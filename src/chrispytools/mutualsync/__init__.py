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

These models and scripts were developed in the course of the PhD thesis: C. Hoyer,
`Analysis of the Synchronization of Mutually Delay-Coupled Phase-Locked-Loops in Flat Hierarchy
<https://nbn-resolving.org/urn:nbn:de:bsz:14-qucosa2-910567>`__,
dissertation, TU Dresden, 2024.

They were developed through the work on these publications:

* C. Hoyer,
  *Analysis of the Synchronization of Mutually Delay-Coupled Phase-Locked-Loops in Flat Hierarchy*,
  dissertation, TU Dresden, 2024, https://nbn-resolving.org/urn:nbn:de:bsz:14-qucosa2-910567

  All models and simulations of this module

* C. Hoyer, D. Prousalis, L. Wetzel, R. Riaz, J. Wagner, F. Jülicher and F. Ellinger,
  *Mutual Synchronization with 24 GHz Oscillators*,
  IEEE ISCAS, 2021, https://doi.org/10.1109/ISCAS51556.2021.9401555

  ``Net_2Mutually``, ``Calc_linear``, ``Calc_nonlinear`` and the ``2Cplg`` versions

* C. Hoyer, L. Wetzel, D. Prousalis, J. Wagner, F. Jülicher and F. Ellinger,
  *Mutual Synchronization of Spatially Distributed 24 GHz Oscillators up to Distances of 500 m*,
  IEEE Trans. Circuits Syst. II, vol. 69, no. 9, 2022, https://doi.org/10.1109/TCSII.2022.3176827

  Nyquist criterion for long delays: ``Net_2Mutually``, ``Calc_linear``, ``Calc_2Cplg_linear``

* C. Hoyer, F. A. Dürrwald, F. Protze, J. Wagner, T. Meister and F. Ellinger,
  *Self-Organized Synchronization of Mutually Coupled Spatially Distributed 60-GHz PLLs*,
  IEEE I2MTC, 2024, https://doi.org/10.1109/I2MTC60896.2024.10560789

  60 GHz PLLs with a phase frequency detector: ``Calc_linear``

* C. Hoyer, L. Wetzel, D. Prousalis, J. Wagner, F. Jülicher and F. Ellinger,
  *Stability Analysis of Mutually Synchronized Spatially Distributed 24 GHz Oscillators*,
  IEEE I2MTC, 2022.

  Transient synchronization and initial phase: ``Run_Timeseries``

* C. Hoyer, L. Wetzel, D. Prousalis, J. Wagner, F. Jülicher and F. Ellinger,
  *Entrainment of Mutually Synchronized Spatially Distributed 24 GHz Oscillators*,
  IEEE Trans. Circuits Syst. I, 2023, https://doi.org/10.1109/TCSI.2023.3264996

  Time domain simulation of entrained networks: ``Run_Timeseries``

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
