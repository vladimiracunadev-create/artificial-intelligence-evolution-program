"""Debt-at-Risk educativo: predicción distribucional de deuda/PIB **sintética**.

DaR(h) = Q0,95(deuda/PIB en t+h | información disponible en t).

Es un ejercicio de predicción por cuantiles inspirado en la *idea* de Furceri et al.
(IMF WP/25/86). No reproduce su metodología, sus datos ni sus resultados: ningún
número de este módulo describe a un país.

Unidades: deuda en % del PIB; crecimiento nominal, tasa de interés nominal, balance
primario (positivo = superávit) y ajuste stock-flujo en % anual (o % del PIB);
condiciones financieras como índice sin unidades (mayor = más restrictivas).

Disponibilidad de información en el origen ``t``: la tasa y las condiciones
financieras se observan en ``t``; deuda, crecimiento y balance primario se publican
con un periodo de retardo, así que solo se conoce su valor de ``t - 1``.
"""

from __future__ import annotations

import math
import random
from functools import lru_cache
from typing import Callable, Sequence

from .risk import (
    _tree,
    coverage_below,
    empirical_quantile,
    fit_boosting,
    fit_forest,
    fit_linear,
    fit_quantile,
    pinball,
)

ECONOMIES = 20
UNSEEN = 5  # las últimas UNSEEN economías sirven para la prueba de generalización
YEARS = 70
TRAIN_END = 39  # último año cuyo dato puede usarse como objetivo de entrenamiento
VALID_END = 51  # último objetivo usado para elegir hiperparámetros
BREAK = 52  # el régimen simulado cambia justo después de validación
HORIZONS = (1, 3, 5)
QUANTILES = (0.5, 0.9, 0.95)
FEATURES = ("deuda_t-1", "crecimiento_t-1", "balance_t-1", "tasa_t", "condiciones_t")
BOOSTING_ROUNDS = (15, 45)  # rejilla fijada antes de evaluar
FOREST_LEAF = (10, 30)

Row = dict
Quantiles = Callable[[Sequence[float]], dict]


# --------------------------------------------------------------------------
# proceso generador
# --------------------------------------------------------------------------
@lru_cache(maxsize=32)
def debt_panel(seed: int, regime_change: bool = True) -> tuple[dict, ...]:
    """Trayectorias anuales de 20 economías ficticias.

    Identidad contable de la deuda (la única parte que no es una elección libre)::

        d_t = d_{t-1} * (1 + r_t/100) / (1 + g_t/100) - pb_t + sfa_t

    El resto es una elección de diseño: un factor común ``z`` mueve las condiciones
    financieras; condiciones restrictivas amplían la varianza del crecimiento y la
    probabilidad de un salto positivo del ajuste stock-flujo (de ahí la cola
    superior). Con ``regime_change``, desde ``BREAK`` suben tasas y saltos y cae el
    crecimiento. Los mismos números aleatorios se consumen con y sin cambio, de modo
    que ambos paneles son contrafactuales comparables.
    """
    rng = random.Random(seed)
    common = [0.0]
    for _ in range(1, YEARS):
        common.append(0.65 * common[-1] + rng.gauss(0, 0.6))

    records: list[dict] = []
    for economy in range(ECONOMIES):
        debt = rng.uniform(25.0, 95.0)
        base_growth = rng.uniform(4.0, 7.0)
        base_rate = base_growth + rng.uniform(-1.5, 0.5)
        growth, rate, balance, conditions = base_growth, base_rate, 0.0, 0.0
        for year in range(YEARS):
            shifted = regime_change and year >= BREAK
            if year:
                previous = conditions
                conditions = 0.6 * conditions + 0.5 * common[year] + rng.gauss(0, 0.4)
                scale = 1.0 + 0.8 * max(previous, 0.0)
                growth = (
                    0.5 * growth + 0.5 * base_growth - 0.5 * previous
                    + rng.gauss(0, 1.1) * scale - (0.5 if shifted else 0.0)
                )
                rate = (
                    0.7 * rate + 0.3 * base_rate + 0.35 * conditions + 0.008 * (debt - 60)
                    + rng.gauss(0, 0.4) + (0.2 if shifted else 0.0)
                )
                balance = (
                    0.6 * balance + 0.04 * (debt - 60) + 0.2 * (growth - base_growth)
                    + rng.gauss(0, 0.9)
                )
                jump_probability = 0.02 + 0.07 * max(previous, 0.0) + (0.04 if shifted else 0.0)
                jump_draw, jump_size = rng.random(), rng.uniform(5.0, 20.0)
                adjustment = rng.gauss(0, 0.8) + (jump_size if jump_draw < jump_probability else 0.0)
                debt = max(
                    debt * (1 + rate / 100) / (1 + growth / 100) - balance + adjustment, 1.0
                )
            records.append(
                {
                    "country": f"D{economy + 1:02d}",
                    "year": year,
                    "debt": debt,
                    "growth": growth,
                    "rate": rate,
                    "balance": balance,
                    "conditions": conditions,
                }
            )
    return tuple(records)


