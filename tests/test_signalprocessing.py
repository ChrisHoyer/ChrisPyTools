"""Run from the repo root: python -m unittest discover tests"""

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import chrispytools.signalprocessing as csig


class SignalTest(unittest.TestCase):
    clock = np.array([0, 3] * 12, float)
    data = np.full(24, 3.0)
    select = np.zeros(24)
    select[4:10] = select[14:20] = 3

    def words(self, select, **kwargs):
        return [len(w) for w in csig.Digitalize_Data(self.data, self.clock, select, **kwargs)]

    def test_chip_select(self):
        self.assertEqual(self.words(self.select), [3, 3])
        self.assertEqual(self.words(self.select, edge_trigger="falling"), [3, 3])
        open_at_start = self.select.copy()
        open_at_start[0:2] = 3
        self.assertEqual(self.words(open_at_start), [3, 3])
        with self.assertRaises(ValueError):
            self.words(self.select[:-1])

    def test_moving_average_window_too_large(self):
        with self.assertRaises(ValueError):
            csig.MovingFilter([0, 1, 2], [1, 2, 3], N=5)

    def test_frequency_filtering(self):
        for n in (200, 201):
            t = np.arange(n) / n
            slow, fast = 2 + np.sin(2 * np.pi * 3 * t), np.cos(2 * np.pi * 40 * t)
            np.testing.assert_allclose(csig.FrequencyFiltering(slow + fast, 20, -1), slow, atol=1e-9)
            np.testing.assert_allclose(
                csig.FrequencyFiltering(slow + fast, 20, 60, "Bandpass"),
                fast,
                atol=1e-9,
            )

    def test_linearization_uses_tolerance(self):
        x = np.linspace(0, 10, 101)
        narrow = csig.Linearization_Point(x, 10 + x**2, 5, 0.001)[0]
        wide = csig.Linearization_Point(x, 10 + x**2, 5, 0.02)[0]
        self.assertLess(len(narrow), len(wide))
        self.assertTrue(narrow[0] <= 5 <= narrow[-1])
        line = csig.Linearization_Point(x, 3 + 2 * x, 0, 0.01)
        np.testing.assert_allclose(line, [x, 3 + 2 * x])
        with self.assertRaises(ValueError):
            csig.Linearization_Point(x, np.exp(x), 5, 1e-9)
        x = np.linspace(-5, 5, 101)  # line through zero
        np.testing.assert_allclose(csig.Linearization_Point(x, x, 0, 0.01), [x, x], atol=1e-9)

    def test_linearization_ignores_noise(self):
        x = np.linspace(0, 5, 501)
        noise = 0.3 * np.random.default_rng(0).standard_normal(len(x))
        clean, noisy = [csig.Linearization_Point(x, 1 + 2 * np.exp(0.5 * x) + n, 2.5, 0.02)[0] for n in (0, noise)]
        np.testing.assert_allclose(noisy[[0, -1]], clean[[0, -1]], atol=0.05)

    def test_fits(self):
        x = np.linspace(1e9, 2e9, 50)  # GHz range
        y = ((x - 1.5e9) / 1e9) ** 3 + 1
        self.assertAlmostEqual(csig.FindPoint_FitFct(x, y, 1.5e9, 10), 1)
        self.assertAlmostEqual(csig.FindPoint_FitFct(x, y, 1e9, 10), 0.875)
        with self.assertRaises(ValueError):
            csig.FindPoint_FitFct(x, y, 1e9, 2)
        x = np.linspace(0, 2, 30)
        for points in (None, "5:25", ":20"):
            np.testing.assert_allclose(
                csig.FitFct_Exp(x, 1 + 2 * np.exp(0.5 * x), points),
                [1, 2, 0.5],
                rtol=1e-4,
            )
        self.assertEqual(csig.FindPoint_NextValue([0, 1, 2], [5, 6, 7], 1.2), 6)

    def test_data_reduction(self):
        x = np.arange(10)
        np.testing.assert_allclose(csig.Average(x, 2 * x, 5), [[2, 7], [4, 14]])
        np.testing.assert_allclose(csig.Average(x, x, 100), [[4.5], [4.5]])
        np.testing.assert_allclose(csig.LimitDataset(x, x, 1, 3)[0], [0, 1, 2, 3])
        raw = {"Time[s]": [0, 0], "Freq[Hz]": [[1, 2], [2]], "Mag[dBm]": [[3, 4], [5]]}
        _, grid_y, grid_z = csig.XYZ_Plot(raw)
        self.assertEqual(grid_y, [1, 2])
        np.testing.assert_array_equal(grid_z, [[3, np.nan], [4, 5]])

    def test_complex_format(self):
        result = csig.CMPLX2Format(10 * np.exp(1j * np.deg2rad([170, 190])), voltage=True)
        np.testing.assert_allclose(result["PhaseDeg"], [170, 190])
        np.testing.assert_allclose(result["dB"], [20, 20])

    def test_spectrum_minimizer(self):
        result = csig.Spectrum_Minimizer(
            [[0, 0, 0, 1], [0, 1, 1, 1]],
            [[0, 0, 3, -100], [0, 0, 0, 0]],
            Freqsize=2,
            minmax=False,
        )
        np.testing.assert_allclose(result["Max_Spectrum[dBm]"], [1, 0])
        np.testing.assert_allclose(result["Min_Spectrum[dBm]"], [0, 0])
        self.assertFalse(result["Lock_Estimation"])
        with self.assertRaises(ValueError):
            csig.Spectrum_Minimizer([[0, 1]], [[0]])

    def test_digital_clock(self):
        t = np.arange(12.0)
        wave = np.array([0, 0, 3, 3] * 3, float)
        for edge, first in (("rising", 5), ("falling", 7)):
            times, periods = csig.Extract_DigitalClock(t, wave, edge)
            self.assertEqual(times[0], first)
            self.assertTrue(np.all(periods == 4))

    def test_spectrum_ignores_samples_outside_of_the_axis(self):
        result = csig.Spectrum_Minimizer([[1e9, 2e9]], [[-5, -30]], Freq_min=1.5e9, Freq_max=2.5e9, Freqsize=3)
        np.testing.assert_array_equal(result["Max_Spectrum[dBm]"], [np.nan, -30, np.nan])
        with self.assertRaises(ValueError):
            csig.Spectrum_Minimizer([[1e9, 2e9]], [[-5, -30]])

    def test_envelope(self):
        result = csig.MovingFilter(np.arange(8), np.array([0, 2, 0, 3, 0, 2, 0, 1]), "Envelope")
        np.testing.assert_array_equal(result["YData_max"], [2, 3, 2])
        np.testing.assert_array_equal(result["XData_min"], [2, 4, 6])


if __name__ == "__main__":
    unittest.main()
