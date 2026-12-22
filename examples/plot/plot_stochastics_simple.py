import sys

import matplotlib.pyplot as plt
import numpy as np

# If using it with pypi, the following line can be removed
sys.path.insert(1, "../../src")
import chrispytools.plot as cpy

# Two normal distributions with different mean and width
data1 = np.random.normal(loc=0, scale=1, size=1000)
data2 = np.random.normal(loc=0.5, scale=2, size=1000) + 2


# Example 1: Histogram
Y_label = [r"Hits", ""]
X_label = [r"Value", ""]

Data_Histo = [[data1, data1, "Data"]]

fig = plt.figure(figsize=(3.5, 2.2), dpi=300)
ax = plt.subplot(111)

cpy.HistogramPlot(ax, Data_Histo, X_label, Y_label, Legend=False)

plt.show()


# Example 2: Box plot
# Dataset: [ positions on the X axis, one dataset per position, label ]
Data_Box = [[[1, 2], [data1, data2], "Data"]]

# Labels (customize as needed)
X_label = ["Category", ""]
Y_label = ["Value", ""]

fig = plt.figure(figsize=(3.5, 2.2), dpi=300)
ax = plt.subplot(111)

# Median, quartiles and outliers of each dataset
cpy.BoxPlot(ax, Data_Box, X_label, Y_label)

plt.show()
