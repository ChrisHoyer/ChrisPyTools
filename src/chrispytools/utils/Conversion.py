"""RF conversion: parameters of the networks in Touchstone files. Needs scikit-rf."""

import numpy as np

_PORTS = {"11": (0, 0), "12": (0, 1), "21": (1, 0), "22": (1, 1)}


def _load_network(File):
    # scikit-rf is only needed here, so it is imported here
    try:
        import skrf
    except ImportError as error:
        raise ImportError("Reading .sNp files needs scikit-rf: pip install chrispytools[rf]") from error

    return skrf.Network(str(File))


def _s_to_h(s11, s12, s21, s22):
    """H11, H12, H21 and H22 of a two port, normalized to the reference impedance."""
    det = s11 * s22 - s12 * s21
    denominator = -det - s11 + s22 + 1

    return (
        (det + s11 + s22 + 1) / denominator,
        2 * s12 / denominator,
        -2 * s21 / denominator,
        (det - s11 - s22 + 1) / denominator,
    )


def _db(value):
    return 20 * np.log10(np.abs(value))


def Network2Sparam(File, S3P=False, S1P=False):
    """
    S parameters of a Touchstone file.

    Parameters
    ----------
    File : str or path
        Touchstone file.
    S3P : bool, optional
        Also return S33.
    S1P : bool, optional
        The file is a one port, only S11 is returned.

    Returns
    -------
    dict
        ``S11``, ``S12``, ``S21``, ``S22`` (complex), their magnitude in dB as ``S11_db``, ``S12_dB``,
        ``S21_dB``, ``S22_dB`` and ``freq`` (Hz).
    """
    network = _load_network(File)
    ports = {"11": (0, 0)} if S1P else dict(_PORTS)
    if S3P:
        ports["33"] = (2, 2)

    result = {f"S{name}": network.s[:, row, col] for name, (row, col) in ports.items()}
    for name in ports:
        # the key of S11 ends with a small b, kept for existing scripts
        result[f"S{name}{'_db' if name == '11' else '_dB'}"] = _db(result[f"S{name}"])

    result["freq"] = network.frequency.f
    return result


def Network2HParam(File):
    """
    H parameters of a two port Touchstone file, normalized to the reference impedance Z0.

    Parameters
    ----------
    File : str or path
        Touchstone file of a two port.

    Returns
    -------
    dict
        ``H11`` (h11/Z0), ``H12``, ``H21``, ``H22`` (h22*Z0), their magnitude in dB with the ending
        ``_db`` and ``freq`` (Hz).
    """
    network = _load_network(File)
    values = _s_to_h(*(network.s[:, row, col] for row, col in _PORTS.values()))

    result = {f"H{name}": value for name, value in zip(_PORTS, values)}
    result.update({f"H{name}_db": _db(value) for name, value in zip(_PORTS, values)})
    result["freq"] = network.frequency.f
    return result


def Network2GParam(File):
    """
    G parameters (inverse of the H matrix) of a two port Touchstone file, normalized to Z0.

    Parameters
    ----------
    File : str or path
        Touchstone file of a two port.

    Returns
    -------
    dict
        ``G11`` (g11*Z0), ``G12``, ``G21``, ``G22`` (g22/Z0), their magnitude in dB with the ending
        ``_db`` and ``freq`` (Hz).
    """
    h = Network2HParam(File)
    det = h["H11"] * h["H22"] - h["H12"] * h["H21"]
    values = (h["H22"] / det, -h["H12"] / det, -h["H21"] / det, h["H11"] / det)

    result = {f"G{name}": value for name, value in zip(_PORTS, values)}
    result.update({f"G{name}_db": _db(value) for name, value in zip(_PORTS, values)})
    result["freq"] = h["freq"]
    return result


def Network2Zparam(File, Z1P=False):
    """
    Z parameters of a Touchstone file in ohm.

    Parameters
    ----------
    File : str or path
        Touchstone file.
    Z1P : bool, optional
        The file is a one port, only Z11 is returned.

    Returns
    -------
    dict
        ``Z11``, ``Z12``, ``Z21``, ``Z22``, the reference impedance ``Z0`` and ``freq`` (Hz).
    """
    network = _load_network(File)
    ports = {"11": (0, 0)} if Z1P else _PORTS
    z = network.z

    result = {f"Z{name}": z[:, row, col] for name, (row, col) in ports.items()}
    result["Z0"] = network.z0
    result["freq"] = network.frequency.f
    return result
