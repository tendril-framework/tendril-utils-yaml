"""Check a built pure Python distribution before a tagged release."""

import os
import re
import tarfile
import tomllib
from email.parser import BytesParser
from pathlib import Path
from zipfile import ZipFile


def check_release(tag: str, directory: Path) -> None:
    if not re.fullmatch(
        r"v(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)", tag
    ):
        raise SystemExit("Expected vX.Y.Z")
    (wheel,) = directory.glob("*.whl")
    (source,) = directory.glob("*.tar.gz")
    with ZipFile(wheel) as archive:
        paths = archive.namelist()
        (metadata,) = [p for p in paths if p.endswith(".dist-info/METADATA")]
        wheel_info = archive.read(metadata)
        if "tendril/__init__.py" in paths:
            raise SystemExit("Shared namespace must stay implicit")
        if not any(
            p.startswith("tendril/") and p.endswith(".py") and archive.read(p).strip()
            for p in paths
        ):
            raise SystemExit("No Python modules in wheel")
    with tarfile.open(source) as tree:
        (info,) = [
            p for p in tree.getnames() if p.count("/") == 1 and p.endswith("/PKG-INFO")
        ]
        stream = tree.extractfile(info)
        if stream is None:
            raise SystemExit("Missing sdist metadata")
        source_info = stream.read()
    name = tomllib.loads(Path("pyproject.toml").read_text("utf-8"))["project"]["name"]
    for data in (source_info, wheel_info):
        record = BytesParser().parsebytes(data)
        if record["Name"] != name or record["Version"] != tag[1:]:
            raise SystemExit("Distribution name or version does not match release")


if __name__ == "__main__":
    check_release(os.environ["GITHUB_REF_NAME"], Path("dist"))
