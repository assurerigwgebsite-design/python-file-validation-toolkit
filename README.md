# Python File Validation Toolkit

A small, dependency-free Python library for basic validation of files received by applications. It checks file size, allowed extensions, empty files, and selected binary file signatures.

> **Security note:** This toolkit is a starting point, not a complete malware scanner or a guarantee that a file is safe. For production uploads, also use server-generated storage names, store files outside the web root, enforce authentication and authorization, apply rate limits, scan with an appropriate malware-scanning service, and parse files with maintained libraries in a restricted environment.

## Features

- Allowed-extension checks
- Maximum file-size checks
- Empty-file detection
- Signature checks for PDF, PNG, JPEG, GIF, and ZIP-based Office formats
- Conservative filename sanitization helper
- Structured validation results
- Automated tests with pytest
- No runtime dependencies

## Requirements

- Python 3.9 or newer

## Install for development

Clone the repository, then run:

```bash
python -m venv .venv
```

Activate the environment:

```bash
# macOS / Linux
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1
```

Install the package and test tools:

```bash
python -m pip install -e ".[dev]"
```

## Quick start

```python
from file_validation_toolkit import validate_file

result = validate_file(
    "uploads/report.pdf",
    allowed_extensions={".pdf", ".png", ".jpg"},
    max_size_bytes=5 * 1024 * 1024,
)

if result.valid:
    print("File passed the configured checks.")
else:
    print("Rejected:", result.errors)

print(result.to_dict())
```

## Filename helper

```python
from file_validation_toolkit import sanitize_filename

safe_display_name = sanitize_filename("../../quarterly report?.pdf")
print(safe_display_name)
```

Do not rely on a sanitized user-provided filename as a unique storage path. Generate a random server-side storage name instead.

## Run tests

```bash
python -m pytest
```

## Current limitations

- Signature checks are implemented only for selected formats.
- Text files do not have a reliable magic signature check.
- ZIP signatures do not prove that a DOCX/XLSX/PPTX file is structurally valid.
- MIME types are inferred from the filename and are informational only.
- The library does not inspect archives for path traversal, decompression bombs, malware, or embedded active content.
- The library validates a path on disk; web frameworks should enforce request-size limits while streaming uploads, before writing large files to disk.

Contributions, bug reports, and security-focused improvements are welcome. Please do not include sensitive files or credentials in issues.

## License

MIT. See [LICENSE](LICENSE).
