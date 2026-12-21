import pytest

from openabf import ABF, AbfError, AbfFormatError, UnsupportedAbfError


def test_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        ABF(tmp_path / "nope.abf")


def test_directory(tmp_path):
    with pytest.raises(ValueError, match="folder"):
        ABF(tmp_path)


def test_not_abf(tmp_path):
    path = tmp_path / "junk.abf"
    path.write_bytes(b"x" * 2048)
    with pytest.raises(AbfFormatError, match="Not an ABF file"):
        ABF(path)


def test_too_short(tmp_path):
    path = tmp_path / "short.abf"
    path.write_bytes(b"ABF2")
    with pytest.raises(AbfFormatError, match="too short"):
        ABF(path)


def test_abf1_is_unsupported(tmp_path):
    path = tmp_path / "old.abf"
    path.write_bytes(b"ABF " + b"\x00" * 2044)
    with pytest.raises(UnsupportedAbfError, match="ABF1"):
        ABF(path)


def test_truncated_data(abf_path):
    raw = abf_path.read_bytes()
    abf_path.write_bytes(raw[:-1000])
    with pytest.raises(AbfFormatError, match="truncated"):
        ABF(abf_path)


def test_empty_sections(tmp_path):
    path = tmp_path / "empty.abf"
    path.write_bytes(b"ABF2" + b"\x00" * 508)
    with pytest.raises(AbfFormatError, match="no protocol"):
        ABF(path)


def test_error_hierarchy():
    assert issubclass(AbfFormatError, AbfError)
    assert issubclass(UnsupportedAbfError, AbfError)
