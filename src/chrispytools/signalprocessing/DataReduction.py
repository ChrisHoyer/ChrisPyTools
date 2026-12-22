import numpy as np


def Average(XData, YData, Points=200):
    """
    Reduce the data by averaging it in chunks.

    Parameters
    ----------
    XData, YData : array_like
        Data points of equal length.
    Points : int, optional
        Number of samples per chunk. If the length is not a multiple of it,
        the chunks get slightly larger.

    Returns
    -------
    [X, Y] : list of ndarray
        Middle X position and mean Y value of every chunk.
    """
    if Points < 1:
        raise ValueError("Points must be >= 1")
    if len(XData) != len(YData) or len(YData) == 0:
        raise ValueError("XData and YData must have the same length and not be empty")
    chunks = max(1, len(YData) // Points)
    X = np.array([(x[0] + x[-1]) / 2 for x in np.array_split(np.asarray(XData), chunks)])
    Y = np.array([np.mean(y) for y in np.array_split(np.asarray(YData), chunks)])
    return [X, Y]


def LimitDataset(Xdata, Ydata, Xcenter, Xrange):
    """
    Cut the data to a window around an X position.

    Parameters
    ----------
    Xdata, Ydata : array_like
        Data points.
    Xcenter : float
        X position of the window center.
    Xrange : int
        Number of samples to keep before the center; the window ends
        `Xrange` samples after it (end not included).

    Returns
    -------
    [X, Y] : list of ndarray
        The data inside the window, shorter at the edges of the data.
    """
    Xdata, Ydata = np.asarray(Xdata), np.asarray(Ydata)
    center = int(np.argmin(np.abs(Xdata - Xcenter)))
    window = slice(max(center - Xrange, 0), center + Xrange)
    return [Xdata[window], Ydata[window]]


def XYZ_Plot(raw_data, xname="Time[s]", yname="Freq[Hz]", zname="Mag[dBm]", nan=float("nan")):
    """
    Build a common grid from several sweeps, e.g. for a waterfall diagram.

    Despite its name, the function does not plot. Pass the result to
    :func:`chrispytools.plot.PseudoColorPlot` to show it.

    Parameters
    ----------
    raw_data : dict
        ``raw_data[xname]`` holds one X value per sweep, ``raw_data[yname]``
        and ``raw_data[zname]`` hold one sequence per sweep.
    xname, yname, zname : str, optional
        Keys in `raw_data`.
    nan : float, optional
        Value for grid cells without data.

    Returns
    -------
    [grid_x, grid_y, grid_z]
        X values as given, sorted list of all Y values and an array of shape
        ``(len(grid_y), len(grid_x))``.
    """
    grid_x = raw_data[xname]
    sweeps = [dict(zip(raw_data[yname][i], raw_data[zname][i])) for i in range(len(grid_x))]
    grid_y = sorted(set().union(*sweeps))
    grid_z = np.array([[sweep.get(y, nan) for sweep in sweeps] for y in grid_y], dtype=float)
    return [grid_x, grid_y, grid_z]
