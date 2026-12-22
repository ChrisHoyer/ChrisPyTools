import numpy as np
from scipy.optimize import curve_fit


def FindPoint_NextValue(XData, YData, XPoint):
    """
    Return the Y value of the sample closest to a given X position.

    Parameters
    ----------
    XData, YData : array_like
        Data points.
    XPoint : float
        X position to look up.

    Returns
    -------
    float
        The Y value at the X value nearest to `XPoint`.
    """
    index = np.argmin(np.abs(np.asarray(XData) - XPoint))
    return np.asarray(YData)[index]


def FindPoint_FitFct(XData, YData, XPoint, Approx_Range):
    """
    Estimate the Y value at `XPoint` with a third order polynomial fit.

    Parameters
    ----------
    XData, YData : array_like
        Data points, sorted by X.
    XPoint : float
        X position to evaluate.
    Approx_Range : int
        Number of samples used on each side of the sample nearest to `XPoint`.

    Returns
    -------
    float
        Value of the fitted polynomial at `XPoint`.

    Raises
    ------
    ValueError
        If fewer than 4 samples are inside the range.
    """
    XData, YData = np.asarray(XData), np.asarray(YData)
    index = int(np.argmin(np.abs(XData - XPoint)))
    window = slice(max(index - Approx_Range, 0), index + Approx_Range + 1)
    if len(XData[window]) < 4:
        raise ValueError("At least 4 samples are needed for the fit")
    return np.polynomial.Polynomial.fit(XData[window], YData[window], 3)(XPoint)


def Linearization_Point(XData, YData, XPoint, Tolerance):
    """
    Find the region around `XPoint` which can be approximated by a straight line.

    A 6th order polynomial through all data serves as smooth reference, so
    noise does not end the search. The window around `XPoint` grows until a
    straight line fitted to the reference deviates from it by more than
    `Tolerance`.

    Parameters
    ----------
    XData, YData : array_like
        Data points, sorted by X. At least 7 samples.
    XPoint : float
        X position to linearize around.
    Tolerance : float
        Largest allowed error relative to the largest absolute Y value inside
        the window, e.g. 0.01 for 1 %.

    Returns
    -------
    [X_Lin, Y_Lin] : list of ndarray
        X values of the linear region and the fitted straight line there.

    Raises
    ------
    ValueError
        If there are fewer than 7 samples, or even the smallest window of
        3 samples exceeds the tolerance.
    """
    XData, YData = np.asarray(XData), np.asarray(YData)
    if len(XData) < 7:
        raise ValueError("At least 7 samples are needed")
    reference = np.polynomial.Polynomial.fit(XData, YData, 6)(XData)
    center = int(np.argmin(np.abs(XData - XPoint)))

    result = None
    # shortcut: refits every window size (O(n^2)), bisect if long recordings get slow
    for half in range(1, len(XData)):
        window = slice(max(center - half, 0), center + half + 1)
        X = XData[window]
        Y = np.polynomial.Polynomial.fit(X, reference[window], 1)(X)
        if np.max(np.abs(reference[window] - Y)) > Tolerance * np.max(np.abs(reference[window])):
            break
        result = [X, Y]
        if len(X) == len(XData):
            break

    if result is None:
        raise ValueError("No linear region within the tolerance around XPoint")
    return result


def FitFct_Exp(XData, YData, UsePoints=None, **kwargs):
    """
    Fit the function ``a + b*exp(c*x)`` to the data.

    Parameters
    ----------
    XData, YData : array_like
        Data points.
    UsePoints : str, optional
        Restrict the fit to a part of the samples, written like a slice:
        ``"10:50"``, ``":100"`` or ``"20:"``.
    **kwargs : dict
        Passed to :func:`scipy.optimize.curve_fit`, e.g. ``p0`` for the start
        values.

    Returns
    -------
    ndarray
        The parameters ``[a, b, c]``.
    """
    XData, YData = np.asarray(XData), np.asarray(YData)
    if UsePoints:
        parts = UsePoints.split(":")
        if len(parts) == 1:
            parts = ["", parts[0]]
        window = slice(*[int(p) if p else None for p in parts])
        XData, YData = XData[window], YData[window]

    popt, _ = curve_fit(lambda x, a, b, c: a + b * np.exp(c * x), XData, YData, **kwargs)
    return popt
