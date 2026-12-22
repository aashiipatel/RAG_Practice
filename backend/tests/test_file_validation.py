import pytest

from backend.app.utils.file_validation import (
    FileValidationError,
    sanitize_filename,
    validate_extension,
    validate_size,
    safe_destination,
)


def test_sanitize_filename_strips_path_traversal():
    assert sanitize_filename("../../etc/passwd") == "passwd"
    assert sanitize_filename("..\\..\\windows\\system32\\config") == "config"


def test_sanitize_filename_strips_special_chars():
    assert sanitize_filename("my report (final)!.txt") == "my_report__final__.txt"


def test_validate_extension_accepts_supported():
    assert validate_extension("doc.pdf") == ".pdf"
    assert validate_extension("doc.DOCX") == ".docx"


def test_validate_extension_rejects_unsupported():
    with pytest.raises(FileValidationError):
        validate_extension("script.exe")


def test_validate_size_rejects_empty_and_oversized():
    with pytest.raises(FileValidationError):
        validate_size(0)
    with pytest.raises(FileValidationError):
        validate_size(100 * 1024 * 1024)


def test_safe_destination_confined_to_upload_dir(tmp_path):
    upload_dir = str(tmp_path / "uploads")
    name, dest = safe_destination(upload_dir, "abc123", "../../../etc/passwd")
    assert dest.startswith(str(tmp_path.resolve()) + "/uploads") or dest.startswith(
        str((tmp_path / "uploads").resolve())
    )
    assert ".." not in dest