@lru_cache(maxsize=64)
def supervised(seed: int, horizon: int, regime_change: bool = True) -> tuple[Row, ...]:
    """Filas (origen ``t``, objetivo ``t + horizon``) con retardos de publicación.

    El objetivo de ajuste es el **cambio** ``d_{t+h} - d_{t-1}``: los árboles no
    extrapolan niveles. Como ``d_{t-1}`` se conoce en ``t``, sumar ese valor a un
    cuantil del cambio da el mismo cuantil del nivel.
    """
    if horizon < 1:
        raise ValueError("el horizonte debe ser al menos 1")
    panel = debt_panel(seed, regime_change)
    by_key = {(r["country"], r["year"]): r for r in panel}
    rows = []
    for record in panel:
        country, t = record["country"], record["year"]
        if t < 1 or t + horizon >= YEARS:
            continue
        lagged, target = by_key[country, t - 1], by_key[country, t + horizon]
        rows.append(
            {
                "country": country,
                "origin": t,
                "target_year": t + horizon,
                "x": (lagged["debt"], lagged["growth"], lagged["balance"],
                      record["rate"], record["conditions"]),
                "debt_known": lagged["debt"],
                "target": target["debt"],
                "change": target["debt"] - lagged["debt"],
            }
        )
    return tuple(rows)


def split(rows: Sequence[Row]) -> tuple[list[Row], list[Row], list[Row]]:
    """Corta por la fecha del objetivo; los orígenes de cada bloque no ven el futuro."""
    train = [r for r in rows if r["target_year"] <= TRAIN_END]
    valid = [r for r in rows if r["origin"] > TRAIN_END and r["target_year"] <= VALID_END]
    test = [r for r in rows if r["origin"] > VALID_END]
    return train, valid, test


# --------------------------------------------------------------------------
# modelos: todos devuelven una función x -> {q: cuantil del cambio de deuda}
# --------------------------------------------------------------------------
def rearrange(values: dict) -> dict:
    """Corrige cruces reordenando los cuantiles (Chernozhukov et al., 2010)."""
    levels = sorted(values)
    return dict(zip(levels, sorted(values[q] for q in levels)))


def crossing_rate(predictions: Sequence[dict]) -> float:
    """Fracción de filas en que un cuantil menor supera a uno mayor."""
    crossed = 0
    for p in predictions:
        ordered = [p[q] for q in sorted(p)]
        crossed += any(a > b + 1e-9 for a, b in zip(ordered, ordered[1:]))
    return crossed / len(predictions)


def fit_persistence(x, y) -> Quantiles:
    """A. La deuda cambia como solía cambiar, sin mirar ninguna variable."""
    values = {q: empirical_quantile(y, q) for q in QUANTILES}
    return lambda row: dict(values)


def fit_homoskedastic(x, y) -> Quantiles:
    """B. Media lineal más cuantiles de un residuo de varianza constante."""
    mean, _ = fit_linear(x, y)
    residuals = [v - mean(row) for row, v in zip(x, y)]
    offsets = {q: empirical_quantile(residuals, q) for q in QUANTILES}
    return lambda row: {q: mean(row) + offsets[q] for q in QUANTILES}


def fit_quantile_regression(x, y) -> Quantiles:
    """C. Una regresión lineal independiente por cuantil (Koenker y Bassett, 1978)."""
    models = {q: fit_quantile(x, y, q, iterations=30)[0] for q in QUANTILES}
    return lambda row: {q: models[q](row) for q in QUANTILES}


