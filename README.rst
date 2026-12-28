YAML utilities for Tendril
==========================

Load a trusted YAML document from one file or compose it from ordered fragments.
The distribution requires Python 3.12+ and PyYAML. It works independently of
Tendril instance configuration.

.. code-block:: python

   from tendril.utils.files import yml

   project = yml.load("project.yaml")

The loader reads the base file first, then visits files in ``project.d/`` in
lexicographic order. A subdirectory named ``tests.d/`` contributes to the
``tests`` key. See ``docs/usage.rst`` for an example and migration notes.

Use only trusted input and trusted symlink targets. The loader retains
PyYAML's general-purpose constructors.

To test a Git checkout, install ``tox`` and ``tox-uv`` in your development
environment and run ``tox``. See ``CONTRIBUTING.md`` for individual checks.

Copyright 2015–2026 Chintalagiri Shashank. AGPL-3.0-or-later.
