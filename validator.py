"""Basic, dependency-free file validation helpers.

This module checks size, extension, emptiness, and selected file signatures.
It does not prove that a file is harmless or fully parse/validate its contents.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import mimetypes
import re
from typing import Iterable, Optional


_SIGNATURES = {
    ".pdf": ((b"%PDF-", 0),),
    ".png": ((b"\x89PNG\r\n\x1a\n", 0),),
    ".jpg": ((b"\xff\xd8\xff", 0),),
    ".jpeg": ((b"\xff\xd8\xff", 0),),
    ".gif": ((b"GIF87a", 0), (b"GIF89a", 0)),
    ".zip": ((b"PK\x03\x04", 0), (b"PK\x05\x06", 0), (b"PK\x07\x08", 0)),
    ".docx": ((b"PK\x03\x04", 0),),
    ".xlsx": ((b"PK\x03\x04", 0),),
    ".pptx": ((b"PK\x03\x04", 0),),
}


@dataclass(frozen=True)
class ValidationResult:
    """Outcome of validating a file."""

    valid: bool
    filename: str
    size_bytes: int
    extension: str
    detected_mime_type: Optional[str]
    errors: tuple[str, ...]

    def to_dict(self) -> dict:
        """Return a JSON-friendly representation."""
        return {
            "valid": self.valid,
            "filename": self.filename,
            "size_bytes": self.size_bytes,
            "extension": self.extension,
            "detected_mime_type": self.detected_mime_type,
            "errors": list(self.errors),
        }


def sanitize_filename(filename: str) -> str:
    """Return a conservative filename without path components or unsafe chars.

    This is a display/storage-name helper, not a substitute for storing uploads
    under server-generated random names.
    """
    name = str(filename).replace("\\", "/").split("/")[-1]
    name = re.sub(r"[\x00-\x1f\x7f]", "", name)
    name = re.sub(r"[^A-Za-z0-9._ -]", "_", name).strip(" .")
    name = re.sub(r"\s+", "_", name)
    return name[:180] or "uploaded_file"


def _signature_matches(extension: str, header: bytes) -> bool:
    signatures = _SIGNATURES.get(extension)
    if signatures is None:
        return True  # No built-in signature rule for this extension.
    return any(header.startswith(signature) for signature, _offset in signatures)


def validate_file(
    file_path: str | Path,
    *,
    allowed_extensions: Iterable[str] = (".pdf", ".png", ".jpg", ".jpeg", ".gif", ".txt"),
    max_size_bytes: int = 10 * 1024 * 1024,
    verify_signature: bool = True,
) -> ValidationResult:
    """Validate a file on disk and return all detected validation errors.

    Args:
        file_path: Path to an existing file.
        allowed_extensions: Allowed suffixes, with or without leading dots.
        max_size_bytes: Maximum permitted size in bytes (must be non-negative).
        verify_signature: Check known binary formats against their file headers.

    Raises:
        FileNotFoundError: If the path does not exist.
        IsADirectoryError: If the path points to a directory.
        ValueError: If max_size_bytes is negative.
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(path)
    if path.is_dir():
        raise IsADirectoryError(path)
    if max_size_bytes < 0:
        raise ValueError("max_size_bytes must be zero or greater")

    size = path.stat().st_size
    extension = path.suffix.lower()
    normalized_allowed = {
        item.lower() if str(item).startswith(".") else f".{str(item).lower()}"
        for item in allowed_extensions
    }
    errors: list[str] = []

    if size == 0:
        errors.append("File is empty.")
    if size > max_size_bytes:
        errors.append(f"File exceeds the maximum size of {max_size_bytes} bytes.")
    if extension not in normalized_allowed:
        errors.append(f"File extension '{extension or '[none]'}' is not allowed.")

    with path.open("rb") as stream:
        header = stream.read(16)

    if verify_signature and extension in _SIGNATURES:
        if not _signature_matches(extension, header):
            errors.append(f"File content does not match the expected {extension} signature.")

    mime_type, _encoding = mimetypes.guess_type(path.name)
    return ValidationResult(
        valid=not errors,
        filename=sanitize_filename(path.name),
        size_bytes=size,
        extension=extension,
        detected_mime_type=mime_type,
        errors=tuple(errors),
    )
