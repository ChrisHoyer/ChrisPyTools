[![Release](https://github.com/ChrisHoyer/ChrisPyTools/actions/workflows/release.yml/badge.svg)](https://github.com/ChrisHoyer/ChrisPyTools/actions/workflows/release.yml)
![GitHub Release](https://img.shields.io/github/v/release/ChrisHoyer/ChrisPyTools)
[![PyPI Release](https://img.shields.io/pypi/v/ChrisPyTools.svg)](https://pypi.org/project/ChrisPyTools/)
[![Documentation Status](https://readthedocs.org/projects/chrispytools/badge/?version=latest)](https://chrispytools.readthedocs.io/latest)

# ChrisPyTools

ChrisPyTools is a set of tools and functions that can be used to quickly plot and analyze data. I started the project in 2019 as my personal “Python toolbox,” and it has been continuously refined and extended since then. I would love to share these functions with you to make your life easier!

See full documentation here: [ReadTheDocs](https://chrispytools.readthedocs.io)

To install `chrispytools`, use the following command:

```bash
pip install chrispytools
```

Requirements: Python 3.8, numpy 1.21, matplotlib 3.6 and scipy 1.7, or newer.

## Functions

| Module | Functions |
|---|---|
| `chrispytools.plot` | `LinearPlot`, `SemiLogXPlot`, `SemiLogYPlot`, `BarPlot`, `BarHPlot`, `BoxPlot`, `HistogramPlot`, `PseudoColorPlot`, `FillPlot`, `RectanglePlot`, `VLinePlot`, `HLinePlot` |
| `chrispytools.signalprocessing` | `MovingFilter`, `FrequencyFiltering`, `Digitalize_Data`, `Extract_DigitalClock`, `Average`, `LimitDataset`, `XYZ_Plot`, `FindPoint_NextValue`, `FindPoint_FitFct`, `Linearization_Point`, `FitFct_Exp`, `CMPLX2Format`, `Spectrum_Minimizer` |
| `chrispytools.utils` | `EngNot`, `RevEngNot`, `printProgressBar` |

## Development

Run the tests from the repository root:

```bash
python -m unittest discover tests
```

## Examples - Plotting

<table>
  <tr>
    <td><img src="docs/source/img/LinearPlot.png" width="400"></td>
    <td><img src="docs/source/img/SemiLogXPlot.png" width="400"></td>
  </tr>
  <tr>
    <td><img src="docs/source/img/SemiLogYPlot.png" width="400"></td>
    <td><img src="docs/source/img/ComplexPlot.png" width="400"></td>
  </tr>
  <tr>
    <td><img src="docs/source/img/HistogramPlot.png" width="400"></td>
    <td><img src="docs/source/img/BoxPlot.png" width="400"></td>
  </tr>
</table>