def fit_location_scale(x, y) -> Quantiles:
    """D. y = media(x) + escala(x) * e: la dispersión también depende de x."""
    mean, _ = fit_linear(x, y)
    residuals = [v - mean(row) for row, v in zip(x, y)]
    log_scale, _ = fit_linear(x, [math.log(abs(e) + 0.1) for e in residuals])

    def scale(row):
        return math.exp(max(min(log_scale(row), 6.0), -6.0))

    standardized = [e / scale(row) for row, e in zip(x, residuals)]
    offsets = {q: empirical_quantile(standardized, q) for q in QUANTILES}
    return lambda row: {q: mean(row) + scale(row) * offsets[q] for q in QUANTILES}


def fit_quantile_forest(x, y, seed: int, min_leaf: int = 20, trees: int = 25,
                        depth: int = 5) -> Quantiles:
    """E. Bosque cuantílico (idea de Meinshausen, 2006): las hojas guardan datos."""
    rng = random.Random(seed)
    n_features = max(1, math.ceil(len(x[0]) * 0.6))
    forest = []
    for _ in range(trees):
        sample = [rng.randrange(len(y)) for _ in y]
        forest.append(_tree(x, y, sample, depth, min_leaf, rng, n_features,
                            lambda idx: [y[i] for i in idx]))

    def predict(row):
        weighted = []
        for tree in forest:
            leaf = tree(row)
            weighted.extend((value, 1 / (len(leaf) * len(forest))) for value in leaf)
        weighted.sort()
        out, total, position = {}, 0.0, 0
        for q in QUANTILES:
            while position < len(weighted) - 1 and total + weighted[position][1] < q:
                total += weighted[position][1]
                position += 1
            out[q] = weighted[position][0]
        return out

    return predict


def fit_quantile_boosting(x, y, rounds: int = 45) -> Quantiles:
    """F. Un boosting con pérdida pinball por cuantil."""
    models = {q: fit_boosting(x, y, rounds=rounds, rate=0.1, depth=2, quantile=q)
              for q in QUANTILES}
    return lambda row: {q: models[q](row) for q in QUANTILES}


SIMPLE_MODELS = {
    "persistencia": fit_persistence,
    "lineal_varianza_constante": fit_homoskedastic,
    "regresion_cuantilica": fit_quantile_regression,
    "localizacion_escala": fit_location_scale,
}


# --------------------------------------------------------------------------
# evaluación
# --------------------------------------------------------------------------
def predict_levels(model: Quantiles, rows: Sequence[Row]) -> list[dict]:
    """Cuantiles del nivel de deuda/PIB, sin corregir cruces."""
    return [{q: r["debt_known"] + value for q, value in model(r["x"]).items()} for r in rows]


def evaluate(rows: Sequence[Row], raw: Sequence[dict]) -> dict:
    """Métricas sobre cuantiles ya reordenados; informa el cruce previo."""
    fixed = [rearrange(p) for p in raw]
    y = [r["target"] for r in rows]
    result = {
        f"pinball_p{round(q * 100)}": round(pinball(y, [p[q] for p in fixed], q), 4)
        for q in QUANTILES
    }
    result["cobertura_p95"] = round(coverage_below(y, [p[0.95] for p in fixed]), 4)
    result["cobertura_p50"] = round(coverage_below(y, [p[0.5] for p in fixed]), 4)
    result["brecha_p95_p50_media"] = round(sum(p[0.95] - p[0.5] for p in fixed) / len(fixed), 4)
    result["cruce_antes_de_reordenar"] = round(crossing_rate(raw), 4)
    return result


def _pinball_mean(rows, model) -> float:
    fixed = [rearrange(p) for p in predict_levels(model, rows)]
    y = [r["target"] for r in rows]
    return sum(pinball(y, [p[q] for p in fixed], q) for q in QUANTILES) / len(QUANTILES)


def _xy(rows):
    return [r["x"] for r in rows], [r["change"] for r in rows]


