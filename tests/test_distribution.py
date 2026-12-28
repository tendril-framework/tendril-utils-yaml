from importlib.metadata import distribution
from pathlib import Path

from tendril.utils.files import yml


def test_installed_distribution() -> None:
    dist = distribution("tendril-utils-yaml")
    assert dist.version
    files = {path.as_posix() for path in dist.files or ()}
    module = "tendril/utils/files/yml.py"
    assert module in files
    assert Path(yml.__file__).resolve() == Path(str(dist.locate_file(module))).resolve()
    for prefix in ("tendril", "tendril/utils", "tendril/utils/files"):
        assert f"{prefix}/__init__.py" not in files
    assert not any(path.endswith("/.gitkeep") for path in files)
