Public API
==========

.. automodule:: tendril.utils.files.yml

.. currentmodule:: tendril.utils.files.yml

.. autofunction:: load

   A string is a path. Pass a readable stream for in-memory YAML.
   Missing inputs raise ``FileNotFoundError``. Malformed documents raise a
   PyYAML error. The only supported method is ``merge``.

.. autofunction:: load_yamls

   An empty iterable returns ``None``.

.. autofunction:: data_merge

   A conflict can leave earlier changes in the first collection.
   Copy inputs first if you need to preserve them.

.. autofunction:: dump

.. autoexception:: YamlReaderError
