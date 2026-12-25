from pathlib import Path

import pytest

from file_validation_toolkit import sanitize_filename, validate_file


def test_valid_pdf(tmp_path: Path):
    file_path = tmp_path / "report.pdf"
    file_path.write_bytes(b"%PDF-1.7 sample")
    result = validate_file(file_path)
    assert result.valid is True
    assert result.errors == ()
    assert result.extension == ".pdf"


def test_rejects_wrong_signature(tmp_path: Path):
    file_path = tmp_path / "fake.pdf"
    file_path.write_text("not a pdf", encoding="utf-8")
    result = validate_file(file_path)
    assert result.valid is False
    assert any("signature" in error for error in result.errors)


def test_rejects_disallowed_extension(tmp_path: Path):
    file_path = tmp_path / "script.exe"
    file_path.write_bytes(b"MZ")
    result = validate_file(file_path)
    assert result.valid is False
    assert any("not allowed" in error for error in result.errors)


def test_rejects_oversized_file(tmp_path: Path):
    file_path = tmp_path / "small.txt"
    file_path.write_bytes(b"12345")
    result = validate_file(file_path, max_size_bytes=4)
    assert result.valid is False
    assert any("maximum size" in error for error in result.errors)


def test_rejects_empty_file(tmp_path: Path):
    file_path = tmp_path / "empty.txt"
    file_path.write_bytes(b"")
    result = validate_file(file_path)
    assert result.valid is False
    assert "File is empty." in result.errors


def test_sanitize_filename_removes_path_and_unsafe_chars():
    assert sanitize_filename("../../my report?.pdf") == "my_report_.pdf"


def test_missing_file_raises(tmp_path: Path):
    with pytest.raises(FileNotFoundError):
        validate_file(tmp_path / "missing.pdf")


def test_negative_limit_raises(tmp_path: Path):
    file_path = tmp_path / "a.txt"
    file_path.write_text("a", encoding="utf-8")
    with pytest.raises(ValueError):
        validate_file(file_path, max_size_bytes=-1)
