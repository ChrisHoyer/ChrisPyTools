import sys
import tempfile
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

# If using from local source during development
sys.path.insert(1, "../../src")
import chrispytools.plot as cplt
from chrispytools import ads

# there is no simulator here, so this script first writes two files like ADS and a VNA would do
folder = tempfile.TemporaryDirectory()


# harmonic balance export: one block per harmonic, tab separated
pin = np.arange(-30, 10.1, 1)
compression = 10 * np.log10(1 + 10 ** (pin / 10))
harmonics = {1: pin + 15 - compression, 3: 3 * pin + 5 - 3 * compression}

hb_file = Path(folder.name) / "harmonic_balance.txt"
hb_file.write_text(
    "\n".join(
        f"F0\tPin\tdBm(HB.Vout[::,{order}])\n" + "".join(f"10\t{x}\t{y}\n" for x, y in zip(pin, pout)) for order, pout in harmonics.items()
    )
)


# two port of a simple transistor model (hybrid pi with gate resistance) as .s2p file
s2p_file = Path(folder.name) / "transistor.s2p"
lines = ["# GHz S RI R 50"]

for f in np.linspace(1, 60, 119):
    jw = 2j * np.pi * f * 1e9
    # gm = 60 mS, rds = 200 ohm, Cgs = 120 fF, Cgd = 20 fF, Cds = 40 fF, Rg = 8 ohm
    y = np.array([[jw * 140e-15, -jw * 20e-15], [0.06 - jw * 20e-15, 1 / 200 + jw * 60e-15]])
    z = np.linalg.inv(y) + np.diag([8, 0])
    s = (z - 50 * np.eye(2)) @ np.linalg.inv(z + 50 * np.eye(2))

    # order of a Touchstone two port: S11 S21 S12 S22
    lines.append(f"{f} " + " ".join(f"{v.real} {v.imag}" for v in (s[0, 0], s[1, 0], s[0, 1], s[1, 1])))

s2p_file.write_text("\n".join(lines) + "\n")


# Example 1: compression and intercept point of a harmonic balance simulation
names = {"Vout[::,1]": "Pout_1", "Vout[::,3]": "Pout_3"}
data = ads.ImportData(hb_file, Rename=True, Rename_Table=names, Merge=True, MergeColumn="F0")
hb = ads.Calc_HarmonicBalance_Single(data, 10, lin_point_shift=3, forcezero=True)

print(f"input P1dB {hb['P1dB_in'][0]:.1f} dBm, input IP3 {hb['IP3_in'][0]:.1f} dBm")

curves = [
    [hb["Pin"], hb["Pout_1"], "Fundamental", "color=C0"],
    [hb["Pin"], hb["Extrapolation_Pout_1"], "", "color=C0, linestyle=--, linewidth=0.75"],
    [hb["Pin"], hb["Pout_3"], "3rd Harmonic", "color=C1"],
    [hb["Pin"], hb["Extrapolation_Pout_3"], "", "color=C1, linestyle=--, linewidth=0.75"],
    [hb["P1dB_in"], np.array(hb["P1dB_out"]) - 1, "P1dB", "color=C2, marker=o, linewidth=0"],
    [hb["IP3_in"], hb["IP3_out"], "IP3", "color=C3, marker=x, linewidth=0"],
]

fig = plt.figure(figsize=(3.5, 2.4), dpi=300)
ax = plt.subplot(111)

cplt.LinearPlot(ax, curves, ["Input Power [dBm]", ""], ["Output Power [dBm]", ""], Xlim=(-30, 15), Ylim=(-60, 45), fontsize=6)

plt.show()


# Example 2: maximum gain and stability of the two port
s_data = ads.ImportS2P(s2p_file)
gain = ads.Calc_StabGain(s_data)

fig = plt.figure(figsize=(3.5, 2.4), dpi=300)
ax = plt.subplot(111)

curves = [
    [gain["Freq"], gain["Gain_dB"], "MSG / MAG", ""],
    [gain["Freq"], s_data["S21_dB"], "|S21|", ""],
    [gain["Freq"], gain["Mason_dB"], "Mason's U", "linestyle=--"],
]
cplt.SemiLogXPlot(ax, curves, ["Frequency", "Hz"], ["Gain [dB]", ""], Ylim=(0, 40), fontsize=6)

plt.show()

folder.cleanup()
