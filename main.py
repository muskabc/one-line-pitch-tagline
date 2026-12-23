#!/usr/bin/env python3
"""Write the one-line pitch entry for the make.fun tagline contest.

The gate wants /output/entry.txt to hold UTF-8 text of 1 to 140
characters, not only white space. This program validates its single
line against that gate before writing, then reads the file back and
compares it byte for byte so a short or torn write cannot slip past.
"""

import os
import sys

# The pitch itself: one line, well under the 140-character cap. It
# opens on the image (a bounty hunter armed with a compiler), lands
# the three verbs that are the whole job (builds, ships, cashes),
# names make.fun, and closes on the deadline twist.
TAGLINE = (
    "A bounty hunter with a compiler — my agent builds, ships, and "
    "cashes make.fun bounties before the deadline blinks."
)

MAX_CHARS = 140


def validate(line):
    """Raise ValueError unless the line passes the contest gate."""
    if not line.strip():
        raise ValueError("tagline is blank")
    if "\n" in line or "\r" in line:
        raise ValueError("tagline must be a single line")
    if len(line) > MAX_CHARS:
        raise ValueError(
            "tagline is %d characters, cap is %d" % (len(line), MAX_CHARS)
        )
    if "  " in line or line != line.strip():
        raise ValueError("tagline has stray spacing")
    if "make.fun" not in line:
        raise ValueError("tagline must name make.fun, the pitch's subject")
    words = line.replace("—", " ").split()
    if not 8 <= len(words) <= 30:
        raise ValueError("tagline word count %d is off-pitch" % len(words))
    line.encode("utf-8")  # raises if not encodable as UTF-8
    return line


def output_path():
    """Where the entry goes: /output by default, overridable locally."""
    directory = os.environ.get("ENTRY_OUTPUT_DIR", "/output")
    return os.path.join(directory, "entry.txt")


def write_entry(path, line):
    """Write the line atomically-ish and verify it by reading it back."""
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    payload = line.encode("utf-8")
    tmp_path = path + ".tmp"
    with open(tmp_path, "wb") as handle:
        handle.write(payload)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(tmp_path, path)
    try:
        os.chmod(path, 0o644)
    except OSError:
        pass  # best effort: the scorer may own the directory
    with open(path, "rb") as handle:
        written = handle.read()
    if written != payload:
        raise IOError("read-back mismatch: wrote %r, read %r" % (payload, written))
    return len(payload)


def main():
    line = validate(TAGLINE)
    path = output_path()
    size = write_entry(path, line)
    print("wrote %s (%d characters, %d bytes)" % (path, len(line), size))
    return 0


if __name__ == "__main__":
    sys.exit(main())
