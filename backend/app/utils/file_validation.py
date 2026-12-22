import hashlib
import os
import re
import uuid
from typing import Tuple

ALLOWED_EXTENSIONS = {".pdf", ".txt", ".csv", ".xlsx", ".docx", ".json"}
MAX_FILE_SIZE_BYTES = 25 * 1024 * 1024  # 25 MB per file, matches typical free-tier disk limits


class FileValidationError(ValueError):
    pass


def sanitize_filename(filename: str) -> str:
    """Strip directory components and disallowed characters to prevent path traversal."""
    name = filename.replace("\x00", "")
    name = name.replace("\\", "/")  # normalize Windows-style separators too
    name = os.path.basename(name)
    name = re.sub(r"[^A-Za-z0-9._-]", "_", name)
    name = name.strip().lstrip(".")  # no leading dots (hidden files / '..' remnants)
    if not name:
        name = "unnamed_file"
    return name


def validate_extension(filename: str) -> str:
    ext = os.path.splitext(filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise FileValidationError(
            f"Unsupported file type '{ext}'. Allowed: {', '.join(sorted(ALLOWED_EXTENSIONS))}"
        )
    return ext


def validate_size(size_bytes: int):
    if size_bytes <= 0:
        raise FileValidationError("File is empty.")
    if size_bytes > MAX_FILE_SIZE_BYTES:
        raise FileValidationError(
            f"File exceeds max size of {MAX_FILE_SIZE_BYTES // (1024 * 1024)} MB."
        )


def hash_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def new_doc_id() -> str:
    return uuid.uuid4().hex


def safe_destination(upload_dir: str, doc_id: str, filename: str) -> Tuple[str, str]:
    """Returns (safe_filename, absolute_path) confined to upload_dir."""
    safe_name = sanitize_filename(filename)
    dest_name = f"{doc_id}_{safe_name}"
    dest_path = os.path.abspath(os.path.join(upload_dir, dest_name))
    if not dest_path.startswith(os.path.abspath(upload_dir) + os.sep):
        raise FileValidationError("Invalid destination path.")
    return safe_name, dest_path
