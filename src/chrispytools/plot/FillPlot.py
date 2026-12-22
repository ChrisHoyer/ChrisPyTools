import numpy as np
from matplotlib import patches

from chrispytools.plot.base import draw_flat_grid


def FillPlot(
    ax,
    XAxis,
    YAxis1,
    YAxis2=None,
    XLimits=None,
    StickyLimits=True,
    minor_gridcolor="#e8e8e8",
    major_gridcolor="#d0d0d0",
    major_gridlw=1.2,
    minor_gridlw=1.0,
    minor_gridzorder=0,
    major_gridzorder=0,
    FlatGridPlot=False,
    **kwargs,
):
    """
    Fills the area between two curves or between a curve and baseline on the given axis.

    Parameters
    ----------
    ax : matplotlib.axes.Axes
        The axis to draw on.
    XAxis : array-like
        X-axis data points.
    YAxis1 : array-like
        Y-axis data points for the first curve.
    YAxis2 : array-like or None, optional
        Y-axis data points for the second curve. If None, defaults to zero line (default).
    XLimits : list or tuple of two floats, optional
        Range [start, end] on X-axis to limit the fill area (default is None, use all).
    StickyLimits : bool, optional
        If True, keeps the original axis limits after plotting (default is True).
    minor_gridcolor, major_gridcolor : str, optional
        Colors of the hand drawn grid (only with FlatGridPlot).
    major_gridlw, minor_gridlw : float, optional
        Line widths of the hand drawn grid.
    minor_gridzorder, major_gridzorder : int, optional
        Z-order of the hand drawn grid (default 0, behind the data).
    FlatGridPlot : bool, optional
        If True, draw the grid by hand as lines behind the data (default False).
    **kwargs
        Additional keyword arguments passed to `ax.fill_between()`.

    Returns
    -------
    None
        Modifies the axis in-place.
    """

    # get old limits
    old_xlim = ax.get_xlim()
    old_ylim = ax.get_ylim()

    # limits for x axis
    if XLimits is not None:
        XAxis, YAxis1 = np.asarray(XAxis), np.asarray(YAxis1)
        Xstart = np.argmin(np.abs(XAxis - XLimits[0]))
        Xstop = np.argmin(np.abs(XAxis - XLimits[1]))

        XAxis = XAxis[Xstart : Xstop + 1]
        YAxis1 = YAxis1[Xstart : Xstop + 1]

        if YAxis2 is not None:
            YAxis2 = np.asarray(YAxis2)[Xstart : Xstop + 1]

    if YAxis2 is None:
        YAxis2 = np.zeros(len(YAxis1))

    # generate Fill Pattern
    ax.fill_between(XAxis, YAxis1, YAxis2, **kwargs)

    # set old limits
    if StickyLimits:
        ax.set_xlim(old_xlim)
        ax.set_ylim(old_ylim)

    if FlatGridPlot:
        draw_flat_grid(
            ax,
            major_gridcolor,
            minor_gridcolor,
            major_gridlw,
            minor_gridlw,
            major_gridzorder,
            minor_gridzorder,
        )


def RectanglePlot(ax, xCenter, xSpan, yCenter, ySpan, fullSpanY=False, StickyLimits=True, **kwargs):
    """
    Draws a rectangle patch centered at (xCenter, yCenter) with given width and height.

    Parameters
    ----------
    ax : matplotlib.axes.Axes
        The axis to draw on.
    xCenter : float
        X-coordinate of the rectangle center.
    xSpan : float
        Width of the rectangle.
    yCenter : float
        Y-coordinate of the rectangle center.
    ySpan : float
        Height of the rectangle.
    fullSpanY : bool, optional
        If True, rectangle spans full current y-axis limits ignoring yCenter and ySpan (default False).
    StickyLimits : bool, optional
        If True, keeps the original axis limits after plotting (default True).
    **kwargs
        Additional keyword arguments passed to `matplotlib.patches.Rectangle()`.

    Returns
    -------
    None
        Modifies the axis in-place.
    """

    # get old limits
    old_xlim = ax.get_xlim()
    old_ylim = ax.get_ylim()

    # calculate startpoints
    xstart = xCenter - xSpan / 2
    ystart = yCenter - ySpan / 2

    if fullSpanY:
        ystart = min(old_ylim)
        ySpan = old_ylim[1] - old_ylim[0]

    # generate Rectangle
    rect = patches.Rectangle((xstart, ystart), xSpan, ySpan, **kwargs)
    ax.add_patch(rect)

    # set old limits
    if StickyLimits:
        ax.set_xlim(old_xlim)
        ax.set_ylim(old_ylim)
