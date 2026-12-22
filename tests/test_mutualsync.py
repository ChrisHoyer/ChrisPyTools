import io
import unittest

import numpy as np

import chrispytools.mutualsync as sync

F0 = 24.25e9
OMEGA = 2 * np.pi * 23.5e9 / 512


def oscillators(theta0=(0.0, 1.0), lf_fct=None, **extra):
    return [
        {
            "omega0": OMEGA,
            "theta0": theta,
            "K_vco": 2 * np.pi * 757.47e6 / 512,
            "pd_amplitude": 0.8,
            "pd_fct": "SIN",
            "lf_fct": lf_fct,
            "lf_tau": 220 * 680e-12,
            **extra,
        }
        for theta in theta0
    ]


def pair(delay):
    return {
        "cplg_gain": np.array([[0, 1], [1, 0]]),
        "cplg_delay": np.array([[0, delay], [delay, 0]]),
    }


class LinearModel(unittest.TestCase):
    def setUp(self):
        # one delay with a phase of pi/2, where the triangle detector is at zero
        self.omega_div = 2 * np.pi * F0 / 512
        delay = (np.pi / 2) / self.omega_div
        self.solution = sync.Calc_linear(
            time_start=delay,
            time_end=delay,
            time_points=1,
            Nqy_skip=1,
            Nqy_freq=np.linspace(1e3, 100e6, 200),
            PrintOutput=False,
        )

    def test_keys(self):
        self.assertEqual(set(self.solution), {"0.0", "1.0"})

    def test_network_frequency_at_zero_of_the_detector(self):
        for mode in self.solution.values():
            self.assertAlmostEqual(mode["Network_Freq"][0] / (F0 / 512), 1.0, places=9)

    def test_stability_and_pole(self):
        pole = -1.6 * 2 * np.pi * 757.47e6 / (512 * np.pi)
        self.assertEqual(len(self.solution["1.0"]["Network_Freq_Stable"]), 1)
        self.assertTrue(np.isfinite(self.solution["1.0"]["Network_Freq_Stable"][0]))
        self.assertTrue(np.isnan(self.solution["0.0"]["Network_Freq_Stable"][0]))
        self.assertAlmostEqual(np.real(self.solution["1.0"]["Poles"][0][0]) / pole, 1.0, places=6)

    def test_stability_is_a_plain_bool(self):
        self.assertIs(self.solution["0.0"]["Stability"][0], False)
        self.assertIs(self.solution["1.0"]["Stability"][0], True)

    def test_two_node_wrapper(self):
        result = sync.Calc_2Cplg_linear(
            time_start=0,
            time_end=1e-10,
            time_points=2,
            Nqy_freq=np.linspace(1e3, 100e6, 50),
            PrintOutput=False,
        )
        self.assertEqual(set(result), {"m_0", "m_pi"})

    def test_unknown_coupling_function(self):
        with self.assertRaises(ValueError):
            sync.Calc_linear(time_points=1, coupling_function="square", PrintOutput=False)


class TimeSeries(unittest.TestCase):
    def run_pair(self, delay=2e-9, tstop=3e-6, **kwargs):
        return sync.Run_Timeseries(oscillators(**kwargs), pair(delay), tstop, 1e-9, PrintOutput=False)

    def test_final_frequency_solves_the_kuramoto_equation(self):
        delay = 2e-9
        _, results, _info = self.run_pair(delay)
        coupling = 0.8 * 2 * np.pi * 757.47e6 / 512
        final = results[0]["angular_frequency"][-1]
        # the pair locks in-phase or anti-phase, so the sign is either of both
        self.assertAlmostEqual(abs(final - OMEGA) / (coupling * abs(np.sin(final * delay))), 1.0, places=3)
        self.assertAlmostEqual(results[1]["angular_frequency"][-1] / final, 1.0, places=6)

    def test_settling(self):
        time, _, info = self.run_pair(tstop=10e-6)
        self.assertTrue(info[0]["success"])
        self.assertLess(2e-9, info[0]["settlingtime"])
        self.assertLess(info[0]["settlingtime"], time[-2])
        # counted from the start of coupling: the first of 25 quiet steps after the 2ns delay
        quiet = np.abs(np.diff(info[0]["delta_theta"][2:])) < 1e-4
        first = next(i for i in range(len(quiet)) if quiet[i : i + 25].all())
        self.assertEqual(info[0]["settlingtime_theta"], time[first])

    def test_result_can_be_saved(self):
        buffer = io.BytesIO()
        np.save(buffer, self.run_pair(tstop=1e-7))
        buffer.seek(0)
        time, results, info = np.load(buffer, allow_pickle=True)
        self.assertEqual((len(time), len(results), len(info)), (100, 2, 2))

    def test_matrix_and_array_give_the_same_result(self):
        network = {key: np.matrix(value) for key, value in pair(2e-9).items()}
        first = sync.Run_Timeseries(oscillators(), network, 2e-7, 1e-9, PrintOutput=False)
        second = self.run_pair(tstop=2e-7)
        np.testing.assert_allclose(first[1][0]["theta"], second[1][0]["theta"])

    def test_loop_filter_and_noise_change_the_result(self):
        plain = self.run_pair(tstop=2e-7)[1][0]["theta"]
        for extra in (
            {"lf_fct": "1_RC"},
            {"lf_fct": "2_RC_Casc", "lf_tau": [1e-7, 1e-7]},
            {"vco_noise": [1e5, 1e5]},
        ):
            with self.subTest(extra=extra):
                np.random.seed(0)
                self.assertFalse(np.allclose(self.run_pair(tstop=2e-7, **extra)[1][0]["theta"], plain))

    def test_caller_parameters_are_not_changed(self):
        parameters = oscillators()
        sync.Run_Timeseries(parameters, pair(2e-9), 1e-7, 1e-9, PrintOutput=False)
        self.assertNotIn("div_N", parameters[0])

    def test_bad_input(self):
        for kwargs in ({"lf_fct": "2_RC"}, {"delay": 1.0}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                self.run_pair(tstop=1e-7, **kwargs)


if __name__ == "__main__":
    unittest.main()
