"""
Different Scripts to Model State-Locked-Loops, mutually synchronized PLL networks.

Available Functions:

- Net_2Mutually                 : Simple Network in Laplace with two bidirectional coupled nodes to Calc Global Freq
- Perform_Timeseries_Simulation : Internal Simulation Engine

Prototype Models

- Calc_2Cplg_linear             : Calculates important Values for Steady State Analysis
- Calc_linear                   : Calculates important Values for Steady State Analysis
- Calc_2Cplg_nonlinear          : Calculates important Values for Steady State Analysis (nonlinear)
- Calc_nonlinear                : Calculates important Values for Steady State Analysis (nonlinear)

Dynamical Models

- Run_Timeseries                : Calulate Euler Simulation of Coupled Oscillators

The module needs sympy and is imported separately:
``import chrispytools.mutualsync``.

Reference

These functions were used for the PhD thesis: C. Hoyer,
`Analysis of the Synchronization of Mutually Delay-Coupled Phase-Locked-Loops in Flat Hierarchy
<https://nbn-resolving.org/urn:nbn:de:bsz:14-qucosa2-910567>`__,
dissertation, TU Dresden, 2024.

"""

# Autor: C. Hoyer (info@chrishoyer.de)
# Date: 06-11-2021

from .Network import Net_2Mutually
from .Prototypes import (
    Calc_2Cplg_linear,
    Calc_2Cplg_nonlinear,
    Calc_linear,
    Calc_nonlinear,
)
from .Timeseries import Perform_Timeseries_Simulation, Run_Timeseries

__all__ = [
    "Calc_2Cplg_linear",
    "Calc_2Cplg_nonlinear",
    "Calc_linear",
    "Calc_nonlinear",
    "Net_2Mutually",
    "Perform_Timeseries_Simulation",
    "Run_Timeseries",
]
