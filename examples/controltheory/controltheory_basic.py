import sys
import numpy as np
import matplotlib.pyplot as plt
import sympy

# If using from local source during development
sys.path.insert(1, '../../src')
import chrispytools.controltheory as cth


s = sympy.Symbol("s")

# Phase locked loop like system: integrator with an additional pole
feedforward = 2e4 / (s * (1 + s / 3e4))
feedback = sympy.Integer(1)

# Bode plot with loop bandwidth and phase margin
with plt.rc_context({"figure.dpi": 300}):
    result = cth.BodePlot_FBCTRL(feedforward, feedback, np.logspace(2, 5, 300), Add_LoopBW=True)
result["fig"].tight_layout()
print(f"Loop bandwidth: {result['LoopBW']:.0f} Hz, phase margin: {result['PhaseMargin']:.1f} deg")

# Step response of the closed loop
closed_loop = sympy.together(feedforward / (1 + feedforward * feedback))
fig = plt.figure(figsize=(4.5, 3), dpi=300)
cth.StepResponse(closed_loop, np.linspace(0, 5e-4, 100), delay=5e-5, ax=plt.subplot(111),
                 Ylabel_Amplitude=["Amplitude", ""])
plt.tight_layout()
plt.show()
