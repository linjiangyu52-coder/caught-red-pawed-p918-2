"""Evidence No. 25: The Paw Was Already Up.

Entry for make.fun's Caught Red-Pawed Christmas dog picture contest.

The picture: a golden retriever in a crooked paper crown and a sauce-stained
napkin bib, sitting at the ruined Christmas dinner table with one cranberry-
covered paw raised in surrender and the other still on the turkey skeleton,
yellow evidence markers around the scene. It swears it was only guarding it.

The program copies the bundled picture to /output/entry.png, checking first
that the file really is a JPEG within the contest's 1 MiB / 1024x1024 gate.
"""

import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "entry.jpg"
OUTPUT = Path("/output/entry.png")
MAX_BYTES = 1_048_576
MAX_SIDE = 1024


def jpeg_size(data: bytes) -> tuple[int, int]:
    """Read (width, height) from a JPEG's start-of-frame segment."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("entry.jpg is not a JPEG")
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            raise ValueError("corrupt JPEG segment")
        marker = data[i + 1]
        length = struct.unpack(">H", data[i + 2 : i + 4])[0]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[i + 5 : i + 9])
            return width, height
        i += 2 + length
    raise ValueError("no JPEG frame found")


def main() -> int:
    data = SOURCE.read_bytes()
    width, height = jpeg_size(data)
    if len(data) > MAX_BYTES:
        print(f"picture is {len(data)} bytes, over the 1 MiB gate", file=sys.stderr)
        return 1
    if width > MAX_SIDE or height > MAX_SIDE:
        print(f"picture is {width}x{height}, over the 1024 gate", file=sys.stderr)
        return 1
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_bytes(data)
    print(f"wrote {OUTPUT}: {width}x{height} JPEG, {len(data)} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
