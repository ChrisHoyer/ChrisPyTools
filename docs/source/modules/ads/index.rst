ADS Evaluation
**************

The ADS module evaluates results of Keysight Advanced Design System simulations. It imports the tab
separated ASCII files which ADS exports, renames columns and merges blocks. From harmonic balance
sweeps it determines the 1 dB compression point, the second and third order intercept points and the
saturated output power. For two ports it imports Touchstone files and calculates the stability factor,
the maximum available or stable gain, Mason's unilateral gain and the stability circles. Four port
simulations of differential circuits are converted to mixed mode parameters. Reading Touchstone files
needs scikit-rf, which is installed with ``pip install chrispytools[rf]``.

.. toctree::
    :maxdepth: 4

    ads_fct
