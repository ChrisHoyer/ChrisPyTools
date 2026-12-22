Mutual Synchronization
**********************

The mutual synchronization module models networks of phase-locked loops which are coupled with time
delays and synchronize without a reference clock. For two identical nodes, the analytic model
calculates the network frequency of the in-phase and anti-phase state over the coupling delay, with
a linear or a fitted nonlinear oscillator tuning curve. The stability of each state follows from the
poles of the loop and the Nyquist criterion. A time domain simulation handles arbitrary network
topologies, initial phases, loop filters and oscillator noise, and reports whether and when the
coupled oscillators settle. The models were developed for 24 GHz and 60 GHz prototypes.

.. toctree::
    :maxdepth: 4

    mutualsync_fct

References
====================

The models and scripts of this module were developed through the work on the following
publications.

1. C. Hoyer, *Analysis of the Synchronization of Mutually Delay-Coupled Phase-Locked-Loops in Flat Hierarchy*, Dissertation, TU Dresden, 2024. https://nbn-resolving.org/urn:nbn:de:bsz:14-qucosa2-910567
2. C. Hoyer, D. Prousalis, L. Wetzel, R. Riaz, J. Wagner, F. Jülicher and F. Ellinger, *Mutual Synchronization with 24 GHz Oscillators*, IEEE ISCAS, 2021. https://doi.org/10.1109/ISCAS51556.2021.9401555
3. C. Hoyer, L. Wetzel, D. Prousalis, J. Wagner, F. Jülicher and F. Ellinger, *Stability Analysis of Mutually Synchronized Spatially Distributed 24 GHz Oscillators*, IEEE I2MTC, 2022.
4. C. Hoyer, L. Wetzel, D. Prousalis, J. Wagner, F. Jülicher and F. Ellinger, *Mutual Synchronization of Spatially Distributed 24 GHz Oscillators up to Distances of 500 m*, IEEE Trans. Circuits Syst. II, vol. 69, no. 9, 2022. https://doi.org/10.1109/TCSII.2022.3176827
5. C. Hoyer, L. Wetzel, D. Prousalis, J. Wagner, F. Jülicher and F. Ellinger, *Entrainment of Mutually Synchronized Spatially Distributed 24 GHz Oscillators*, IEEE Trans. Circuits Syst. I, 2023. https://doi.org/10.1109/TCSI.2023.3264996
6. C. Hoyer, L. Wetzel, D. Prousalis, J. Wagner, F. Jülicher and F. Ellinger, *Heterogeneity in Time Delays between Mutually Synchronized 24 GHz Oscillators*, 2023.
7. C. Hoyer, J. Wagner and F. Ellinger, *Phase Noise in Networks of Mutual Synchronized Spatially Distributed 24-GHz PLLs*, IEEE Trans. Microw. Theory Techn., 2023. https://doi.org/10.1109/TMTT.2023.3300180
8. C. Hoyer, F. A. Dürrwald, F. Protze, J. Wagner, T. Meister and F. Ellinger, *Self-Organized Synchronization of Mutually Coupled Spatially Distributed 60-GHz PLLs*, IEEE I2MTC, 2024. https://doi.org/10.1109/I2MTC60896.2024.10560789
9. C. Hoyer, J. Wagner and F. Ellinger, *Impact of Frequency Heterogeneity on Mutually Synchronized Spatially Distributed 24 GHz PLLs*, IEEE Open J. Circuits Syst., vol. 5, 2024. https://doi.org/10.1109/OJCAS.2024.3396336
