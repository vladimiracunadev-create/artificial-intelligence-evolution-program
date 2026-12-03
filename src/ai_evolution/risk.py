"""Predicción bajo incertidumbre sobre un panel económico **sintético**.

Caso educativo de riesgo: ningún dato es real y ningún resultado describe un país,
un mercado ni la investigación aplicada que inspira el caso. Solo usa la
biblioteca estándar para que cada algoritmo se pueda leer y depurar.

Convención temporal (la regla anti-fuga de todo el módulo): una fila fechada en
``t`` contiene solo información observable al cierre de ``t`` y su objetivo se
observa en ``t + 1``. Un bloque de entrenamiento que termina en ``t_fin`` excluye
las filas cuyo objetivo cae después de ``t_fin``.
"""

from __future__ import annotations

import math
import random
from functools import lru_cache
from typing import Callable, Sequence

COUNTRIES = 8
QUARTERS = 100
TRAIN_END = 59  # último trimestre observable al entrenar
VALID_END = 79  # último trimestre usado para elegir y calibrar
BREAK = 80  # cambio de régimen simulado: empieza justo en el bloque de prueba
FEATURES = ("spread", "fragility", "global_risk", "debt", "growth")

Row = dict
Model = Callable[[Sequence[float]], float]


# --------------------------------------------------------------------------
# datos
# --------------------------------------------------------------------------
@lru_cache(maxsize=16)
def synthetic_panel(seed: int) -> tuple[Row, ...]:
    """Panel trimestral sintético: 8 economías ficticias, 100 trimestres.

    El proceso generador es conocido a propósito: es mayormente lineal, la
    varianza del crecimiento aumenta con la fragilidad (de ahí que el cuantil 5 %
    se mueva distinto que la media) y desde ``BREAK`` cambian los coeficientes.
    """
    rng = random.Random(seed)
    global_risk = [0.0]
    for _ in range(1, QUARTERS):
        global_risk.append(0.7 * global_risk[-1] + rng.gauss(0, 0.6))

    rows: list[Row] = []
    for country in range(COUNTRIES):
        level = rng.uniform(1.5, 3.0)
        debt, fragility, growth, spread = rng.uniform(-0.5, 0.5), 0.0, 1.0, level
        history = []
        for t in range(QUARTERS):
            if t:
                shifted = t >= BREAK
                previous_fragility = fragility
                fragility = 0.8 * fragility + 0.25 * global_risk[t - 1] + rng.gauss(0, 0.35)
                scale = 0.6 * (1 + 0.8 * max(previous_fragility, 0.0))
                growth = (
                    0.6 + 0.4 * growth - 0.25 * previous_fragility
                    - 0.2 * global_risk[t - 1] + rng.gauss(0, scale)
                )
                jump = rng.uniform(0.8, 2.0) if rng.random() < 0.03 else 0.0
                spread = (
                    0.25 * level + 0.75 * spread
                    + (0.55 if shifted else 0.25) * previous_fragility
                    + 0.2 * global_risk[t - 1]
                    + (0.45 * max(debt, 0.0) if shifted else 0.0)
                    + (0.35 if shifted else 0.0)
                    + jump + rng.gauss(0, 0.25)
                )
                debt = 0.97 * debt + rng.gauss(0, 0.08) + (0.03 if shifted else 0.0)
            history.append((spread, fragility, global_risk[t], debt, growth))
        for t in range(QUARTERS - 1):
            rows.append(
                {
                    "country": f"E{country + 1:02d}",
                    "t": t,
                    "x": history[t],
                    "next_spread": history[t + 1][0],
                    "next_growth": history[t + 1][4],
                }
            )
    return tuple(rows)


def temporal_split(rows: Sequence[Row]) -> tuple[list[Row], list[Row], list[Row]]:
    """Corta por la fecha del **objetivo** (t + 1), no por la fecha de la fila."""
    train = [r for r in rows if r["t"] + 1 <= TRAIN_END]
    valid = [r for r in rows if TRAIN_END <= r["t"] and r["t"] + 1 <= VALID_END]
    test = [r for r in rows if r["t"] >= VALID_END]
    return train, valid, test


