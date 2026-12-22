Mutual Synchronization Examples
===============================

Delay sweep, Nyquist plot, transient and initial phase of two coupled PLLs
--------------------------------------------------------------------------

.. list-table::

    * - .. image:: ../img/mutualsync/DelaySweep.png
           :width: 400
      - .. image:: ../img/mutualsync/Nyquist.png
           :width: 400
    * - .. image:: ../img/mutualsync/Transient.png
           :width: 400
      - .. image:: ../img/mutualsync/InitialPhaseTime.png
           :width: 400
    * - .. image:: ../img/mutualsync/InitialPhaseFreq.png
           :width: 400
      - .. image:: ../img/mutualsync/Chain4Frequency.png
           :width: 400
    * - .. image:: ../img/mutualsync/Chain4Phase.png
           :width: 400
      -

.. literalinclude:: ../../../examples/mutualsync/mutualsync_basic.py
   :language: python
   :linenos:

Nyquist plot for long delays:

.. literalinclude:: ../../../examples/mutualsync/mutualsync_nyquist.py
   :language: python
   :linenos:

Time series simulation, transient and initial phase sweep:

.. literalinclude:: ../../../examples/mutualsync/mutualsync_timeseries.py
   :language: python
   :linenos:

Time series simulation of four PLLs in a chain:

.. literalinclude:: ../../../examples/mutualsync/mutualsync_timeseries_chain4.py
   :language: python
   :linenos:
