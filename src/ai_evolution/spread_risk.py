"""Predicción de spreads **sintéticos** en puntos básicos y escenario de refinanciamiento.

Tres cosas distintas que este módulo mantiene separadas:

* una **predicción**: sale de un modelo entrenado y evaluado sobre datos sintéticos;
* un **supuesto**: un spread o una tasa que alguien escribe en un escenario;
* un **cálculo**: aritmética determinista de intereses sobre lo anterior.

Ningún número describe un país, un mercado ni un instrumento real. Unidades: spread
en puntos básicos (pb); tasas y crecimiento en % anual; deuda en % del PIB; montos
en millones de US$. 100 pb = 1 punto porcentual.

Disponibilidad en el origen ``t`` (trimestral): precios y encuestas se observan en
``t``; deuda, balance y fragilidad bancaria se publican con un trimestre de retardo.
El riesgo de cola del crecimiento no se observa: se **estima** solo con entrenamiento.
"""

from __future__ import annotations

import math
import random
from functools import lru_cache
from typing import Callable, Sequence

from .risk import (
    coverage_below,
    empirical_quantile,
    fit_boosting,
    fit_forest,
    fit_linear,
    fit_quantile,
    mae,
    pinball,
    rmse,
)

ECONOMIES = 10
QUARTERS = 100
TRAIN_END = 59
VALID_END = 79
BREAK = 80
HORIZONS = (1, 4, 8, 12)  # trimestres: 3 meses, 1, 2 y 3 años
FEATURES = (
    "log_spread", "deuda_pib", "crecimiento_esperado", "balance_primario", "tasa_referencia",
    "condiciones_globales", "tension_global", "fragilidad_bancaria", "exposicion_externa",
    "necesidad_refinanciamiento", "cola_crecimiento_estimada",
)
ACCESS_LIMIT_BP = 1500.0  # supuesto del ejercicio, no una regla de mercado


# --------------------------------------------------------------------------
# datos
# --------------------------------------------------------------------------
@lru_cache(maxsize=16)
def spread_panel(seed: int, regime_change: bool = True) -> tuple[dict, ...]:
    """10 economías ficticias, 100 trimestres. El spread se genera en pb.

    Dinámica lineal en el logaritmo (el spread no puede ser negativo) con saltos.
    Desde ``BREAK`` sube la sensibilidad a la deuda y a la tensión. Los mismos
    números aleatorios se consumen con y sin cambio de régimen.
    """
    rng = random.Random(seed)
    stress, world, reference = [0.0], [0.0], [3.0]
    for _ in range(1, QUARTERS):
        stress.append(0.75 * stress[-1] + rng.gauss(0, 0.5))
        world.append(0.8 * world[-1] + 0.3 * stress[-1] + rng.gauss(0, 0.3))
        reference.append(max(0.9 * reference[-1] + 0.3 + rng.gauss(0, 0.2), 0.0))

    rows = []
    for index in range(ECONOMIES):
        level = rng.uniform(math.log(120), math.log(350))
        exposure = rng.uniform(0.2, 0.8)
        log_spread, debt = level, rng.uniform(30.0, 80.0)
        growth, balance, fragility, need = 2.5, 0.0, 0.0, rng.uniform(8.0, 18.0)
        for t in range(QUARTERS):
            if t:
                shifted = regime_change and t >= BREAK
                old_debt, old_fragility = debt, fragility
                growth = 0.6 * growth + 0.8 - 0.7 * stress[t] + rng.gauss(0, 1.4)
                balance = 0.7 * balance + 0.008 * (debt - 55) + 0.1 * (growth - 2.0) + rng.gauss(0, 0.4)
                fragility = 0.85 * fragility + 0.2 * stress[t - 1] + rng.gauss(0, 0.25)
                need = max(0.85 * need + 1.8 + rng.gauss(0, 0.8), 1.0)
                debt = max(debt + 0.08 * (reference[t] + math.exp(log_spread) / 100 - growth - 2.5)
                           - 0.5 * balance - 0.05 * (debt - 55) + rng.gauss(0, 0.8), 5.0)
                jump_draw, jump = rng.random(), rng.uniform(0.3, 0.9)
                log_spread = (
                    0.15 * level + 0.85 * log_spread
                    + (0.004 if shifted else 0.0025) * (old_debt - 55)
                    + (0.12 if shifted else 0.06) * stress[t - 1]
                    + 0.03 * world[t - 1] + 0.05 * old_fragility
                    - 0.015 * (growth - 2.0) + 0.04 * exposure * stress[t - 1]
                    + (0.04 if shifted else 0.0)
                    + (jump if jump_draw < (0.05 if shifted else 0.02) else 0.0)
                    + rng.gauss(0, 0.10)
                )
                # topes del generador: evitan una espiral sin fin entre deuda y spread
                log_spread = min(max(log_spread, math.log(20)), math.log(5000))
                debt = min(debt, 200.0)
            rows.append({
                "country": f"S{index + 1:02d}", "t": t, "spread_bp": math.exp(log_spread),
                "debt": debt, "growth": growth, "balance": balance, "reference": reference[t],
                "world": world[t], "stress": stress[t], "fragility": fragility,
                "exposure": exposure, "need": need,
            })
    return tuple(rows)


