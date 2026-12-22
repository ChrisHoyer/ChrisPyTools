"""
This module provides a collection of reusable singal processing functions.

Available Functions:

- MovingFilter         : moving filter with different properties
- Digitalize_Data      : extracts binary data from measured signals (e.g. SPI or I2C)
- Extract_DigitalClock : clock period of an analog clock waveform
- Average              : average data in chunks
- LimitDataset         : cut data to a window around an X position
- XYZ_Plot             : build a grid from several sweeps (waterfall diagrams)
- FindPoint_NextValue  : Y value of the nearest sample
- FindPoint_FitFct     : value of a point from a polynomial fit
- Linearization_Point  : linear region around a point
- FitFct_Exp           : fit a + b*exp(c*x)
- CMPLX2Format         : complex data to magnitude, phase and dB
- FrequencyFiltering   : band pass / band stop filter
- Spectrum_Minimizer   : maximum, mean and minimum spectrum of many sweeps

"""

from .DataReduction import Average, LimitDataset, XYZ_Plot
from .DigitalizeData import Digitalize_Data, Extract_DigitalClock
from .Fitting import (
    FindPoint_FitFct,
    FindPoint_NextValue,
    FitFct_Exp,
    Linearization_Point,
)
from .MovingFilter import MovingFilter
from .Spectrum import CMPLX2Format, FrequencyFiltering, Spectrum_Minimizer

__all__ = [
    "Average",
    "CMPLX2Format",
    "Digitalize_Data",
    "Extract_DigitalClock",
    "FindPoint_FitFct",
    "FindPoint_NextValue",
    "FitFct_Exp",
    "FrequencyFiltering",
    "LimitDataset",
    "Linearization_Point",
    "MovingFilter",
    "Spectrum_Minimizer",
    "XYZ_Plot",
]
