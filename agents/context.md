# YAML utilities

The distribution tendril-utils-yaml owns tendril.utils.files.yml. Its parents
are shared namespaces. It has no instance bootstrap or plugin registration.
Preserve the public import, deterministic order, stream behaviour and branch-local
cycle detection. Review loader trust assumptions before changing constructors.

See docs/usage.rst, docs/api.rst and tests/test_composition.py. The consumer tests
in tests/test_distribution.py and tests/test_public_api.py exercise an installed wheel.
Caller-side discovery in tendril-utils-core is outside this package.
