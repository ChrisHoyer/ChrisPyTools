import sys

import matplotlib.pyplot as plt
import numpy as np
import sympy

# If using from local source during development
sys.path.insert(1, "../../src")
import chrispytools.mutualsync as sync
import chrispytools.plot as cplt

F_DIV = 23.5e9 / 512  # divided frequency of the free running oscillators
K_VCO = 2 * np.pi * 757.47e6  # VCO sensitivity in rad/s/V
TAU = 220 * 680e-12  # time constant of the loop filter


# Example 1: network frequency and stability of two coupled PLLs over the delay
s = sympy.Symbol("s", complex=True)

# K_LF is a first order RC filter, Nqy_skip=1 checks the stability at every delay
delay_model = sync.Calc_linear(
    time_start=0,
    time_end=50e-9,
    time_points=200,
    VCO_freq0=2 * np.pi * 23.5e9,
    Div_N=512,
    K_VCO=K_VCO,
    K_PD=1.6,
    K_LF=1 / (1 + s * TAU),
    s=s,
    Nqy_freq=np.linspace(1e3, 100e6, 1000),
    Nqy_skip=1,
    PrintOutput=False,
)

delay = np.linspace(0, 50e-9, 200)  # same values as inside Calc_linear

# collect one stable and one unstable branch per locking mode,
# points which do not belong to a branch are NaN and therefore not drawn
curves = []
for mode, label, color in (("0.0", "in-phase", "C0"), ("1.0", "anti-phase", "C1")):
    stable = delay_model[mode]["Network_Freq_Stable"]
    unstable = delay_model[mode]["Network_Freq_UnStable"]
    curves.append([delay, stable, label + " stable", f"color={color}"])
    curves.append([delay, unstable, label + " unstable", f"color={color}, linestyle=:"])

fig = plt.figure(figsize=(3.5, 2.4), dpi=300)
ax = plt.subplot(111)

cplt.LinearPlot(
    ax,
    curves,
    ["Delay", "s"],
    ["Network Frequency", "Hz"],
    legendcol=2,
    Ylim=(42e6, 52e6),
)

plt.show()


# Example 2: Nyquist plot, does the delay make a stable mode unstable?
# six delays, 11ns apart: the stable mode alternates between anti-phase and in-phase
nyquist_delays = np.linspace(5e-9, 60e-9, 6)
nyquist_model = sync.Calc_linear(
    time_start=nyquist_delays[0],
    time_end=nyquist_delays[-1],
    time_points=len(nyquist_delays),
    VCO_freq0=2 * np.pi * 23.5e9,
    Div_N=512,
    K_VCO=K_VCO,
    K_PD=1.6,
    K_LF=1 / (1 + s * TAU),
    s=s,
    Nqy_freq=np.linspace(1e3, 20e6, 20000),
    Nqy_skip=1,
    PrintOutput=False,
)

# open loop response of the network, only for the mode which has a stable pole
curves = []
for index, value in enumerate(nyquist_delays):
    for mode, label in (("0.0", "in-phase"), ("1.0", "anti-phase")):
        if nyquist_model[mode]["Stability"][index]:
            response = nyquist_model[mode]["Nyquist_Solution"][index]
            name = f"{value * 1e9:.0f} ns, {label}"
            curves.append([response.real, response.imag, name, f"color=C{index}, linewidth=1"])

# the network is unstable if a curve crosses the real axis right of this point
curves.append([[1], [0], "critical point", "color=k, marker=x, linewidth=0"])

fig = plt.figure(figsize=(3.5, 2.8), dpi=300)
ax = plt.subplot(111)

cplt.LinearPlot(ax, curves, ["Real", ""], ["Imaginary", ""], TicksEng=False, legendcol=2, fontsize=6, Ylim=(-1.3, 1.3))

plt.show()


# Example 3: transient simulation of the same pair
delay = 5e-9

# two equal oscillators which start with different phases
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

# entry [i, j] couples oscillator j into oscillator i
network = {
    "cplg_gain": np.array([[0, 1], [1, 0]]),
    "cplg_delay": np.array([[0, delay], [delay, 0]]),
}

# simulate 10us with a step size of 0.5ns
time, results, info = sync.Run_Timeseries(oscillators, network, 10e-6, 0.5e-9, PrintOutput=False)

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