@lru_cache(maxsize=16)
def tail_growth_model(seed: int, regime_change: bool = True):
    """Cuantil 5 % del crecimiento del trimestre siguiente, ajustado solo con train."""
    panel = spread_panel(seed, regime_change)
    by_key = {(r["country"], r["t"]): r for r in panel}
    x, y = [], []
    for r in panel:
        if r["t"] + 1 <= TRAIN_END:
            x.append((r["growth"], r["stress"]))
            y.append(by_key[r["country"], r["t"] + 1]["growth"])
    return fit_quantile(x, y, 0.05, iterations=25)[0]


@lru_cache(maxsize=64)
def supervised(seed: int, horizon: int, regime_change: bool = True) -> tuple[dict, ...]:
    """Filas (origen t, objetivo t+horizonte). El modelo predice el cambio logarítmico."""
    if not isinstance(horizon, int) or horizon < 1:
        raise ValueError("el horizonte es un entero de trimestres >= 1")
    panel = spread_panel(seed, regime_change)
    by_key = {(r["country"], r["t"]): r for r in panel}
    tail = tail_growth_model(seed, regime_change)
    history: dict[str, list[float]] = {}
    out = []
    for r in panel:
        country, t = r["country"], r["t"]
        seen = history.setdefault(country, [])
        seen.append(r["spread_bp"])
        if t < 1 or t + horizon >= QUARTERS:
            continue
        lag = by_key[country, t - 1]
        target = by_key[country, t + horizon]["spread_bp"]
        x = (math.log(r["spread_bp"]), lag["debt"], r["growth"], lag["balance"], r["reference"],
             r["world"], r["stress"], lag["fragility"], r["exposure"], r["need"],
             tail((r["growth"], r["stress"])))
        out.append({
            "country": country, "origin": t, "target_t": t + horizon, "x": x,
            "spread_bp": r["spread_bp"], "history_mean_bp": sum(seen) / len(seen),
            "target_bp": target, "change": math.log(target / r["spread_bp"]),
        })
    return tuple(out)


def split(rows: Sequence[dict]):
    train = [r for r in rows if r["target_t"] <= TRAIN_END]
    valid = [r for r in rows if r["origin"] > TRAIN_END and r["target_t"] <= VALID_END]
    test = [r for r in rows if r["origin"] > VALID_END]
    return train, valid, test


# --------------------------------------------------------------------------
# modelos: función fila -> spread en pb
# --------------------------------------------------------------------------
def _xy(rows):
    return [r["x"] for r in rows], [r["change"] for r in rows]


def _from_change(model) -> Callable[[dict], float]:
    # el recorte evita que una extrapolación lineal absurda desborde la exponencial
    return lambda r: r["spread_bp"] * math.exp(max(min(model(r["x"]), 3.0), -3.0))


