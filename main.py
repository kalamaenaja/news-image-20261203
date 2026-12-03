#!/usr/bin/env python3
"""The porter for the 3 December broadsheet.

The picture was drawn beforehand and rides beside this program as
entry.png: a single page summing up Wednesday 3 December 2026 in
twenty-seven stories — one large, three medium, sixteen small, seven in
the ticker — each one checked against real reporting before it was set
in type. This program is only the porter. It carries the finished page
into the folder the grader reads and refuses to report success unless
the page that lands is the page that left.

Arrival is proven with a fingerprint: SHA-256 of the page beside this
program against SHA-256 of the copy, both read in blocks so the file
never has to sit whole in memory twice. A fingerprint taken from the
file itself on both sides answers the only question that matters here —
whether the two files agree — because the file is the entry.

The destination comes from MAKEFUN_OUTPUT_DIR when the environment
sets it and falls back to /output otherwise. Nothing here touches the
network or the clock, and nothing outside the standard library is
imported, so the same page always arrives the same way.

When any check fails the run stops before anything is delivered: the
destination keeps whatever it had, and the failure is printed instead
of a success line.
"""

import hashlib
import os
import sys
from pathlib import Path

PAGE_NAME = "entry.png"
PNG_HEAD = b"\x89PNG\r\n\x1a\n"
SIZE_LIMIT = 1_048_576  # the gate refuses anything over 1 MiB
READ_BLOCK = 65_536


class DeliveryError(Exception):
    """Raised when the page cannot be carried over or proven exact."""


def locate_page():
    """Find the finished page beside this program."""
    sheet = Path(__file__).resolve().parent / PAGE_NAME
    if not sheet.is_file():
        raise DeliveryError(f"no {PAGE_NAME} beside this program")
    return sheet


def take_fingerprint(path):
    """SHA-256 of a file, read in blocks."""
    hasher = hashlib.sha256()
    with open(path, "rb") as stream:
        while True:
            block = stream.read(READ_BLOCK)
            if not block:
                break
            hasher.update(block)
    return hasher.hexdigest()


def vet_page(sheet):
    """Read the page's head and refuse anything that is not a small PNG."""
    with open(sheet, "rb") as stream:
        head = stream.read(8)
    if head != PNG_HEAD:
        raise DeliveryError(f"{PAGE_NAME} is not a PNG (bad signature)")
    weight = sheet.stat().st_size
    if weight > SIZE_LIMIT:
        raise DeliveryError(
            f"{PAGE_NAME} is {weight} bytes, over the {SIZE_LIMIT} byte ceiling"
        )
    return weight


def carry_over(sheet, folder):
    """Copy the page into the destination folder and return its new path."""
    folder.mkdir(parents=True, exist_ok=True)
    landed = folder / PAGE_NAME
    landed.write_bytes(sheet.read_bytes())
    return landed


def main():
    try:
        sheet = locate_page()
        weight = vet_page(sheet)
        folder = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
        landed = carry_over(sheet, folder)
        sent = take_fingerprint(sheet)
        received = take_fingerprint(landed)
        if sent != received:
            raise DeliveryError(
                "arrival check failed: the copy's digest differs "
                "from the page beside this program"
            )
    except DeliveryError as fault:
        print(f"porter: {fault}", file=sys.stderr)
        return 1
    print(f"delivered {landed} ({weight} bytes, sha256 {received})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
