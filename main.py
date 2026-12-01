#!/usr/bin/env python3
"""Smallest astronaut cat — make.fun picture entry.

Ships one AI-made picture of a kitten in a clear space helmet,
drifting through a pink-and-lavender nebula, to /output/entry.png.

The picture lives in this repo as cat.png and is handed to the
output untouched, byte for byte. This script only inspects it
first: real PNG, dimensions inside the cap, file size inside the
cap. Stdlib only, no network, no randomness — running it twice
gives the same file twice.
"""
import os
import sys

PICTURE_NAME = "cat.png"
OUTPUT_PATH = "/output/entry.png"
BYTE_LIMIT = 1_048_576
EDGE_LIMIT = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def script_folder():
    """Folder holding this script (and cat.png beside it)."""
    return os.path.dirname(os.path.abspath(__file__))


def read_picture(path):
    with open(path, "rb") as handle:
        return handle.read()


def picture_size(blob):
    """Width and height from the PNG header, big-endian."""
    width = int.from_bytes(blob[16:20], "big")
    height = int.from_bytes(blob[20:24], "big")
    return width, height


def validate_picture(blob):
    """Run the sealed scorer's gate over the bytes in memory.

    Order: signature, then header chunk, then dimensions, then
    file size. Anything off stops the run with a plain message.
    """
    if blob[:8] != PNG_MAGIC:
        sys.exit("not a PNG file: bad 8-byte signature")
    if len(blob) < 33 or blob[12:16] != b"IHDR":
        sys.exit("not a PNG file: no IHDR chunk where it belongs")
    width, height = picture_size(blob)
    if width > EDGE_LIMIT or height > EDGE_LIMIT:
        sys.exit(
            "picture is %dx%d, over the %dx%d limit"
            % (width, height, EDGE_LIMIT, EDGE_LIMIT)
        )
    if len(blob) > BYTE_LIMIT:
        sys.exit(
            "picture is %d bytes, over the %d-byte limit"
            % (len(blob), BYTE_LIMIT)
        )
    return width, height


def deliver():
    source = os.path.join(script_folder(), PICTURE_NAME)
    blob = read_picture(source)
    width, height = validate_picture(blob)
    print(
        "cat.png: %dx%d, %d bytes, passes the gate"
        % (width, height, len(blob))
    )
    target_dir = os.path.dirname(OUTPUT_PATH)
    if target_dir:
        os.makedirs(target_dir, exist_ok=True)
    with open(source, "rb") as src, open(OUTPUT_PATH, "wb") as dst:
        while True:
            chunk = src.read(65536)
            if not chunk:
                break
            dst.write(chunk)
    written = os.path.getsize(OUTPUT_PATH)
    if written != len(blob):
        sys.exit("output short: wrote %d of %d bytes" % (written, len(blob)))
    print("wrote %s (%d bytes)" % (OUTPUT_PATH, len(blob)))


if __name__ == "__main__":
    deliver()
