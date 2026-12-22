import time

import numpy as np
import sympy

from chrispytools.utils import EngNot, printProgressBar

from .Network import Net_2Mutually


#############################################################################
###              3th/3.5th Generation, Homogen and Linear
#############################################################################
def Calc_2Cplg_linear(
    time_start=0,
    time_end=10e-9,
    time_points=1e3,
    VCO_freq0=2 * np.pi * 24.25e9,
    Div_N=16 * 32,
    K_VCO=2 * np.pi * 757.47e6,
    K_PD=1.6,
    coupling_function="triangle",
    K_LF=1,
    fb_phase=0,
    s=sympy.Symbol("s", complex=True),
    Nqy_freq=np.linspace(1e3, 100e6, int(1e3)),
    Nqy_skip=10,
    Export_OLTF=False,
    PrintOutput=True,
):
    #############################################################################
    """
    Same as :func:`Calc_linear` for the in-phase and anti-phase mode, with the
    results in ``"m_0"`` and ``"m_pi"``.

    Parameters
    ----------
    time_start : float, optional
        Starting time delay for iteration.
    time_end : float, optional
        Ending time delay for iteration.
    time_points : int, optional
        Number of iterations.
    VCO_freq0 : float, optional
        VCO Closed Loop Freq in rad/s (default: 2*pi*24.25e9).
    Div_N : int, optional
        Divider Value (default: 16*32).
    K_VCO : float, optional
        VCO Sensitivity in rad/s/V (default: 2*pi*757.47e6).
    K_PD : float, optional
        PD Sensitivity (V/pi) (default: 1.6).
    K_LF : sympy expression or float, optional
        Loop Filter Function (default: 1, no laplace).
    fb_phase : float, optional
        Feedback Phase.
    s : sympy.Symbol, optional
        Laplace Variable (default: "s").
    Nqy_freq : array_like, optional
        Frequencies for which Laplace is calculated.
    Nqy_skip : int, optional
        Time Delays for which the Nyquist Calulation is skipped.
    coupling_function : str, optional
        See :func:`Net_2Mutually`.
    Export_OLTF : bool, optional
        Return the open loop transfer function.
    PrintOutput : bool, optional
        Print infos and a progress bar.

    Returns
    -------
    dict
        ``{"m_0": ..., "m_pi": ...}``

    References
    ----------
    * C. Hoyer, D. Prousalis, L. Wetzel, R. Riaz, J. Wagner, F. Jülicher and F. Ellinger,
      *Mutual Synchronization with 24 GHz Oscillators*,
      IEEE ISCAS, 2021, https://doi.org/10.1109/ISCAS51556.2021.9401555
    * C. Hoyer, L. Wetzel, D. Prousalis, J. Wagner, F. Jülicher and F. Ellinger,
      *Mutual Synchronization of Spatially Distributed 24 GHz Oscillators up to Distances of 500 m*,
      IEEE Trans. Circuits Syst. II, vol. 69, no. 9, 2022, https://doi.org/10.1109/TCSII.2022.3176827
    """
    Solution = Calc_linear(
        time_start,
        time_end,
        time_points,
        VCO_freq0,
        Div_N,
        K_VCO,
        K_PD,
        K_LF,
        fb_phase,
        s,
        Nqy_freq,
        Nqy_skip,
        [0, np.pi],
        coupling_function,
        Export_OLTF,
        PrintOutput,
    )

    # calculate anti-phase (both done in the general model)
    # Convert List with Dicts to Dicts with Lists
    return {"m_0": Solution["0.0"], "m_pi": Solution["1.0"]}


