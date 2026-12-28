from io import StringIO
from pathlib import Path

import pytest

from tendril.utils.files import yml


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


@pytest.mark.parametrize("base", [True, False])
def test_project(tmp_path: Path, base: bool) -> None:
    project = tmp_path / "project.yaml"
    if base:
        write(project, "tests: [initial]\nmetadata: {version: 1, name: demo}\n")
    folder = tmp_path / "project.d"
    write(folder / "tests.d/20_advanced tests.yml", "- advanced\n")
    write(folder / "tests.d/10_basic_tests.yml", "- basic\n- checks\n")
    write(folder / "metadata.d/10_general.yaml", "version: 2\n")
    write(folder / "metadata.d/owner.d/info.yml", "team: engineering\n")
    write(folder / "tests.d/01_ignore.txt", "- ignored\n")
    result = yml.load(str(project))
    assert isinstance(result, dict)
    assert result["tests"] == (["initial"] if base else []) + [
        "basic",
        "checks",
        "advanced",
    ]
    assert result["metadata"] == {
        **({"name": "demo"} if base else {}),
        "version": 2,
        "owner": {"team": "engineering"},
    }


def test_order_across_files_and_folders(tmp_path: Path) -> None:
    folder = tmp_path / "project.d"
    write(folder / "00_first.yml", "tests: [first]\n")
    write(folder / "tests.d/01.yml", "- middle\n")
    write(folder / "zz_last.yaml", "tests: [last]\n")
    assert yml.load(tmp_path / "project.yml") == {"tests": ["first", "middle", "last"]}


def test_conflict(tmp_path: Path) -> None:
    write(tmp_path / "project.yaml", "tests: {}\n")
    write(tmp_path / "project.d/tests.d/10_basic.yml", "- basic\n")
    with pytest.raises(yml.YamlReaderError, match=r"10_basic.yml.*tests"):
        yml.load(tmp_path / "project.yaml")


def test_previous_directory_name(tmp_path: Path) -> None:
    write(tmp_path / "project.yaml", "name: demo")
    write(tmp_path / "project.yaml.d/01.yml", "name: other")
    with pytest.raises(yml.YamlReaderError, match="project.yaml.d"):
        yml.load(tmp_path / "project.yaml")


def test_stream() -> None:
    assert yml.load(StringIO("name: example")) == {"name": "example"}


def test_concat_is_explicitly_retired() -> None:
    with pytest.raises(ValueError, match="merge"):
        yml.load("project.yaml", method="concat")


def test_missing(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        yml.load(tmp_path / "missing.yaml")


def test_linked_root_and_ordered_fragments(tmp_path: Path) -> None:
    shared = tmp_path / "shared"
    write(shared / "tests.d/20_advanced tests.yml", "- advanced\n")
    write(shared / "tests.d/10_basic.yaml", "- basic\n")
    (tmp_path / "project.d").symlink_to(shared, target_is_directory=True)
    assert yml.load(tmp_path / "project.yaml") == {"tests": ["basic", "advanced"]}


def test_shared_external_directory_under_two_keys(tmp_path: Path) -> None:
    shared = tmp_path / "common"
    write(shared / "01.yaml", "name: demo\n")
    root = tmp_path / "project.d"
    root.mkdir()
    for name in ("left.d", "right.d"):
        (root / name).symlink_to("../common", target_is_directory=True)
    result = yml.load(tmp_path / "project.yaml")
    assert isinstance(result, dict)
    assert result == {"left": {"name": "demo"}, "right": {"name": "demo"}}
    assert result["left"] is not result["right"]


def test_sibling_link(tmp_path: Path) -> None:
    root = tmp_path / "project.d"
    write(root / "original.d/01.yaml", "- item\n")
    (root / "alias.d").symlink_to("original.d", target_is_directory=True)
    assert yml.load(tmp_path / "project.yml") == {
        "alias": ["item"],
        "original": ["item"],
    }


@pytest.mark.parametrize("target", [".", ".."])
def test_directory_cycle(tmp_path: Path, target: str) -> None:
    child = tmp_path / "project.d/inner.d"
    child.mkdir(parents=True)
    (child / "loop.d").symlink_to(target, target_is_directory=True)
    with pytest.raises(yml.YamlReaderError, match=r"Directory cycle.*inner\.d/loop\.d"):
        yml.load(tmp_path / "project.yaml")


def test_circular_symlink_chain(tmp_path: Path) -> None:
    (tmp_path / "project.d").symlink_to("other.d", target_is_directory=True)
    (tmp_path / "other.d").symlink_to("project.d", target_is_directory=True)
    with pytest.raises(yml.YamlReaderError, match=r"symlink chain.*project\.d"):
        yml.load(tmp_path / "project.yaml")
