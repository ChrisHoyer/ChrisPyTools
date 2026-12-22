import numpy as np
import sympy
from scipy import optimize
from sympy.integrals.transforms import (
    InverseLaplaceTransform,
    inverse_laplace_transform,
)

from chrispytools.plot import LinearPlot

from .SymbolicEvaluation import Extract_Sympy_1Var, _symbol


def ZeroPole_Plot(symbolic, variable="s", init_guess=1 + 1j, tolerance=1e-14):
    """
    Find one zero and one pole of a transfer function with Newton's method.
    Despite its name, the function does not plot.

    Parameters
    ----------
    symbolic : sympy expression
        Transfer function.
    variable : str or sympy.Symbol, optional
        Name of the variable.
    init_guess : complex, optional
        Start value; the zero and pole found usually are the ones close to it.
        A real start value only finds real solutions.
    tolerance : float, optional
        Absolute and relative tolerance of the solution.

    Returns
    -------
    [zero, pole]
        NaN if numerator or denominator do not contain the variable.

    Raises
    ------
    RuntimeError
        If the search does not converge.
    """
    symbolic = sympy.sympify(symbolic)
    variable = _symbol(symbolic, variable)

    def solve(expression):
        if variable not in expression.free_symbols:
            return float("nan")
        return optimize.newton(
            sympy.lambdify(variable, expression),
            x0=init_guess,
            fprime=sympy.lambdify(variable, sympy.diff(expression, variable)),
            tol=tolerance,
            rtol=tolerance,
            maxiter=100,
        )

    numerator, denominator = sympy.fraction(sympy.simplify(symbolic))
    return [solve(numerator), solve(denominator)]


def StepResponse(
    system,
    time,
    delay=1,
    variable_laplace="s",
    variable_time="t",
    substitute=True,
    ax=None,
    normalize_plot=True,
    evaluation="subs",
    Heaviside_Value=0,
    Name_StepFct="Step Function, normalized",
    Name_System="Step Response, normalized",
    Xlabel_time=("", "s"),
    Ylabel_Amplitude=("", "V"),
):
    """
    Step response of a transfer function.

    Parameters
    ----------
    system : sympy expression
        Transfer function in the Laplace domain.
    time : array_like
        Time values, only used for plotting.
    delay : float, optional
        Time of the step.
    variable_laplace : str, optional
        Name of the Laplace variable.
    variable_time : str, optional
        Name of the time variable of the result.
    substitute : bool, optional
        Use exact fractions instead of float numbers for the inverse transform.
    ax : matplotlib.axes.Axes, optional
        If given, step and response are evaluated over `time` and plotted.
    normalize_plot : bool, optional
        Divide both curves by their last value (unless it is 0).
    evaluation : {'subs', 'lambdify'}, optional
        See :func:`Extract_Sympy_1Var`, used for plotting.
    Heaviside_Value : float, optional
        Value of the step at its jump, used for plotting.
    Name_StepFct, Name_System : str, optional
        Legend labels.
    Xlabel_time, Ylabel_Amplitude : list, optional
        Axis label and unit.

    Returns
    -------
    [step, response]
        Sympy expressions in the time domain.

    Raises
    ------
    ValueError
        If sympy can not do the inverse Laplace transform.
    """
    system = sympy.sympify(system)
    s = _symbol(system, variable_laplace)
    t = sympy.Symbol(variable_time, positive=True)

    laplace = system / s
    if substitute:
        # float numbers, e.g. in a dead time exp(-T*s), make sympy fail
        laplace = sympy.nsimplify(laplace, rational=True)
    response = inverse_laplace_transform(laplace, s, t)
    if response.has(InverseLaplaceTransform):
        raise ValueError("Sympy can not do the inverse Laplace transform of this system")

    # the delay is applied as a shift after the transform
    step = sympy.Heaviside(t - delay)
    response = response.subs(t, t - delay) * step

    if ax is not None:
        curves = []
        for expression in (step, response):
            values = np.real(
                Extract_Sympy_1Var(
                    expression,
                    time,
                    variable=t,
                    evaluation=evaluation,
                    Heaviside_Value=Heaviside_Value,
                )
            )
            if normalize_plot and values[-1] != 0:
                values = values / values[-1]
            curves.append(values)
        LinearPlot(
            ax,
            [
                [time, curves[0], Name_StepFct, "linewidth=0.5"],
                [time, curves[1], Name_System, "linewidth=1"],
            ],
            Xlabel_time,
            Ylabel_Amplitude,
        )

    return [step, response]
