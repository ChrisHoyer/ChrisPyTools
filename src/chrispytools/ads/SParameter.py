import numpy as np

from chrispytools.utils.Conversion import _PORTS, _load_network, _s_to_h

from .ImportData import ImportData


def ImportS2P(File, ZParam=False, HParam=False, PhaseOffs=True):
    """
    Import a .s2p file. Needs scikit-rf: ``pip install chrispytools[rf]``.

    Parameters
    ----------
    File : str or path
        Touchstone file of a two port.
    ZParam : bool, optional
        Also return the Z parameters.
    HParam : bool, optional
        Also return the H parameters, normalized to the reference impedance (H11 = h11/Z0, H22 = h22*Z0).
    PhaseOffs : bool, optional
        Phase and angle start at 0 at the first frequency.

    Returns
    -------
    dict
        ``S11`` to ``S22`` (and ``Z..``, ``H..``) as complex arrays, each also with the endings ``_dB``,
        ``_Phase`` (unwrapped, degree) and ``_Angle`` (radian), and ``Z0`` and ``freq`` (Hz).
    """
    network = _load_network(File)
    params = {f"S{name}": network.s[:, row, col] for name, (row, col) in _PORTS.items()}

    if ZParam:
        z = network.z
        params.update({f"Z{name}": z[:, row, col] for name, (row, col) in _PORTS.items()})

    if HParam:
        values = _s_to_h(*(params[f"S{name}"] for name in _PORTS))
        params.update({f"H{name}": value for name, value in zip(_PORTS, values)})

    result = {}
    for name, value in params.items():
        result[name] = value
        result[name + "_dB"] = 20 * np.log10(np.abs(value))

        phase = np.unwrap(np.angle(value))
        phase_offset = phase[0] if PhaseOffs else 0
        angle_offset = np.angle(value[0]) if PhaseOffs else 0

        result[name + "_Phase"] = np.rad2deg(phase - phase_offset)
        result[name + "_Angle"] = np.angle(value) - angle_offset

    result["Z0"] = network.z0
    result["freq"] = network.frequency.f
    return result


def Calc_StabGain(S_Data):
    """
    Stability factor and gains of a two port.

    Parameters
    ----------
    S_Data : dict
        ``S11``, ``S12``, ``S21``, ``S22`` (complex arrays) and ``freq``, e.g. from :func:`ImportS2P`.

    Returns
    -------
    dict
        - ``K_Fact``      Rollett stability factor
        - ``K_Stability`` sign of K - 1
        - ``K_Point``     [frequency, gain in dB] where K crosses 1, the last frequency if it never does
        - ``Gain``        MAG where K >= 1, MSG elsewhere (``Gain_dB``)
        - ``Mason``       Mason's unilateral gain U (``Mason_dB``)
        - ``Gmax``        theoretical maximum gain of the device (``Gmax_dB``), NaN for U < 1
        - ``Freq``        frequencies
    """
    s11, s12, s21, s22 = (np.asarray(S_Data[name]) for name in ("S11", "S12", "S21", "S22"))
    freq = np.asarray(S_Data["freq"])

    det = s11 * s22 - s12 * s21
    k = (1 - np.abs(s11) ** 2 - np.abs(s22) ** 2 + np.abs(det) ** 2) / (2 * np.abs(s12 * s21))
    stability = np.sign(k - 1)

    # maximum available gain if unconditionally stable (K >= 1), otherwise maximum stable gain
    msg = np.abs(s21 / s12)
    gain = np.where(k >= 1, msg * (k - np.sqrt(np.abs(k**2 - 1))), msg)

    mason = np.abs(s21 / s12 - 1) ** 2 / (2 * k * msg - 2 * np.real(s21 / s12))
    # U < 1 has no real solution
    with np.errstate(invalid="ignore"):
        gmax = (2 * mason - 1) + 2 * np.sqrt(mason * (mason - 1))

    k_point = np.where(np.diff(np.sign(stability)))[0]
    if k_point.size == 0:
        k_point = len(k) - 1

    return {
        "K_Fact": k,
        "K_Stability": stability,
        "K_Point": [freq[k_point], 10 * np.log10(gain[k_point])],
        "Gain": gain,
        "Gain_dB": 10 * np.log10(gain),
        "Mason": mason,
        "Mason_dB": 10 * np.log10(mason),
        "Gmax": gmax,
        "Gmax_dB": 10 * np.log10(gmax),
        "Freq": freq,
    }


