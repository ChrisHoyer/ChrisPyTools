Installation & Usage Guide
**************************

Installation
============

To install `chrispytools`, use the following command:

.. code-block:: bash

    pip install chrispytools

Dependencies  
--------------

The following dependencies are automatically installed with `chrispytools`:

.. list-table::
    :header-rows: 1

    * - Dependency
      - Minimum version
      - Used for
    * - Python
      - 3.8
      -
    * - `numpy`
      - 1.21
      - math
    * - `matplotlib`
      - 3.6
      - rendering plots
    * - `scipy`
      - 1.7
      - curve fitting, root finding
    * - `sympy`
      - 1.12
      - control theory

Optional dependency, installed with ``pip install chrispytools[rf]``:

.. list-table::
    :header-rows: 1

    * - Dependency
      - Minimum version
      - Used for
    * - `scikit-rf`
      - 1.9
      - reading Touchstone files (`ads.ImportS2P`, RF conversion in `utils`)

From the Python standard library `ast` and `re` are used. The package `cycler`
is installed together with `matplotlib`.


Usage
======


