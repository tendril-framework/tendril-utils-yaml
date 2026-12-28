Compose a project
=================

.. warning::

   Use trusted files, streams and symlink targets only. The PyYAML loader
   supports Python object construction. A symlink can lead outside the project.

Start with ``project.yaml`` containing the following mapping.

.. code-block:: yaml

   name: Bench controller
   tests: [power]

Create ``project.d/tests.d/10_basic_tests.yml`` with the first group.

.. code-block:: yaml

   - continuity
   - polarity

Add ``project.d/tests.d/20_advanced tests.yml`` with the second group.

.. code-block:: yaml

   - communication

Load the project from its parent directory.

.. code-block:: python

   from tendril.utils.files import yml

   project = yml.load("project.yaml")
   assert isinstance(project, dict)
   assert project["tests"] == ["power", "continuity", "polarity", "communication"]

The base file is optional if fragments exist. The loader processes it first,
then walks ``project.d`` depth first. Files and subdirectories at each level
share a lexicographic order. Zero-pad numeric prefixes. Both ``.yml`` and
``.yaml`` files contribute values. Each nested ``name.d`` adds the key
``name``. Ordinary subdirectories are ignored. A directory can be linked under
multiple keys. A link back to an ancestor raises ``YamlReaderError``.

Mappings merge by key. Lists extend in order. Later scalars replace earlier
scalars. Mixing these three shapes at the same key raises ``YamlReaderError``.
Use a one-item list for a single test. Empty documents parse as ``None``.

Migrating existing files
------------------------

Rename ``project.yaml.d`` to ``project.d``. The old directory name causes
an explicit error. Replace ``method="concat"`` with the default merge mode.
Each fragment must parse independently. Keep YAML anchors and aliases in the
same document. Use ``load_yamls`` when you need an explicit sequence of files
without automatic directory discovery.
