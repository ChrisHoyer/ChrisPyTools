import ast
import re
import matplotlib.ticker as tck
from cycler import cycler
import numpy as np

# Black and White Style
monochrome = (cycler('color', ['k']) * cycler('linestyle', ['-', '--', ':']) * cycler('marker', ['^', '.','v', '<', '>']))

def parse_style(text):
    """
    Turn a style string such as ``"color=red,lw=1,dashes=(2,2)"`` into a dict.
    Python literals are converted, everything else stays a string.
    """
    userargs = {}
    # split only at commas that start a new "key=", so tuples stay intact
    for part in re.split(r",(?=\s*\w+\s*=)", text.strip().rstrip(",")):
        if not part:
            continue
        key, value = (item.strip() for item in part.split("=", 1))
        try:
            parsed = ast.literal_eval(value)
        except (ValueError, SyntaxError):
            parsed = value
        # matplotlib wants gray levels as strings, e.g. color="0.5"
        gray = key.endswith("color") and isinstance(parsed, (int, float))
        userargs[key] = value if parsed is None or gray else parsed
    return userargs

def draw_flat_grid(ax, major_gridcolor, minor_gridcolor, major_gridlw, minor_gridlw,
                   major_gridzorder, minor_gridzorder):
    """
    Draw the grid by hand as real lines at zorder 0, so that the data stays on
    top of it in every export. Replaces the normal grid of the axis.
    """
    # redraw instead of stacking, if the axis already has a hand drawn grid
    for old in [c for c in ax.collections if c.get_gid() == "flatgrid"]:
        old.remove()

    xlim, ylim = ax.get_xlim(), ax.get_ylim()
    styles = [(False, major_gridcolor, "-", major_gridlw, major_gridzorder),
              (True, minor_gridcolor, ":", minor_gridlw, minor_gridzorder)]

    for minor, color, linestyle, linewidth, zorder in styles:
        if linewidth <= 0:
            continue
        for axis, limits, lines, transform in (
                (ax.xaxis, xlim, ax.vlines, ax.get_xaxis_transform()),
                (ax.yaxis, ylim, ax.hlines, ax.get_yaxis_transform())):
            ticks = axis.get_ticklocs(minor=minor)
            # keep the ticks where the lines are, even if the figure is resized
            (axis.set_minor_locator if minor else axis.set_major_locator)(tck.FixedLocator(ticks))
            inside = ticks[(ticks >= min(limits)) & (ticks <= max(limits))]
            lines(inside, 0, 1, transform=transform, colors=color, linestyles=linestyle,
                  linewidth=linewidth, zorder=zorder, gid="flatgrid")

    ax.set_xlim(xlim)
    ax.set_ylim(ylim)
    ax.grid(visible=False, which="both")

#############################################################################
###         Generate Generic Plot
#############################################################################
def BasePlot(func, ax, Plot_list, X_label, Y_label, Legend=True, LegendLoc=0,
             TwinX=None, TwinY=None, TwinReuseTicks="BOTH", Ylim=None, Xlim=None,
             XAutolim=True, fontsize=7, TicksEng=True, XTicksLabel=None,
             YTicksLabel=None, legendcol=1, fontsize_label=8, yaxis_pad=0, xaxis_pad=0, 
             BlackWhite=False, grid=True, minor_gridcolor="#e8e8e8", major_gridcolor="#d0d0d0",
             LegendFrame=True, funcReturn=False, major_gridlw=1.2, minor_gridlw=1.0,
             minor_gridzorder=0, major_gridzorder=0, FlatGridPlot=False):
    """
    Prepares a plot using a specified plotting function and applies common layout settings.
    
    Args:
        func (Callable): Plotting function that takes (ax, plot, Y_label, X_label) as input (e.g. LinearPlot)
        ax (matplotlib.axes.Axes): Axis to plot on.
        Plot_list (list): A list of plot elements, e.g. [X, Y, label, optional args].
        X_label (str or tuple): X-axis label, optionally (label, unit, scale).
        Y_label (str or tuple): Y-axis label, optionally (label, unit, scale).

        Legend (bool, optional): Show legend. Defaults to True.
        LegendLoc (int, optional): Location code for legend. Defaults to 0.
        legendcol (int, optional): Number of columns in legend. Defaults to 1.
        LegendFrame (bool, optional): Show a box around the legend. Defaults to True.
        BlackWhite (bool, optional): Enable monochrome color scheme. Defaults to False.
        fontsize (int, optional): Font size for ticks and legend. Defaults to 7.
        fontsize_label (int, optional): Font size for axis labels. Defaults to 8.
        xaxis_pad (int, optional): Padding between X label and axis. Defaults to 0.
        yaxis_pad (int, optional): Padding between Y label and axis. Defaults to 0.
    
        Xlim (tuple, optional): Set X-axis limits. Defaults to None.
        Ylim (tuple, optional): Set Y-axis limits. Defaults to None.
        XAutolim (bool, optional): Automatically calculate X-axis limits. Defaults to True.
    
        TicksEng (bool, optional): Enable engineering tick formatting. Defaults to True.
        XTicksLabel (int, optional): Show every nth X-axis tick. Defaults to None.
        YTicksLabel (int, optional): Show every nth Y-axis tick. Defaults to None.
    
        grid (bool, optional): Enable major/minor grid lines. Defaults to True.
        major_gridcolor (str, optional): Color of major grid lines. Defaults to "#d0d0d0".
        minor_gridcolor (str, optional): Color of minor grid lines. Defaults to "#e8e8e8".
        major_gridlw (float, optional): Line width of major grid. Defaults to 1.2.
        minor_gridlw (float, optional): Line width of minor grid. Defaults to 1.0.
        major_gridzorder (int, optional): Z-order of major grid. Defaults to 0.
        minor_gridzorder (int, optional): Z-order of minor grid. Defaults to 0.
        FlatGridPlot (bool, optional): Draw the grid by hand as lines behind the data,
            e.g. for PDF/A export. Defaults to False.
    
        TwinX (Axes, optional): Add a second X-axis. Defaults to None.
        TwinY (Axes, optional): Add a second Y-axis. Defaults to None.
        TwinReuseTicks (str, optional): Reuse tick locations ('NONE', 'AX1', 'BOTH'). Defaults to "BOTH".
    
        funcReturn (bool, optional): Return values from plot function. Defaults to False.
    
    Returns:
        matplotlib.axes.Axes or list: Axis object if `funcReturn` is False,
        otherwise a list of return values from `func`.
    """

    # BlackWhite Default Settings
    if BlackWhite:
        ax.set_prop_cycle(monochrome)
        
    # for multiple returns
    returnvals = []
        
    # check if Plot has entries
    if len(Plot_list) == 0:
        print("Nothing to Plot!")
        return
    
    for index in range(len(Plot_list)):
        
        plot = Plot_list[index]
        
        # Call Specific Plotting Function
        if funcReturn:
            ax, _, returnval = func(ax, plot, Y_label, X_label)
            returnvals.append(returnval)
            
        else:
            ax, _ = func(ax, plot, Y_label, X_label)
        
    # label
    ax.set_ylabel(Y_label[0], labelpad=yaxis_pad)
    ax.set_xlabel(X_label[0], labelpad=xaxis_pad)
    
    # ticks in engineering formatter
    if TicksEng:
        ax.yaxis.set_major_formatter(tck.EngFormatter(unit=Y_label[1]))
        ax.xaxis.set_major_formatter(tck.EngFormatter(unit=X_label[1]))
    
    # x limits: tight around everything drawn, including bars and short traces
    if XAutolim:
        ax.autoscale(enable=True, axis="x", tight=True)
        ax.set_xlim(ax.get_xlim()) # freeze, so later marker lines do not widen it

    # xlimit
    if Xlim:
        ax.set_xlim([Xlim[0],Xlim[1]])
        
    # ylimit    
    if Ylim:
        ax.set_ylim([Ylim[0],Ylim[1]])
        
    # set font sizes (all)
    for item in ([ax.title, ax.xaxis.label, ax.yaxis.label] +
             ax.get_xticklabels() + ax.get_yticklabels()):
        item.set_fontsize(fontsize)
    
    # set font size label
    for item in ([ax.xaxis.label, ax.yaxis.label]):
        item.set_fontsize(fontsize_label)

    # =================================== 
    # change XTick Label Position
    if XTicksLabel:
        
        # change visibility of each Nth tick
        for (index,label) in enumerate(ax.xaxis.get_ticklabels()):
            if index % XTicksLabel != 0:
                label.set_visible(False)

    # change YTick Label Position
    if YTicksLabel:
        
        # change visibility of each Nth tick
        for (index,label) in enumerate(ax.yaxis.get_ticklabels()):
            if index % YTicksLabel != 0:
                label.set_visible(False)                
                
    # ===================================    
    # Legend and grid for two axis
    if not(TwinX==None) and type(TwinX) == type(ax):

        # include axis labels in single legend
        all_lines = TwinX.get_lines() + ax.get_lines()
        all_labels = [l.get_label() for l in all_lines]
        
        if Legend:        
            # plot legend
            TwinX.legend(all_lines, all_labels, loc=LegendLoc) 
        
        # Align Axis
        AlignAxis(ax, TwinX, AxisType="Y", Method=TwinReuseTicks)
        
    elif not(TwinY==None) and type(TwinY) == type(ax):
 
        # include axis labels in single legend
        all_lines = TwinY.get_lines() + ax.get_lines()
        all_labels = [l.get_label() for l in all_lines]

        if Legend:        
            # plot legend
            TwinY.legend(all_lines, all_labels, frameon=LegendFrame, loc=LegendLoc) 
        
        # Align Axis
        AlignAxis(ax, TwinY, AxisType="X", Method=TwinReuseTicks)


    # ===================================    
    # grid and legend
    else:
        
        if Legend:
            # legend
            ax.legend(frameon=LegendFrame, loc=LegendLoc, fontsize=fontsize, ncol=legendcol)
            
        if grid:
            
            if minor_gridlw > 0.0:
                ax.minorticks_on()
                ax.grid(which='minor', color = minor_gridcolor, linestyle=':',
                        linewidth = minor_gridlw, zorder = minor_gridzorder)
                
            ax.grid(which='major', color=major_gridcolor, linestyle='-',
                    linewidth=major_gridlw, zorder = major_gridzorder) 

    # ===================================
    if FlatGridPlot:
        if minor_gridlw > 0.0:
            ax.minorticks_on()
        draw_flat_grid(ax, major_gridcolor, minor_gridcolor, major_gridlw, minor_gridlw,
                       major_gridzorder, minor_gridzorder)

    #return
    if funcReturn:
        return returnvals
    else:
        return ax

