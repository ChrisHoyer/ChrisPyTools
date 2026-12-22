import sys

import matplotlib.pyplot as plt
import numpy as np
import sympy

# If using from local source during development
sys.path.insert(1, "../../src")
import chrispytools.controltheory as cth
import chrispytools.plot as cplt

# Laplace variable and frequencies in Hz
s = sympy.Symbol("s")
freq = np.linspace(0, 100, 2000)

# Open loop with and without dead time
loop = 20 / ((1 + s / 10) * (1 + s / 100))
delayed = loop * sympy.exp(-0.002 * s)  # 2ms dead time


# Example 1: Nyquist plot of both open loops
fig = plt.figure(figsize=(3.5, 3), dpi=300)
ax = plt.subplot(111)

cth.NyquistPlot(loop, freq, ax, label=" no delay")

# unity=True adds the unit circle to the plot
cth.NyquistPlot(delayed, freq, ax, label=" with delay", unity=True, LegendLoc=1)

plt.show()


# Example 2: magnitude of both closed loops
f = np.logspace(-1, 2.5, 300)

# BodePlot only calculates, the plot is made with the plot module
curves = [cth.BodePlot(g / (1 + g), f) for g in (loop, delayed)]

fig = plt.figure(figsize=(3.5, 2.2), dpi=300)
ax = plt.subplot(111)

cplt.SemiLogXPlot(
    ax,
    [
        [curves[0][0], curves[0][1], "Closed Loop"],
        [curves[1][0], curves[1][1], "Closed Loop with delay"],
    ],
    ["Frequency", "Hz"],
    ["Magnitude", "dB"],
)

plt.show()


# Zeros, poles and single values
print("Zero and pole:", cth.ZeroPole_Plot((s + 2) / (s**2 + 2 * s + 5)))
print("DC gain:", cth.Extract_Sympy_1Var(loop, 0.0))
