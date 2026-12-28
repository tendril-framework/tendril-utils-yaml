from io import StringIO
from pathlib import Path

import pytest
from yaml import YAMLError

from tendril.utils.files import yml


def test_dump_round_trip() -> None:
    document = {"tests": ["basic", "advanced"], "enabled": True}
    text = yml.dump(document)
    assert isinstance(text, str)
    assert yml.load(StringIO(text)) == document
    stream = StringIO()
    assert yml.dump(document, stream) is None
    assert yml.load(StringIO(stream.getvalue())) == document


def test_explicit_file_order(tmp_path: Path) -> None:
    first = tmp_path / "z.yml"
    second = tmp_path / "a.yml"
    first.write_text("items: [first]\ncount: 1", encoding="utf-8")
    second.write_text("items: [second]\ncount: 2", encoding="utf-8")
    assert yml.load_yamls([first, second]) == {"items": ["first", "second"], "count": 2}


def test_invalid_yaml() -> None:
    with pytest.raises(YAMLError):
        yml.load(StringIO("items: ["))
