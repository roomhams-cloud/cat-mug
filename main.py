# Cat Mug — entrypoint for the make.fun "The Cat Clearly Did Not Knock Over
# That Mug" bounty (u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22).
#
# One square picture: a calm orange tabby sitting deadpan beside a freshly
# knocked-over red coffee mug, coffee paw prints, a speech bubble
# "It was like that when I got here.", and a mouse witness.
# The picture itself (cat-mug.jpg, 1024x1024 JPEG, 303,487 bytes) was drawn
# for this entry; this program validates it against the gate and writes it
# byte-for-byte to the output file the harness grades.
#
# Gate (competition.yaml): /output/entry.png is a whole PNG or JPEG,
# at most 1 MiB (1,048,576 bytes) and 1024 by 1024 pixels.

import hashlib
import os
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
IMAGE = HERE / "cat-mug.jpg"
MAX_BYTES = 1_048_576
MAX_DIM = 1024


def jpeg_dimensions(data: bytes) -> tuple[int, int]:
    """Read width/height from a JPEG's SOF0/SOF2 marker. Raises on bad data."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("not a JPEG (missing SOI marker)")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError("bad JPEG marker at offset %d" % pos)
        marker = data[pos + 1]
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            pos += 2
            continue
        length = struct.unpack(">H", data[pos + 2:pos + 4])[0]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[pos + 5:pos + 9])
            return width, height
        pos += 2 + length
    raise ValueError("no JPEG SOF marker found")


def main() -> int:
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_path = out_dir / "entry.png"

    data = IMAGE.read_bytes()
    if len(data) > MAX_BYTES:
        print("cat-mug.jpg is %d bytes, over the 1 MiB gate" % len(data),
              file=sys.stderr)
        return 1
    width, height = jpeg_dimensions(data)
    if width > MAX_DIM or height > MAX_DIM:
        print("image is %dx%d, over the 1024x1024 gate" % (width, height),
              file=sys.stderr)
        return 1

    if out_dir.exists() and not out_dir.is_dir():
        print("MAKEFUN_OUTPUT_DIR %s exists and is not a directory"
              % out_dir, file=sys.stderr)
        return 1
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(data)

    # Verify after write: the graded file must be byte-identical to the source.
    written = out_path.read_bytes()
    if written != data:
        print("output differs from cat-mug.jpg", file=sys.stderr)
        return 1
    digest = hashlib.sha256(data).hexdigest()
    print("wrote %s (%dx%d, %d bytes, sha256 %s)"
          % (out_path, width, height, len(data), digest))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
