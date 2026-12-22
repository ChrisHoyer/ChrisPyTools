import numpy as np


def CMPLX2Format(complex_data, voltage=False):
    """
    Convert complex data (a+jb) into magnitude, phase and dB.

    Parameters
    ----------
    complex_data : array_like
        Complex input values.
    voltage : bool, optional
        If True the dB values are ``20*log10``, otherwise ``10*log10``.

    Returns
    -------
    dict
        ``"complex"``, ``"dB"``, ``"mag"`` and the unwrapped phase in degree
        ``"PhaseDeg"``.
    """
    complex_data = np.asarray(complex_data)
    magnitude = np.abs(complex_data)
    return {
        "complex": complex_data,
        "dB": (20 if voltage else 10) * np.log10(magnitude),
        "mag": magnitude,
        "PhaseDeg": np.rad2deg(np.unwrap(np.angle(complex_data))),
    }


def FrequencyFiltering(Data, pass_start, pass_end, filtertype="Bandstop"):
    """
    Ideal band pass or band stop filter in the frequency domain.

    Parameters
    ----------
    Data : array_like
        Real valued signal with constant sample rate.
    pass_start, pass_end : int
        First and last (not included) FFT bin of the band. Bin ``k`` is the
        frequency ``k * sample_rate / len(Data)``. ``pass_end=-1`` selects
        everything up to the highest frequency.
    filtertype : {'Bandstop', 'Bandpass'}, optional
        Remove the band or keep only the band.

    Returns
    -------
    ndarray
        Filtered signal with the same length as `Data`.
    """
    if filtertype not in ("Bandstop", "Bandpass"):
        raise ValueError("filtertype must be 'Bandstop' or 'Bandpass'")
    Data = np.asarray(Data)
    spectrum = np.fft.rfft(Data)
    band = np.zeros(len(spectrum), dtype=bool)
    band[pass_start : None if pass_end == -1 else pass_end] = True
    spectrum[band if filtertype == "Bandstop" else ~band] = 0
    return np.fft.irfft(spectrum, n=len(Data))


def Spectrum_Minimizer(
    Freq_Matrix,
    Mag_Matrix,
    nanvalue=-100,
    minmax=True,
    Freqsize=30,
    Freq_min=0,
    Freq_max=1,
    diff_max_lock=40,
):
    """
    Combine many spectra into maximum, mean and minimum spectrum.

    Every value is sorted into the nearest of `Freqsize` frequency points.
    Values of one sweep which fall into the same point are averaged.

    Parameters
    ----------
    Freq_Matrix, Mag_Matrix : array_like
        Frequency in Hz and magnitude in dBm, one row per sweep.
    nanvalue : float, optional
        Magnitude which marks missing values. NaN is always ignored.
    minmax : bool, optional
        If True, `Freq_min` and `Freq_max` set the frequency axis. If False,
        the range of `Freq_Matrix` is used.
    Freqsize : int, optional
        Number of frequency points.
    Freq_min, Freq_max : float, optional
        Frequency axis limits, used if `minmax` is True.
    diff_max_lock : float, optional
        Lock is assumed if the highest peak is at least this much above the
        mean of the maximum spectrum (dB).

    Returns
    -------
    dict
        ``"Freq[Hz]"``, ``"Max_Spectrum[dBm]"``, ``"Mean_Spectrum[dBm]"``,
        ``"Min_Spectrum[dBm]"`` (NaN where no data) and ``"Lock_Estimation"``.
    """
    Freq_Matrix = np.asarray(Freq_Matrix, dtype=float)
    Mag_Matrix = np.asarray(Mag_Matrix, dtype=float)
    if Freq_Matrix.shape != Mag_Matrix.shape or Freq_Matrix.ndim != 2:
        raise ValueError("Freq_Matrix and Mag_Matrix must be 2D arrays of equal shape")
    if not minmax:
        Freq_min, Freq_max = np.nanmin(Freq_Matrix), np.nanmax(Freq_Matrix)
    Freq = np.linspace(Freq_min, Freq_max, Freqsize)

    total = np.zeros((len(Freq_Matrix), Freqsize))
    count = np.zeros_like(total)
    for row, (freqs, mags) in enumerate(zip(Freq_Matrix, Mag_Matrix)):
        valid = ~np.isnan(mags) & (mags != nanvalue)
        # also drops NaN frequencies and samples outside of the axis
        valid &= (freqs >= Freq_min) & (freqs <= Freq_max)
        index = np.argmin(np.abs(freqs[valid, None] - Freq), axis=1)
        np.add.at(total[row], index, mags[valid])
        np.add.at(count[row], index, 1)

    maximum, mean, minimum = np.full((3, Freqsize), np.nan)
    for column in range(Freqsize):
        filled = count[:, column] > 0
        if filled.any():
            values = total[filled, column] / count[filled, column]
            maximum[column], mean[column], minimum[column] = (
                values.max(),
                values.mean(),
                values.min(),
            )
    if np.isnan(maximum).all():
        raise ValueError("No valid data")

    peaks = maximum[~np.isnan(maximum)]
    return {
        "Freq[Hz]": Freq,
        "Max_Spectrum[dBm]": maximum,
        "Mean_Spectrum[dBm]": mean,
        "Min_Spectrum[dBm]": minimum,
        "Lock_Estimation": bool(peaks.max() - peaks.mean() >= diff_max_lock),
    }
