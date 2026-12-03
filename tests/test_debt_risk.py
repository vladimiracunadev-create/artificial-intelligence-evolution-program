from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ai_evolution import debt_risk as dar
from ai_evolution.labs import RUNNERS, run_lab
from ai_evolution.risk import pinball


class GeneratorTests(unittest.TestCase):
    def test_reproducible_and_positive(self):
        first = dar.debt_panel(7)
        dar.debt_panel.cache_clear()
        self.assertEqual(first, dar.debt_panel(7))
        self.assertTrue(all(r["debt"] > 0 for r in first))

    def test_regime_change_only_affects_the_future(self):
        changed, stable = dar.debt_panel(7), dar.debt_panel(7, regime_change=False)
        before = [(a, b) for a, b in zip(changed, stable) if a["year"] < dar.BREAK]
        self.assertTrue(all(a == b for a, b in before))
        self.assertNotEqual(changed, stable)
        self.assertGreater(dar.BREAK, dar.VALID_END)


class LeakageTests(unittest.TestCase):
    def test_targets_respect_horizon_and_cuts(self):
        for horizon in dar.HORIZONS:
            train, valid, test = dar.split(dar.supervised(7, horizon))
            for row in train + valid + test:
                self.assertEqual(row["target_year"] - row["origin"], horizon)
            self.assertLessEqual(max(r["target_year"] for r in train), dar.TRAIN_END)
            self.assertGreater(min(r["origin"] for r in valid), dar.TRAIN_END)
            self.assertLessEqual(max(r["target_year"] for r in valid), dar.VALID_END)
            self.assertGreater(min(r["origin"] for r in test), dar.VALID_END)

    def test_macro_variables_are_published_with_lag(self):
        panel = {(r["country"], r["year"]): r for r in dar.debt_panel(7)}
        row = dar.supervised(7, 3)[10]
        lagged = panel[row["country"], row["origin"] - 1]
        now = panel[row["country"], row["origin"]]
        self.assertEqual(row["x"], (lagged["debt"], lagged["growth"], lagged["balance"],
                                    now["rate"], now["conditions"]))

    def test_invalid_horizon(self):
        with self.assertRaises(ValueError):
            dar.supervised(7, 0)


class QuantileTests(unittest.TestCase):
    def test_crossing_and_rearrangement(self):
        crossed = {0.5: 10.0, 0.9: 14.0, 0.95: 12.0}
        self.assertEqual(dar.crossing_rate([crossed]), 1.0)
        self.assertEqual(dar.rearrange(crossed), {0.5: 10.0, 0.9: 12.0, 0.95: 14.0})
        self.assertEqual(dar.crossing_rate([dar.rearrange(crossed)]), 0.0)

    def test_rearrangement_never_raises_total_pinball(self):
        crossed = {0.5: 10.0, 0.9: 14.0, 0.95: 12.0}
        for y in (0.0, 11.0, 13.0, 30.0):
            before = sum(pinball([y], [v], q) for q, v in crossed.items())
            after = sum(pinball([y], [v], q) for q, v in dar.rearrange(crossed).items())
            self.assertLessEqual(after, before + 1e-12)

    def test_known_values_and_extreme_robustness(self):
        self.assertAlmostEqual(pinball([100], [80], 0.95), 19.0)
        self.assertAlmostEqual(pinball([60], [80], 0.95), 1.0)
        x = [(0.0,)] * 100
        y = [float(i) for i in range(100)]
        base = dar.fit_persistence(x, y)((0.0,))[0.95]
        shocked = dar.fit_persistence(x, y[:-1] + [1e6])((0.0,))[0.95]
        self.assertEqual(base, shocked)  # un único extremo no mueve el cuantil 95


class ExperimentTests(unittest.TestCase):
    """Sostienen las afirmaciones que el material hace sobre la semilla 45."""

    @classmethod
    def setUpClass(cls):
        cls.result = dar.debt_at_risk_experiment(45)

    def test_ordered_quantiles_for_every_model(self):
        _, _, test = dar.split(dar.supervised(45, 3))
        models, _ = dar.fit_all(45, 3)
        for model in models.values():
            raw = dar.predict_levels(model, test)
            self.assertEqual(dar.crossing_rate([dar.rearrange(p) for p in raw]), 0.0)

    def test_coverage_degrades_with_regime_change(self):
        for values in self.result["sensibilidad_al_regimen_h3"].values():
            self.assertLess(values["cobertura_p95_con_cambio"], values["cobertura_p95_sin_cambio"])
        for horizon in self.result["horizontes"].values():
            for model in horizon["modelos"].values():
                self.assertLess(model["prueba"]["cobertura_p95"], 0.95)

    def test_contract_and_isolation_of_previous_engines(self):
        for kind in ("risk_point", "risk_quantile", "risk_tension", "risk_debt"):
            self.assertIn(kind, RUNNERS)
        output = run_lab("risk_debt", seed=45)
        for key in ("kind", "seed", "evidence", "limitations"):
            self.assertIn(key, output)

    def test_catalog_declares_the_generator(self):
        catalog = (ROOT / "datasets" / "catalog.yaml").read_text(encoding="utf-8")
        self.assertIn("synthetic-debt-panel", catalog)
        self.assertIn("src/ai_evolution/debt_risk.py", catalog)


if __name__ == "__main__":
    unittest.main()