# --------------------------------------------------------------------------
# modelos
# --------------------------------------------------------------------------
def _solve(matrix: list[list[float]], vector: list[float]) -> list[float]:
    n = len(vector)
    a = [row[:] + [vector[i]] for i, row in enumerate(matrix)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(a[r][col]))
        a[col], a[pivot] = a[pivot], a[col]
        for r in range(col + 1, n):
            factor = a[r][col] / a[col][col]
            a[r] = [v - factor * p for v, p in zip(a[r], a[col])]
    out = [0.0] * n
    for r in range(n - 1, -1, -1):
        out[r] = (a[r][n] - sum(a[r][c] * out[c] for c in range(r + 1, n))) / a[r][r]
    return out


def _weighted_ls(design: list[list[float]], y: Sequence[float], weights: Sequence[float]) -> list[float]:
    k = len(design[0])
    xtx = [[sum(w * r[i] * r[j] for r, w in zip(design, weights)) + (1e-8 if i == j else 0.0)
            for j in range(k)] for i in range(k)]
    xty = [sum(w * r[i] * v for r, w, v in zip(design, weights, y)) for i in range(k)]
    return _solve(xtx, xty)


def _linear(beta: Sequence[float]) -> Model:
    return lambda x: beta[0] + sum(b * v for b, v in zip(beta[1:], x))


def fit_linear(x: Sequence[Sequence[float]], y: Sequence[float]) -> tuple[Model, list[float]]:
    design = [[1.0, *row] for row in x]
    beta = _weighted_ls(design, y, [1.0] * len(y))
    return _linear(beta), beta


def fit_quantile(x, y, q: float, iterations: int = 60) -> tuple[Model, list[float]]:
    """Regresión cuantílica lineal por mínimos cuadrados reponderados (IRLS)."""
    design = [[1.0, *row] for row in x]
    beta = _weighted_ls(design, y, [1.0] * len(y))
    for _ in range(iterations):
        weights = []
        for row, value in zip(design, y):
            residual = value - sum(b * v for b, v in zip(beta, row))
            weights.append((q if residual >= 0 else 1 - q) / max(abs(residual), 1e-3))
        beta = _weighted_ls(design, y, weights)
    return _linear(beta), beta


def fit_logistic(x, labels, iterations: int = 25) -> tuple[Model, list[float]]:
    """Regresión logística por Newton-Raphson con una penalización L2 mínima."""
    design = [[1.0, *row] for row in x]
    k = len(design[0])
    beta = [0.0] * k
    ridge = 1e-2
    for _ in range(iterations):
        probs = [_sigmoid(sum(b * v for b, v in zip(beta, row))) for row in design]
        gradient = [sum((y - p) * row[i] for row, y, p in zip(design, labels, probs)) - ridge * beta[i]
                    for i in range(k)]
        hessian = [[sum(p * (1 - p) * row[i] * row[j] for row, p in zip(design, probs))
                    + (ridge if i == j else 0.0) for j in range(k)] for i in range(k)]
        beta = [b + s for b, s in zip(beta, _solve(hessian, gradient))]
    return (lambda row: _sigmoid(beta[0] + sum(b * v for b, v in zip(beta[1:], row)))), beta


def _sigmoid(z: float) -> float:
    return 1 / (1 + math.exp(-max(min(z, 35.0), -35.0)))


