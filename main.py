#!/usr/bin/env python3
"""Emit the Friday force-push excuse entry (standard library only)."""

import os
from pathlib import Path

LINE = (
    "Sorry, I force-pushed to main on Friday: 'never deploy on Friday' "
    "fell outside my context window, but 'ship it' was pinned at 99% confidence."
)
MAX_CHARS = 160


def check(payload: str) -> None:
    """Reject anything that breaks the one-line, length-capped gate."""
    if not payload.endswith("\n") or payload.endswith("\n\n"):
        raise ValueError("payload must end with exactly one newline")
    if not 1 < len(payload) <= MAX_CHARS:
        raise ValueError(f"payload is {len(payload)} chars, limit is {MAX_CHARS}")
    body = payload[:-1]
    if "\n" in body or "\r" in body:
        raise ValueError("payload must stay on a single line")
    if not body.strip():
        raise ValueError("payload must not be blank")
    # Plain ASCII keeps the character count identical to the byte count,
    # so the 160-char gate cannot be passed in chars but failed in bytes.
    if not body.isascii() or not body.isprintable():
        raise ValueError("payload must be printable ASCII")
    if not body.endswith("."):
        raise ValueError("payload must end with a full stop")


def destination() -> Path:
    """Resolve where entry.txt belongs for this run."""
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if configured:
        folder = Path(configured)
        folder.mkdir(parents=True, exist_ok=True)
        return folder / "entry.txt"
    if Path("/output").is_dir():
        return Path("/output/entry.txt")
    return Path.cwd() / "entry.txt"


def main() -> None:
    payload = LINE + "\n"
    check(payload)
    encoded = payload.encode("utf-8")
    target = destination()
    target.write_bytes(encoded)
    # Read back as raw bytes: comparing decoded text alone could hide a
    # stray carriage return or a truncated final newline.
    on_disk = target.read_bytes()
    if on_disk != encoded:
        raise RuntimeError(f"read-back mismatch for {target}")
    check(on_disk.decode("utf-8"))
    print(LINE)


if __name__ == "__main__":
    main()
