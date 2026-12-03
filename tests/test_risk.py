from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ai_evolution import risk


class MetricTests(unittest.TestCase):
    def test_hand_computed_values(self):
        self.assertAlmostEqual(risk.pinball([-2], [-1], 0.05), 0.95)
        self.assertAlmostEqual(risk.pinball([0], [-1], 0.05), 0.05)
        self.assertEqual(risk.auroc([0, 0, 1, 1], [0.1, 0.4, 0.35, 0.8]), 0.75)
        self.assertAlmostEqual(risk.average_precision([0, 1], [0.5, 0.5]), 0.5)
        self.assertAlmostEqual(risk.brier([1, 0], [0.9, 0.2]), 0.025)


class TemporalTests(unittest.TestCase):
    def test_no_target_crosses_a_split(self):
        train, valid, test = risk.temporal_split(risk.synthetic_panel(45))
        self.assertLessEqual(max(r["t"] + 1 for r in train), risk.TRAIN_END)
        self.assertGreater(min(r["t"] + 1 for r in valid), risk.TRAIN_END)
        self.assertLessEqual(max(r["t"] + 1 for r in valid), risk.VALID_END)
        self.assertGreater(min(r["t"] + 1 for r in test), risk.VALID_END)

    def test_future_changes_do_not_alter_the_past(self):
        """El régimen empieza en la prueba: las filas de entrenamiento no lo ven."""
        original = risk.BREAK
        before = risk.temporal_split(risk.synthetic_panel(3))[0]
        try:
            risk.BREAK = risk.QUARTERS
            risk.synthetic_panel.cache_clear()
            after = risk.temporal_split(risk.synthetic_panel(3))[0]
        finally:
            risk.BREAK = original
            risk.synthetic_panel.cache_clear()
        self.assertEqual(before, after)


class ExperimentTests(unittest.TestCase):
    """Sostienen las afirmaciones que el material hace sobre estas semillas."""

    def test_reproducible(self):
        first = risk.point_forecast_experiment(45)
        risk.point_forecast_experiment.cache_clear()
        risk.synthetic_panel.cache_clear()
        self.assertEqual(first, risk.point_forecast_experiment(45))

    def test_point_claims(self):
        result = risk.point_forecast_experiment(45)
        mae = {name: blocks["prueba"]["mae"] for name, blocks in result["modelos"].items()}
        self.assertLess(mae["lineal_con_rezagos"], mae["random_forest"])
        self.assertLess(mae["lineal_con_rezagos"], mae["gradient_boosting"])
        self.assertLess(mae["persistencia"], mae["lineal_con_rezagos"])
        leak = result["fuga_de_informacion"]
        self.assertLess(leak["mae_prueba_con_fuga"], 0.01)
        interval = result["intervalo_conforme"]
        self.assertLess(interval["cobertura_prueba"], interval["cobertura_validacion"])

    def test_quantile_and_tension_shapes(self):
        quantile = risk.quantile_experiment(38)
        for blocks in quantile["modelos"].values():
            self.assertTrue(0 <= blocks["prueba"]["cobertura"] <= 1)
        tension = risk.tension_experiment(47)
        base = tension["modelos"]["tasa_base"]["prueba"]
        self.assertEqual(base["auroc"], 0.5)
        self.assertAlmostEqual(base["auprc"], base["prevalencia"], places=3)


if __name__ == "__main__":
    unittest.main()
