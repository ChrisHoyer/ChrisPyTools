import sys

import matplotlib.pyplot as plt
import numpy as np

# If using from local source during development
sys.path.insert(1, "../../src")
import chrispytools.plot as cplt
import chrispytools.signalprocessing as csig

rng = np.random.default_rng(2)  # fixed seed, same result every run

# Sweeps of a spectrum with a peak which settles over time
freq = np.linspace(0.9e9, 1.1e9, 101)
times = np.linspace(0, 1, 40)
peaks = 1.0e9 + 5e7 * np.exp(-4 * times)  # peak frequency of each sweep

# noise floor at -80 dBm plus a 70 dB peak
spectra = [-80 + 3 * rng.standard_normal(len(freq)) + 70 * np.exp(-(((freq - f) / 6e6) ** 2)) for f in peaks]


# Example 1: waterfall diagram
raw = {"Time[s]": times, "Freq[Hz]": [freq] * len(times), "Mag[dBm]": spectra}

# brings all sweeps onto one common grid
grid_x, grid_y, grid_z = csig.XYZ_Plot(raw)
X, Y = np.meshgrid(grid_x, grid_y)

fig = plt.figure(figsize=(3.5, 2.5), dpi=300)
ax = plt.subplot(111)

cplt.PseudoColorPlot(
    ax,
    [[X, Y, grid_z, "Waterfall", "cmap=viridis, rasterized=True"]],
    ["Time", "s"],
    ["Frequency", "Hz"],
    Legend=False,
    grid=False,
)

plt.show()


# Example 2: maximum, mean and minimum of all sweeps
result = csig.Spectrum_Minimizer([freq] * len(times), spectra, Freqsize=60, minmax=False)

fig = plt.figure(figsize=(3.5, 2.2), dpi=300)
ax = plt.subplot(111)

cplt.LinearPlot(
    ax,
    [
        [result["Freq[Hz]"], result["Max_Spectrum[dBm]"], "Maximum"],
        [result["Freq[Hz]"], result["Mean_Spectrum[dBm]"], "Mean"],
        [result["Freq[Hz]"], result["Min_Spectrum[dBm]"], "Minimum"],
    ],
    ["Frequency", "Hz"],
    ["Magnitude", "dBm"],
)

plt.show()


# Example 3: magnitude and phase of complex data, here an RC low pass
f = np.logspace(2, 6, 200)
data = csig.CMPLX2Format(1 / (1 + 1j * f / 1e4), voltage=True)  # 10 kHz corner

fig = plt.figure(figsize=(3.5, 3), dpi=300)
ax1, ax2 = plt.subplot(211), plt.subplot(212)

cplt.SemiLogXPlot(ax1, [[f, data["dB"], "Magnitude"]], ["", "Hz"], ["", "dB"])
cplt.SemiLogXPlot(ax2, [[f, data["PhaseDeg"], "Phase"]], ["Frequency", "Hz"], ["", "deg"])

plt.tight_layout()
plt.show()