@lru_cache(maxsize=32)
def fit_all(seed: int, horizon: int) -> tuple[dict, dict]:
    """Ajusta los seis modelos; los hiperparámetros se eligen solo en validación."""
    train, valid, _ = split(supervised(seed, horizon))
    x, y = _xy(train)
    models = {name: fit(x, y) for name, fit in SIMPLE_MODELS.items()}

    forests = {leaf: fit_quantile_forest(x, y, seed, min_leaf=leaf) for leaf in FOREST_LEAF}
    leaf = min(forests, key=lambda k: _pinball_mean(valid, forests[k]))
    models["bosque_cuantilico"] = forests[leaf]

    boosts = {n: fit_quantile_boosting(x, y, rounds=n) for n in BOOSTING_ROUNDS}
    rounds = min(boosts, key=lambda k: _pinball_mean(valid, boosts[k]))
    models["boosting_cuantilico"] = boosts[rounds]
    return models, {"bosque_min_hoja": leaf, "boosting_rondas": rounds}


def _group_calibration(train, rows, predictions) -> dict:
    """Cobertura del P95 según deuda alta o baja; el corte se fija en entrenamiento."""
    cut = empirical_quantile([r["debt_known"] for r in train], 0.5)
    out = {}
    for name, keep in (("deuda_baja", lambda d: d <= cut), ("deuda_alta", lambda d: d > cut)):
        members = [(r, p) for r, p in zip(rows, predictions) if keep(r["debt_known"])]
        if members:
            out[name] = {
                "n": len(members),
                "cobertura_p95": round(coverage_below(
                    [r["target"] for r, _ in members],
                    [rearrange(p)[0.95] for _, p in members]), 4),
            }
    return out


def _tail_errors(rows, predictions) -> dict:
    """Qué pasa en el 10 % de mayores aumentos de deuda observados en prueba.

    Es un diagnóstico condicionado al resultado: sirve para entender fallos, no
    para elegir modelos (premiaría pronosticar siempre alto).
    """
    cut = empirical_quantile([r["change"] for r in rows], 0.9)
    tail = [(r, rearrange(p)[0.95]) for r, p in zip(rows, predictions) if r["change"] >= cut]
    return {
        "n": len(tail),
        "fraccion_sobre_p95": round(sum(r["target"] > q for r, q in tail) / len(tail), 4),
        "exceso_medio_sobre_p95": round(sum(max(r["target"] - q, 0) for r, q in tail) / len(tail), 4),
    }


def bootstrap_p95_spread(seed: int, horizon: int, draws: int = 40) -> dict:
    """Incertidumbre **epistémica** del P95: reajustar con años remuestreados.

    Su dispersión indica cuánto cambia la estimación con otra muestra. No es la
    incertidumbre aleatoria (la brecha P95-P50), que no desaparece con más datos.
    Remuestrear años sueltos ignora la dependencia entre años solapados.
    """
    train, _, test = split(supervised(seed, horizon))
    years: dict[int, list[Row]] = {}
    for row in train:
        years.setdefault(row["origin"], []).append(row)
    blocks = list(years.values())
    rng = random.Random(seed)
    sample_rows = test[::10]
    estimates = [[] for _ in sample_rows]
    for _ in range(draws):
        sample = [r for _ in blocks for r in blocks[rng.randrange(len(blocks))]]
        model = fit_location_scale(*_xy(sample))
        for store, p in zip(estimates, predict_levels(model, sample_rows)):
            store.append(p[0.95])
    widths = [empirical_quantile(e, 0.95) - empirical_quantile(e, 0.05) for e in estimates]
    return {"remuestreos": draws, "ancho_ic90_medio_del_p95": round(sum(widths) / len(widths), 4)}


def p95_importance(seed: int, horizon: int, name: str = "localizacion_escala") -> dict:
    """Cuánto empeora la pinball P95 de prueba al barajar cada variable.

    Describe en qué se apoya el modelo; no identifica causas de la deuda.
    """
    _, _, test = split(supervised(seed, horizon))
    model = fit_all(seed, horizon)[0][name]
    base = evaluate(test, predict_levels(model, test))["pinball_p95"]
    rng = random.Random(seed)
    out = {}
    for i, feature in enumerate(FEATURES):
        column = [r["x"][i] for r in test]
        rng.shuffle(column)
        permuted = [{**r, "x": (*r["x"][:i], v, *r["x"][i + 1:])} for r, v in zip(test, column)]
        out[feature] = round(
            evaluate(permuted, predict_levels(model, permuted))["pinball_p95"] - base, 4)
    return out


