import time

import numpy as np

from chrispytools.utils import EngNot, printProgressBar


# Iterative Task during Simulation
def Perform_Timeseries_Simulation(t_index, dt, results, Osc_Param, Network_Param, CheckEnableCplg=False):
    #############################################################################
    """
    Subfunction, which is called for each transient step during simulation

    Parameters
    ----------
    t_index : int
        Current time index.
    dt : float
        Time step.
    results : list of dict
        Result vectors storing transient results, one dict per oscillator.
    Osc_Param : list of dict
        Oscillator parameters, see :func:`Run_Timeseries`.
    Network_Param : dict
        Network parameters, see :func:`Run_Timeseries`.
    CheckEnableCplg : bool, optional
        Check if coupling can be enabled.

    Returns
    -------
    list of dict
        `results`, filled at `t_index`.
    """
    #############################################################################

    def PD_Fct(phase1, phase2, osc_index):

        # phase error
        phase_error = phase1 - phase2

        # PD Gain
        pd_gain = Osc_Param[osc_index]["pd_amplitude"]

        if Osc_Param[osc_index]["pd_fct"].upper() == "XOR":
            # triangle wave between -1 and 1, same as scipy.signal.sawtooth(width=0.5) but much faster for one value
            cycle = phase_error % (2 * np.pi)
            rising = cycle < np.pi
            return pd_gain * ((cycle if rising else 2 * np.pi - cycle) / (np.pi / 2) - 1)

        if Osc_Param[osc_index]["pd_fct"].upper() == "SIN":
            return pd_gain * np.sin(phase_error)

        raise ValueError(f"pd_fct must be 'XOR' or 'SIN', not {Osc_Param[osc_index]['pd_fct']!r}")

    #############################################################################

    def LF_Fct(V_out, V_in, osc_index):

        # first order RC
        # https://en.wikipedia.org/wiki/Low-pass_filter#Discrete-time_realization
        lf_fct = str(Osc_Param[osc_index]["lf_fct"]).upper()

        if lf_fct == "1_RC":
            # PD Gain and time constant RC
            lf_tau = np.atleast_1d(Osc_Param[osc_index]["lf_tau"])[0]

            # calculate first stage
            dVC1 = V_out[t_index - 1] * (lf_tau) / (dt + lf_tau)
            VC1 = V_in[t_index] * dt / (dt + lf_tau)

            V_out[t_index] = VC1 + dVC1

            return V_out

        # second order cascaded RC
        if lf_fct == "2_RC_CASC":
            # additional parameters needed for second order
            if t_index == 1:
                results[osc_index]["lf_2nd"] = np.zeros(len(V_out))

            # PD Gain and time constant
            lf_tau1 = Osc_Param[osc_index]["lf_tau"][0]
            lf_tau2 = Osc_Param[osc_index]["lf_tau"][1]

            # calculate first filter
            dVC1 = results[osc_index]["lf_2nd"][t_index - 1] * (lf_tau1) / (dt + lf_tau1)
            VC1 = V_in[t_index] * dt / (dt + lf_tau1)

            results[osc_index]["lf_2nd"][t_index] = VC1 + dVC1

            # calculate second stage
            dVC2 = V_out[t_index - 1] * (lf_tau2) / (dt + lf_tau2)
            VC2 = results[osc_index]["lf_2nd"][t_index] * dt / (dt + lf_tau2)

            V_out[t_index] = VC2 + dVC2

            return V_out

        # no filter Vout = Vin
        if lf_fct == "NONE":
            V_out[t_index] = V_in[t_index]
            return V_out

        raise ValueError(f"lf_fct must be '1_RC', '2_RC_Casc' or None, not {Osc_Param[osc_index]['lf_fct']!r}")

    #############################################################################

    def PD_Adder(osc_index):

        # calculate adder voltage
        v_add = 0

        # iterate each coupled node, do the PD and adding
        cplg_gains = np.asarray(Network_Param["cplg_gain"])[osc_index]
        for cplg_index in range(np.size(cplg_gains)):
            # Get coupling gain and delay
            cplg_gain = cplg_gains[cplg_index]
            delay = np.asarray(Network_Param["cplg_delay"])[osc_index, cplg_index]
            delay_steps = int(round(delay / dt))  # noqa: RUF046

            # get latest values of coupled oscillator
            cplg_theta = results[cplg_index]["theta"]

            # calculate coupling phase value
            phase_own = results[osc_index]["theta"][t_index - 1]
            # before the delay has passed there is no signal yet
            delayed_index = t_index - 1 - delay_steps
            phase_cplg = cplg_theta[delayed_index] if delayed_index >= 0 else 0

            # no coupling until the first signal has arrived
            if CheckEnableCplg and delayed_index < 0:
                continue

            # calculate coupling input
            v_add += cplg_gain * PD_Fct(phase_cplg, phase_own, osc_index)

        # Check if there is any coupling present, otherwise close loop
        # with 0 at PD input
        if not (cplg_gains.any()):
            phase_own = results[osc_index]["theta"][t_index - 1]
            v_add = PD_Fct(0.0, phase_own, osc_index)

        return v_add

    #############################################################################

    # Calculus for each oscillator
    for osc_index in range(len(results)):
        # adder voltage
        results[osc_index]["vadd"][t_index] = PD_Adder(osc_index)

        # calculate tuning voltage using loop filter
        results[osc_index]["vtune"] = LF_Fct(results[osc_index]["vtune"], results[osc_index]["vadd"], osc_index)

        # calculate VCO Output Voltage
        osc_value = Osc_Param[osc_index]["omega0"] + Osc_Param[osc_index]["K_vco"] * results[osc_index]["vtune"][t_index]

        # Next Iterations Value
        dt_osc_value = dt * osc_value

        # Add oscillator noise as Wiener process (Euler-Maruyama)
        # NOTE: vco_noise[1] enters wn and the square root
        if "vco_noise" in Osc_Param[osc_index]:
            # Generate phase noise
            fn = Osc_Param[osc_index]["vco_noise"][0] * np.random.randn()  # flicker noise
            wn = Osc_Param[osc_index]["vco_noise"][1] * np.random.randn()  # white noise

            dt_osc_value += 2 * np.pi * fn * dt + np.sqrt(2 * np.pi * Osc_Param[osc_index]["vco_noise"][1] * dt) * wn

        # divided frequency
        dt_osc_div_value = dt_osc_value * 1 / Osc_Param[osc_index]["div_N"]

        # Calculate divided frequency
        results[osc_index]["theta_vco"][t_index] = results[osc_index]["theta_vco"][t_index - 1] + dt_osc_value
        results[osc_index]["theta"][t_index] = results[osc_index]["theta"][t_index - 1] + dt_osc_div_value

        # calculate frequency
        results[osc_index]["angular_frequency"][t_index] = (
            results[osc_index]["theta"][t_index] - results[osc_index]["theta"][t_index - 1]
        ) / dt
        results[osc_index]["angular_frequency_vco"][t_index] = (
            results[osc_index]["theta_vco"][t_index] - results[osc_index]["theta_vco"][t_index - 1]
        ) / dt

    # return results
    return results


