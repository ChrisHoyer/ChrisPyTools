import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import brentq

from chrispytools.plot import HLinePlot, LinearPlot, SemiLogXPlot, VLinePlot
from chrispytools.signalprocessing import CMPLX2Format

from .SymbolicEvaluation import Extract_Sympy_1Var


def _response(system, freq, variable, evaluation="lambdify"):
    """Complex frequency response of `system` at the frequencies `freq` in Hz."""
    omega = 2j * np.pi * np.asarray(freq, dtype=float)
    return Extract_Sympy_1Var(system, omega, variable=variable, evaluation=evaluation)


def _crossover(system, freq, variable):
    """First frequency in `freq` where the magnitude crosses 1, or None."""

    def excess(f):
        return abs(_response(system, f, variable)) - 1

    above = np.abs(_response(system, freq, variable)) > 1
    changes = np.where(above[:-1] != above[1:])[0]
    if not len(changes):
        return None
    return brentq(excess, freq[changes[0]], freq[changes[0] + 1])


def BodePlot(system, freq, evaluation="lambdify", returncomplex=False, variable="s"):
    """
    Frequency response of a transfer function. Despite its name, the function
    does not plot.

    Parameters
    ----------
    system : sympy expression
        Transfer function in the Laplace domain.
    freq : array_like
        Frequencies in Hz.
    evaluation : {'lambdify', 'subs'}, optional
        See :func:`Extract_Sympy_1Var`.
    returncomplex : bool, optional
        If True, only the complex response is returned.
    variable : str or sympy.Symbol, optional
        Name of the Laplace variable.

    Returns
    -------
    [freq, magnitude, phase] : list of ndarray
        Magnitude in dB (``20*log10``) and unwrapped phase in degree, or the
        complex response if `returncomplex` is True.
    """
    freq = np.asarray(freq, dtype=float)
    response = _response(system, freq, variable, evaluation)
    if returncomplex:
        return response
    data = CMPLX2Format(response, voltage=True)
    return [freq, data["dB"], data["PhaseDeg"]]


