"""
This module provides utility functions for numerical formatting and terminal interaction.

Available Functions
-------------------

- EngNot           : Converts numeric values into engineering notation with optional SI prefixes.
- RevEngNot        : Parses strings in engineering notation (e.g., '10k', '2.2u') back to numeric values.
- printProgressBar : Displays a live progress bar in the terminal during loops or iterative processes.

RF formulas
-----------

- dBm_to_W         : power in dBm to watt
- dBm_to_mw        : power in dBm to milliwatt

RF conversion
-------------

Parameters of the networks in Touchstone files, needs scikit-rf (``pip install chrispytools[rf]``).

- Network2Sparam   : S parameters
- Network2HParam   : H parameters
- Network2GParam   : G parameters
- Network2Zparam   : Z parameters

These tools are designed for convenience in scientific computing, logging, and command-line applications.
"""

from .Conversion import Network2GParam, Network2HParam, Network2Sparam, Network2Zparam
from .EngNot import EngNot, RevEngNot
from .ProgressBar import printProgressBar
from .RF import dBm_to_mw, dBm_to_W

__all__ = [
    "EngNot",
    "Network2GParam",
    "Network2HParam",
    "Network2Sparam",
    "Network2Zparam",
    "RevEngNot",
    "dBm_to_W",
    "dBm_to_mw",
    "printProgressBar",
]
