"""Run from the repo root: python -m unittest discover tests"""

import sys
import unittest
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import chrispytools.plot as cplt

LABEL = ["a", ""]
LINE = [[1, 2, 3], [1, 2, 3], "d"]


class PlotTest(unittest.TestCase):
    def setUp(self):
        self.ax = plt.subplots()[1]

    def tearDown(self):
        plt.close("all")

    def test_every_plot_draws(self):
        for func in (
            cplt.LinearPlot,
            cplt.SemiLogXPlot,
            cplt.SemiLogYPlot,
            cplt.BarPlot,
            cplt.BarHPlot,
            cplt.HistogramPlot,
        ):
            func(plt.subplots()[1], [LINE], LABEL, LABEL)
        x, y = np.meshgrid(range(4), range(3))
        cplt.PseudoColorPlot(self.ax, [[x, y, x + y, "m"]], LABEL, LABEL, Legend=False)
        self.ax.figure.canvas.draw()

    def test_style_strings(self):
        for style in (
            "zorder=-1",
            "color=0.5",
            "lw=1,",
            "dashes=(2,2)",
            "color=red, linestyle=--",
            "marker=.",
            "rasterized=False",
        ):
            cplt.LinearPlot(self.ax, [LINE + [style]], LABEL, LABEL)
        self.ax.figure.canvas.draw()
        self.assertFalse(self.ax.lines[-1].get_rasterized())

    def test_unknown_option_is_rejected(self):
        with self.assertRaises(TypeError):
            cplt.LinearPlot(self.ax, [LINE], LABEL, LABEL, linewidth=5)

    def test_horizontal_bars_and_scaling(self):
        cplt.BarHPlot(self.ax, [[[1, 2], [10, 20], "d"]], ["x", "", 1000], LABEL)
        self.assertEqual(self.ax.patches[1].get_width(), 20000)
        ax = plt.subplots()[1]
        cplt.BarPlot(ax, [[[1, 2], [1, 2], "d"]], LABEL, ["y", "", 1000])
        self.assertEqual(ax.patches[1].get_height(), 2000)

    def test_x_limits_keep_all_data(self):
        cplt.LinearPlot(self.ax, [[[0, 10], [0, 1], "a"], [[4, 5], [0, 1], "b"]], LABEL, LABEL)
        self.assertEqual(tuple(self.ax.get_xlim()), (0, 10))
        ax = plt.subplots()[1]
        cplt.BarPlot(ax, [[[1, 2, 3], [1, 2, 3], "d"]], LABEL, LABEL)
        self.assertLess(ax.get_xlim()[0], 0.61)
        self.assertGreater(ax.get_xlim()[1], 3.39)

    def test_later_marker_does_not_widen_x(self):
        cplt.LinearPlot(self.ax, [[[0, 5, 10], [0, 1, 0], "d"]], LABEL, LABEL)
        cplt.VLinePlot(self.ax, 15, "x")
        self.assertEqual(tuple(self.ax.get_xlim()), (0, 10))

    def test_histogram_bins(self):
        data = np.random.default_rng(0).normal(size=1000)
        cplt.HistogramPlot(self.ax, [[data, data, "d"]], LABEL, LABEL)
        self.assertEqual(len(self.ax.patches), len(np.histogram_bin_edges(data, "fd")) - 1)
        ax = plt.subplots()[1]
        cplt.HistogramPlot(ax, [[data, data, "d", "bins=10"]], LABEL, LABEL)
        self.assertEqual(len(ax.patches), 10)
        cplt.HistogramPlot(ax, [[np.ones(5), np.ones(5), "d"]], LABEL, LABEL)

    def test_box_plot(self):
        boxes = cplt.BoxPlot(self.ax, [[[1], [[1, 2, 3]], "A"]], LABEL, LABEL)
        self.assertGreater(np.ptp(boxes[0]["boxes"][0].get_xdata()), 0)
        cplt.BoxPlot(self.ax, [[[2], [[1, 2, 3]], "B", "color=red"]], LABEL, LABEL)
        self.assertEqual([t.get_text() for t in self.ax.get_legend().get_texts()], ["A", "B"])
        ax = plt.subplots()[1]
        cplt.BoxPlot(ax, [[[1], [[1, 2, 3]], "A"]], LABEL, LABEL, Legend=False)
        self.assertIsNone(ax.get_legend())

    def test_flat_grid(self):
        cplt.LinearPlot(self.ax, [[[0, 5, 10], [0, 1, 0], "old"]], LABEL, LABEL)
        for _ in range(2):  # a second call must not stack a second grid
            cplt.LinearPlot(
                self.ax,
                [[[0, 10], [1, 0], "new"]],
                LABEL,
                LABEL,
                FlatGridPlot=True,
                XTicksLabel=2,
            )
        self.ax.figure.tight_layout()
        self.ax.figure.canvas.draw()
        grid = [c for c in self.ax.collections if c.get_gid() == "flatgrid"]
        self.assertEqual(len(grid), 4)  # x and y, major and minor
        self.assertLess(
            max(c.get_zorder() for c in grid),
            min(l.get_zorder() for l in self.ax.lines),
        )
        self.assertEqual(len(self.ax.lines), 3)  # nothing erased, grid not in get_lines
        self.assertEqual(tuple(self.ax.get_xlim()), (0, 10))
        ticks = [s[0][0] for s in grid[0].get_segments()]
        self.assertTrue(set(ticks) <= set(self.ax.get_xticks()))

    def test_flat_grid_under_fill(self):
        x = np.arange(11.0)
        cplt.LinearPlot(self.ax, [[x, x, "d"]], LABEL, LABEL)
        cplt.FillPlot(self.ax, x, x, FlatGridPlot=True)
        self.assertEqual(len(self.ax.lines), 1)
        fill = [c for c in self.ax.collections if c.get_gid() != "flatgrid"]
        self.assertEqual(len(fill), 1)
        self.assertLess(
            max(c.get_zorder() for c in self.ax.collections if c not in fill),
            fill[0].get_zorder(),
        )

    def test_every_nth_y_label(self):
        cplt.LinearPlot(self.ax, [LINE], LABEL, LABEL, YTicksLabel=2)

    def test_fill_includes_last_point(self):
        x = np.arange(11.0)
        cplt.FillPlot(self.ax, x, x, XLimits=[0, 10])
        self.assertEqual(self.ax.collections[0].get_paths()[0].vertices[:, 0].max(), 10)

    def test_scaled_single_marker(self):
        for function in (cplt.LinearPlot, cplt.SemiLogXPlot, cplt.SemiLogYPlot):
            ax = plt.subplots()[1]
            function(ax, [[1.0, 2.0, "m", "marker=x"]], ["x", "", 1000], ["y", "", 10])
            np.testing.assert_allclose(ax.lines[0].get_xydata(), [[1000, 20]])

    def test_lists_are_accepted(self):
        cplt.FillPlot(self.ax, [0, 1, 2], [0, 1, 2], [0, 0, 0], XLimits=[0, 1])
        ax = plt.subplots()[1]
        grid = [[[[0, 1], [0, 1]], [[0, 0], [1, 1]], [[1, 2], [3, 4]], "m"]]
        cplt.PseudoColorPlot(ax, grid, ["x", "", 2], ["y", "", 3], Legend=False)
        self.assertEqual((ax.get_xlim()[1], ax.get_ylim()[1]), (3, 4.5))

    def test_rectangle(self):
        cplt.RectanglePlot(self.ax, 2, 2, 3, 4)
        self.assertEqual(self.ax.patches[0].get_bbox().bounds, (1, 1, 2, 4))

    def test_twin_axis_shares_ticks(self):
        other = self.ax.twinx()
        other.plot([0, 1], [0, 70], label="b")
        cplt.LinearPlot(self.ax, [[[0, 1], [0, 3], "a"]], LABEL, LABEL, TwinX=other)
        self.assertEqual(len(self.ax.get_yticks()), len(other.get_yticks()))
        self.assertEqual(len(other.get_legend().get_texts()), 2)


if __name__ == "__main__":
    unittest.main()
