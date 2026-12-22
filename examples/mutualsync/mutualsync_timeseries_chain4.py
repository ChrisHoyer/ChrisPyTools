import sys

import matplotlib.pyplot as plt
import numpy as np

# If using from local source during development
sys.path.insert(1, "../../src")
import chrispytools.mutualsync as sync
import chrispytools.plot as cplt

# divided oscillator frequency in Hz, VCO sensitivity in rad/s/V
# and time constant of the loop filter in s
F_DIV = 23.5e9 / 512
K_VCO = 2 * np.pi * 757.47e6
TAU = 220 * 680e-12

# time a signal needs from one PLL to its neighbor, at this delay
# in-phase and anti-phase are both stable
delay = 120e-9

# four PLLs in a chain, only neighbors are coupled:
#
#      [PLL A] <--delay--> [PLL B] <--delay--> [PLL C] <--delay--> [PLL D]
#
# entry [i, j] couples oscillator j into oscillator i (0 = A ... 3 = D),
# B and C have two neighbors, so each of their inputs counts only half
gain = np.array(
    [
        [0, 1, 0, 0],
        [0.5, 0, 0.5, 0],
        [0, 0.5, 0, 0.5],
        [0, 0, 1, 0],
    ]
)

# every existing connection has the same delay
network = {"cplg_gain": gain, "cplg_delay": delay * (gain > 0)}

phase_curves = []
frequency_curves = []
labeled = set()

# one simulation per start phase difference between the neighbors, in units of pi
for difference in (0.2, 0.4, 0.6, 0.8, 1.2, 1.4, 1.6, 1.8):
    # A and C start at 0, B and D start with the phase difference
    oscillators = [
        {
            "omega0": 2 * np.pi * F_DIV,
            "theta0": theta0,
            "K_vco": K_VCO / 512,
            "pd_amplitude": 0.8,
            "pd_fct": "XOR",
            "lf_fct": "1_RC",
            "lf_tau": TAU,
        }
        for theta0 in (0, difference * np.pi, 0, difference * np.pi)
    ]

    # simulate 10 us with a time step of 1 ns
    time, results, info = sync.Run_Timeseries(oscillators, network, 10e-6, 1e-9, PrintOutput=False)

    # phase difference between A and B in units of pi, in the range -0.5 to 1.5
    phase = (info[0]["delta_theta"] / np.pi + 0.5) % 2 - 0.5

    # the state which is reached at the end decides the color
    state, color = ("anti-phase", "C1") if phase[-1] > 0.5 else ("in-phase", "C0")

    # only one legend entry per state, matplotlib hides names starting with "_"
    name = "_" if state in labeled else state
    labeled.add(state)

    phase_curves.append([time, phase, name, f"color={color}, linewidth=0.75"])
    frequency_curves.append([time, results[0]["frequency"], name, f"color={color}, linewidth=0.75"])

    print(f"start {difference} pi -> {state}, {results[0]['frequency'][-1] / 1e6:.2f} MHz")

# phase difference between A and B over time
fig = plt.figure(figsize=(3.5, 2.2), dpi=300)
ax = plt.subplot(111)

cplt.LinearPlot(ax, phase_curves, ["Time", "s"], [r"Phase Difference A - B [$\pi$ rad]", ""], Xlim=(0, 6e-6), Ylim=(-0.5, 1.5))

# plain numbers on the y axis, not 500 m for 0.5
ax.yaxis.set_major_formatter("{x:g}")

plt.show()

# frequency of oscillator A over time
fig = plt.figure(figsize=(3.5, 2.2), dpi=300)
ax = plt.subplot(111)

cplt.LinearPlot(ax, frequency_curves, ["Time", "s"], ["Frequency of A", "Hz"], Xlim=(0, 6e-6))

plt.show()
