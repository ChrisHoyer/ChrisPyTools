Utilities
*********

The utilities module contains small helpers which the mutual synchronization module uses and which
are also useful in own scripts. Numbers can be formatted in engineering notation with SI prefixes,
so that 4.7e-9 is printed as 4.7n, and such strings can be converted back into floating point
numbers. This keeps console output, legend entries and annotations of plots short and readable,
especially for frequencies, time delays and component values which span many orders of magnitude. A
text progress bar shows how far long parameter sweeps or time domain simulations have advanced. It
only uses plain characters and therefore also works when the output is redirected. For RF work, powers
in dBm are converted to watt, and S, H, G and Z parameters are read from Touchstone files (needs
scikit-rf).

Function Description
=====================

.. automodule:: chrispytools.utils