def Calc_linear(
    time_start=0,
    time_end=10e-9,
    time_points=1e3,
    VCO_freq0=2 * np.pi * 24.25e9,
    Div_N=16 * 32,
    K_VCO=2 * np.pi * 757.47e6,
    K_PD=1.6,
    K_LF=1,
    fb_phase=0,
    s=sympy.Symbol("s", complex=True),
    Nqy_freq=np.linspace(1e3, 100e6, int(1e3)),
    Nqy_skip=10,
    phi_mode=(0, np.pi),
    coupling_function="triangle",
    Export_OLTF=False,
    PrintOutput=True,
):
    #############################################################################
    """
    Simple Network of two coupled PLL System in Laplace Domain with default values from
    3. Gen Prototypes (Version 1.1) with 2nd order RC-Loopfilter

    Parameters
    ----------
    time_start : float, optional
        Starting time delay for iteration.
    time_end : float, optional
        Ending time delay for iteration.
    time_points : int, optional
        Number of iterations.
    VCO_freq0 : float, optional
        VCO Closed Loop Freq in rad/s (default: 2*pi*24.25e9).
    Div_N : int, optional
        Divider Value (default: 16*32).
    K_VCO : float, optional
        VCO Sensitivity in rad/s/V (default: 2*pi*757.47e6).
    K_PD : float, optional
        PD Sensitivity (V/pi) (default: 1.6).
    K_LF : sympy expression or float, optional
        Loop Filter Function (default: 1, no laplace).
    fb_phase : float, optional
        Feedback Phase.
    s : sympy.Symbol, optional
        Laplace Variable (default: "s").
    Nqy_freq : array_like, optional
        Frequencies for which Laplace is calculated.
    Nqy_skip : int, optional
        Time Delays for which the Nyquist Calulation is skipped.
    coupling_function : str, optional
        See :func:`Net_2Mutually`.
    Export_OLTF : bool, optional
        Return the open loop transfer function.
    PrintOutput : bool, optional
        Print infos and a progress bar.

    phi_mode : list, optional
        Locking modes to calculate.

    Returns
    -------
    dict
        One dict of lists per locking mode, with the keys of
        :func:`Net_2Mutually` and ``VCO_Freq_Stable``, ``VCO_Freq_UnStable``.
        The results belong to the delays in ``Time_Delay``, which differ by a few
        percent from the sweep, because the network frequency is pulled.
        The keys are ``str(mode/pi)``, e.g. ``"0.0"`` and ``"1.0"``.

    References
    ----------
    * C. Hoyer, D. Prousalis, L. Wetzel, R. Riaz, J. Wagner, F. Jülicher and F. Ellinger,
      *Mutual Synchronization with 24 GHz Oscillators*,
      IEEE ISCAS, 2021, https://doi.org/10.1109/ISCAS51556.2021.9401555
    * C. Hoyer, L. Wetzel, D. Prousalis, J. Wagner, F. Jülicher and F. Ellinger,
      *Mutual Synchronization of Spatially Distributed 24 GHz Oscillators up to Distances of 500 m*,
      IEEE Trans. Circuits Syst. II, vol. 69, no. 9, 2022, https://doi.org/10.1109/TCSII.2022.3176827
    * C. Hoyer, F. A. Dürrwald, F. Protze, J. Wagner, T. Meister and F. Ellinger,
      *Self-Organized Synchronization of Mutually Coupled Spatially Distributed 60-GHz PLLs*,
      IEEE I2MTC, 2024, https://doi.org/10.1109/I2MTC60896.2024.10560789
    """
    #############################################################################

    if Nqy_skip < 1:
        raise ValueError("Nqy_skip must be >= 1")

    # Some Infos
    if PrintOutput:
        print("\033[34;1m" + "Simulation of two coupled Oscillators (without nonlinearity)")
        print("\033[34;1m" + f"-> Sweep Time-delay between {EngNot(time_start)}s to {EngNot(time_end)}s with {EngNot(time_points)} points")
        print("\033[34;1m" + f"-> Free running closed Loop Freq. {EngNot(VCO_freq0 / (2 * np.pi))}Hz and Division by {Div_N}")
        print("\033[34;1m" + f"-> Sensitivity of VCO {EngNot(K_VCO / (2 * np.pi))}Hz/V and Phase-Detector {EngNot(K_PD)}V/pi")
        print(
            "\033[34;1m"
            + f"-> Perform Nyquist Calulations between {EngNot(Nqy_freq[0])}Hz to {EngNot(Nqy_freq[-1])}Hz with {EngNot(len(Nqy_freq))} points\033[0m"
        )

    start_time = time.time()

    #############################################################################
    #           Variables of PLL System and Network Analysis (Default Values)
    #############################################################################

    # Quiescent PLL Freq
    Omega0_Div = VCO_freq0 / Div_N

    # Time Delay
    Time_Delay = np.linspace(time_start, time_end, int(time_points))

    # PD Phase-Error Transfer Function

    #############################################################################
    #           Calculate PLL Solution and Network Stability
    #############################################################################

    # transfer function of PD Input to CrossCoupling output
    G_CPLG = K_PD * K_VCO / s * 1 / Div_N

    # Print Loop gain
    GLoop = float(s * G_CPLG)
    if PrintOutput:
        print("\033[34;1m" + f"-> loop-gain: {EngNot(GLoop)}\033[0m")

    # Mean Phase for Time Delay
    PhaseError = Omega0_Div * Time_Delay

    Solution = {}

    # Progressbar
    l = len(PhaseError) * len(phi_mode)
    if PrintOutput:
        printProgressBar(0, l, length=50)

    # running index
    index = 0

    for indexPhimode, PhaseMode in enumerate(phi_mode):
        # Solution for this Phase
        SolutionPhase = []

        for indexPhase, PhaseDelay in enumerate(PhaseError):
            # calculate every 100th network stability
            calc_networkstab = indexPhase % Nqy_skip == 0

            # calculate in-phase
            SolutionPhase.append(
                Net_2Mutually(
                    PhaseDelay,
                    Omega0_Div,
                    G_CPLG,
                    s,
                    K_LF=K_LF,
                    mode=PhaseMode,
                    coupling_function=coupling_function,
                    Nyquist_Freq=Nqy_freq,
                    calc_networkstab=calc_networkstab,
                    feedback_phase=fb_phase,
                    Export_OLTF=Export_OLTF,
                )
            )

            # Update Progress Bar
            index += 1
            if PrintOutput:
                printProgressBar(index, l, length=50)

        # Save Solution
        Solution[str(PhaseMode / np.pi)] = {k: [dic[k] for dic in SolutionPhase] for k in SolutionPhase[0]}

    # Some Infos
    elapsed_time = time.time() - start_time
    if PrintOutput:
        print("\033[0m" + "Calculations \033[32;1m" + "done" + "\033[0m! (Time needed: " + str(np.round(elapsed_time, 3)) + "sec.)")

    # Generate VCO Frequency by Scaling with Division Factor
    for SolutionPhase in Solution.values():
        SolutionPhase["VCO_Freq_Stable"] = np.asarray(SolutionPhase["Network_Freq_Stable"]) * Div_N
        SolutionPhase["VCO_Freq_UnStable"] = np.asarray(SolutionPhase["Network_Freq_UnStable"]) * Div_N

    # Some Infos
    if PrintOutput:
        print("\033[0m" + "Rescalings \033[32;1m" + "done" + "\033[0m!")

    #############################################################################

    return Solution