def fit_models(train: Sequence[dict], seed: int) -> dict[str, Callable[[dict], float]]:
    x, y = _xy(train)
    ar, _ = fit_linear([(row[0],) for row in x], y)
    linear, _ = fit_linear(x, y)
    median, _ = fit_quantile(x, y, 0.5, iterations=25)
    return {
        "persistencia": lambda r: r["spread_bp"],
        "media_historica": lambda r: r["history_mean_bp"],
        "autoregresivo_1": _from_change(lambda row: ar((row[0],))),
        "regresion_lineal": _from_change(linear),
        "random_forest": _from_change(fit_forest(x, y, seed, trees=20, depth=5, min_leaf=15)),
        "gradient_boosting": _from_change(fit_boosting(x, y, rounds=30, rate=0.1)),
        "cuantilica_mediana": _from_change(median),
    }


def fit_interval(train: Sequence[dict], low: float = 0.05, high: float = 0.95):
    """Regresión cuantílica para un intervalo nominal ``high - low``."""
    x, y = _xy(train)
    lower, upper = (fit_quantile(x, y, q, iterations=25)[0] for q in (low, high))
    lo, hi = _from_change(lower), _from_change(upper)
    return lambda r: tuple(sorted((lo(r), hi(r))))  # reordenar evita el cruce


def evaluate(rows: Sequence[dict], predict) -> dict:
    y = [r["target_bp"] for r in rows]
    p = [predict(r) for r in rows]
    cut = empirical_quantile(y, 0.9)
    extreme = [(a, b) for a, b in zip(y, p) if a >= cut]
    return {
        "mae_pb": round(mae(y, p), 2),
        "rmse_pb": round(rmse(y, p), 2),
        "mae_extremos_pb": round(mae([a for a, _ in extreme], [b for _, b in extreme]), 2),
        "sesgo_pb": round(sum(b - a for a, b in zip(y, p)) / len(y), 2),
    }


def evaluate_interval(rows: Sequence[dict], interval) -> dict:
    y = [r["target_bp"] for r in rows]
    bounds = [interval(r) for r in rows]
    low, high = [b[0] for b in bounds], [b[1] for b in bounds]
    return {
        "cobertura_nominal": 0.9,
        "cobertura": round(sum(a <= v <= b for v, a, b in zip(y, low, high)) / len(y), 4),
        "bajo_p05": round(coverage_below(y, low), 4),
        "sobre_p95": round(sum(v > b for v, b in zip(y, high)) / len(y), 4),
        "ancho_medio_pb": round(sum(b - a for a, b in bounds) / len(y), 2),
        "pinball_p95_pb": round(pinball(y, high, 0.95), 2),
    }


@lru_cache(maxsize=32)
def fit_horizon(seed: int, horizon: int):
    train, _, _ = split(supervised(seed, horizon))
    return fit_models(train, seed), fit_interval(train)


@lru_cache(maxsize=32)
def horizon_report(seed: int, horizon: int) -> dict:
    """Evalúa un horizonte. El modelo recomendado se elige **solo** con validación."""
    train, valid, test = split(supervised(seed, horizon))
    models, interval = fit_horizon(seed, horizon)
    scores = {name: {"validacion": evaluate(valid, m), "prueba": evaluate(test, m)}
              for name, m in models.items()}
    chosen = min(scores, key=lambda n: scores[n]["validacion"]["mae_pb"])
    return {
        "horizonte_trimestres": horizon,
        "filas": {"train": len(train), "validacion": len(valid), "prueba": len(test)},
        "modelos": scores,
        "elegido_en_validacion": chosen,
        "degradacion_mae_prueba_sobre_validacion": round(
            scores[chosen]["prueba"]["mae_pb"] / scores[chosen]["validacion"]["mae_pb"], 3),
        "intervalo_90": {"validacion": evaluate_interval(valid, interval),
                         "prueba": evaluate_interval(test, interval)},
    }


