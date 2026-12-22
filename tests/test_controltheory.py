"""Run from the repo root: python -m unittest discover tests"""
import sys
import unittest
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import sympy

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import chrispytools.controltheory as cth

s = sympy.Symbol("s")
ONE = sympy.Integer(1)


class EvaluationTest(unittest.TestCase):
    def test_lambdify_and_subs_agree(self):
        x = np.array([1j, 2.5j])
        for evaluation in ("lambdify", "subs"):
            np.testing.assert_allclose(
                cth.Extract_Sympy_1Var(1 / (s + 1), x, evaluation=evaluation), 1 / (x + 1))
        np.testing.assert_array_equal(cth.Extract_Sympy_1Var(ONE * 3, [1, 2]), [3, 3])
        positive = sympy.Symbol("s", positive=True)
        self.assertEqual(cth.Extract_Sympy_1Var(2 * positive, 4.0), 8)
        with self.assertRaises(ValueError):
            cth.Extract_Sympy_1Var(s * sympy.Symbol("k"), [1])

    def test_heaviside_value(self):
        t = sympy.Symbol("t")
        for evaluation in ("lambdify", "subs"):
            values = cth.Extract_Sympy_1Var(sympy.Heaviside(t), [-1, 0, 1], "t",
                                            evaluation, Heaviside_Value=0.25)
            np.testing.assert_allclose(values, [0, 0.25, 1])

    def test_substitute_round_trip(self):
        expression = -0.5 * s / (s + 0.5) + 2.5 / (s**2 + 2.5)
        replaced, mapping = cth.Substitute_Datatype(expression)
        self.assertFalse(replaced.atoms(sympy.Float))
        self.assertEqual(cth.ReSubstitute_Datatype(replaced, mapping), expression)


class FrequencyTest(unittest.TestCase):
    def tearDown(self):
        plt.close("all")

    def test_bode_values(self):
        _, magnitude, phase = cth.BodePlot(1 / (s + 1), [1 / (2 * np.pi)])
        np.testing.assert_allclose([magnitude[0], phase[0]], [-20 * np.log10(np.sqrt(2)), -45])

    def test_loop_bandwidth_and_phase_margin(self):
        freq = np.logspace(-3, 1, 20)
        result = cth.BodePlot_FBCTRL(1 / (s * (s + 1)), ONE, freq, Add_LoopBW=True)
        omega = np.sqrt((np.sqrt(5) - 1) / 2)  # |G(j*omega)| = 1
        self.assertAlmostEqual(result["LoopBW"], omega / (2 * np.pi))
        self.assertAlmostEqual(result["PhaseMargin"], 90 - np.degrees(np.arctan(omega)))
        none = cth.BodePlot_FBCTRL(ONE / 10, ONE, freq, PlotBlackWhite=True)
        self.assertIsNone(none["LoopBW"])

    def test_nyquist(self):
        ax = plt.subplots()[1]
        values = cth.NyquistPlot(2 / (s + 1), np.linspace(0, 10, 100), ax, unity=True)
        self.assertEqual(values[0], 2)
        self.assertEqual(len(ax.lines), 2)
        self.assertLessEqual(ax.get_xlim()[0], -0.99)  # unit circle not cut off


class SystemTest(unittest.TestCase):
    def tearDown(self):
        plt.close("all")

    def test_zero_and_pole(self):
        np.testing.assert_allclose(cth.ZeroPole_Plot((s + 2) / (s + 5)), [-2, -5])
        zero, pole = cth.ZeroPole_Plot(1 / (s**2 + 2 * s + 5))
        self.assertTrue(np.isnan(zero))
        np.testing.assert_allclose(pole, -1 + 2j)
        np.testing.assert_allclose(cth.ZeroPole_Plot(1 / (s + 3e6))[1], -3e6)

    def values(self, response, time):
        return np.real(cth.Extract_Sympy_1Var(response, time, "t"))

    def test_step_response(self):
        time = np.linspace(0, 8, 33)
        for delay in (1, 1.5):
            _, response = cth.StepResponse(1 / (1 + 0.5 * s), time, delay=delay)
            expected = np.where(time > delay, 1 - np.exp(-2 * (time - delay)), 0)
            np.testing.assert_allclose(self.values(response, time), expected, atol=1e-9)

    def test_step_response_dead_time(self):
        time = np.array([0.5, 1.5, 2.75, 4.0, 6.0])
        for dead in (2, 1.5, 0.5):
            _, response = cth.StepResponse(sympy.exp(-dead * s) / (s + 1), time, delay=1)
            expected = np.where(time > 1 + dead, 1 - np.exp(-(time - 1 - dead)), 0)
            np.testing.assert_allclose(self.values(response, time), expected, atol=1e-9)

    def test_step_response_underdamped(self):
        time = np.linspace(0, 8, 33)
        _, response = cth.StepResponse(5 / (s**2 + 2.0 * s + 5.0), time, delay=0,
                                       ax=plt.subplots()[1])
        expected = 1 - np.exp(-time) * (np.cos(2 * time) + np.sin(2 * time) / 2)
        np.testing.assert_allclose(self.values(response, time), expected, atol=1e-9)


if __name__ == "__main__":
    unittest.main()
