import sys
import time

# If using from local source during development
sys.path.insert(1, "../../src")
from chrispytools.utils import EngNot, RevEngNot, printProgressBar

# Numbers in engineering notation and back
for value in (1500, 2.2e-12, 4.7e6):
    text = EngNot(value)  # e.g. 1500 -> "1.5k"
    print(value, "->", text, "->", RevEngNot(text))


# Progress of a loop
for i in range(21):
    printProgressBar(i, 20, fill="#", length=30)  # current step, total steps
    time.sleep(0.02)  # stands for the real work
