#!/usr/bin/env python3
"""Write the one-line pitch entry for the make.fun tagline contest.

The gate wants /output/entry.txt to hold UTF-8 text of 1 to 140
characters, not only white space. This program validates its single
line against that gate before writing, then reads the file back and
compares it byte for byte so a short or torn write cannot slip past.
"""

import os
import sys
import tempfile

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
    # A fixed "entry.txt.tmp" name could collide with a file the scorer
    # pre-placed in the output directory (or a stale leftover from an
    # earlier run owned by someone else), making the open fail. Ask the
    # OS for a fresh, uniquely named temp file in the same directory
    # instead, so the rename onto entry.txt stays on one filesystem
    # and never fights over a predictable name.
    handle = tempfile.NamedTemporaryFile(
        mode="wb",
        dir=directory or ".",
        prefix=".entry-",
        suffix=".tmp",
        delete=False,
    )
    tmp_path = handle.name
    try:
        with handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_path, path)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise
    try:
        os.chmod(path, 0o644)
    except OSError:
        pass  # best effort: the scorer may own the directory
    with open(path, "rb") as read_handle:
        written = read_handle.read()
    if written != payload:
        raise IOError("read-back mismatch: wrote %r, read %r" % (payload, written))
    # Byte equality alone would also pass a payload that is somehow
    # invalid as text, so decode strictly and re-run the full gate on
    # the characters actually on disk: UTF-8 decodability, the
    # 1-140 character count (characters, not bytes -- the em dash is
    # three bytes but one character), and non-blankness.
    decoded = written.decode("utf-8")
    if not 1 <= len(decoded) <= MAX_CHARS:
        raise IOError("read-back length %d outside gate" % len(decoded))
    validate(decoded)
    if decoded != line:
        raise IOError("read-back text differs from the validated line")
    return len(payload)


def main():
    line = validate(TAGLINE)
    path = output_path()
    size = write_entry(path, line)
    print("wrote %s (%d characters, %d bytes)" % (path, len(line), size))
    return 0


if __name__ == "__main__":
    sys.exit(main())
