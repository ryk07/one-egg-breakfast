"""One Egg, One Legendary Breakfast — entry program.

The dish: one fried egg, its yolk broken open so the gold runs like lava
over a tall crispy potato-hash nest, with buttered toast soldiers, crispy
shallots and chives on a dark ceramic plate — steam curling in warm morning
light. The photograph is shipped in this repository as breakfast.jpg
(1024x1024 JPEG, generated fresh for this entry).

This program copies those exact bytes to /output/entry.png using only the
Python standard library. It validates the asset first (JPEG magic, size
under the 1 MiB gate, dimensions at most 1024x1024) and refuses to write
anything invalid. No network, no third-party packages, fully deterministic:
the same input bytes always produce the same output.
"""

import hashlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ASSET = HERE / "breakfast.jpg"
OUTPUT_DIR = Path("/output")
OUTPUT = OUTPUT_DIR / "entry.png"

MAX_BYTES = 1_048_576
MAX_DIMENSION = 1024


def jpeg_dimensions(data: bytes) -> tuple:
    """Read width and height from a JPEG's first SOF marker (stdlib only)."""
    pos = 2
    while pos + 9 < len(data):
        if data[pos] != 0xFF:
            pos += 1
            continue
        marker = data[pos + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height = int.from_bytes(data[pos + 5:pos + 7], "big")
            width = int.from_bytes(data[pos + 7:pos + 9], "big")
            return width, height
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            pos += 2
            continue
        length = int.from_bytes(data[pos + 2:pos + 4], "big")
        pos += 2 + length
    raise ValueError("no SOF marker found in JPEG")


def main() -> int:
    data = ASSET.read_bytes()
    if len(data) > MAX_BYTES:
        print(f"asset too large: {len(data)} bytes", file=sys.stderr)
        return 1
    if not data.startswith(b"\xff\xd8\xff"):
        print("asset is not a JPEG", file=sys.stderr)
        return 1
    try:
        width, height = jpeg_dimensions(data)
    except ValueError as exc:
        print(f"cannot read JPEG dimensions: {exc}", file=sys.stderr)
        return 1
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        print(f"asset too large: {width}x{height}", file=sys.stderr)
        return 1
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT, "wb") as fh:
        fh.write(data)
    digest = hashlib.sha256(data).hexdigest()
    written = OUTPUT.read_bytes()
    if hashlib.sha256(written).hexdigest() != digest:
        print("output does not match asset bytes", file=sys.stderr)
        return 1
    print(f"wrote {OUTPUT} ({len(data)} bytes, {width}x{height}, "
          f"sha256 {digest})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
