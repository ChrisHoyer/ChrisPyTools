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


s = sympy.Symbol("s", complex=True)

# Nyquist plot of two coupled PLLs: does a long delay make a stable mode unstable?
# the longer the delay, the closer the curves get to the critical point
nyquist_delays = np.linspace(200e-9, 500e-9, 7)

# calculate the locked state and the Nyquist curve for each delay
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

# one curve per delay, only for the state which has a stable pole
curves = []
for index in range(len(nyquist_delays)):
    for mode, label in (("0.0", "in-phase"), ("1.0", "anti-phase")):
        if nyquist_model[mode]["Stability"][index]:
            response = nyquist_model[mode]["Nyquist_Solution"][index]
            value = nyquist_model[mode]["Time_Delay"][index]
            name = f"{value * 1e9:.0f} ns, {label}"
            style = f"color=C{index}, linewidth=1"

            # Nyquist_Point is only set if the delay makes this state unstable
            # NOTE: "Stability" does not see this and stays True
            if not np.isnan(nyquist_model[mode]["Nyquist_Point"][index]):
                name += ", unstable"
                style += ", linestyle=:"

            curves.append([response.real, response.imag, name, style])

# unstable if a curve crosses the real axis right of this point
curves.append([[1], [0], "critical point", "color=k, marker=x, linewidth=0"])

# plot, zoomed to the area around the critical point
fig = plt.figure(figsize=(3.5, 2.8), dpi=300)
ax = plt.subplot(111)

cplt.LinearPlot(ax, curves, ["Real", ""], ["Imaginary", ""], TicksEng=False, legendcol=2, fontsize=6, Xlim=(0, 1.2), Ylim=(-0.8, 1.4))

plt.show()