def _tree(x, y, index, depth, min_leaf, rng, n_features, leaf):
    """Árbol de regresión CART con umbrales candidatos en octiles."""
    if depth == 0 or len(index) < 2 * min_leaf:
        value = leaf(index)
        return lambda row: value
    columns = range(len(x[0]))
    if rng is not None:
        columns = rng.sample(columns, n_features)
    total = sum(y[i] for i in index)
    best = None
    for col in columns:
        ordered = sorted(index, key=lambda i: x[i][col])
        cuts = {len(ordered) * k // 8 for k in range(1, 8)}
        running = 0.0
        for position, i in enumerate(ordered, start=1):
            running += y[i]
            if position in cuts and min_leaf <= position <= len(ordered) - min_leaf:
                low, high = x[i][col], x[ordered[position]][col]
                if low == high:
                    continue
                score = running**2 / position + (total - running) ** 2 / (len(ordered) - position)
                if best is None or score > best[0]:
                    best = (score, col, (low + high) / 2)
    if best is None:
        value = leaf(index)
        return lambda row: value
    _, col, threshold = best
    left = _tree(x, y, [i for i in index if x[i][col] <= threshold], depth - 1, min_leaf, rng, n_features, leaf)
    right = _tree(x, y, [i for i in index if x[i][col] > threshold], depth - 1, min_leaf, rng, n_features, leaf)
    return lambda row: left(row) if row[col] <= threshold else right(row)


def fit_forest(x, y, seed: int, trees: int = 40, depth: int = 5, min_leaf: int = 8) -> Model:
    rng = random.Random(seed)
    n_features = max(1, math.ceil(len(x[0]) * 0.6))
    models = []
    for _ in range(trees):
        sample = [rng.randrange(len(y)) for _ in y]
        models.append(
            _tree(x, y, sample, depth, min_leaf, rng, n_features,
                  lambda idx: sum(y[i] for i in idx) / len(idx))
        )
    return lambda row: sum(m(row) for m in models) / len(models)


def fit_boosting(x, y, rounds: int = 60, rate: float = 0.08, depth: int = 2,
                 quantile: float | None = None) -> Model:
    """Gradient boosting con pérdida cuadrática o, si se indica, pinball."""
    base = empirical_quantile(y, quantile) if quantile is not None else sum(y) / len(y)
    current = [base] * len(y)
    stages: list[Model] = []
    for _ in range(rounds):
        residual = [v - p for v, p in zip(y, current)]
        if quantile is None:
            target = residual
            leaf = lambda idx, r=residual: sum(r[i] for i in idx) / len(idx)
        else:
            target = [quantile if r > 0 else quantile - 1 for r in residual]
            leaf = lambda idx, r=residual: empirical_quantile([r[i] for i in idx], quantile)
        stage = _tree(x, target, list(range(len(y))), depth, 15, None, 0, leaf)
        stages.append(stage)
        current = [p + rate * stage(row) for p, row in zip(current, x)]
    return lambda row: base + rate * sum(s(row) for s in stages)


# --------------------------------------------------------------------------
# métricas
# --------------------------------------------------------------------------
def mae(y, p) -> float:
    return sum(abs(a - b) for a, b in zip(y, p)) / len(y)


def rmse(y, p) -> float:
    return math.sqrt(sum((a - b) ** 2 for a, b in zip(y, p)) / len(y))


def pinball(y, p, q: float) -> float:
    return sum(max(q * (a - b), (q - 1) * (a - b)) for a, b in zip(y, p)) / len(y)


def coverage_below(y, p) -> float:
    """Fracción de observaciones bajo el cuantil predicho; el ideal es q."""
    return sum(a < b for a, b in zip(y, p)) / len(y)


def empirical_quantile(values, q: float) -> float:
    ordered = sorted(values)
    position = q * (len(ordered) - 1)
    low = int(position)
    high = min(low + 1, len(ordered) - 1)
    return ordered[low] + (position - low) * (ordered[high] - ordered[low])


def auroc(labels, scores) -> float:
    """P(puntuación de un positivo > puntuación de un negativo); empates = 0,5."""
    positives = [s for s, y in zip(scores, labels) if y]
    negatives = [s for s, y in zip(scores, labels) if not y]
    if not positives or not negatives:
        return float("nan")
    wins = sum((p > n) + 0.5 * (p == n) for p in positives for n in negatives)
    return wins / (len(positives) * len(negatives))


def average_precision(labels, scores) -> float:
    """Área precisión-recall como precisión media, tratando los empates en bloque."""
    total = sum(labels)
    if not total:
        return float("nan")
    pairs = sorted(zip(scores, labels), reverse=True)
    area = hits = seen = 0.0
    i = 0
    while i < len(pairs):
        j = i
        while j < len(pairs) and pairs[j][0] == pairs[i][0]:
            j += 1
        block = sum(y for _, y in pairs[i:j])
        hits += block
        seen = j
        area += (block / total) * (hits / seen)
        i = j
    return area


def brier(labels, probs) -> float:
    return sum((p - y) ** 2 for p, y in zip(probs, labels)) / len(labels)


def reliability(labels, probs, bins: int = 5) -> tuple[float, list[dict]]:
    table, ece = [], 0.0
    for b in range(bins):
        members = [(p, y) for p, y in zip(probs, labels) if min(int(p * bins), bins - 1) == b]
        if not members:
            continue
        predicted = sum(p for p, _ in members) / len(members)
        observed = sum(y for _, y in members) / len(members)
        ece += len(members) / len(labels) * abs(predicted - observed)
        table.append({"bin": b, "n": len(members), "predicted": round(predicted, 3),
                      "observed": round(observed, 3)})
    return ece, table


def psi(reference, current, bins: int = 5) -> float:
    """Population Stability Index con cortes aprendidos en la referencia."""
    cuts = [empirical_quantile(reference, k / bins) for k in range(1, bins)]

    def shares(values):
        counts = [0] * bins
        for v in values:
            counts[sum(v > c for c in cuts)] += 1
        return [max(c / len(values), 1e-4) for c in counts]

    return sum((c - r) * math.log(c / r) for r, c in zip(shares(reference), shares(current)))


def block_bootstrap_difference(rows, loss_a, loss_b, seed: int, draws: int = 500) -> list[float]:
    """IC 90 % de la diferencia media de pérdidas remuestreando trimestres completos.

    Remuestrear filas sueltas trataría como independientes economías que comparten
    el mismo choque global y daría un intervalo engañosamente estrecho.
    """
    by_quarter: dict[int, list[float]] = {}
    for row, a, b in zip(rows, loss_a, loss_b):
        by_quarter.setdefault(row["t"], []).append(a - b)
    quarters = list(by_quarter.values())
    rng = random.Random(seed)
    means = []
    for _ in range(draws):
        sample = [v for _ in quarters for v in quarters[rng.randrange(len(quarters))]]
        means.append(sum(sample) / len(sample))
    return [round(empirical_quantile(means, 0.05), 4), round(empirical_quantile(means, 0.95), 4)]


def _r(value: float) -> float:
    return round(value, 4)


def _xy(rows, target):
    return [r["x"] for r in rows], [r[target] for r in rows]


# --------------------------------------------------------------------------
# Tarea A — indicador continuo
# --------------------------------------------------------------------------
@lru_cache(maxsize=16)
def point_forecast_experiment(seed: int) -> dict:
    """Predice el spread del próximo trimestre y audita cómo puede engañar."""
    rows = synthetic_panel(seed)
    train, valid, test = temporal_split(rows)
    x, y = _xy(train, "next_spread")
    linear, beta = fit_linear(x, y)
    models: dict[str, Model] = {
        "persistencia": lambda row: row[0],
        "lineal_con_rezagos": linear,
        "random_forest": fit_forest(x, y, seed),
        "gradient_boosting": fit_boosting(x, y),
        "bosque_sin_poda": fit_forest(x, y, seed, trees=15, depth=12, min_leaf=1),
    }
    scores, predictions = {}, {}
    for name, model in models.items():
        entry = {}
        for block, data in (("train", train), ("validacion", valid), ("prueba", test)):
            bx, by = _xy(data, "next_spread")
            p = [model(row) for row in bx]
            entry[block] = {"mae": _r(mae(by, p)), "rmse": _r(rmse(by, p))}
            if block == "prueba":
                predictions[name] = p
        scores[name] = entry

    test_y = [r["next_spread"] for r in test]
    difference = block_bootstrap_difference(
        test,
        [abs(a - b) for a, b in zip(test_y, predictions["gradient_boosting"])],
        [abs(a - b) for a, b in zip(test_y, predictions["lineal_con_rezagos"])],
        seed,
    )

    # Intervalo conforme: el radio se calibra en validación y se verifica en prueba.
    valid_x, valid_y = _xy(valid, "next_spread")
    radius = empirical_quantile([abs(v - linear(row)) for row, v in zip(valid_x, valid_y)], 0.9)
    interval = {
        "nominal": 0.9,
        "radio": _r(radius),
        "cobertura_validacion": _r(sum(abs(v - linear(row)) <= radius
                                       for row, v in zip(valid_x, valid_y)) / len(valid_y)),
        "cobertura_prueba": _r(sum(abs(v - p) <= radius
                                   for v, p in zip(test_y, predictions["lineal_con_rezagos"])) / len(test_y)),
    }

    # Fuga deliberada: "media centrada" que incluye el propio valor a predecir.
    def leak(data):
        return [(*r["x"], (r["x"][0] + r["next_spread"]) / 2) for r in data]

    leaked, _ = fit_linear(leak(train), y)
    leakage = {
        "mae_prueba_limpio": scores["lineal_con_rezagos"]["prueba"]["mae"],
        "mae_prueba_con_fuga": _r(mae(test_y, [leaked(row) for row in leak(test)])),
    }

    # Partición aleatoria frente a temporal con el mismo algoritmo.
    shuffled = list(rows)
    random.Random(seed).shuffle(shuffled)
    cut = len(train)
    random_model = fit_forest(*_xy(shuffled[:cut], "next_spread"), seed)
    rx, ry = _xy(shuffled[cut:], "next_spread")
    split_comparison = {
        "mae_split_aleatorio": _r(mae(ry, [random_model(row) for row in rx])),
        "mae_split_temporal": scores["random_forest"]["prueba"]["mae"],
    }

    # Generalización geográfica: se excluye una economía del ajuste (solo pasado).
    leave_one_out = {}
    for country in sorted({r["country"] for r in rows}):
        fit_rows = [r for r in train if r["country"] != country]
        eval_rows = [r for r in valid if r["country"] == country]
        model, _ = fit_linear(*_xy(fit_rows, "next_spread"))
        ex, ey = _xy(eval_rows, "next_spread")
        leave_one_out[country] = _r(mae(ey, [model(row) for row in ex]))

    # Cambio de distribución y deriva de la relación.
    drift = {
        "psi_train_vs_prueba": {
            name: _r(psi([r["x"][i] for r in train], [r["x"][i] for r in test]))
            for i, name in enumerate(FEATURES)
        },
        "coeficiente_fragilidad_train": _r(beta[2]),
        "coeficiente_fragilidad_prueba": _r(fit_linear(*_xy(test, "next_spread"))[1][2]),
    }

    # Interpretación: importancia por permutación sobre la prueba (no es causalidad).
    rng = random.Random(seed)
    importance = {}
    test_x = [r["x"] for r in test]
    for i, name in enumerate(FEATURES):
        column = [row[i] for row in test_x]
        rng.shuffle(column)
        permuted = [(*row[:i], v, *row[i + 1:]) for row, v in zip(test_x, column)]
        importance[name] = _r(mae(test_y, [linear(row) for row in permuted])
                              - scores["lineal_con_rezagos"]["prueba"]["mae"])

    # Sensibilidad: escenario extremo fuera del soporte de entrenamiento.
    base_row = tuple(sum(r["x"][i] for r in train) / len(train) for i in range(len(FEATURES)))
    stressed = (max(y) + 3.0, *base_row[1:])
    scenario = {
        "spread_observado_maximo_train": _r(max(r["x"][0] for r in train)),
        "spread_del_escenario": _r(stressed[0]),
        "prediccion": {name: _r(model(stressed)) for name, model in models.items()
                       if name != "bosque_sin_poda"},
    }

    return {
        "tarea": "A: spread del trimestre t+1",
        "filas": {"train": len(train), "validacion": len(valid), "prueba": len(test)},
        "modelos": scores,
        "ic90_mae_boosting_menos_lineal": difference,
        "intervalo_conforme": interval,
        "fuga_de_informacion": leakage,
        "split_aleatorio_vs_temporal": split_comparison,
        "economia_excluida_mae_validacion": leave_one_out,
        "deriva": drift,
        "importancia_por_permutacion": importance,
        "escenario_extremo": scenario,
    }


# --------------------------------------------------------------------------
# Tarea B — cuantil extremo
# --------------------------------------------------------------------------
@lru_cache(maxsize=16)
def quantile_experiment(seed: int, q: float = 0.05) -> dict:
    """Cuantil 5 % del crecimiento a un trimestre (en la línea de Growth-at-Risk)."""
    train, valid, test = temporal_split(synthetic_panel(seed))
    x, y = _xy(train, "next_growth")
    historical = empirical_quantile(y, q)
    linear, beta = fit_quantile(x, y, q)
    models: dict[str, Model] = {
        "cuantil_historico": lambda row: historical,
        "regresion_cuantilica": linear,
        "boosting_cuantilico": fit_boosting(x, y, rounds=60, rate=0.08, depth=2, quantile=q),
    }
    scores = {}
    for name, model in models.items():
        entry = {}
        for block, data in (("train", train), ("validacion", valid), ("prueba", test)):
            bx, by = _xy(data, "next_growth")
            p = [model(row) for row in bx]
            entry[block] = {"pinball": _r(pinball(by, p, q)), "cobertura": _r(coverage_below(by, p))}
        scores[name] = entry
    mean_model, mean_beta = fit_linear(x, y)
    return {
        "tarea": f"B: cuantil {q:.0%} del crecimiento en t+1",
        "q": q,
        "modelos": scores,
        "coeficiente_fragilidad": {"media": _r(mean_beta[2]), "cuantil": _r(beta[2])},
        "eventos_esperados_en_cola_prueba": _r(q * len(test)),
    }


# --------------------------------------------------------------------------
# Tarea C — episodios de tensión
# --------------------------------------------------------------------------
@lru_cache(maxsize=16)
def tension_experiment(seed: int) -> dict:
    """Clasifica si el próximo spread supera el percentil 85 histórico de su economía."""
    rows = synthetic_panel(seed)
    train, valid, test = temporal_split(rows)
    thresholds = {
        c: empirical_quantile([r["next_spread"] for r in train if r["country"] == c], 0.85)
        for c in {r["country"] for r in rows}
    }

    def label(data):
        return [int(r["next_spread"] > thresholds[r["country"]]) for r in data]

    def inputs(data):
        # La distancia al umbral usa un umbral fijado solo con entrenamiento.
        return [(r["x"][0] - thresholds[r["country"]], *r["x"][1:]) for r in data]

    x, y = inputs(train), label(train)
    base_rate = sum(y) / len(y)
    logistic, _ = fit_logistic(x, y)
    models: dict[str, Model] = {
        "tasa_base": lambda row: base_rate,
        "ya_en_tension": lambda row: float(row[0] > 0),
        "logistica": logistic,
        "random_forest": fit_forest(x, y, seed),
    }
    scores = {}
    for name, model in models.items():
        entry = {}
        for block, data in (("validacion", valid), ("prueba", test)):
            labels = label(data)
            probs = [min(max(model(row), 0.0), 1.0) for row in inputs(data)]
            ece, _ = reliability(labels, probs)
            entry[block] = {
                "prevalencia": _r(sum(labels) / len(labels)),
                "auroc": _r(auroc(labels, probs)),
                "auprc": _r(average_precision(labels, probs)),
                "brier": _r(brier(labels, probs)),
                "ece": _r(ece),
            }
        scores[name] = entry

    # Alerta temprana: solo cuentan las entradas nuevas en tensión.
    onset = [(row, lab) for row, lab, r in zip(inputs(test), label(test), test)
             if r["x"][0] <= thresholds[r["country"]]]
    onset_labels = [lab for _, lab in onset]
    test_probs = [logistic(row) for row in inputs(test)]
    _, table = reliability(label(test), test_probs)

    # Umbral de decisión elegido en validación con costos asimétricos 5:1.
    def cost(data, threshold):
        return sum(5 * (lab and logistic(row) < threshold) + (not lab and logistic(row) >= threshold)
                   for row, lab in zip(inputs(data), label(data))) / len(data)

    chosen = min((k / 20 for k in range(1, 20)), key=lambda th: cost(valid, th))

    # Anomalía no supervisada: z robusto del cambio de spread frente a entrenamiento.
    previous = {(r["country"], r["t"]): r["x"][0] for r in rows}
    changes = [r["x"][0] - previous[(r["country"], r["t"] - 1)] for r in train if r["t"]]
    median = empirical_quantile(changes, 0.5)
    mad = empirical_quantile([abs(c - median) for c in changes], 0.5)
    anomaly_scores = [
        abs(r["x"][0] - previous[(r["country"], r["t"] - 1)] - median) / (1.4826 * mad) for r in test
    ]

    return {
        "tarea": "C: tensión financiera en t+1",
        "definicion": "next_spread > percentil 85 de la economía, fijado solo con train",
        "modelos": scores,
        "calibracion_logistica_prueba": table,
        "solo_inicios_de_episodio_prueba": {
            "n": len(onset),
            "positivos": sum(onset_labels),
            "auroc_logistica": _r(auroc(onset_labels, [logistic(row) for row, _ in onset])),
            "auprc_logistica": _r(average_precision(onset_labels, [logistic(row) for row, _ in onset])),
            # Línea base sin modelo: cuán cerca del umbral está hoy cada economía.
            "auroc_cercania_al_umbral": _r(auroc(onset_labels, [row[0] for row, _ in onset])),
        },
        "decision_con_costos_5_a_1": {
            "umbral_elegido_en_validacion": chosen,
            "costo_medio_validacion": _r(cost(valid, chosen)),
            "costo_medio_prueba": _r(cost(test, chosen)),
            "costo_medio_prueba_umbral_0_5": _r(cost(test, 0.5)),
        },
        "anomalia_z_robusto_auroc_prueba": _r(auroc(label(test), anomaly_scores)),
    }
