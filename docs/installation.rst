Installation
============

Use Python 3.12 or newer. From a Git checkout with version history run

.. code-block:: console

   $ python -m pip install .
   $ python -c "from tendril.utils.files import yml; print(yml.__file__)"

PyYAML is the only runtime dependency. No Tendril instance directory is needed.
To verify a checkout independently, run ``tox -e py``. The test environment
installs a wheel and runs outside the source tree.