def direct_versus_iterated(seed: int, horizon: int = 8) -> dict:
    """Modelo directo a ``horizon`` frente a repetir ``horizon`` veces uno a un trimestre."""
    one, _, _ = split(supervised(seed, 1))
    ar, _ = fit_linear([(r["x"][0],) for r in one], [r["change"] for r in one])
    train, _, test = split(supervised(seed, horizon))
    direct, _ = fit_linear([(r["x"][0],) for r in train], [r["change"] for r in train])

    def iterated(r):
        value = r["x"][0]
        for _ in range(horizon):  # cada paso consume la predicción anterior
            value += ar((value,))
        return math.exp(value)

    return {
        "horizonte_trimestres": horizon,
        "directo_mae_pb": evaluate(test, lambda r: r["spread_bp"] * math.exp(direct((r["x"][0],))))["mae_pb"],
        "iterado_mae_pb": evaluate(test, iterated)["mae_pb"],
    }


def regime_sensitivity(seed: int, horizon: int = 4) -> dict:
    models, interval = fit_horizon(seed, horizon)
    out = {}
    for name, flag in (("sin_cambio", False), ("con_cambio", True)):
        _, _, test = split(supervised(seed, horizon, flag))
        out[name] = {"mae_lineal_pb": evaluate(test, models["regresion_lineal"])["mae_pb"],
                     "cobertura_90": evaluate_interval(test, interval)["cobertura"]}
    return out


def data_problems(seed: int, horizon: int = 4) -> dict:
    """Datos incompletos (imputados) y sesgo de selección (se borran las crisis)."""
    train, _, test = split(supervised(seed, horizon))
    medians = [empirical_quantile([r["x"][i] for r in train], 0.5) for i in range(len(FEATURES))]
    rng = random.Random(seed)

    def hide(rows):  # 20 % de las variables (no el spread) faltan al azar
        return [{**r, "x": (r["x"][0], *(medians[i] if rng.random() < 0.2 else v
                                         for i, v in enumerate(r["x"]) if i))} for r in rows]

    def linear(rows):
        return _from_change(fit_linear(*_xy(rows))[0])

    cut = empirical_quantile([r["target_bp"] for r in train], 0.85)
    calm = [r for r in train if r["target_bp"] <= cut]
    return {
        "completo": evaluate(test, linear(train)),
        "incompleto_imputado": evaluate(hide(test), linear(hide(train))),
        "entrenado_sin_episodios_altos": evaluate(test, linear(calm)),
    }


# --------------------------------------------------------------------------
# abstención
# --------------------------------------------------------------------------
@lru_cache(maxsize=16)
def training_support(seed: int, horizon: int) -> dict:
    train, _, _ = split(supervised(seed, horizon))
    return {
        "paises": frozenset(r["country"] for r in train),
        "rangos": tuple((min(r["x"][i] for r in train), max(r["x"][i] for r in train))
                        for i in range(len(FEATURES))),
    }


def applicability(case: dict, support: dict) -> dict:
    """Decide si el modelo puede dar una cifra defendible para ``case``.

    ``case`` lleva ``country``, ``x`` y opcionalmente ``market_access`` y
    ``defaulted``. Estar dentro del rango no garantiza que la cifra sea buena.
    """
    stop, warn = [], []
    if case.get("defaulted"):
        stop.append("incumplimiento o reestructuración: el spread deja de medir lo mismo")
    if case.get("market_access") is False:
        stop.append("sin compradores: no hay precio al que refinanciar")
    if math.exp(case["x"][0]) > ACCESS_LIMIT_BP:
        stop.append(f"spread actual sobre {ACCESS_LIMIT_BP:.0f} pb: fuera del uso previsto")
    outside = [name for name, value, (lo, hi) in zip(FEATURES, case["x"], support["rangos"])
               if not lo <= value <= hi]
    if len(outside) >= 2:
        stop.append("varias variables fuera del rango de entrenamiento: " + ", ".join(outside))
    elif outside:
        warn.append("variable fuera del rango de entrenamiento: " + outside[0])
    far = [name for name, value, (lo, hi) in zip(FEATURES, case["x"], support["rangos"])
           if not lo - 0.25 * (hi - lo) <= value <= hi + 0.25 * (hi - lo)]
    if far:
        stop.append("extrapolación lejana (más de 25 % del rango): " + ", ".join(far))
    if case.get("country") not in support["paises"]:
        warn.append("economía no representada en entrenamiento")
    status = "abstencion" if stop else "advertencia" if warn else "sin_alertas"
    return {"estado": status, "motivos": stop + warn}


