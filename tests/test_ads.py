import tempfile
import unittest
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from chrispytools import ads, utils

try:
    import skrf
except ImportError:
    skrf = None


def amplifier(freq=2.0):
    """20 dB gain and IIP3 = 10 dBm, IIP2 = 20 dBm, compressing above -6 dBm."""
    pin = np.arange(-40, 10.1, 0.5)
    compression = 10 * np.log10(1 + 10 ** (pin / 10))
    return {
        "F0": [freq] * len(pin),
        "Pin": list(pin),
        "Pout_1": list(pin + 20 - compression),
        "Pout_2": list(2 * pin - 2 * compression),
        "Pout_3": list(3 * pin - 3 * compression),
    }


class Files(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)

    def write(self, name, text):
        path = Path(self.folder.name) / name
        path.write_text(text)
        return path


class TestImportData(Files):
    def test_rename_and_merge_blocks(self):
        path = self.write("hb.txt", "F0\tPin\tdBm(HB.Vout[::,1])\n3\t-1\t1.5\n3\t0\tbad\n\nF0\tPin\tdBm(HB.Vout[::,3])\n3\t-1\t-30\n")
        rename = {"Vout[::,1]": "Pout_1", "Vout[::,3]": "Pout_3"}
        data = ads.ImportData(path, Rename=True, Rename_Table=rename, Merge=True, MergeColumn="F0")

        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]["Pout_1"][0], 1.5)
        self.assertTrue(np.isnan(data[0]["Pout_1"][1]))
        self.assertEqual(data[0]["Pout_3"], [-30])

    def test_magnitude_and_angle(self):
        path = self.write("s.txt", "freq\tS\n1\t2 / 90\n")
        self.assertAlmostEqual(ads.ImportData(path, complexdata=True)[0]["S"][0], 2j)


class TestHarmonicBalance(unittest.TestCase):
    def test_intercept_and_compression_points(self):
        result = ads.Calc_HarmonicBalance([amplifier(), amplifier(60.0)], forcezero=True)

        # 60 GHz is outside of the default frequency range
        self.assertEqual(result["Freq"], [2e9])
        self.assertAlmostEqual(result["IP3_in"][0], 10, delta=0.1)
        self.assertAlmostEqual(result["IP3_out"][0], 30, delta=0.2)
        self.assertAlmostEqual(result["IP2_in"][0], 20, delta=0.1)
        self.assertAlmostEqual(result["P1dB_in"][0], -5.9, delta=0.5)

    def test_single_frequency_without_second_harmonic(self):
        data = amplifier()
        del data["Pout_2"]
        result = ads.Calc_HarmonicBalance_Single([data], 2.0, lin_point_shift=3, forcezero=True)

        self.assertNotIn("IP2_in", result)
        self.assertAlmostEqual(result["Extrapolation_Pout_1"][0], -20, delta=0.1)
        with self.assertRaises(ValueError):
            ads.Calc_HarmonicBalance_Single([data], 3.0)

    def test_debugplot(self):
        ads.Calc_HarmonicBalance([amplifier()], debugplot=True, forcezero=True)
        self.addCleanup(plt.close, "all")
        self.assertEqual(len(plt.get_fignums()), 1)


class TestMixedMode(Files):
    def test_ideal_differential_line(self):
        # port 1 -> 3 and port 2 -> 4: two independent lines with a gain of 0.5
        matrix = np.zeros((4, 4))
        matrix[2, 0] = matrix[3, 1] = matrix[0, 2] = matrix[1, 3] = 0.5
        names = [f'var("S")({r + 1},{c + 1})({r + 1},{c + 1})' for r in range(4) for c in range(4)]
        path = self.write("mm.txt", "\t".join(["freq", *names]) + "\n" + "\t".join(["1e9", *map(str, matrix.ravel())]) + "\n")

        result = ads.MixedModeSparam(path, ZParam=True)

        # Sdd21 and Scc43 keep the gain, no mode conversion
        self.assertAlmostEqual(result["MixedMode"]["S21"][0], 0.5)
        self.assertAlmostEqual(result["MixedMode"]["S43"][0], 0.5)
        self.assertAlmostEqual(result["MixedMode"]["S41"][0], 0)
        self.assertAlmostEqual(result["ZMatrix"]["Z11"][0].real, 50 * 1.25 / 0.75)


@unittest.skipIf(skrf is None, "needs scikit-rf")
class TestTwoPort(Files):
    def setUp(self):
        super().setUp()
        # an amplifier like two port at 1 and 2 GHz, in magnitude / angle
        self.file = self.write(
            "amp.s2p",
            "# GHz S MA R 50\n1 0.6 -60 3.0 120 0.05 40 0.5 -40\n2 0.5 -100 2.0 80 0.08 30 0.4 -70\n",
        )
        self.network = skrf.Network(str(self.file))

    def test_conversion(self):
        s = utils.Network2Sparam(self.file)
        np.testing.assert_allclose(s["S21"], self.network.s[:, 1, 0])
        np.testing.assert_allclose(s["S11_db"], 20 * np.log10([0.6, 0.5]))

        # H = [v1, i2] over [i1, v2], from the Z parameters
        z = self.network.z
        h = utils.Network2HParam(self.file)
        np.testing.assert_allclose(h["H11"], np.linalg.det(z) / z[:, 1, 1] / 50)
        np.testing.assert_allclose(h["H22"], 50 / z[:, 1, 1])
        np.testing.assert_allclose(h["H21"], -z[:, 1, 0] / z[:, 1, 1])

        g = utils.Network2GParam(self.file)
        np.testing.assert_allclose(g["G11"], 50 / z[:, 0, 0])
        np.testing.assert_allclose(g["G21"], z[:, 1, 0] / z[:, 0, 0])

        np.testing.assert_allclose(utils.Network2Zparam(self.file)["Z12"], z[:, 0, 1])

    def test_import_gain_and_circles(self):
        data = ads.ImportS2P(self.file, ZParam=True, HParam=True)
        np.testing.assert_allclose(data["H22"], utils.Network2HParam(self.file)["H22"])

        gain = ads.Calc_StabGain(data)
        np.testing.assert_allclose(gain["K_Fact"], self.network.stability)

        # every point of the output circle gives |input reflection| = 1
        circles = ads.Calculate_StabCircle(data, 1e9)
        s = self.network.s[0]
        load = circles["Output_Circle"]
        np.testing.assert_allclose(np.abs(s[0, 0] + s[0, 1] * s[1, 0] * load / (1 - s[1, 1] * load)), 1)


class TestPower(unittest.TestCase):
    def test_dbm(self):
        self.assertAlmostEqual(utils.dBm_to_mw(30), 1000)
        np.testing.assert_allclose(utils.dBm_to_W([0, 30]), [1e-3, 1])


if __name__ == "__main__":
    unittest.main()
