# Development

Read AGENTS.md. Use Python 3.12+ and a Git checkout with at least one commit.
Use your existing development environment (for example, pyenv's tendril). Run

```sh
python -m pip install tox tox-uv build twine
tox
python -m build
python -m twine check --strict dist/*
```

Run tox with a specific interpreter using e.g. `tox -e py313`.
The default test environment uses the active Python. See _build/html for the guide.
Keep dependency minimums evidence-based. Avoid pins and speculative caps.
Use comprehensive inline annotations without stubs or py.typed.

The distribution owns tendril.utils.files.yml. Keep the three parent directories
as implicit namespaces. Exercise the public API using the installed wheel and
check the Unreleased notes when behaviour changes.

## Release setup

The owner configures the GitHub pypi environment with required reviewers,
disables administrator bypass and restricts deployments to release tags.
For a solo maintainer allow approval of their own deployments. Protect tag
creation and review workflow changes. Configure PyPI Trusted Publishing for
tendril-framework/tendril-utils-yaml, release.yml, environment pypi.
No PyPI secrets are required. Import this repository in Read the Docs, attach
it to the tendril parent and add the verified documentation URL to metadata.

Move Unreleased notes to a dated version, commit and push a vX.Y.Z tag on
the reviewed commit. Check the validated artifacts before approving deployment.
If required reviewers are unavailable, automated publishing stays blocked.

AI-assisted tools may help with code, documentation and review. Human
maintainers remain responsible for reviewing and accepting contributions.
