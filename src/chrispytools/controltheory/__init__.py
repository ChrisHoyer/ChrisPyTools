"""
This module provides control theory functions for sympy transfer functions.

Available Functions:

- Extract_Sympy_1Var    : evaluate a sympy expression over a range
- BodePlot_FBCTRL       : Bode plot of a feedback loop with bandwidth and phase margin
- BodePlot              : magnitude and phase of a transfer function
- NyquistPlot           : Nyquist plot
- ZeroPole_Plot         : one zero and one pole of a transfer function
- StepResponse          : step response
- Substitute_Datatype   : replace numbers by symbols
- ReSubstitute_Datatype : put the numbers back

The module needs sympy and is imported separately:
``import chrispytools.controltheory``.

"""

from .SymbolicEvaluation import Extract_Sympy_1Var, Substitute_Datatype, ReSubstitute_Datatype
from .FrequencyDomain import BodePlot, BodePlot_FBCTRL, NyquistPlot
from .SystemResponse import ZeroPole_Plot, StepResponse

__all__ = [
    'Extract_Sympy_1Var', 'BodePlot_FBCTRL', 'BodePlot', 'NyquistPlot',
    'ZeroPole_Plot', 'StepResponse', 'Substitute_Datatype', 'ReSubstitute_Datatype'
]
