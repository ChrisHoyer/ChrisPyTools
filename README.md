[![Release](https://github.com/ChrisHoyer/ChrisPyTools/actions/workflows/release.yml/badge.svg)](https://github.com/ChrisHoyer/ChrisPyTools/actions/workflows/release.yml)
![GitHub Release](https://img.shields.io/github/v/release/ChrisHoyer/ChrisPyTools)
[![PyPI Release](https://img.shields.io/pypi/v/ChrisPyTools.svg)](https://pypi.org/project/ChrisPyTools/)
[![Documentation Status](https://readthedocs.org/projects/chrispytools/badge/?version=latest)](https://chrispytools.readthedocs.io/latest)

# ChrisPyTools

ChrisPyTools is a set of tools and functions to quickly plot and analyze measurement and simulation data: consistent matplotlib plots, signal processing and fitting, control theory with sympy transfer functions, mutually synchronized PLL networks and a few small helpers.

I started the project in 2019 as my personal “Python toolbox,” and it has been continuously refined and extended since then. I would love to share these functions with you to make your life easier!

See full documentation here: [ReadTheDocs](https://chrispytools.readthedocs.io)

To install `chrispytools`, use the following command:

```bash
pip install chrispytools
```

Requirements: Python 3.8, numpy 1.21, matplotlib 3.6, scipy 1.7 and sympy 1.12, or newer.

Reading Touchstone files also needs scikit-rf 1.9 or newer: `pip install chrispytools[rf]`.

## Modules

### `chrispytools.plot`

Plotting functions based on matplotlib with a consistent style, grid and engineering notation on the axes.

| Function | Description |
|---|---|
| `LinearPlot` | Linear X-Y plot |
| `SemiLogXPlot` | Logarithmic X axis |
| `SemiLogYPlot` | Logarithmic Y axis |
| `BarPlot` | Vertical bars |
| `BarHPlot` | Horizontal bars |
| `BoxPlot` | Box plot of distributions |
| `HistogramPlot` | Histogram |
| `PseudoColorPlot` | Color map of 2D data |
| `FillPlot` | Filled area between curves |
| `RectanglePlot` | Highlighting rectangle |
| `VLinePlot` | Vertical line with label |
| `HLinePlot` | Horizontal line with label |

<table>
  <tr>
    <td><img src="docs/source/img/plot/LinearPlot.png" width="400" alt="LinearPlot"></td>
    <td><img src="docs/source/img/plot/ComplexPlot.png" width="400" alt="ComplexPlot"></td>
  </tr>
  <tr>
    <td><img src="docs/source/img/plot/SemiLogXPlot.png" width="400" alt="SemiLogXPlot"></td>
    <td><img src="docs/source/img/plot/SemiLogYPlot.png" width="400" alt="SemiLogYPlot"></td>
  </tr>
  <tr>
    <td><img src="docs/source/img/plot/BarPlot.png" width="400" alt="BarPlot"></td>
    <td><img src="docs/source/img/plot/BarHPlot.png" width="400" alt="BarHPlot"></td>
  </tr>
  <tr>
    <td><img src="docs/source/img/plot/HistogramPlot.png" width="400" alt="HistogramPlot"></td>
    <td><img src="docs/source/img/plot/BoxPlot.png" width="400" alt="BoxPlot"></td>
  </tr>
  <tr>
    <td><img src="docs/source/img/plot/FillPlot.png" width="400" alt="FillPlot"></td>
    <td><img src="docs/source/img/plot/PseudoColorPlot.png" width="400" alt="PseudoColorPlot"></td>
  </tr>
</table>

The code is in [`examples/plot`](examples/plot).

### `chrispytools.signalprocessing`

Filtering, fitting and evaluation of measured data.

| Function | Description |
|---|---|
| `MovingFilter` | Moving average or envelope |
| `FrequencyFiltering` | Band pass or band stop filter with FFT |
| `Digitalize_Data` | Binary data from analog data and clock signals |
| `Extract_DigitalClock` | Clock period of an analog clock signal |
| `Average` | Average in chunks |
| `LimitDataset` | Cut data to a window around a position |
| `XYZ_Plot` | Common grid from several sweeps for waterfall diagrams (does not plot) |
| `FindPoint_NextValue` | Value of the nearest sample |
| `FindPoint_FitFct` | Value of a point from a polynomial fit |
| `Linearization_Point` | Linear region around a point |
| `FitFct_Exp` | Fit `a + b*exp(c*x)` |
| `CMPLX2Format` | Magnitude, phase and dB of complex data |
| `Spectrum_Minimizer` | Maximum, mean and minimum of many spectra |

<table>
  <tr>
    <td><img src="docs/source/img/signalprocessing/MovingAvg.png" width="400" alt="MovingAvg"></td>
    <td><img src="docs/source/img/signalprocessing/MovingEnvelope.png" width="400" alt="MovingEnvelope"></td>
  </tr>
  <tr>
    <td><img src="docs/source/img/signalprocessing/DigiRaw.png" width="400" alt="DigiRaw"></td>
    <td><img src="docs/source/img/signalprocessing/DigiResult.png" width="400" alt="DigiResult"></td>
  </tr>
  <tr>
    <td><img src="docs/source/img/signalprocessing/FittingFiltering.png" width="400" alt="FittingFiltering"></td>
    <td><img src="docs/source/img/signalprocessing/DataReduction.png" width="400" alt="DataReduction"></td>
  </tr>
  <tr>
    <td><img src="docs/source/img/signalprocessing/DigitalClock.png" width="400" alt="DigitalClock"></td>
    <td><img src="docs/source/img/signalprocessing/ComplexFormat.png" width="400" alt="ComplexFormat"></td>
  </tr>
  <tr>
    <td><img src="docs/source/img/signalprocessing/Waterfall.png" width="400" alt="Waterfall"></td>
    <td><img src="docs/source/img/signalprocessing/SpectrumMinimizer.png" width="400" alt="SpectrumMinimizer"></td>
  </tr>
</table>

The code is in [`examples/signalprocessing`](examples/signalprocessing).

### `chrispytools.controltheory`

Analysis of transfer functions in the Laplace domain, written as sympy expressions. Imported separately: `import chrispytools.controltheory`.

| Function | Description |
|---|---|
| `BodePlot_FBCTRL` | Bode plot of a feedback loop with loop bandwidth and phase margin |
| `BodePlot` | Magnitude and phase of a transfer function (does not plot) |
| `NyquistPlot` | Nyquist plot |
| `ZeroPole_Plot` | One zero and one pole (does not plot) |
| `StepResponse` | Step response |
| `Extract_Sympy_1Var` | Evaluate a sympy expression over a range |
| `Substitute_Datatype` | Replace numbers by symbols |
| `ReSubstitute_Datatype` | Put the numbers back |

<table>
  <tr>
    <td><img src="docs/source/img/controltheory/BodePlot.png" width="400" alt="BodePlot"></td>
    <td><img src="docs/source/img/controltheory/StepResponse.png" width="400" alt="StepResponse"></td>
  </tr>
  <tr>
    <td><img src="docs/source/img/controltheory/NyquistPlot.png" width="400" alt="NyquistPlot"></td>
    <td><img src="docs/source/img/controltheory/ClosedLoop.png" width="400" alt="ClosedLoop"></td>
  </tr>
</table>

The code is in [`examples/controltheory`](examples/controltheory).

### `chrispytools.mutualsync`

Networks of PLLs that synchronize each other over delayed coupling paths: stability analysis in the Laplace domain and simulation in the time domain. Imported separately: `import chrispytools.mutualsync`.

These models and scripts were developed in the course of the PhD thesis: C. Hoyer, [*Analysis of the Synchronization of Mutually Delay-Coupled Phase-Locked-Loops in Flat Hierarchy*](https://nbn-resolving.org/urn:nbn:de:bsz:14-qucosa2-910567), dissertation, TU Dresden, 2024.

| Function | Description |
|---|---|
| `Net_2Mutually` | Network frequency and stability of two coupled PLLs for one delay |
| `Calc_linear` | Sweep of the delay with a linear VCO |
| `Calc_nonlinear` | The same with a nonlinear VCO tuning curve |
| `Calc_2Cplg_linear` | `Calc_linear` for in-phase and anti-phase (`m_0`, `m_pi`) |
| `Calc_2Cplg_nonlinear` | `Calc_nonlinear` for in-phase and anti-phase |
| `Run_Timeseries` | Transient simulation of any coupling network |
| `Perform_Timeseries_Simulation` | One time step of the simulation |

<table>
  <tr>
    <td><img src="docs/source/img/mutualsync/DelaySweep.png" width="400" alt="DelaySweep"></td>
    <td><img src="docs/source/img/mutualsync/Nyquist.png" width="400" alt="Nyquist"></td>
  </tr>
  <tr>
    <td><img src="docs/source/img/mutualsync/Transient.png" width="400" alt="Transient"></td>
    <td><img src="docs/source/img/mutualsync/InitialPhaseTime.png" width="400" alt="InitialPhaseTime"></td>
  </tr>
  <tr>
    <td><img src="docs/source/img/mutualsync/InitialPhaseFreq.png" width="400" alt="InitialPhaseFreq"></td>
    <td><img src="docs/source/img/mutualsync/Chain4Frequency.png" width="400" alt="Chain4Frequency"></td>
  </tr>
  <tr>
    <td><img src="docs/source/img/mutualsync/Chain4Phase.png" width="400" alt="Chain4Phase"></td>
    <td><img src="docs/source/img/mutualsync/Ring3DelaySweep.png" width="400" alt="Ring3DelaySweep"></td>
  </tr>
  <tr>
    <td><img src="docs/source/img/mutualsync/Ring3Phase.png" width="400" alt="Ring3Phase"></td>
  </tr>
</table>

The code is in [`examples/mutualsync`](examples/mutualsync).

### `chrispytools.ads`

Evaluation of Keysight Advanced Design System (ADS) simulations. Imported separately: `import chrispytools.ads`.

| Function | Description |
|---|---|
| `ImportData` | ASCII data file exported from ADS |
| `Calc_HarmonicBalance` | P1dB, IP2, IP3 and Psat for several frequencies |
| `Calc_HarmonicBalance_Single` | The same for one frequency, with the extrapolated lines |
| `ImportS2P` | S, Z and H parameters of a .s2p file |
| `Calc_StabGain` | K factor, MAG/MSG, Mason's gain and maximum gain |
| `Calculate_StabCircle` | Stability circles |
| `MixedModeSparam` | Mixed mode parameters of a four port |

<table>
  <tr>
    <td><img src="docs/source/img/ads/HarmonicBalance.png" width="400" alt="HarmonicBalance"></td>
    <td><img src="docs/source/img/ads/StabGain.png" width="400" alt="StabGain"></td>
  </tr>
</table>

The code is in [`examples/ads`](examples/ads).

### `chrispytools.utils`

Small helpers for scripts and the terminal.

| Function | Description |
|---|---|
| `EngNot` | Number to engineering notation (`1500` to `1.5k`) |
| `RevEngNot` | Engineering notation back to number |
| `printProgressBar` | Progress bar in the terminal |

RF formulas and RF conversion (the conversion needs scikit-rf):

| Function | Description |
|---|---|
| `dBm_to_W`, `dBm_to_mw` | Power in dBm to W or mW |
| `Network2Sparam` | S parameters of a Touchstone file |
| `Network2HParam`, `Network2GParam` | H and G parameters, normalized to Z0 |
| `Network2Zparam` | Z parameters |

```python
from chrispytools.utils import EngNot, RevEngNot

EngNot(4.7e6)  # '4.7M'
RevEngNot("2.2p")  # 2.2e-12
```

The code is in [`examples/utils`](examples/utils).

## Development

Run the tests from the repository root:

```bash
python -m unittest discover tests
```

Regenerate the images of the documentation from the scripts in `examples`:

```bash
python docs/make_images.py
```
