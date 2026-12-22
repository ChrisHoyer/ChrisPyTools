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


# Example 1: transient simulation of two coupled PLLs
delay = 5e-9

# two equal oscillators with a phase detector (XOR) and a RC loop filter,
# they only differ in the start phase: 0 and 0.6 pi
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
    for theta0 in (0, 0.6 * np.pi)
]

# two mutually coupled PLLs, each one sends its signal to the other:
#
#         +---------- delay ----------+
#         |                           v
#      [PLL A]                     [PLL B]
#         ^                           |
#         +---------- delay ----------+
#
# entry [i, j] couples oscillator j into oscillator i (0 = A, 1 = B),
# the zeros on the diagonal mean that no PLL is coupled to itself
network = {
    "cplg_gain": np.array([[0, 1], [1, 0]]),
    "cplg_delay": np.array([[0, delay], [delay, 0]]),
}

# simulate 10 us with a time step of 0.5 ns
time, results, info = sync.Run_Timeseries(oscillators, network, 10e-6, 0.5e-9, PrintOutput=False)

# plot the frequency of both oscillators over time
fig = plt.figure(figsize=(3.5, 2.2), dpi=300)
ax = plt.subplot(111)

cplt.LinearPlot(
    ax,
    [
        [time, results[0]["frequency"], "Oscillator A"],
        [time, results[1]["frequency"], "Oscillator B", "linestyle=--"],
    ],
    ["Time", "s"],
    ["Frequency", "Hz"],
    Xlim=(0, 4e-6),
)

plt.show()

# info has one entry per coupling path
print("Settled:", info[0]["success"], "-", info[0]["settlingtime"], "s after the start of coupling")


# Example 2: initial phase sweep, which state is reached and how fast?
# oscillators of 1 rad/s with a long delay, so in-phase and anti-phase are both stable
delay = 4.5
network["cplg_delay"] = np.array([[0, delay], [delay, 0]])

# 101 simulations with different start phases of oscillator B
states = {"in-phase": [], "anti-phase": []}
for theta0 in np.linspace(0, 2 * np.pi, 101):
    # sine shaped phase detector and no loop filter (Kuramoto model)
    oscillators = [
        {"omega0": 1, "theta0": theta, "K_vco": 0.3, "pd_amplitude": 1, "pd_fct": "SIN", "lf_fct": None} for theta in (0, theta0)
    ]
    time, results, info = sync.Run_Timeseries(oscillators, network, 61, 0.1, PrintOutput=False, EnableCouplingAtDelay=True)

    # phase difference in units of pi: at the start of coupling and at the end
    initial = (info[0]["initial_delta_theta"] / np.pi) % 2
    final = (info[0]["delta_theta"][-1] / np.pi) % 2

    # NaN is not drawn, used for runs which never settle
    settling_time = info[0]["settlingtime"] if info[0]["success"] else np.nan

    # store initial phase, settling time and settled frequency by final state
    state = "anti-phase" if 0.5 < final < 1.5 else "in-phase"
    states[state].append((initial, settling_time, results[0]["angular_frequency"][-1]))

# two figures: settling time (column 1) and settled frequency (column 2)
for column, label in ((1, ["Settling Time [s]", ""]), (2, ["Settled Frequency [rad/s]", ""])):
    curves = []
    for (name, points), color in zip(states.items(), ("C0", "C1")):
        points = np.array(points)
        curves.append([points[:, 0], points[:, column], name, f"color={color}, marker=o, markersize=2, linewidth=0"])

    fig = plt.figure(figsize=(3.5, 2.2), dpi=300)
    ax = plt.subplot(111)

    cplt.LinearPlot(ax, curves, [r"Initial Phase Difference [$\pi$ rad]", ""], label, TicksEng=False)

    plt.show()
