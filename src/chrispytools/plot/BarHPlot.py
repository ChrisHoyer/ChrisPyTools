from chrispytools.plot.base import BasePlot, parse_style
import numpy as np

def BarHPlot(ax, Plot_list, X_label, Y_label, **kwargs):
    """
    Plots a horizontal bar chart using a standardized plotting interface.

    This function renders horizontal bars with support for axis scaling, user-defined
    matplotlib style arguments, and optional legend handling via
    :func:`chrispytools.plot.base.BasePlot`.

    Parameters
    ----------
    ax : matplotlib.axes.Axes
        The matplotlib axis object to render the plot on.

    Plot_list : list
        A list of plot definitions. Each plot should be a list or tuple with the form:
        ``[YData, XData, Label, style_string (optional)]``

        - **YData** (array-like): Bar positions on the Y-axis.
        - **XData** (array-like): Lengths of the bars (X-direction).
        - **Label** (str): Legend label for the bars.
        - **style_string** (str, optional): A comma-separated string of matplotlib style parameters,
          e.g., ``"color=blue,height=0.3,align=center"``.

    X_label : list
        A 2- or 3-element list defining the X-axis label and unit:
        ``[Label (str), Unit (str), Scale (float, optional)]``

    Y_label : list
        A 2- or 3-element list defining the Y-axis label and unit:
        ``[Label (str), Unit (str), Scale (float, optional)]``

    **kwargs : dict
        Additional keyword arguments passed to :func:`chrispytools.plot.base.BasePlot`.

    Returns
    -------
    matplotlib.axes.Axes
        The updated axis object with the horizontal bar chart rendered.
    """


    def Process_Plot(ax, plot, Y_label, X_label):
           
                
        # bar positions (Y-axis) and bar lengths (X-axis)
        y_plot = plot[0]
        width_plot = plot[1]
                
        userargs = parse_style(plot[3]) if len(plot) >= 4 else {}

        # rescaling required?
        if len(Y_label) == 3:
            y_plot = np.asarray(y_plot) * Y_label[2]
            userargs.setdefault("height", 0.8 * Y_label[2])
        if len(X_label) == 3:
            width_plot = np.asarray(width_plot) * X_label[2]

        ax.barh(y_plot, width_plot, label=plot[2], **userargs)

        return ax, width_plot

    # call function and return
    return BasePlot(Process_Plot, ax, Plot_list, X_label, Y_label, **kwargs)
