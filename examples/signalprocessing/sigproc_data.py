import sys

import matplotlib.pyplot as plt
import numpy as np

# If using from local source during development
sys.path.insert(1, "../../src")
import chrispytools.plot as cplt
import chrispytools.signalprocessing as csig

rng = np.random.default_rng(1)  # fixed seed, same result every run


# Example 1: cut out a window, average it and estimate single points
x = np.linspace(0, 10, 2000)
y = np.sin(x) + 0.2 * rng.standard_normal(len(x))

# 600 samples on each side of x=5, then the mean of every 60 samples
x_win, y_win = csig.LimitDataset(x, y, Xcenter=5, Xrange=600)
x_avg, y_avg = csig.Average(x_win, y_win, Points=60)

# two ways to get the value at x=5
y_next = csig.FindPoint_NextValue(x_avg, y_avg, 5)  # nearest sample
y_fit = csig.FindPoint_FitFct(x, y, 5, Approx_Range=300)  # polynomial fit

fig = plt.figure(figsize=(3.5, 2.2), dpi=300)
ax = plt.subplot(111)

cplt.LinearPlot(
    ax,
    [
        [x, y, "Data", "lw=0.3"],
        [x_avg, y_avg, "Average of window", "marker=o, markersize=2"],
        [[5], [y_next], "Nearest Value", "lw=0, marker=s, markersize=5"],
        [[5], [y_fit], "Fitted Value", "lw=0, marker=x, markersize=6"],
    ],
    ["x", ""],
    ["y", ""],
    LegendLoc="lower left",
)

plt.show()


# Example 2: clock period of an analog clock which gets slower
t = np.linspace(0, 1e-3, 4000)
phase = 2 * np.pi * (30e3 * t - 1e7 * t**2)  # frequency falls from 30 kHz
clock = 2.5 * (np.sin(phase) > 0) + 0.002 * rng.standard_normal(len(t))

# measures the time between the edges, the thresholds suppress the noise
t_clk, period = csig.Extract_DigitalClock(t, clock, threshold_high=2, threshold_low=0.5)

fig = plt.figure(figsize=(3.5, 2.2), dpi=300)
ax = plt.subplot(111)

cplt.LinearPlot(ax, [[t_clk, 1 / period, "Clock Frequency"]], ["Time", "s"], ["Frequency", "Hz"])

plt.show()
