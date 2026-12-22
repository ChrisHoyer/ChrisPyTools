import matplotlib.pyplot as plt
import numpy as np


def _linearization_points(x, pout, lin_point_shift, lin_point_tolerance, forcezero):
    """Input power at which the straight line of each harmonic is attached to its curve."""
    points = {}
    try:
        for order, y in pout.items():
            slope = np.diff(y) / np.diff(x)

            # with forcezero look for the ideal slope (= order) instead of the maximum of the curve
            if forcezero:
                slope = slope - (order - lin_point_tolerance)

            # first change of sign, lin_point_shift moves the point towards small input powers
            index = np.where(np.diff(np.sign(slope)))[0][0]
            points[order] = x[index // (lin_point_shift + 1)]
    except IndexError:
        # no change of sign in one of the harmonics: linearize all of them at 0 dBm
        points = dict.fromkeys(pout, 0)

    return points


def Calc_HarmonicBalance(
    Data,
    debugplot=False,
    debugvalue=False,
    lin_point_shift=1,
    forcezero=False,
    lin_point_tolerance=0.15,
    freq_range=(0, 40),
):
    """
    1 dB compression point, IP2, IP3 and saturated output power of a harmonic balance simulation.

    Parameters
    ----------
    Data : list of dict
        Result of :func:`ImportData`, one dict per frequency with the columns ``F0`` (GHz), ``Pin`` and
        ``Pout_1``, ``Pout_2``, ``Pout_3`` (dBm, harmonics of order 1 to 3). ``Pout_1`` is needed, the others
        are optional. Blocks without ``Pout_1`` are skipped.
    debugplot : bool, optional
        Plot the curves, the straight lines and the points for each frequency.
    debugvalue : bool, optional
        Also return ``Y_Index_1`` to ``Y_Index_3``, the sample at which each line is attached.
    lin_point_shift : int, optional
        Moves the linearization point towards small input powers, try other values if the lines do not fit.
    forcezero : bool, optional
        Linearize where the slope reaches the order of the harmonic minus `lin_point_tolerance`.
    lin_point_tolerance : float, optional
        Accepted difference of the slope, only used with `forcezero`.
    freq_range : tuple, optional
        Only frequencies ``F0`` between these two values (both excluded, in GHz) are used.

    Returns
    -------
    dict
        Lists with one entry per frequency: ``Freq`` (Hz), ``P1dB_in``, ``P1dB_out``, ``Psat_out``,
        ``IP2_in``, ``IP2_out``, ``IP3_in`` and ``IP3_out`` (dBm). The IP2 and IP3 entries are only there
        if the harmonic is in the data.

    Notes
    -----
    ``P1dB_out`` is read from the extrapolated straight line at ``P1dB_in``, so the output power of the
    amplifier at this point is 1 dB lower.
    """
    result = {}

    def add(key, value):
        result.setdefault(key, []).append(value)

    for dataset in Data:
        if "Pout_1" not in dataset or not freq_range[0] < dataset["F0"][0] < freq_range[1]:
            continue

        x = np.array(dataset["Pin"])
        pout = {order: np.array(dataset[f"Pout_{order}"]) for order in (1, 2, 3) if f"Pout_{order}" in dataset}
        points = _linearization_points(x, pout, lin_point_shift, lin_point_tolerance, forcezero)

        # straight line with slope = order through the sample behind the linearization point
        index = {order: np.where(x > points[order])[0][0] for order in pout}
        offset = {order: y[index[order]] - order * x[index[order]] for order, y in pout.items()}

        add("Freq", dataset["F0"][0] * 1e9)
        add("Psat_out", np.max(pout[1]))

        # 1 dB compression: where the curve is closest to 1 dB below the line
        line = x + offset[1]
        compression = np.argmin(np.abs(line - pout[1] - 1))
        add("P1dB_in", x[compression])
        add("P1dB_out", line[compression])

        # intercept points: where the line of the fundamental crosses the line of the harmonic
        for order in (2, 3):
            if order in pout:
                intercept = (offset[1] - offset[order]) / (order - 1)
                add(f"IP{order}_in", intercept)
                add(f"IP{order}_out", order * intercept + offset[order])

        if debugvalue:
            for order in pout:
                add(f"Y_Index_{order}", index[order])

        if debugplot:
            _, ax = plt.subplots(figsize=(5, 6))
            ax.set_title(f"Frequency: {dataset['F0'][0]}")
            for order, y in pout.items():
                (curve,) = ax.plot(x, y)
                ax.plot(x, order * x + offset[order], linestyle="--", color=curve.get_color())
                ax.plot(x[index[order]], y[index[order]], marker="o", color=curve.get_color())
            for name in ("IP2", "IP3"):
                if f"{name}_in" in result:
                    ax.plot(result[f"{name}_in"][-1], result[f"{name}_out"][-1], marker="x", color="r")
            ax.plot(result["P1dB_in"][-1], result["P1dB_out"][-1], marker="x", color="r")
            ax.plot(x[np.argmax(pout[1])], result["Psat_out"][-1], marker="x", color="r")
            ax.grid(True)

    return result


def Calc_HarmonicBalance_Single(Data, Freq, lin_point_shift=0, lin_point_tolerance=0.25, forcezero=False, freq_range=(0, 40)):
    """
    Harmonic balance values of one frequency together with the curves and their extrapolation.

    Parameters
    ----------
    Data : list of dict
        Result of :func:`ImportData`, see :func:`Calc_HarmonicBalance`.
    Freq : float
        Frequency ``F0`` of the dataset, as it is in the data.
    lin_point_shift, lin_point_tolerance, forcezero, freq_range : optional
        See :func:`Calc_HarmonicBalance`.

    Returns
    -------
    dict
        ``Freq``, ``Pin``, ``Pout_n`` and ``Extrapolation_Pout_n`` for each harmonic of the data, and
        ``P1dB_in``, ``P1dB_out``, ``IP2_in``, ``IP2_out``, ``IP3_in``, ``IP3_out`` and ``Psat_out`` as lists
        with one entry.

    Raises
    ------
    ValueError
        If there is no dataset with this frequency and ``Pout_1``, or it is outside `freq_range`.
    """
    dataset = next((d for d in Data if "Pout_1" in d and d["F0"][0] == Freq), None)
    if dataset is None or not freq_range[0] < Freq < freq_range[1]:
        raise ValueError(f"No dataset with Pout_1 at F0 = {Freq} inside freq_range {freq_range}")

    values = Calc_HarmonicBalance(
        [dataset],
        debugvalue=True,
        lin_point_shift=lin_point_shift,
        lin_point_tolerance=lin_point_tolerance,
        forcezero=forcezero,
        freq_range=freq_range,
    )

    x = np.array(dataset["Pin"])
    result = {"Freq": Freq, "Pin": dataset["Pin"]}

    for order in (1, 2, 3):
        name = f"Pout_{order}"
        if name in dataset:
            index = values.pop(f"Y_Index_{order}")[0]
            result[name] = dataset[name]
            result[f"Extrapolation_{name}"] = order * x + dataset[name][index] - order * x[index]

    values.pop("Freq")
    result.update(values)
    return result
