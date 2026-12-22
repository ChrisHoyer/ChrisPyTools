"""
Run the examples and save their figures to docs/source/img/<module>/.

Run from the repo root: python docs/make_images.py
"""

import os
import runpy
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]

# example script -> (image folder, image names in the order the figures are shown)
IMAGES = {
    "plot/plot_xy_simple": ("plot", "LinearPlot SemiLogXPlot SemiLogYPlot ComplexPlot"),
    "plot/plot_stochastics_simple": ("plot", "HistogramPlot BoxPlot"),
    "plot/plot_datamaps": ("plot", "PseudoColorPlot"),
    "plot/plot_bars_fill": ("plot", "BarPlot BarHPlot FillPlot"),
    "signalprocessing/sigproc_filter": ("signalprocessing", "MovingAvg MovingEnvelope"),
    "signalprocessing/sigproc_digitalize": ("signalprocessing", "DigiRaw DigiResult"),
    "signalprocessing/sigproc_analysis": ("signalprocessing", "FittingFiltering"),
    "signalprocessing/sigproc_data": ("signalprocessing", "DataReduction DigitalClock"),
    "signalprocessing/sigproc_spectrum": (
        "signalprocessing",
        "Waterfall SpectrumMinimizer ComplexFormat",
    ),
    "controltheory/controltheory_basic": ("controltheory", "BodePlot StepResponse"),
    "controltheory/controltheory_analysis": ("controltheory", "NyquistPlot ClosedLoop"),
    "ads/ads_evaluation": ("ads", "HarmonicBalance StabGain"),
    "mutualsync/mutualsync_basic": ("mutualsync", "DelaySweep"),
    "mutualsync/mutualsync_timeseries": ("mutualsync", "Transient InitialPhaseTime InitialPhaseFreq"),
    "mutualsync/mutualsync_timeseries_chain4": ("mutualsync", "Chain4Phase Chain4Frequency"),
    "mutualsync/mutualsync_nyquist": ("mutualsync", "Nyquist"),
    "mutualsync/mutualsync_timeseries_ring3": ("mutualsync", "Ring3DelaySweep Ring3Phase"),
}


def run(script, folder, names):
    target = ROOT / "docs" / "source" / "img" / folder
    target.mkdir(parents=True, exist_ok=True)
    remaining = names.split()

    def save():
        for number in plt.get_fignums():
            path = target / (remaining.pop(0) + ".png")
            plt.figure(number).savefig(path, bbox_inches="tight")
            print(path.relative_to(ROOT).as_posix())
        plt.close("all")

    plt.show = save
    path = ROOT / "examples" / (script + ".py")
    os.chdir(path.parent)  # the examples use paths relative to their folder
    runpy.run_path(str(path))
    assert not remaining, f"{script}: no figure for {remaining}"


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT / "src"))
    for script, (folder, names) in IMAGES.items():
        run(script, folder, names)
