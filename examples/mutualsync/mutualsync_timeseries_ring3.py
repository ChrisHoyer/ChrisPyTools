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

# time step of the simulation in s
DT = 0.4e-9

# three PLLs in a ring, each one is coupled to both others:
#
#               [PLL A]
#              /       \
#         <--delay-->  <--delay-->
#            /             \
#      [PLL B] <--delay--> [PLL C]
#
# every PLL has two inputs, so each of them counts only half
gain = np.array(
    [
        [0, 0.5, 0.5],
        [0.5, 0, 0.5],
        [0.5, 0.5, 0],
    ]
)

# the states of a ring: all in phase, or each PLL a third of a period after the other,
# written as phase of B and C relative to A in units of pi
STATES = {
    "in-phase": (0, 0),
    "twisted +": (2 / 3, 4 / 3),
    "twisted -": (4 / 3, 2 / 3),
}


def simulate(delay, start):
    """Simulate the ring for 10 us, `start` are the start phases of B and C in units of pi."""
    oscillators = [
        {
            "omega0": 2 * np.pi * F_DIV,
            "theta0": theta0 * np.pi,
            "K_vco": K_VCO / 512,
            "pd_amplitude": 0.8,
            "pd_fct": "XOR",
            "lf_fct": "1_RC",
            "lf_tau": TAU,
        }
        for theta0 in (0, *start)
    ]
    network = {"cplg_gain": gain, "cplg_delay": delay * (gain > 0)}

    # the delay is rounded to whole time steps, so the step has to fit the delays of the sweep
    return sync.Run_Timeseries(oscillators, network, 10e-6, DT, PrintOutput=False)


def classify(results):
    """Name of the state which is reached at the end, or None."""
    # not settled if the frequency still moves in the last 1 us
    if np.ptp(results[0]["frequency"][-round(1e-6 / DT) :]) > 20e3:
        return None

    for name, phases in STATES.items():
        # distance on the circle, in units of pi
        errors = [(results[i]["theta"][-1] - results[0]["theta"][-1]) / np.pi - phase for i, phase in enumerate(phases, 1)]
        if all(abs((error + 1) % 2 - 1) < 0.1 for error in errors):
            return name
    return None


# Example 1: delay sweep, which states are reached and at which frequency?
# start close to each of the three states, and at one arbitrary point
starts = [(0.1, -0.1), (0.6, 1.4), (1.4, 0.6), (1.0, 0.3)]

points = {name: [] for name in STATES}
for delay in np.linspace(10e-9, 50e-9, 51):
    found = set()
    for start in starts:
        time, results, info = simulate(delay, start)
        state = classify(results)
        if state:
            points[state].append((delay, results[0]["frequency"][-1]))
            found.add(state)

    print(f"{delay * 1e9:4.1f} ns: {', '.join(sorted(found)) or 'still oscillating'}")

# one marker per simulation, different sizes so that states on top of each other stay visible
curves = []
for (name, values), style in zip(points.items(), ("marker=o, markersize=3", "marker=x, markersize=4", "marker=+, markersize=5")):
    if values:
        delays, frequencies = np.array(values).T
        curves.append([delays, frequencies, name, f"{style}, linewidth=0"])

fig = plt.figure(figsize=(3.5, 2.4), dpi=300)
ax = plt.subplot(111)

cplt.LinearPlot(ax, curves, ["Delay", "s"], ["Network Frequency", "Hz"], Ylim=(44e6, 49e6), Xlim=(10e-9, 50e-9), legendcol=3, fontsize=6)

plt.show()


# Example 2: both rotating directions at 48 ns delay, the start phases decide.
# the lines of the two states lie on top of each other, so the first one is drawn wider
curves = []
for start, color, width in (((0.6, 1.4), "C1", 2.5), ((1.4, 0.6), "C2", 0.75)):
    time, results, info = simulate(48e-9, start)

    # phase of B and C relative to A in units of pi, in the range 0 to 2
    for index, node, style in ((1, "B", "-"), (2, "C", "--")):
        phase = ((results[index]["theta"] - results[0]["theta"]) / np.pi) % 2
        name = f"{node} - A, {classify(results)}"
        curves.append([time, phase, name, f"color={color}, linestyle={style}, linewidth={width}"])

fig = plt.figure(figsize=(3.5, 2.4), dpi=300)
ax = plt.subplot(111)

labels = ["Time", "s"], [r"Phase Difference [$\pi$ rad]", ""]
cplt.LinearPlot(ax, curves, *labels, Xlim=(0, 6e-6), Ylim=(0, 2.6), legendcol=2, fontsize=6)

# plain numbers on the y axis, not 500 m for 0.5
ax.yaxis.set_major_formatter("{x:g}")

plt.show()
