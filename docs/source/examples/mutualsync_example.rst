Mutual Synchronization Examples
===============================

Delay sweep of two coupled PLLs
-------------------------------

.. list-table::

    * - .. image:: ../img/mutualsync/DelaySweep.png
           :width: 400

.. literalinclude:: ../../../examples/mutualsync/mutualsync_basic.py
   :language: python
   :linenos:

Nyquist plot for long delays
----------------------------

.. list-table::

    * - .. image:: ../img/mutualsync/Nyquist.png
           :width: 400

.. literalinclude:: ../../../examples/mutualsync/mutualsync_nyquist.py
   :language: python
   :linenos:

Time series, transient and initial phase sweep
----------------------------------------------

.. list-table::

    * - .. image:: ../img/mutualsync/Transient.png
           :width: 400
      - .. image:: ../img/mutualsync/InitialPhaseTime.png
           :width: 400
    * - .. image:: ../img/mutualsync/InitialPhaseFreq.png
           :width: 400
      -

.. literalinclude:: ../../../examples/mutualsync/mutualsync_timeseries.py
   :language: python
   :linenos:

Time series of four PLLs in a chain
-----------------------------------

.. list-table::

    * - .. image:: ../img/mutualsync/Chain4Phase.png
           :width: 400
      - .. image:: ../img/mutualsync/Chain4Frequency.png
           :width: 400

.. literalinclude:: ../../../examples/mutualsync/mutualsync_timeseries_chain4.py
   :language: python
   :linenos:

Delay sweep and time series of three PLLs in a ring
---------------------------------------------------

.. list-table::

    * - .. image:: ../img/mutualsync/Ring3DelaySweep.png
           :width: 400
      - .. image:: ../img/mutualsync/Ring3Phase.png
           :width: 400

.. literalinclude:: ../../../examples/mutualsync/mutualsync_timeseries_ring3.py
   :language: python
   :linenos:
