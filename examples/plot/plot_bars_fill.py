import sys

import matplotlib.pyplot as plt
import numpy as np

# If using from local source during development
sys.path.insert(1, "../../src")
import chrispytools.plot as cplt

# Planned and finished parts per month
month = np.arange(1, 7)
plan = np.array([12, 15, 14, 18, 21, 20])
done = np.array([10, 16, 13, 19, 18, 22])


# Example 1: BarPlot, two series next to each other
fig = plt.figure(figsize=(3.5, 2.2), dpi=300)
ax = plt.subplot(111)

# shift both series by half a bar width, so they do not overlap
cplt.BarPlot(
    ax,
    [
        [month - 0.2, plan, "Plan", "width=0.4"],
        [month + 0.2, done, "Done", "width=0.4"],
    ],
    ["Month", ""],
    ["Parts", ""],
)

plt.show()


# Example 2: BarHPlot, horizontal bars
fig = plt.figure(figsize=(3.5, 2.2), dpi=300)
ax = plt.subplot(111)

cplt.BarHPlot(ax, [[month, done, "Done"]], ["Parts", ""], ["Month", ""])

plt.show()


# Example 3: FillPlot between two curves, with limited X range
x = np.linspace(0, 10, 500)
upper = 1.2 + np.sin(x)
lower = 0.4 * np.cos(x)

fig = plt.figure(figsize=(3.5, 2.2), dpi=300)
ax = plt.subplot(111)

# draw the curves first, then fill the area between them from x=2 to x=7
cplt.LinearPlot(ax, [[x, upper, "Upper"], [x, lower, "Lower"]], ["x", ""], ["y", ""])
cplt.FillPlot(ax, x, upper, lower, XLimits=[2, 7], alpha=0.3, color="C2")

plt.show()
