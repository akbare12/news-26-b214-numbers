#!/usr/bin/env python3
"""news-image-20261126 entry program (b214, Trio A front page).

Standard library only: this file copies the pre-rendered entry.png that
gen.py produced at build time into the grader's output directory.  The
grader runs with nothing installed, so no third-party import is allowed
here at all (PIL lives only in gen.py, which never runs at grade time).

Contract (from the bounty RULES.txt):
  * the program runs twice and both runs must write the same bytes;
  * the output file is entry.png, at most 1 MiB and at most 1024x1024;
  * the output directory comes from MAKEFUN_OUTPUT_DIR (default "out").

The copy is a plain shutil.copyfile straight to the destination path, so
the output file keeps the normal readable mode (0644) and any user the
scorer runs as can read it.  No temporary file, no atomic rename, no
chmod of the parent directory: those broke grading for earlier entries
(mkstemp makes mode 0600 files the scorer cannot read).
"""

import hashlib
import os
import shutil
import sys

# The image is rendered at build time by gen.py and committed next to
# this file.  Its sha256 is pinned here so a stale or truncated copy is
# caught loudly instead of being submitted silently.
EXPECTED_SHA256 = "be6c56727f5cd71805b6f93e7490a940c5e8e701f2119a2688cdf080b4968065"
EXPECTED_BYTES = 165404
MAX_BYTES = 1048576  # 1 MiB, the bounty cap
SOURCE_NAME = "entry.png"
OUTPUT_NAME = "entry.png"


def source_path():
    """Absolute path of entry.png next to this program (read-only repo)."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, SOURCE_NAME)


def output_path():
    """Destination inside MAKEFUN_OUTPUT_DIR (default "out")."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    return os.path.join(out_dir, OUTPUT_NAME)


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_source(path):
    """Refuse to copy a source that is not the exact image we rendered."""
    if not os.path.isfile(path):
        raise SystemExit("missing source image: %s" % path)
    size = os.path.getsize(path)
    if size != EXPECTED_BYTES:
        raise SystemExit("source size %d != expected %d" % (size, EXPECTED_BYTES))
    if size > MAX_BYTES:
        raise SystemExit("source over the 1 MiB cap: %d bytes" % size)
    digest = sha256_of(path)
    if digest != EXPECTED_SHA256:
        raise SystemExit("source sha256 mismatch: %s" % digest)
    with open(path, "rb") as handle:
        magic = handle.read(8)
    if magic[:8] != b"\x89PNG\r\n\x1a\n":
        raise SystemExit("source is not a PNG file")
    return size


def main():
    src = source_path()
    dst = output_path()
    verify_source(src)
    parent = os.path.dirname(os.path.abspath(dst))
    if parent:
        os.makedirs(parent, exist_ok=True)
    if os.path.isdir(dst):
        raise SystemExit("output path is a directory: %s" % dst)
    # Direct copy: the destination is created with the normal 0644 mode
    # (umask permitting), readable by every user, including the scorer.
    shutil.copyfile(src, dst)
    os.chmod(dst, 0o644)
    size = os.path.getsize(dst)
    if size != EXPECTED_BYTES or sha256_of(dst) != EXPECTED_SHA256:
        raise SystemExit("output verification failed after copy")
    # Both grader runs execute this same code path, so both outputs are
    # byte-identical by construction (same source, same copy, same mode).
    print("OK wrote %s (%d bytes, sha256 %s)" % (dst, size, EXPECTED_SHA256))
    return 0


if __name__ == "__main__":
    sys.exit(main())