def predict_spread(case: dict, seed: int, horizon: int) -> dict:
    """Predicción en pb, o ``None`` con motivos cuando corresponde abstenerse."""
    check = applicability(case, training_support(seed, horizon))
    if check["estado"] != "abstencion":
        coverage = horizon_report(seed, horizon)["intervalo_90"]["validacion"]["cobertura"]
        if coverage < 0.8:  # solo mira validación, nunca la prueba
            check = {"estado": "advertencia", "motivos": check["motivos"] + [
                f"intervalo mal calibrado en validación (cobertura {coverage} para 0,9)"]}
    if horizon > 4 and check["estado"] != "abstencion":
        check = {"estado": "advertencia", "motivos": check["motivos"] + [
            "horizonte de varios años: pocas observaciones independientes para validarlo"]}
    out = {"origen": "prediccion_de_modelo_sintetico", "horizonte_trimestres": horizon,
           **check, "spread_pb": None, "intervalo_90_pb": None}
    if check["estado"] != "abstencion":
        models, interval = fit_horizon(seed, horizon)
        row = {**case, "spread_bp": math.exp(case["x"][0]),
               "history_mean_bp": case.get("history_mean_bp", math.exp(case["x"][0]))}
        central = models["cuantilica_mediana"](row)
        low, high = interval(row)
        # los tres cuantiles se ajustan por separado: se reordenan si se cruzan
        low, central, high = sorted((low, central, high))
        out["spread_pb"] = round(central, 1)
        out["intervalo_90_pb"] = [round(low, 1), round(high, 1)]
    return out


def stress_case(seed: int, **changes) -> dict:
    """Caso hipotético: la mediana de entrenamiento de S01 con cambios explícitos."""
    train, _, _ = split(supervised(seed, 4))
    base = [empirical_quantile([r["x"][i] for r in train], 0.5) for i in range(len(FEATURES))]
    flags = {k: changes.pop(k) for k in ("country", "market_access", "defaulted") if k in changes}
    spread = changes.pop("spread_bp", None)
    if spread is not None:
        base[0] = math.log(spread)
    for name, value in changes.items():
        base[FEATURES.index(name)] = value
    return {"country": "S01", "x": tuple(base), **flags}


# --------------------------------------------------------------------------
# escenario: cálculo determinista
# --------------------------------------------------------------------------
def total_rate(reference_rate: float, spread_bp: float) -> float:
    """Tasa anual como fracción: referencia (fracción) + pb / 10 000."""
    if spread_bp < 0:
        raise ValueError("este ejercicio no admite spreads negativos")
    return reference_rate + spread_bp / 10_000


def refinancing_scenario(
    spreads_bp: Sequence[float], *, principal_musd: float = 6000.0,
    reference_rate: float = 0.04, access: Sequence[float] | None = None,
) -> list[dict]:
    """Un principal que vence y se refinancia cada año.

    ``access`` es la fracción que el mercado acepta refinanciar. Los intereses se
    calculan solo sobre lo efectivamente refinanciado; el resto es una **brecha de
    financiamiento** que habría que cubrir de otra forma (aquí no se modela cómo) y
    no vuelve a ofrecerse al mercado.
    """
    shares = [1.0] * len(spreads_bp) if access is None else list(access)
    if len(shares) != len(spreads_bp) or any(not 0 <= s <= 1 for s in shares):
        raise ValueError("access debe tener una fracción entre 0 y 1 por año")
    outstanding, out = principal_musd, []
    for year, (spread, share) in enumerate(zip(spreads_bp, shares), start=1):
        rate = total_rate(reference_rate, spread)
        refinanced = outstanding * share
        out.append({
            "año": year, "spread_pb": spread, "tasa_total": round(rate, 6),
            "refinanciado_musd": round(refinanced, 2),
            "intereses_musd": round(refinanced * rate, 2),
            "brecha_musd": round(outstanding - refinanced, 2),
        })
        outstanding = refinanced
    return out


