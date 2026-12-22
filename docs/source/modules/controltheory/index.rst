Control Theory
**************

The control theory module analyzes linear systems which are written as SymPy transfer functions in
the Laplace domain. Symbolic expressions can be evaluated over real or complex ranges, so the
frequency response of a system follows directly from its formula. Bode plots of open and closed
loops mark the loop bandwidth and the phase margin, which makes the design of feedback systems such
as phase-locked loops easier to judge. Nyquist plots, step responses including dead time, and a
search for zeros and poles complete the analysis. Helper functions replace numbers by symbols and
back, to keep long symbolic calculations readable and exact.

.. toctree::
    :maxdepth: 4

    controltheory_fct