#############################################################################
###         Align two Y-axis
#############################################################################
def AlignAxis(ax1, ax2, AxisType="Y", Method="NONE"):
    """
    Aligns two Matplotlib axes (ax1 and ax2) along either the X or Y axis
    so that their ticks are harmonized.

    This function is useful for twin-axis plots where both sides should share
    tick positions or spacing for visual consistency.

    Args:
        ax1 (matplotlib.axes.Axes): First axis to align.
        ax2 (matplotlib.axes.Axes): Second axis to align.
        AxisType (str, optional): Axis to align — either "Y" or "X". Defaults to "Y".
        Method (str, optional): 
            Tick alignment strategy:
            
            - "NONE": Do not align (no-op).  
            - "AX1": Use ax1’s ticks as reference (not implemented).  
            - "BOTH": Recalculate ticks for both axes symmetrically.  

    Returns:
        None: This function modifies the axes in place.

    Note:
        Only the "BOTH" method is currently implemented. If "NONE" or
        unsupported combinations are selected, the function returns early.
    """

    # Generate new Ticks Function
    def Generate_newTicks(ax_dy, ax_ystart, max_ticks):
        
        # Check Intervall
        ax_intervall = np.ceil(ax_dy/(max_ticks - 1))
        
        # Generate new Intervall
        ax_dy_new = (max_ticks -1) * ax_intervall
        
        # generate new Ticks                
        ax_ticks_new = np.linspace(ax_ystart,
                                   ax_ystart+ax_dy_new,
                                   max_ticks)
        
        return ax_ticks_new

