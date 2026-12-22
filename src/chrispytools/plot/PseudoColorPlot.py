import numpy as np

from chrispytools.plot.base import BasePlot, parse_style


def PseudoColorPlot(ax, Plot_list, X_label, Y_label, **kwargs):
    """
    Prepares a pseudo color (pcolor) X-Y plot using a standardized plot wrapper.

    This function handles optional label scaling, user-defined line styles, and passes
    additional configuration to the :func:`chrispytools.plot.base.BasePlot` backend.

    Parameters
    ----------
    ax : matplotlib.axes.Axes
        The matplotlib axis object to render the plot on.

    Plot_list : list
        A list of plot entries, where each entry has the format:
        [XData, YData, ZData, Label, style_string (optional)]

        - XData (array-like): Data for the X-axis.
        - YData (array-like): Data for the Y-axis.
        - ZData (array-like): Color values.
        - Label (str): Legend label for the plotted trace.
        - style_string (str, optional): A comma-separated string of matplotlib style arguments,
          e.g., ``"linestyle=--, color=red"``.

    X_label : list
        A 2- or 3-element list representing the X-axis label configuration:
        [Label (str), Unit (str), Scale (float, optional)]

    Y_label : list
        A 2- or 3-element list representing the Y-axis label configuration:
        [Label (str), Unit (str), Scale (float, optional)]

    **kwargs : dict
        Additional keyword arguments forwarded to :func:`chrispytools.plot.base.BasePlot`.

    Returns
    -------
    list
        One ``QuadMesh`` per entry of `Plot_list`, e.g. for a colorbar.
    """

    def Process_Plot(ax, plot, Y_label, X_label):

        # check dimension
        x_plot = plot[0]
        y_plot = plot[1]
        z_plot = plot[2]

        userargs = parse_style(plot[4]) if len(plot) >= 5 else {}

        # rescaling of the y-axis required?
        if len(Y_label) == 3:
            y_plot = np.asarray(y_plot) * Y_label[2]

        # rescaling of the x-axis required?
        if len(X_label) == 3:
            x_plot = np.asarray(x_plot) * X_label[2]

        returnval = ax.pcolor(x_plot, y_plot, z_plot, label=plot[3], **userargs)

        return ax, x_plot, returnval

    # get collection from Plot
    return BasePlot(Process_Plot, ax, Plot_list, X_label, Y_label, funcReturn=True, **kwargs)
