import sys

import matplotlib.pyplot as plt
import numpy as np
import sympy

# If using from local source during development
sys.path.insert(1, "../../src")
import chrispytools.mutualsync as sync
import chrispytools.plot as cplt

# VCO sensitivity in rad/s/V and time constant of the loop filter in s
K_VCO = 2 * np.pi * 757.47e6
TAU = 220 * 680e-12


# Example 1: network frequency and stability of two coupled PLLs over the delay
s = sympy.Symbol("s", complex=True)

# calculate the locked state for 200 delays between 0 and 50 ns,
# the loop filter is a first order RC low pass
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

# one stable (solid) and one unstable (dotted) line per state,
# "0.0" and "1.0" are the phase difference in units of pi
curves = []
for mode, label, color in (("0.0", "in-phase", "C0"), ("1.0", "anti-phase", "C1")):
    # delays which belong to the results, slightly different from the sweep
    delay = delay_model[mode]["Time_Delay"]
    stable = delay_model[mode]["Network_Freq_Stable"]
    unstable = delay_model[mode]["Network_Freq_UnStable"]
    curves.append([delay, stable, label + " stable", f"color={color}"])
    curves.append([delay, unstable, label + " unstable", f"color={color}, linestyle=:"])

# plot the network frequency over the delay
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