#############################################################################  
        
    # Find Round Digits
    def Generate_RoundPoint(ax_dy, max_ticks):
        
        # Check Decimal
        log = np.log10(abs(ax_dy/max_ticks))
        exponent = np.floor(log)-1
        
        # Generate Rounded Value
        ax_roundto = 10**exponent
        
        return ax_roundto
    
#############################################################################  
         
    if Method == "BOTH":
        
        # try to align both axis using 
        if AxisType == "Y":
            # get maximum number of ticks
            max_ticks = max(len(ax1.get_yticks()),len(ax2.get_yticks()))
                
            # get axis distance between ticks
            ax1_dy = ax1.get_ybound()[1] - ax1.get_ybound()[0]   
            ax2_dy = ax2.get_ybound()[1] - ax2.get_ybound()[0]
            
        elif  AxisType == "X":
            # get maximum number of ticks
            max_ticks = max(len(ax1.get_xticks()),len(ax2.get_xticks()))
                
            # get axis distance between ticks
            ax1_dy = ax1.get_xbound()[1] - ax1.get_xbound()[0]   
            ax2_dy = ax2.get_xbound()[1] - ax2.get_xbound()[0]
         
        # Roundto Number
        ax1_roundto = Generate_RoundPoint(ax1_dy, max_ticks)
        ax2_roundto = Generate_RoundPoint(ax2_dy, max_ticks)
    
        
        if AxisType == "Y":     
            # get axis bounds and scale
            YBound_ax1 = [np.floor(ax1.get_ybound()[0]/ax1_roundto),
                          np.ceil(ax1.get_ybound()[1]/ax1_roundto)]
            YBound_ax2 = [np.floor(ax2.get_ybound()[0]/ax2_roundto),
                          np.ceil(ax2.get_ybound()[1]/ax2_roundto)]
    
        elif  AxisType == "X":
            # get axis bounds and scale
            YBound_ax1 = [np.floor(ax1.get_xbound()[0]/ax1_roundto),
                          np.ceil(ax1.get_xbound()[1]/ax1_roundto)]
            YBound_ax2 = [np.floor(ax2.get_xbound()[0]/ax2_roundto),
                          np.ceil(ax2.get_xbound()[1]/ax2_roundto)]  
            
        # get axis scaling and scale
        ax1_dy = YBound_ax1[1] - YBound_ax1[0]   
        ax2_dy = YBound_ax2[1] - YBound_ax2[0]
        
        # define starting points
        ax1_start = YBound_ax1[0]
        ax2_start = YBound_ax2[0]
         
        # Generate new Ticks for axis
        ax1_ticks_new =  Generate_newTicks(ax1_dy, ax1_start, max_ticks)
        ax2_ticks_new =  Generate_newTicks(ax2_dy, ax2_start, max_ticks)
        
        # reverse rescaling
        ax1_ticks_new = ax1_ticks_new*ax1_roundto
        ax2_ticks_new = ax2_ticks_new*ax2_roundto

    else:
        #skip
        return
##############################
        
    if AxisType == "Y":    
        # set ticks
        ax1.set_yticks(ax1_ticks_new)
        ax2.set_yticks(ax2_ticks_new)
            
    elif AxisType == "X":
        # set ticks
        ax1.set_xticks(ax1_ticks_new)
        ax2.set_xticks(ax2_ticks_new)       
  
    # jump back    
    return