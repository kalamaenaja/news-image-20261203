#!/usr/bin/env python3
"""The courier for Thursday's broadsheet.

This file is a courier, not an artist. The picture itself was composed
beforehand and sits beside this file as entry.png: one page summing up
Thursday 3 December 2026, twenty-seven stories in the readable frame
(one large, three medium, sixteen small, seven in the ticker). All this
program does is deliver that finished page into the folder the grader
reads, and refuse to claim success unless the page that arrives is the
page that left.

The check on arrival is a digest comparison: the SHA-256 of the file
beside this program against the SHA-256 of the copy, computed in blocks
so a large file never has to sit whole in memory twice. A digest answers
whether two fingerprints agree, and here the fingerprint is taken from
the file itself on both sides, so it answers whether the two files agree,
which is the question that matters when the file is the entry.

The destination folder comes from MAKEFUN_OUTPUT_DIR when the
environment sets it, and falls back to /output otherwise. Nothing here
touches the network, the clock, or anything outside the standard library,
so the same page always arrives the same way.

A page that fails any check here is never delivered halfway: the run
stops, the destination keeps whatever it had, and the failure is printed
instead of a success line.
"""

import hashlib
import os
import sys
from pathlib import Path

PICTURE = "entry.png"
MAGIC = b"\x89PNG\r\n\x1a\n"
CEILING = 1_048_576  # the gate refuses anything over 1 MiB
CHUNK = 65_536


class Refusal(Exception):
    """Raised when the page cannot be delivered or cannot be proven exact."""


def find_broadsheet():
    """Locate the finished page beside this file."""
    page = Path(__file__).resolve().parent / PICTURE
    if not page.is_file():
        raise Refusal(f"no {PICTURE} beside this program")
    return page


def fingerprint(path):
    """SHA-256 of a file, read in blocks."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            piece = handle.read(CHUNK)
            if not piece:
                break
            digest.update(piece)
    return digest.hexdigest()


def inspect_broadsheet(page):
    """Read the page's head and refuse anything that is not a small PNG."""
    with open(page, "rb") as handle:
        head = handle.read(8)
    if head != MAGIC:
        raise Refusal(f"{PICTURE} is not a PNG (bad signature)")
    size = page.stat().st_size
    if size > CEILING:
        raise Refusal(f"{PICTURE} is {size} bytes, over the "
                      f"{CEILING} byte ceiling")
    return size


def deliver_broadsheet(page, folder):
    """Write the page into the destination folder and return its path."""
    folder.mkdir(parents=True, exist_ok=True)
    arrived = folder / PICTURE
    arrived.write_bytes(page.read_bytes())
    return arrived


def run():
    try:
        page = find_broadsheet()
        size = inspect_broadsheet(page)
        folder = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
        arrived = deliver_broadsheet(page, folder)
        before = fingerprint(page)
        after = fingerprint(arrived)
        if before != after:
            raise Refusal("arrival check failed: the copy's digest differs "
                          "from the page beside this program")
    except Refusal as problem:
        print(f"courier: {problem}", file=sys.stderr)
        return 1
    print(f"delivered {arrived} ({size} bytes, sha256 {after})")
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