@lru_cache(maxsize=8)
def debt_at_risk_experiment(seed: int) -> dict:
    """Experimento D completo para los tres horizontes."""
    horizons = {}
    for horizon in HORIZONS:
        train, valid, test = split(supervised(seed, horizon))
        models, chosen = fit_all(seed, horizon)
        scores = {}
        for name, model in models.items():
            raw = predict_levels(model, test)
            scores[name] = {
                "validacion": evaluate(valid, predict_levels(model, valid)),
                "prueba": evaluate(test, raw),
                "grupos_prueba": _group_calibration(train, test, raw),
                "cola_prueba": _tail_errors(test, raw),
            }
        horizons[str(horizon)] = {
            "filas": {"train": len(train), "validacion": len(valid), "prueba": len(test)},
            "hiperparametros_elegidos_en_validacion": chosen,
            "modelos": scores,
        }

    middle = HORIZONS[1]
    # Sensibilidad al régimen: mismos modelos y azar, prueba sin el cambio.
    _, _, stable_test = split(supervised(seed, middle, regime_change=False))
    models, _ = fit_all(seed, middle)
    regime = {
        name: {
            "cobertura_p95_sin_cambio": evaluate(
                stable_test, predict_levels(model, stable_test))["cobertura_p95"],
            "cobertura_p95_con_cambio": horizons[str(middle)]["modelos"][name]["prueba"]["cobertura_p95"],
        }
        for name, model in models.items()
    }

    # Economías no observadas: se ajusta sin las últimas UNSEEN.
    train, _, test = split(supervised(seed, middle))
    hidden = {f"D{i:02d}" for i in range(ECONOMIES - UNSEEN + 1, ECONOMIES + 1)}
    unseen_test = [r for r in test if r["country"] in hidden]
    unseen = {}
    for name, fit in SIMPLE_MODELS.items():
        restricted = fit(*_xy([r for r in train if r["country"] not in hidden]))
        unseen[name] = {
            "pinball_p95_ajustado_con_todas": evaluate(
                unseen_test, predict_levels(models[name], unseen_test))["pinball_p95"],
            "pinball_p95_sin_haberlas_visto": evaluate(
                unseen_test, predict_levels(restricted, unseen_test))["pinball_p95"],
        }

    return {
        "tarea": "D: Debt-at-Risk, cuantil 95 % de deuda/PIB en t+h",
        "unidad": "% del PIB sintético",
        "horizontes": horizons,
        "sensibilidad_al_regimen_h3": regime,
        "economias_no_observadas_h3": unseen,
        "incertidumbre_epistemica_h3": bootstrap_p95_spread(seed, middle),
        "importancia_p95_localizacion_escala_h3": p95_importance(seed, middle),
    }


@lru_cache(maxsize=4)
def multi_seed_summary(seeds: tuple[int, ...] = tuple(range(1, 11)), horizon: int = 3) -> dict:
    """Repite los modelos A-D en varios mundos sintéticos."""
    losses = {name: [] for name in SIMPLE_MODELS}
    coverages = {name: [] for name in SIMPLE_MODELS}
    for seed in seeds:
        train, _, test = split(supervised(seed, horizon))
        for name, fit in SIMPLE_MODELS.items():
            result = evaluate(test, predict_levels(fit(*_xy(train)), test))
            losses[name].append(result["pinball_p95"])
            coverages[name].append(result["cobertura_p95"])
    winners = [min(losses, key=lambda name: losses[name][i]) for i in range(len(seeds))]
    return {
        "horizonte": horizon,
        "semillas": list(seeds),
        "modelos": {
            name: {
                "pinball_p95_medio": round(sum(losses[name]) / len(seeds), 4),
                "cobertura_p95_min": round(min(coverages[name]), 4),
                "cobertura_p95_max": round(max(coverages[name]), 4),
                "semillas_ganadas": winners.count(name),
            }
            for name in SIMPLE_MODELS
        },
    }
