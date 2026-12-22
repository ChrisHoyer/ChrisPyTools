Signal Processing
*****************

The signal processing module collects functions to evaluate measurement and simulation data.
Recorded analog waveforms can be digitized with a Schmitt trigger and sampled at clock edges, for
example to decode SPI or I2C transfers, or to extract the period of a clock. Noisy traces can be
smoothed with a moving average, reduced to their envelope or filtered in the frequency domain.
Fitting functions estimate single points, linear regions and exponential behaviour. Further tools
reduce large data sets, build grids for waterfall diagrams, combine many spectrum sweeps into
maximum, mean and minimum traces and convert complex values into magnitude, phase and decibel.

.. toctree::
    :maxdepth: 4

    sigproc_fct