#############################################################################
###                 Dynamical Model
#############################################################################


# Simulation of coupled oscillators
def Run_Timeseries(
    Osc_Param,
    Network_Param,
    tstop,
    dt,
    threshold_steadystate_phase=1e-4,
    threshold_steadystate_freq=5e-5,
    PrintOutput=True,
    EnableCouplingAtDelay=False,
):
    #############################################################################
    """
    Calculate Coupled Networks using Euler Scheme

    Parameters
    ----------
    Osc_Param : list of dict
        Oscillator parameters, one dict per oscillator:

        - ``omega0``        natural frequency (rad/s)
        - ``theta0``        initial phase
        - ``K_vco``         Sensitivity of the VCO
        - ``pd_amplitude``  Amplitude of PD output
        - ``pd_fct``        PD function: ``"XOR"`` or ``"SIN"``
        - ``lf_fct``        LF function: ``"1_RC"``, ``"2_RC_Casc"`` or ``None``
        - ``lf_tau``        LF time constants (one value, two for ``2_RC_Casc``)
        - ``div_N``         divider value (optional, default 1)
        - ``vco_noise``     (optional) ``[flicker, white]``
    Network_Param : dict
        ``cplg_gain`` and ``cplg_delay`` as matrices. Entry ``[i, j]`` couples
        oscillator j into oscillator i.
    tstop : float
        Stop time or maximale time.
    dt : float
        Time step.
    threshold_steadystate_phase : float, optional
        Threshold for detection of steady state of the phase. Both thresholds
        limit the change per time step, so they depend on `dt`.
    threshold_steadystate_freq : float, optional
        Threshold for detection of steady state of the frequency.
    PrintOutput : bool, optional
        Print infos, warnings and a progress bar.
    EnableCouplingAtDelay : bool, optional
        Disable coupling until delay is reached.

    Returns
    -------
    [t, results, postprocess_coupling]
        As object array, so it can be stored with ``np.save``. Time axis, one dict of arrays per oscillator and one dict per coupling
        path (``success``, ``settlingtime``, phase and frequency differences).
        The settling times are counted from the start of coupling, not from t=0.

    Raises
    ------
    ValueError
        For unknown PD or LF functions or a delay which is negative or not shorter
        than `tstop`.

    Examples
    --------
    Example with 3 nodes in chain::

        Omega0_Net = 2 * np.pi * 23.5e9 / 512
        Kpd = 1.6/2
        lf_tau = 220*680e-12
        Kvco = (2*np.pi*757.47e6)/512

        delay1 = 20e-9
        delay2 = 20e-9

        Osc_Param = []

        # oscillator A, B and C
        for theta0 in (0, 1.1*np.pi, 0.9*np.pi):
            Osc_Param.append( {"omega0": Omega0_Net,
                               "theta0": theta0,
                               "pd_amplitude": Kpd,
                               "pd_fct": "SIN",
                               "K_vco": Kvco,
                               "lf_fct": "1_RC",
                               "lf_tau": lf_tau } )

        # Network Topology
        Network_Param = {
            "cplg_gain": np.array([[0, 1, 0],
                                   [1, 0, 1],
                                   [0, 1, 0]]),
            "cplg_delay": np.array([[0, delay1, 0],
                                    [delay1, 0, delay2],
                                    [0, delay2, 0]])}

        [time, results, info] = Run_Timeseries(Osc_Param, Network_Param, 2e-6, 1e-9)

    References
    ----------
    * C. Hoyer, L. Wetzel, D. Prousalis, J. Wagner, F. Jülicher and F. Ellinger,
      *Stability Analysis of Mutually Synchronized Spatially Distributed 24 GHz Oscillators*,
      IEEE I2MTC, 2022.
    * C. Hoyer, L. Wetzel, D. Prousalis, J. Wagner, F. Jülicher and F. Ellinger,
      *Entrainment of Mutually Synchronized Spatially Distributed 24 GHz Oscillators*,
      IEEE Trans. Circuits Syst. I, 2023, https://doi.org/10.1109/TCSI.2023.3264996
    """
    #############################################################################

    # Steady State detector
    def SteadyStateDetection(dataset, start_index, threshold_steadystate):

        # Find number of threshold times true in a row
        def FindTrue(arr, threshold=25):
            count = 0

            for i, val in enumerate(arr):
                if val:
                    count += 1
                else:
                    count = 0

                if count == threshold:
                    return i - threshold + 1

            return -1

        Delta_Norm = dataset - dataset[-1]
        Delta_Threshold = (np.abs(np.diff(Delta_Norm[start_index::])) < threshold_steadystate)[:-1]

        Index_SteadyState = FindTrue(Delta_Threshold)

        # Check if negative
        if Index_SteadyState < 0:
            Index_SteadyState = -1

        # Return Index
        return Index_SteadyState

    #############################################################################

    # check if all neccessary variables are set
    Osc_Param = [{"div_N": 1, **parameters} for parameters in Osc_Param]
    cplg_gain = np.asarray(Network_Param["cplg_gain"])
    cplg_delay = np.asarray(Network_Param["cplg_delay"])
    Network_Param = {"cplg_gain": cplg_gain, "cplg_delay": cplg_delay}

    # return dictionary
    results = []

    if np.any(cplg_delay[cplg_gain != 0] < 0):
        raise ValueError("Coupling delays must not be negative")

    # simulation time series
    t = np.arange(0, tstop, dt)
    if np.any(np.round(cplg_delay[cplg_gain != 0] / dt) >= len(t) - 1):
        raise ValueError("All coupling delays must be shorter than tstop")

    # Some Infos
    if PrintOutput:
        print("\033[34;1m" + "Time Series Simulation of coupled Oscillators")

        print(f"-> Stop Time {EngNot(tstop)}s using step size {EngNot(dt)}s ({EngNot(len(t))} points)")
    start_time = time.time()

    #############################################################################

    # Initialize solution arrays
    for osc_index in range(len(Osc_Param)):
        oscdata = {}

        # node voltages / values
        oscdata["vadd"] = np.zeros(len(t))  # adder voltage
        oscdata["vtune"] = np.zeros(len(t))  # tuning voltage

        oscdata["theta"] = np.zeros(len(t))  # divided oscillator instantaneous phase
        oscdata["theta_vco"] = np.zeros(len(t))  # oscillator instantaneous phase

        oscdata["angular_frequency"] = np.zeros(len(t))  # divided oscillator frequency
        oscdata["angular_frequency_vco"] = np.zeros(len(t))  # oscillator frequency

        # init values for time 0
        oscdata["angular_frequency"][0] = Osc_Param[osc_index]["omega0"] * 1 / Osc_Param[osc_index]["div_N"]
        oscdata["angular_frequency_vco"][0] = Osc_Param[osc_index]["omega0"]

        oscdata["theta"][0] = Osc_Param[osc_index]["theta0"]
        oscdata["theta_vco"][0] = Osc_Param[osc_index]["theta0"]

        results.append(oscdata)

        # Info - Node Settings
        s_nodes = "\033[34;1m"
        s_nodes += "-> Oscillator {}: natural VCO frequency {}Hz ({}radHz) and initial phase {}rad".format(
            osc_index + 1,
            EngNot(Osc_Param[osc_index]["omega0"] / (2 * np.pi)),
            EngNot(Osc_Param[osc_index]["omega0"]),
            EngNot(Osc_Param[osc_index]["theta0"]),
        )
        s_nodes += "\033[0m"

        # This Oscillator is coupled to...
        s_coupling = "\033[34;1m" + "   Couplings: "

        # Coupled Oscillators to this Index
        for cplg_index in np.flatnonzero(cplg_gain[osc_index]):
            s_coupling += f"{osc_index + 1} <- {EngNot(cplg_delay[osc_index, cplg_index])}s -> {cplg_index + 1} "

        s_coupling += "\033[0m"

        if PrintOutput:
            print(s_nodes)
            print(s_coupling)

    #############################################################################

    # Progressbar
    if PrintOutput:
        printProgressBar(0, len(t), length=50)

    # calculus
    for i in range(1, len(t)):
        # Calulation
        Perform_Timeseries_Simulation(
            i,
            dt,
            results,
            Osc_Param,
            Network_Param,
            CheckEnableCplg=EnableCouplingAtDelay,
        )

        # Update Progress Bar
        if PrintOutput:
            printProgressBar(i + 1, len(t), length=50)

    # Some Infos
    elapsed_time = time.time() - start_time
    if PrintOutput:
        print("\033[0m" + "Calculations \033[32;1m" + "done" + "\033[0m! (Time needed: " + str(np.round(elapsed_time, 3)) + "sec.)")

    #############################################################################
    # Post Process each node
    for osc_index in range(len(Osc_Param)):
        # Post Process Data
        results[osc_index]["frequency"] = results[osc_index]["angular_frequency"] / (2 * np.pi)
        results[osc_index]["phase"] = (results[osc_index]["theta"] * 180 / np.pi) % 360

        results[osc_index]["frequency_vco"] = results[osc_index]["angular_frequency_vco"] / (2 * np.pi)
        results[osc_index]["phase_vco"] = (results[osc_index]["theta_vco"] * 180 / np.pi) % 360

        # Info - Node
        s_nodes = "\033[34;1m"
        s_nodes += "-> Oscillator {}: final frequency {}Hz".format(osc_index + 1, EngNot(results[osc_index]["frequency"][-1], sig_figs=5))
        s_nodes += "\033[0m"

        if PrintOutput:
            print(s_nodes)

    if PrintOutput:
        print("\033[0m" + "Post Processing of Node Parameters \033[32;1m" + "done" + "\033[0m!")

    #############################################################################

    postprocess_coupling = []

    # Post Process Coupling
    for osc_index in range(len(Osc_Param)):
        # Iterate each coupled Oscillator
        for cplg_index in np.flatnonzero(cplg_gain[osc_index]):
            cplg_result = {}
            cplg_result["cplg"] = [osc_index + 1, cplg_index + 1]
            cplg_result["success"] = True

            # Extract Deltas Network level
            cplg_result["delta_theta"] = results[osc_index]["theta"] - results[cplg_index]["theta"]
            cplg_result["delta_phase"] = (cplg_result["delta_theta"] * 180 / np.pi) % 360
            cplg_result["delta_frequency"] = results[osc_index]["frequency"] - results[cplg_index]["frequency"]

            # Extract Deltas VCO level
            cplg_result["delta_theta_vco"] = results[osc_index]["theta_vco"] - results[cplg_index]["theta_vco"]
            cplg_result["delta_phase_vco"] = (cplg_result["delta_theta_vco"] * 180 / np.pi) % 360
            cplg_result["delta_frequency_vco"] = results[osc_index]["frequency_vco"] - results[cplg_index]["frequency_vco"]

            # index of coupling start
            cplg_start = int(round(cplg_delay[osc_index, cplg_index] / dt))  # noqa: RUF046

            # Find settling time
            settled = True
            for name, threshold in (
                ("theta", threshold_steadystate_phase),
                ("frequency", threshold_steadystate_freq),
            ):
                index = SteadyStateDetection(cplg_result["delta_" + name], cplg_start, threshold)
                settled = settled and index >= 0
                # counted from the start of coupling, t[-1] if it never settles (index -1)
                cplg_result["settlingtime_" + name] = t[index]

            cplg_result["settlingtime"] = np.mean(
                [
                    cplg_result["settlingtime_theta"],
                    cplg_result["settlingtime_frequency"],
                ]
            )

            # Check if settling time is smaller than time delay
            if not settled or cplg_result["settlingtime"] >= t[-2]:
                if PrintOutput:
                    print(f"\033[1;31mWARNING - Coupling Path: {osc_index + 1}<->{cplg_index + 1} not settled!\033[0m")
                cplg_result["success"] = False

            # initial phase difference at active coupling
            cplg_result["initial_delta_theta"] = cplg_result["delta_theta"][cplg_start]

            postprocess_coupling.append(cplg_result)

            # Info - Coupling
            s_coupling = "\033[34;1m"
            s_coupling += "-> Coupling Path: {}<->{}: final frequency: {}Hz (delta: {}Hz) final phase difference {}rad".format(
                osc_index + 1,
                cplg_index + 1,
                EngNot(results[osc_index]["frequency"][-1], sig_figs=5),
                EngNot(cplg_result["delta_frequency"][-1], sig_figs=5),
                EngNot(cplg_result["delta_theta"][-1], sig_figs=5),
            )
            s_coupling += "\033[0m"

            if PrintOutput:
                print(s_coupling)

    if PrintOutput:
        print("\033[0m" + "Post Processing of Coupling Parameters \033[32;1m" + "done" + "\033[0m!")

    #############################################################################

    # object array instead of a list, so that np.save() works with numpy >= 1.24
    output = np.empty(3, dtype=object)
    output[:] = [t, results, postprocess_coupling]
    return output