def BodePlot_FBCTRL(
    feedforward,
    feedback,
    freq,
    variable="s",
    evaluation="lambdify",
    Add_LoopBW=False,
    Add_PhaseMargin=True,
    Add_MaxPhaseMargin=True,
    PlotBlackWhite=False,
    Ylim_dB=(),
    Ylim_PH=(),
    Name_LoopBW=r"$f_\mathrm{loop}$ = ",
    Scale_LoopBW=1e3,
    Unit_LoopBW="kHz",
    Name_PhaseMargin=r"$\varphi_\Delta$ = ",
    Max_PhaseMargin=-180,
    Name_OL_dB=r"Open Loop $|\mathrm{G}_\mathrm{OL}|$",
    Name_CL_dB=r"Closed Loop $|\mathrm{G}_\mathrm{CL}|$",
    Name_OL_PH=r"Open Loop $\angle~(\mathrm{G}_\mathrm{OL})$",
    Name_CL_PH=r"Closed Loop $\angle~(\mathrm{G}_\mathrm{CL})$",
    Xlabel_freq=("", "Hz"),
    Ylabel_dB=("", "dB"),
    Ylabel_PH=("", r"$^\circ$"),
    figsize=(4.5, 4),
):
    """
    Bode plot of the open and closed loop of a feedback control system.

    The open loop is ``feedforward * feedback``, the closed loop is
    ``feedforward / (1 + feedforward * feedback)``.

    Parameters
    ----------
    feedforward, feedback : sympy expression
        Transfer functions in the Laplace domain.
    freq : array_like
        Ascending frequencies in Hz.
    variable : str or sympy.Symbol, optional
        Name of the Laplace variable.
    evaluation : {'lambdify', 'subs'}, optional
        See :func:`Extract_Sympy_1Var`.
    Add_LoopBW : bool, optional
        Mark the loop bandwidth, the first frequency where the open loop
        magnitude crosses 1.
    Add_PhaseMargin : bool, optional
        Mark the open loop phase at the loop bandwidth and the phase margin.
    Add_MaxPhaseMargin : bool, optional
        Draw a line at `Max_PhaseMargin`.
    PlotBlackWhite : bool, optional
        Plot in black and white.
    Ylim_dB, Ylim_PH : list, optional
        Limits of the magnitude and phase axis.
    Name_LoopBW, Name_PhaseMargin : str, optional
        Text in front of the values.
    Scale_LoopBW : float, optional
        Divider of the printed loop bandwidth, matching `Unit_LoopBW`.
    Unit_LoopBW : str, optional
        Printed unit of the loop bandwidth.
    Max_PhaseMargin : float, optional
        Phase the margin is measured from, in degree.
    Name_OL_dB, Name_CL_dB, Name_OL_PH, Name_CL_PH : str, optional
        Legend labels.
    Xlabel_freq, Ylabel_dB, Ylabel_PH : list, optional
        Axis label and unit.
    figsize : tuple, optional
        Figure size in inches.

    Returns
    -------
    dict
        ``"fig"``, ``"axes"`` (magnitude, phase), ``"LoopBW"`` in Hz and
        ``"PhaseMargin"`` in degree. Both values are None if the open loop does
        not cross 1 inside `freq`. Call ``plt.show()`` to see the figure.
    """
    freq = np.asarray(freq, dtype=float)
    OpenLoop = feedforward * feedback
    ClosedLoop = feedforward / (1 + OpenLoop)
    OL = CMPLX2Format(_response(OpenLoop, freq, variable, evaluation), voltage=True)
    CL = CMPLX2Format(_response(ClosedLoop, freq, variable, evaluation), voltage=True)

    loop_bw = _crossover(OpenLoop, freq, variable)
    phase_margin = phase = None
    if loop_bw is not None:
        # exact value, on the 360 degree branch of the unwrapped curve
        phase = np.angle(_response(OpenLoop, loop_bw, variable), deg=True)
        curve = np.interp(np.log(loop_bw), np.log(freq), OL["PhaseDeg"])
        phase += 360 * np.round((curve - phase) / 360)
        phase_margin = (phase - Max_PhaseMargin + 180) % 360 - 180

    fig = plt.figure(figsize=figsize)
    ax1, ax2 = fig.add_subplot(211), fig.add_subplot(212)
    SemiLogXPlot(
        ax1,
        [
            [freq, OL["dB"], Name_OL_dB, "linewidth=1.5"],
            [freq, CL["dB"], Name_CL_dB, "linewidth=1.5"],
        ],
        Xlabel_freq,
        Ylabel_dB,
        Ylim=Ylim_dB,
        BlackWhite=PlotBlackWhite,
    )
    SemiLogXPlot(
        ax2,
        [
            [freq, OL["PhaseDeg"], Name_OL_PH, "linewidth=1.5"],
            [freq, CL["PhaseDeg"], Name_CL_PH, "linewidth=1.5"],
        ],
        Xlabel_freq,
        Ylabel_PH,
        Ylim=Ylim_PH,
        BlackWhite=PlotBlackWhite,
    )

    if loop_bw is not None:
        style = {"color": "gray", "linestyle": (0, (5, 10))} if PlotBlackWhite else {}
        if Add_LoopBW:
            text = f"{Name_LoopBW}{np.round(loop_bw / Scale_LoopBW, 3)}{Unit_LoopBW}"
            for ax in (ax1, ax2):
                VLinePlot(ax, loop_bw, text, yDistance=0.1, **style)
        if Add_PhaseMargin:
            if Add_MaxPhaseMargin:
                HLinePlot(ax2, Max_PhaseMargin, str(Max_PhaseMargin) + r"$^\circ$", **style)
            HLinePlot(
                ax2,
                phase,
                Name_PhaseMargin + str(np.round(phase_margin, 3)) + r"$^\circ$",
                **(style or {"color": "k", "linestyle": "--"}),
            )

    return {
        "fig": fig,
        "axes": (ax1, ax2),
        "LoopBW": loop_bw,
        "PhaseMargin": phase_margin,
    }


def NyquistPlot(
    system,
    freq,
    ax=None,
    label="",
    evaluation="lambdify",
    PlotBlackWhite=False,
    unity=False,
    Legend=True,
    LegendLoc=0,
    variable="s",
):
    """
    Nyquist plot of a transfer function.

    Parameters
    ----------
    system : sympy expression
        Transfer function in the Laplace domain.
    freq : array_like
        Frequencies in Hz.
    ax : matplotlib.axes.Axes, optional
        Axis to plot into. Without it, only the values are returned.
    label : str, optional
        Appended to the legend label ``TransferFct``.
    evaluation : {'lambdify', 'subs'}, optional
        See :func:`Extract_Sympy_1Var`.
    PlotBlackWhite : bool, optional
        Plot in black and white.
    unity : bool, optional
        Draw the unit circle.
    Legend : bool, optional
        Show a legend.
    LegendLoc : int or str, optional
        Legend location.
    variable : str or sympy.Symbol, optional
        Name of the Laplace variable.

    Returns
    -------
    ndarray
        Complex frequency response.
    """
    response = _response(system, freq, variable, evaluation)
    if ax is not None:
        if unity:
            t = np.linspace(0, 2 * np.pi, 100)
            ax.plot(
                np.cos(t),
                np.sin(t),
                linewidth=1,
                linestyle="--",
                color="k",
                label="Unity",
            )
        LinearPlot(
            ax,
            [[response.real, response.imag, "TransferFct" + str(label)]],
            ["Re", ""],
            ["Img", ""],
            BlackWhite=PlotBlackWhite,
            Legend=Legend,
            LegendLoc=LegendLoc,
        )
    return response
