# Copyright (C) 2016 Chintalagiri Shashank
#
# This file is part of tendril.
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU Affero General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU Affero General Public License for more details.
#
# You should have received a copy of the GNU Affero General Public License
# along with this program.  If not, see <http://www.gnu.org/licenses/>.

"""Read and compose trusted YAML files, or serialize a Python value."""

import errno
import stat
from collections.abc import Iterable, Iterator
from pathlib import Path
from typing import IO, Any

from yaml import dump as odump
from yaml import load as oload

try:
    from yaml import CDumper as Dumper
    from yaml import CLoader as Loader
except ImportError:
    from yaml import Dumper, Loader


class YamlReaderError(Exception):
    """Incompatible fragments, a directory cycle or an obsolete directory name."""


def data_merge(a: object, b: object) -> object:
    """Merge compatible YAML values, updating the first collection in place."""
    if isinstance(a, dict) and isinstance(b, dict):
        for key, value in b.items():
            try:
                a[key] = data_merge(a[key], value) if key in a else value
            except YamlReaderError as exc:
                raise YamlReaderError(f"At key {key!r}: {exc}") from exc
        return a
    if isinstance(a, list) and isinstance(b, list):
        a.extend(b)
        return a
    if isinstance(a, (dict, list)) or isinstance(b, (dict, list)):
        raise YamlReaderError(
            f"Cannot merge {type(b).__name__} into {type(a).__name__}"
        )
    return b


def _parts(
    folder: Path,
    keys: tuple[str, ...] = (),
    ancestors: frozenset[tuple[int, int]] = frozenset(),
) -> Iterator[tuple[Path, tuple[str, ...]]]:
    try:
        info = folder.stat()  # Follow symlinks, keeping the link name for the YAML key.
    except (FileNotFoundError, NotADirectoryError):
        return
    except OSError as exc:
        if exc.errno == errno.ELOOP:
            raise YamlReaderError(f"Cannot resolve symlink chain at {folder}") from exc
        raise
    if not stat.S_ISDIR(info.st_mode):
        return

    identity = (info.st_dev, info.st_ino)
    if identity in ancestors:
        raise YamlReaderError(f"Directory cycle at {folder}")

    # Each branch may reuse a directory visited by a sibling.
    branch = ancestors | {identity}
    for entry in sorted(folder.iterdir()):
        if entry.suffix == ".d":
            yield from _parts(entry, keys + (entry.stem,), branch)
        elif entry.suffix in {".yaml", ".yml"} and entry.is_file():
            yield entry, keys


def _merge_files(parts: Iterable[tuple[Path, tuple[str, ...]]]) -> object:
    result = None
    for index, (path, keys) in enumerate(parts):
        with path.open("rb") as stream:
            value = oload(stream, Loader=Loader)
        for key in reversed(keys):
            value = {key: value}
        try:
            result = data_merge(result, value) if index else value
        except YamlReaderError as exc:
            raise YamlReaderError(f"{path}: {exc}") from exc
    return result


def load_yamls(filepaths: Iterable[str | Path]) -> object:
    """Merge explicit files in the supplied order, without directory discovery."""
    return _merge_files((Path(path), ()) for path in filepaths)


def load(f: str | Path | IO[Any], method: str = "merge") -> object:
    """Load a trusted stream or a path with optional sibling .d fragments."""
    if method != "merge":
        raise ValueError("Only merge is supported. Use independently valid YAML files.")
    if not isinstance(f, (str, Path)):
        return oload(f, Loader=Loader)

    path = Path(f)
    folder = (
        path.with_suffix(".d")
        if path.suffix in {".yaml", ".yml"}
        else Path(f"{path}.d")
    )
    old = Path(f"{path}.d")
    if old != folder and old.is_dir():
        raise YamlReaderError(f"Move fragments from {old} to {folder}")
    parts: list[tuple[Path, tuple[str, ...]]] = [(path, ())] if path.is_file() else []
    parts.extend(_parts(folder))
    if not parts:
        raise FileNotFoundError(f"No YAML found at {path} or in {folder}")
    return _merge_files(parts)


def dump(
    data: object, f: IO[Any] | None = None, **kwargs: object
) -> str | bytes | None:
    """Serialize with PyYAML. Return the output, or write to f and return None."""
    return odump(data, stream=f, Dumper=Dumper, **kwargs)
