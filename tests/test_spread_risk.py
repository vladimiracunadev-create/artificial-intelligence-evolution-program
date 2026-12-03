from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ai_evolution import spread_risk as sr
from ai_evolution.labs import RUNNERS, run_lab


class UnitTests(unittest.TestCase):
    def test_basis_points(self):
        self.assertAlmostEqual(sr.total_rate(0.04, 250), 0.065)
        self.assertAlmostEqual(sr.total_rate(0.0, 100), 0.01)
        with self.assertRaises(ValueError):
            sr.total_rate(0.04, -1)

    def test_six_billion_interest(self):
        years = sr.refinancing_scenario([250, 400])
        self.assertEqual([y["intereses_musd"] for y in years], [390.0, 480.0])

    def test_interest_only_on_refinanced_amount(self):
        years = sr.refinancing_scenario([250, 250], access=(0.5, 0.5))
        self.assertEqual(years[0]["intereses_musd"], 195.0)
        self.assertEqual(years[0]["brecha_musd"], 3000.0)
        self.assertEqual(years[1]["refinanciado_musd"], 1500.0)
        with self.assertRaises(ValueError):
            sr.refinancing_scenario([250], access=(1.5,))

    def test_feedback_uses_only_past_debt(self):
        base = sr.feedback_scenario([250, 400, 600])
        changed = sr.feedback_scenario([250, 400, 5000])
        self.assertEqual(base[:2], changed[:2])
        self.assertEqual(base[0]["spread_pb"], 250)


class TemporalTests(unittest.TestCase):
    def test_horizons_and_splits(self):
        for horizon in sr.HORIZONS:
            train, valid, test = sr.split(sr.supervised(7, horizon))
            self.assertTrue(all(r["target_t"] - r["origin"] == horizon for r in train + valid + test))
            self.assertLessEqual(max(r["target_t"] for r in train), sr.TRAIN_END)
            self.assertGreater(min(r["origin"] for r in valid), sr.TRAIN_END)
            self.assertLessEqual(max(r["target_t"] for r in valid), sr.VALID_END)
            self.assertGreater(min(r["origin"] for r in test), sr.VALID_END)
        with self.assertRaises(ValueError):
            sr.supervised(7, 0)

    def test_no_future_information(self):
        """El cambio de régimen es futuro: no altera filas ni estimadores de train."""
        for horizon in (1, 4):
            self.assertEqual(sr.split(sr.supervised(7, horizon, True))[0],
                             sr.split(sr.supervised(7, horizon, False))[0])

    def test_reproducible(self):
        first = sr.spread_panel(7)
        sr.spread_panel.cache_clear()
        self.assertEqual(first, sr.spread_panel(7))


class ExperimentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = sr.spread_experiment(45)

    def test_selection_ignores_test(self):
        for block in self.result["horizontes"].values():
            models = block["modelos"]
            best = min(models, key=lambda n: models[n]["validacion"]["mae_pb"])
            self.assertEqual(block["elegido_en_validacion"], best)

    def test_claims_under_regime_change(self):
        for block in self.result["horizontes"].values():
            self.assertLess(block["intervalo_90"]["prueba"]["cobertura"], 0.9)
            self.assertGreater(block["degradacion_mae_prueba_sobre_validacion"], 1)
        sensitivity = self.result["sensibilidad_al_regimen_h4"]
        self.assertGreater(sensitivity["con_cambio"]["mae_lineal_pb"],
                           sensitivity["sin_cambio"]["mae_lineal_pb"])

    def test_abstention_and_warnings(self):
        cases = self.result["casos_de_fallo"]
        for name in ("crecimiento_-10", "salto_de_spread", "sin_compradores",
                     "incumplimiento", "deuda_fuera_de_rango"):
            self.assertEqual(cases[name]["estado"], "abstencion", name)
            self.assertIsNone(cases[name]["spread_pb"])
        self.assertEqual(cases["pais_no_visto"]["estado"], "advertencia")

    def test_intervals_are_ordered(self):
        for entry in self.result["escenario_6000_millones"]["con_spreads_predichos_sinteticos"]:
            low, high = entry["intervalo_90_pb"]
            self.assertLessEqual(low, entry["spread_pb"])
            self.assertLessEqual(entry["spread_pb"], high)

    def test_lab_contract_previous_engines_and_catalog(self):
        for kind in ("risk_point", "risk_quantile", "risk_tension", "risk_debt", "risk_spread"):
            self.assertIn(kind, RUNNERS)
        output = run_lab("risk_spread", seed=45)
        self.assertTrue({"kind", "seed", "evidence", "limitations"} <= set(output))
        catalog = (ROOT / "datasets" / "catalog.yaml").read_text(encoding="utf-8")
        self.assertIn("synthetic-spread-panel", catalog)


if __name__ == "__main__":
    unittest.main()
