import numpy as np
import sympy
from scipy import optimize, signal

from chrispytools.controltheory import Extract_Sympy_1Var

#############################################################################
###                 PLL Network Solver
#############################################################################


# Solving two mutually coupled PLL Nodes
def Net_2Mutually(
    phase_delay,
    omega0_div,
    G_CPLG,
    variable,
    mode=0,
    nonlinear=False,
    feedback_phase=0,
    coupling_function="triangle",
    Nyquist_Freq=np.linspace(0, 1e6, int(1e5)),
    K_LF=None,
    calc_networkstab=True,
    Nyquist_Real=0.999,
    stab_tolerance=1e-14,
    debug_return=True,
    freqinHz=True,
    Export_OLTF=False,
):
    #############################################################################
    """
    Simple Network in Laplace with two bidirectional coupled nodes to calculate
    the global network frequency and stability vs the phase delay
    Note, that this is a differential equation. Where the init value has to be set.

    Parameters
    ----------
    phase_delay : float
        Current phase delay.
    omega0_div : float
        Divided quiescent PLL frequency in rad/s.
    G_CPLG : sympy expression or callable
        Open loop transfer function in steady state (with laplace variable).
        (nonlinear) if nonlinear selected: open loop transfer function in
        steady state (K_LF=1), a function
        ``G_CPLG(H_PD, H_prime_PD=None, derivative=False)``.
    variable : sympy.Symbol
        Laplace variable.
    mode : float, optional
        In-phase (0) or anti-phase (pi) locking mode.
    nonlinear : bool, optional
        Nonlinear coupling function?
    feedback_phase : float, optional
        Inverter in feedback path.
    coupling_function : {'triangle', '-cos', 'sawtooth'}, optional
        PD coupling function (XOR=triangle, Mixer=-cos, PFD=sawtooth).
    Nyquist_Freq : array_like, optional
        Span in Hz where Nyquist Stability is anaylized.
    K_LF : sympy expression or float, optional
        LF Transfer function with laplace variable (no steady state).
    calc_networkstab : bool, optional
        Calculate Network Stability via Nyquist.
    Nyquist_Real : float, optional
        Nyquist realpart checker.
    stab_tolerance : float, optional
        Tolerance of stability solver.
    debug_return : bool, optional
        Return optional values (see below).
    freqinHz : bool, optional
        Return all Frequencies in Hz.
    Export_OLTF : bool, optional
        Return the open loop transfer function with loop filter.

    Returns
    -------
    dict
        ``Phase_Delay``             -phase_delay/pi

        ``Net_Calc``                calc_networkstab

        ``Network_Freq``            Calculated Network Frequency

        ``Network_Freq_Stable``     Stable Network Frequency (else NaN)

        ``Network_Freq_UnStable``   Unstable Network Frequency (else NaN)

        ``Time_Delay``              Time Delay accoring to phase and Network_Freq

        ``Zeros``, ``Poles``        Zeros and Poles for this Solution

        ``Nyquist_Point``           Network Gain at Imaginary Part ~= 0

        ``Nyquist_Point_Freq``      Frequency of the Nyquist Point

        ``Nyquist_Solution``        Solution for Nyquist Stability

        ``Nyquist_Solution_Freq``   Corresponding Frequency Axis (j*f)

        ``OpenLoopTF``              (with Export_OLTF)

        With `debug_return` also ``H_PD``, ``H_prime_PD``, ``Zeros_Success``,
        ``Poles_Success`` and ``Stability``.

    References
    ----------
    * C. Hoyer, D. Prousalis, L. Wetzel, R. Riaz, J. Wagner, F. Jülicher and F. Ellinger,
      *Mutual Synchronization with 24 GHz Oscillators*,
      IEEE ISCAS, 2021, https://doi.org/10.1109/ISCAS51556.2021.9401555
    * C. Hoyer, L. Wetzel, D. Prousalis, J. Wagner, F. Jülicher and F. Ellinger,
      *Mutual Synchronization of Spatially Distributed 24 GHz Oscillators up to Distances of 500 m*,
      IEEE Trans. Circuits Syst. II, vol. 69, no. 9, 2022, https://doi.org/10.1109/TCSII.2022.3176827
    """
    #############################################################################

    # rescale return values to Hz
    if freqinHz:
        scaletoHz = 1 / (2 * np.pi)
    else:
        scaletoHz = 1

    # Use K_LF also for Network Stability
    if K_LF is None:
        K_LF = 1

    # a symbol of the same name but other assumptions is a different one for sympy
    K_LF = sympy.sympify(K_LF)
    K_LF = K_LF.xreplace({sym: variable for sym in K_LF.free_symbols if sym.name == variable.name})

    # return dictionary
    return_var = {}
    return_var["Phase_Delay"] = -phase_delay / np.pi
    return_var["Net_Calc"] = calc_networkstab

    # Calculate Phase Error tilde substitude
    phase_error = mode - phase_delay + feedback_phase

    #############################################################################
    #           Calculate Phase Error Transfer Function
    #############################################################################

    # coupling function, XOR
    if coupling_function == "triangle":
        # Calculate Triangle function
        H_PD = 0.5 * signal.sawtooth(phase_error, width=0.5)

        # derivertive of the slope
        H_prime_PD = 1 / np.pi * signal.square(phase_error, duty=0.5)

    # coupling function, MIXER
    elif coupling_function == "-cos":
        # Calculate Mixer function
        H_PD = -0.5 * np.cos(phase_error)

        # derivertive of the slope
        H_prime_PD = 0.5 * np.sin(phase_error)

    # coupling function, PFD
    elif coupling_function == "sawtooth":
        # Calculate Sawthooth function
        H_PD = 0.5 * signal.sawtooth(phase_error)

        # derivertive of the slope
        # NOTE: the slope of 0.5*sawtooth is 1/(2*pi), this is twice as large
        H_prime_PD = 1 / np.pi * signal.square(phase_error, duty=1)

    else:
        raise ValueError("coupling_function must be 'triangle', '-cos' or 'sawtooth'")

    # return H_PD and H_prime_PD
    if debug_return:
        return_var["H_PD"] = H_PD
        return_var["H_prime_PD"] = H_prime_PD

    #############################################################################
    #           Calculate Network Frequency
    #############################################################################

    if nonlinear:
        # initial value for solving for stability
        G_LS = G_CPLG(0)

        # calculate global frequency
        OmegaNet = G_CPLG(H_PD)

        # calculate time delay
        time_delay = phase_delay / OmegaNet

    # =========================================================================

    else:
        # Locked State Gain (Steady State)
        G_LS = variable * G_CPLG
        G_LS = float(sympy.limit(G_LS, variable, 0))

        # calculate global frequency
        OmegaNet = G_LS * H_PD + omega0_div

        # calculate time delay
        time_delay = phase_delay / OmegaNet

    # =========================================================================

    # Return Values fpr global network frequency and time delay
    return_var["Network_Freq"] = OmegaNet * scaletoHz
    return_var["Time_Delay"] = time_delay

    #############################################################################
    #           Calculate PLL Stability
    #############################################################################

    if nonlinear:
        # Transfer Function of Open Loop (derivative) with H_prime and H
        G_CPLG_TF = G_CPLG(H_PD, H_prime_PD=H_prime_PD, derivative=True) * 1 / variable

        # Transfer Function of Open Loop including LF
        G_CPLG_TF_LF = G_CPLG_TF * K_LF

    # =========================================================================

    else:
        # Transfer Function of Open Loop with H_prime
        G_CPLG_TF = G_CPLG * H_prime_PD

        # Transfer Function of Open Loop with LF with H_prime
        G_CPLG_TF_LF = G_CPLG_TF * K_LF

    # =========================================================================

    # Closed Loop Transfer Function of a Single PLL
    G_CPLG_CL = G_CPLG_TF / (1 + G_CPLG_TF)
    G_CPLG_CL = sympy.simplify(G_CPLG_CL)

    # Generate Nominator and Denmominator for Analyzes of Poles/Zeros
    G_CPLG_CL_nom, G_CPLG_CL_denom = sympy.fraction(G_CPLG_CL)

    # export function for Denom and Nom
    G_CPLG_CL_nom = sympy.lambdify([variable], G_CPLG_CL_nom)
    G_CPLG_CL_denom = sympy.lambdify([variable], G_CPLG_CL_denom)

    # solving for stability
    solved_nom = optimize.root(G_CPLG_CL_nom, G_LS, tol=stab_tolerance)
    solved_denom = optimize.root(G_CPLG_CL_denom, G_LS, tol=stab_tolerance)

    # save solution
    zeros = solved_nom.x
    poles = solved_denom.x

    # return zeros and poles
    return_var["Zeros"] = zeros
    return_var["Poles"] = poles

    # return Success and Stability
    if debug_return:
        # Check Pole for Stability
        return_var["Zeros_Success"] = solved_nom.success
        return_var["Poles_Success"] = solved_denom.success

    # the loop is stable if all roots of 1 + G_open have a negative real part,
    # a higher order loop filter adds poles which the single root above misses
    try:
        num, denom = sympy.fraction(sympy.cancel(sympy.together(G_CPLG_TF_LF)))
        roots = np.roots([complex(c) for c in sympy.Poly(num + denom, variable).all_coeffs()])
        stable = bool(np.all(roots.real < 0))
    except sympy.PolynomialError:
        # shortcut: not rational (e.g. a dead time in K_LF), only the single pole is checked
        stable = bool(poles < 0.0)

    if debug_return:
        return_var["Stability"] = stable

    # Return only Stable Frequencies
    return_var["Network_Freq_Stable"] = OmegaNet * scaletoHz if stable else float("NaN")
    return_var["Network_Freq_UnStable"] = float("NaN") if stable else OmegaNet * scaletoHz

    #############################################################################
    #           Calculate Loop Bandwidth
    #############################################################################

    if Export_OLTF:
        return_var["OpenLoopTF"] = G_CPLG_TF_LF

    #############################################################################
    #           Calculate Network Stability
    #############################################################################

    # Export no Values:
    return_var["Nyquist_Point"] = float("NaN")
    return_var["Nyquist_Point_Freq"] = float("NaN")

    # return Nyquist Calculation
    return_var["Nyquist_Solution"] = float("NaN")
    return_var["Nyquist_Solution_Freq"] = float("NaN")

    # Calculate Network Stability
    if calc_networkstab and not (nonlinear):
        # Laplace Delay block for calculacted Delay
        exp_delay = sympy.exp(-time_delay * variable)

        # Closed Loop Transfer Function of a Single PLL with LF
        G_CPLG_CL_LF = G_CPLG_TF_LF / (1 + G_CPLG_TF_LF)
        G_CPLG_CL_LF = sympy.simplify(G_CPLG_CL_LF)

        # Open loop network transfer function of coupled PLLs
        G_NET = G_CPLG_CL_LF * exp_delay * G_CPLG_CL_LF * exp_delay

        # Calculate Nyquist Frequency Span
        Nyquist_Omega = 2j * np.pi * Nyquist_Freq

        # Nyquist Plot with Complex return
        Nyquist_Calc = Extract_Sympy_1Var(G_NET, Nyquist_Omega, variable=variable)
        # return Nyquist Calculation
        return_var["Nyquist_Solution"] = Nyquist_Calc
        return_var["Nyquist_Solution_Freq"] = Nyquist_Omega * scaletoHz

        # Find Indices where imaginary part sign is changed (except first)
        Nyquist_Sign = (np.roll(np.sign(np.imag(Nyquist_Calc)), 1) - np.sign(np.imag(Nyquist_Calc))) != 0
        Nyquist_Sign = [i for i, x in enumerate(Nyquist_Sign) if x and i > 0]

        # Only where real part is positive
        Nyquist_Sign = [i for i in Nyquist_Sign if np.real(Nyquist_Calc[i]) > Nyquist_Real]

        # several crossings: the one furthest right is the worst, NaN stays if there is none
        if Nyquist_Sign:
            worst = max(Nyquist_Sign, key=lambda i: np.real(Nyquist_Calc[i]))
            return_var["Nyquist_Point"] = Nyquist_Calc[worst]
            return_var["Nyquist_Point_Freq"] = np.imag(Nyquist_Omega[worst] * scaletoHz)

    return return_var