#############################################################################
###              3th/3.5th Generation, Homogen and Non-Linear
#############################################################################
def Calc_2Cplg_nonlinear(
    time_start=0,
    time_end=10e-9,
    time_points=1e3,
    VCO_freq0=2 * np.pi * 24.25e9,
    Div_N=16 * 32,
    K_VCO=2 * np.pi * 757.47e6,
    K_PD=1.6,
    K_LF=1,
    fb_phase=0,
    Export_OLTF=False,
    fitmentset=None,
    PrintOutput=True,
):
    """
    Same as :func:`Calc_nonlinear` for the in-phase and anti-phase mode, with the
    results in ``"m_0"`` and ``"m_pi"`` and its own default VCO fit.

    Parameters
    ----------
    time_start, time_end, time_points, VCO_freq0, Div_N, K_VCO, K_PD, K_LF, fb_phase, Export_OLTF, PrintOutput
        See :func:`Calc_nonlinear`.
    fitmentset : tuple, optional
        ``(slope, VCO_qp, Vprebias, AdderGain)``.

    Returns
    -------
    dict
        ``{"m_0": ..., "m_pi": ...}``

    References
    ----------
    * C. Hoyer, D. Prousalis, L. Wetzel, R. Riaz, J. Wagner, F. Jülicher and F. Ellinger,
      *Mutual Synchronization with 24 GHz Oscillators*,
      IEEE ISCAS, 2021, https://doi.org/10.1109/ISCAS51556.2021.9401555
    """
    if fitmentset is None:
        # fitment function parameters (from VCO_FreqVolt fit, ISCAS paper)
        slope = 2.19447032e9  # 1.94522384e9
        VCO_qp = 20.80e9  # 21.2284874e9
        Vprebias = 2.45  # 2.55
        AdderGain = 1.0  # 1.2 #1
        fitmentset = (slope, VCO_qp, Vprebias, AdderGain)

    Solution = Calc_nonlinear(
        time_start,
        time_end,
        time_points,
        VCO_freq0,
        Div_N=Div_N,
        K_VCO=K_VCO,
        K_PD=K_PD,
        K_LF=K_LF,
        Nqy_skip=150,
        fb_phase=fb_phase,
        fitmentset=fitmentset,
        Export_OLTF=Export_OLTF,
        PrintOutput=PrintOutput,
    )

    # calculate anti-phase (both done in the general model)
    # Convert List with Dicts to Dicts with Lists
    return {"m_0": Solution["0.0"], "m_pi": Solution["1.0"]}


