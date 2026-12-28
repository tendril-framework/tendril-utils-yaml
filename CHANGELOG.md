# Changelog

## Unreleased

## 0.3.0 — 2026-12-28

- Require Python 3.12+ and PyYAML. Drop the runtime dependency on tendril-utils-fsutils.
- Build with Hatchling and hatch-vcs and use native shared namespaces.
- Load project.d fragments in filename order, including nested keys and symlinks.
- Replace raw concatenation with independently parsed YAML fragments. Rename
  project.yaml.d to project.d. Mixing mappings, lists and scalars now raises
  YamlReaderError. See docs/usage.rst before migrating existing data.
