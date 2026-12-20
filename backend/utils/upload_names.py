"""Normalize untrusted upload names before storing them in the database."""
from pathlib import PureWindowsPath


def resume_display_name(filename: str | None) -> str:
    # Browser uploads normally contain just a basename, but arbitrary clients
    # can send Windows or POSIX paths. Never retain the user's directory path.
    name = PureWindowsPath(filename or "").name
    name = "".join(ch for ch in name if ch.isprintable()).strip()
    if name in ("", ".", ".."):
        return "resume.pdf"
    # Bound stored metadata without cutting off the .pdf suffix.
    if len(name) > 255:
        if name.lower().endswith(".pdf"):
            name = name[:251] + name[-4:]
        else:
            name = name[:255]
    return name
