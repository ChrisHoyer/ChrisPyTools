"""RF formulas."""

import numpy as np


def dBm_to_W(x):
    """
    Convert a power in dBm to watt.

    Parameters
    ----------
    x : float or array_like
        Power in dBm.

    Returns
    -------
    float or numpy.ndarray
        Power in W.
    """
    return dBm_to_mw(x) * 1e-3


def dBm_to_mw(x):
    """
    Convert a power in dBm to milliwatt.

    Parameters
    ----------
    x : float or array_like
        Power in dBm.

    Returns
    -------
    float or numpy.ndarray
        Power in mW.
    """
    return 10 ** (np.asarray(x) / 10)