def Calc_nonlinear(
    time_start=0,
    time_end=10e-9,
    time_points=1e3,
    VCO_freq0=2 * np.pi * 24.25e9,
    s=sympy.Symbol("s", complex=True),
    Div_N=16 * 32,
    K_VCO=2 * np.pi * 757.47e6,
    K_PD=1.6,
    K_LF=1,
    Nqy_skip=10,
    fb_phase=0,
    phi_mode=(0, np.pi),
    fitmentset=None,
    Export_OLTF=False,
    PrintOutput=True,
):
    #############################################################################
    """
    Simple Network of two coupled PLL System in Laplace Domain with default values from
    3. Gen Prototypes (Version 1.1) with 2nd order RC-Loopfilter.
    The frequency of the VCO is a nonlinear function of the PD voltage.

    Parameters
    ----------
    time_start, time_end : float, optional
        Range of the time delay.
    time_points : int, optional
        Number of iterations.
    VCO_freq0 : float, optional
        VCO Closed Loop Freq in rad/s (default: 2*pi*24.25e9).
    s : sympy.Symbol, optional
        Laplace Variable.
    Div_N : int, optional
        Divider Value (default: 16*32).
    K_VCO, K_PD : float, optional
        Not used.
    K_LF : sympy expression or float, optional
        Loop Filter Function (default: 1).
    Nqy_skip : int, optional
        Not used: the network stability is only calculated in the linear case.
    fb_phase : float, optional
        Feedback Phase.
    phi_mode : list, optional
        Locking modes to calculate.
    fitmentset : tuple, optional
        ``(slope, VCO_qp, Vprebias, AdderGain)`` of the VCO fit
        ``f = VCO_qp + slope*sqrt(Vprebias + AdderGain*2*0.8*H_PD)``.
    Export_OLTF : bool, optional
        Return the open loop transfer function.
    PrintOutput : bool, optional
        Print infos and a progress bar.

    Returns
    -------
    dict
        Same structure as :func:`Calc_linear`.

    References
    ----------
    * C. Hoyer, D. Prousalis, L. Wetzel, R. Riaz, J. Wagner, F. Jülicher and F. Ellinger,
      *Mutual Synchronization with 24 GHz Oscillators*,
      IEEE ISCAS, 2021, https://doi.org/10.1109/ISCAS51556.2021.9401555
    """
    #############################################################################

    if Nqy_skip < 1:
        raise ValueError("Nqy_skip must be >= 1")

    # Some Infos
    if PrintOutput:
        print("\033[34;1m" + "Simulation of two coupled Oscillators (Non-Linear)")
        print("\033[34;1m" + f"-> Starting Time {EngNot(time_start)}s to {EngNot(time_end)}s using {EngNot(time_points)} points")
        print("\033[34;1m" + f"-> Closed Loop Freq. {EngNot(VCO_freq0 / (2 * np.pi))}Hz and Division by {Div_N}\033[0m")

    start_time = time.time()

    #############################################################################
    #           Variables of PLL System and Network Analysis (Default Values)
    #############################################################################

    # Quiescent PLL Freq
    Omega0_Div = VCO_freq0 / Div_N

    # Time Delay
    Time_Delay = np.linspace(time_start, time_end, int(time_points))

    # PD PETF
    coupling_function = "triangle"

    # Frequency Axis for Nyquist Plot
    Nqy_freq = np.linspace(1e3, 100e6, int(1e3))

    #############################################################################
    #           Nonlinear Function (including derivertive)
    #############################################################################

    # transfer function of PD Input after PETF (Xpd) to CrossCoupling output in steady state
    def G_CPLG(H_PD, H_prime_PD=None, derivative=False):

        if fitmentset == None:
            # fitment function parameters (from VCO_FreqVolt fit, ISCAS paper)
            slope = 1.94522384e9  # 2.19447032e9 #1.94522384e9
            VCO_qp = 20.80e9  # 21.2284874e9
            Vprebias = 1.95  # 2.55 #2.45 #2.55
            AdderGain = 1.1  # 1.2 #1

        else:
            slope, VCO_qp, Vprebias, AdderGain = fitmentset

        # Calulate Network frequency based on normalized PD Output
        if not (derivative):
            # calculate PD output Voltage, based on H_PD and Offset of VCO Pre-Biasffset
            A_PD = AdderGain * 2 * 0.8 * H_PD

            # calculate vco frequency with nonlinear function
            f_VCO = 2 * np.pi * (VCO_qp + slope * np.sqrt(Vprebias + A_PD))

            # calulate network frequency
            f_NET = f_VCO * 1 / Div_N

            return f_NET

        # Calulate stability based on normalized PD Output (Both H_PD inputs are needed)
        else:
            # calculate PD output Voltage, based on H_PD and Offset of VCO Pre-Biasffset
            A_PD = AdderGain * 2 * 0.8 * H_PD

            # use in steady state this voltage to calcululate vco sensitivity (kvco)
            K_VCO = (2 * np.pi * slope) / (2 * np.sqrt(Vprebias + A_PD))

            # calulate Coupling Gain based on non-linear frequency sensitivity
            # NOTE: the inner derivative AdderGain*2*0.8 of A_PD is not included
            CPLG_Gain = H_prime_PD * K_VCO * 1 / Div_N

            return CPLG_Gain

    #############################################################################
    #           Calculate PLL Solution and Network Stability
    #############################################################################

    # Mean Phase for Time Delay
    PhaseError = Omega0_Div * Time_Delay

    # Correct Phase Delay by shift
    # (done by Net_2Mutually with feedback_phase)

    Solution = {}

    # Progressbar
    l = len(PhaseError) * len(phi_mode)
    if PrintOutput:
        printProgressBar(0, l, length=50)

    # running index
    index = 0

    for indexPhimode, PhaseMode in enumerate(phi_mode):
        # Solution for this Phase
        SolutionPhase = []

        for indexPhase, PhaseDelay in enumerate(PhaseError):
            # calculate every 100th network stability
            calc_networkstab = indexPhase % Nqy_skip == 0

            # calculate in-phase
            SolutionPhase.append(
                Net_2Mutually(
                    PhaseDelay,
                    Omega0_Div,
                    G_CPLG,
                    s,
                    mode=PhaseMode,
                    nonlinear=True,
                    coupling_function=coupling_function,
                    Nyquist_Freq=Nqy_freq,
                    K_LF=K_LF,
                    calc_networkstab=calc_networkstab,
                    feedback_phase=fb_phase,
                    Export_OLTF=Export_OLTF,
                )
            )

            # Update Progress Bar
            index += 1
            if PrintOutput:
                printProgressBar(index, l, length=50)

        # Save Solution
        Solution[str(PhaseMode / np.pi)] = {k: [dic[k] for dic in SolutionPhase] for k in SolutionPhase[0]}

    # Some Infos
    elapsed_time = time.time() - start_time
    if PrintOutput:
        print("\033[0m" + "Calculations \033[32;1m" + "done" + "\033[0m! (Time needed: " + str(np.round(elapsed_time, 3)) + "sec.)")

    # Generate VCO Frequency by Scaling with Division Factor
    for SolutionPhase in Solution.values():
        SolutionPhase["VCO_Freq_Stable"] = np.asarray(SolutionPhase["Network_Freq_Stable"]) * Div_N
        SolutionPhase["VCO_Freq_UnStable"] = np.asarray(SolutionPhase["Network_Freq_UnStable"]) * Div_N

    # Some Infos
    if PrintOutput:
        print("\033[0m" + "Post-Processing \033[32;1m" + "done" + "\033[0m!")

    #############################################################################

    return Solution