def Calculate_StabCircle(S_Data, freq, clip_radius=0.0, offset_circle=0):
    """
    Stability circles of a two port at one frequency.

    Parameters
    ----------
    S_Data : dict
        ``S11``, ``S12``, ``S21``, ``S22`` and ``freq``, e.g. from :func:`ImportS2P`.
    freq : float
        Frequency in Hz, the closest one of the data is used.
    clip_radius : float, optional
        Only keep points closer than this to the center of the Smith chart, 0 keeps all.
    offset_circle : float, optional
        Turns the start point of the circle, in degree.

    Returns
    -------
    dict
        ``freq``, ``Output_Circle`` (load plane) and ``Input_Circle`` (source plane) as complex points.
    """
    index = np.argmin(np.abs(np.asarray(S_Data["freq"]) - freq))
    s11, s12, s21, s22 = (S_Data[name][index] for name in ("S11", "S12", "S21", "S22"))
    det = s11 * s22 - s12 * s21

    offset = np.deg2rad(offset_circle)
    unit_circle = np.exp(1j * np.linspace(np.pi + offset, -np.pi + offset, 360))

    def circle(own, other):
        denominator = np.abs(own) ** 2 - np.abs(det) ** 2
        radius = np.abs(s12 * s21 / denominator)
        center = np.conj(own - det * np.conj(other)) / denominator
        points = radius * unit_circle + center
        return points[np.abs(points) < clip_radius] if clip_radius else points

    return {"freq": S_Data["freq"][index], "Output_Circle": circle(s22, s11), "Input_Circle": circle(s11, s22)}


def MixedModeSparam(Sim_file, elementvar='var("S")', complexdata=False, ZParam=False, Z0=50):
    """
    Mixed mode parameters of a four port, ports 1/2 and 3/4 are the two differential pairs.

    Parameters
    ----------
    Sim_file : str or path
        ADS ASCII file with a column ``freq`` and one column per element, named like ``var("S")(2,1)(2,1)``.
    elementvar : str, optional
        Name of the S parameters in the column names.
    complexdata : bool, optional
        The cells are ``magnitude / angle``, needed for complex S parameters.
    ZParam : bool, optional
        Also return Z parameters, calculated from the mixed mode matrix with `Z0` for every mode.
    Z0 : float, optional
        Characteristic impedance.

    Returns
    -------
    dict
        ``freq`` and the dicts ``Standart``, ``MixedMode``, ``MixedMode_dB``, ``MixedMode_Phase`` (degree),
        with `ZParam` also ``ZMatrix`` and ``ZMatrix_mag``. The keys are ``S11`` to ``S44``. In the mixed
        mode dicts the index 1 and 2 are the differential and 3 and 4 the common mode of the two pairs, so
        ``MixedMode["S21"]`` is Sdd21.
    """
    data = ImportData(Sim_file, Merge=True, MergeColumn="freq", complexdata=complexdata)[0]
    index = range(4)

    # one 4x4 matrix per frequency
    standard = np.empty((len(data["freq"]), 4, 4), dtype=complex)
    for row in index:
        for col in index:
            standard[:, row, col] = data[f"{elementvar}({row + 1},{col + 1})({row + 1},{col + 1})"]

    transform = np.array([[1, -1, 0, 0], [0, 0, 1, -1], [1, 1, 0, 0], [0, 0, 1, 1]]) / np.sqrt(2)
    mixed = transform @ standard @ np.linalg.inv(transform)

    def split(matrix, letter="S"):
        return {f"{letter}{row + 1}{col + 1}": matrix[:, row, col] for row in index for col in index}

    result = {
        "freq": data["freq"],
        "Standart": split(standard),
        "MixedMode": split(mixed),
        "MixedMode_dB": split(20 * np.log10(np.abs(mixed))),
        "MixedMode_Phase": split(np.angle(mixed, deg=True)),
    }

    if ZParam:
        identity = np.identity(4)
        z = Z0 * (identity + mixed) @ np.linalg.inv(identity - mixed)
        result["ZMatrix"] = split(z, "Z")
        result["ZMatrix_mag"] = split(np.abs(z), "Z")

    return result
