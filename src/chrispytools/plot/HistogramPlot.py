from chrispytools.plot.base import BasePlot, parse_style
import numpy as np

def HistogramPlot(ax, Plot_list, X_label, Y_label, FreedmanDiacoins=True, **kwargs):
    """
    Plots histograms using a standardized plot wrapper.

    This function supports label scaling, user-defined styles, and optionally
    applies the Freedman–Diaconis rule to determine optimal bin widths for the histogram.
    It integrates with :func:`chrispytools.plot.base.BasePlot` for consistent formatting
    and configuration.
        
    Parameters
    ----------
    ax : matplotlib.axes.Axes
        The matplotlib axis object on which to draw the histogram.

    Plot_list : list
        A list of plot entries. Each entry must be a list or tuple of the form:
        ``[XData, YData, Label, style_string (optional)]``

        - **XData** (array-like): Data values to be binned on the X-axis.
        - **YData** (array-like): Typically ignored in histogram plots, but kept for consistency.
        - **Label** (str): Legend label for the histogram trace.
        - **style_string** (str, optional): A comma-separated string of matplotlib style arguments,
          e.g., ``"color=blue,bins=30,alpha=0.6"``.

    X_label : list
        A list of 2 or 3 elements representing the X-axis labeling scheme:
        ``[Label (str), Unit (str), Scale (float, optional)]``

    Y_label : list
        A list of 2 or 3 elements representing the Y-axis labeling scheme:
        ``[Label (str), Unit (str), Scale (float, optional)]``

    FreedmanDiacoins : bool, default=True
        If True, the bin count is automatically computed using the Freedman–Diaconis rule:
        ``bin_width = 2 * IQR * n^(-1/3)``

    **kwargs : dict
        Additional keyword arguments passed to :func:`chrispytools.plot.base.BasePlot`.

    Returns
    -------
    matplotlib.axes.Axes
        The updated axis object containing the histogram.
    """

    def Process_Plot(ax, plot, Y_label, X_label):   
                
        # check dimension of X-Axis if whole trace
        x_plot = plot[0]
        
        userargs = parse_style(plot[3]) if len(plot) >= 4 else {}

        # rescaling of the x-axis required?
        if len(X_label) == 3:
            x_plot = np.asarray(x_plot) * X_label[2]

        # Freedman-Diaconis bin width, unless the style string sets bins
        if FreedmanDiacoins:
            userargs.setdefault("bins", "fd")

        ax.hist(x_plot, label=plot[2], **userargs)
        
        return ax, x_plot

    # call function and return
    return BasePlot(Process_Plot, ax, Plot_list, X_label, Y_label, **kwargs)
