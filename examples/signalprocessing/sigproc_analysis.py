import sys

import matplotlib.pyplot as plt
import numpy as np

# If using from local source during development
sys.path.insert(1, "../../src")
import chrispytools.plot as cplt
import chrispytools.signalprocessing as csig

# Noisy exponential curve
rng = np.random.default_rng(0)  # fixed seed, same result every run
x = np.linspace(0, 5, 501)
y = 1 + 2 * np.exp(0.5 * x) + 0.3 * rng.standard_normal(len(x))

# Fit y = a + b*exp(c*x) and linearize it around x=2.5
a, b, c = csig.FitFct_Exp(x, y)
x_lin, y_lin = csig.Linearization_Point(x, y, XPoint=2.5, Tolerance=0.02)


# Remove a disturbance from a signal
t = np.arange(1000) / 1000  # 1 s with 1 kHz sample rate, so one FFT bin is 1 Hz
signal = np.sin(2 * np.pi * 5 * t) + 0.3 * np.sin(2 * np.pi * 120 * t)

# only keep the frequencies below 50 Hz
filtered = csig.FrequencyFiltering(signal, 50, -1)


# Both results in one figure
fig = plt.figure(figsize=(4.5, 4), dpi=300)

# upper plot: fit and linearization
ax1 = plt.subplot(211)
cplt.LinearPlot(
    ax1,
    [
        [x, y, "Data", "lw=0.5"],
        [x, a + b * np.exp(c * x), "Exponential Fit"],
        [x_lin, y_lin, "Linear Region"],
    ],
    ["x", ""],
    ["y", ""],
    LegendLoc=2,
)

# lower plot: signal before and after the filter
ax2 = plt.subplot(212)
cplt.LinearPlot(
    ax2,
    [[t, signal, "Signal", "lw=0.5"], [t, filtered, "Filtered"]],
    ["Time", "s"],
    ["Amplitude", "V"],
    LegendLoc=1,
)

plt.tight_layout()
plt.show()