def feedback_scenario(base_spreads_bp: Sequence[float], *, debt_pct: float = 60.0,
                      growth: float = -0.02, reference_rate: float = 0.04,
                      primary_balance: float = -2.0, bp_per_debt_point: float = 5.0) -> list[dict]:
    """Retroalimentación spread-deuda **supuesta**, sin usar información futura.

    El spread del año t depende de la deuda cerrada en t-1; la deuda de t depende
    de ese spread. Supone que toda la deuda se repreciar cada año.
    """
    debt, out = debt_pct, []
    for year, base in enumerate(base_spreads_bp, start=1):
        spread = base + bp_per_debt_point * max(debt - debt_pct, 0.0)
        debt = debt * (1 + total_rate(reference_rate, spread)) / (1 + growth) - primary_balance
        out.append({"año": year, "spread_pb": round(spread, 1), "deuda_pib_cierre": round(debt, 2)})
    return out


ASSUMED_SPREADS_BP = (250, 400, 600, 850, 1100)  # supuesto: tensión gradual


def six_billion_example(seed: int) -> dict:
    """US$6.000 millones con spreads supuestos y, aparte, predichos."""
    assumed = refinancing_scenario(ASSUMED_SPREADS_BP)
    no_access = refinancing_scenario(ASSUMED_SPREADS_BP, access=(1, 1, 0.8, 0.5, 0.0))
    case = stress_case(seed, spread_bp=250, crecimiento_esperado=-2.0, tension_global=1.0,
                       condiciones_globales=1.0)
    predicted = []
    for year, horizon in enumerate((4, 8, 12), start=1):
        forecast = predict_spread(case, seed, horizon)
        entry = {"año": year, **forecast}
        if forecast["spread_pb"] is not None:
            values = [forecast["intervalo_90_pb"][0], forecast["spread_pb"], forecast["intervalo_90_pb"][1]]
            entry["intereses_musd_bajo_central_alto"] = [
                refinancing_scenario([v])[0]["intereses_musd"] for v in values]
        predicted.append(entry)
    return {
        "supuestos": {"principal_musd": 6000, "tasa_referencia": 0.04,
                      "crecimiento_esperado": -0.02, "origen_de_spreads": "inventados para el ejercicio"},
        "con_spreads_supuestos": assumed,
        "con_acceso_restringido_supuesto": no_access,
        "con_spreads_predichos_sinteticos": predicted,
        "sin_prediccion": "años 4 y 5: no hay modelo evaluado para esos horizontes",
        "retroalimentacion_supuesta": feedback_scenario(ASSUMED_SPREADS_BP),
    }


@lru_cache(maxsize=8)
def spread_experiment(seed: int) -> dict:
    """Experimento E completo."""
    failures = {
        "crecimiento_-10": stress_case(seed, crecimiento_esperado=-10.0),
        "salto_de_spread": stress_case(seed, spread_bp=3000),
        "sin_compradores": stress_case(seed, market_access=False),
        "incumplimiento": stress_case(seed, defaulted=True),
        "pais_no_visto": stress_case(seed, country="ZZ"),
        "deuda_fuera_de_rango": stress_case(seed, deuda_pib=250.0),
    }
    return {
        "tarea": "E: spread futuro en puntos básicos (sintético)",
        "horizontes": {str(h): horizon_report(seed, h) for h in HORIZONS},
        "directo_frente_a_iterado": direct_versus_iterated(seed),
        "sensibilidad_al_regimen_h4": regime_sensitivity(seed),
        "datos_defectuosos_h4": data_problems(seed),
        "casos_de_fallo": {name: predict_spread(case, seed, 4) for name, case in failures.items()},
        "escenario_6000_millones": six_billion_example(seed),
    }
