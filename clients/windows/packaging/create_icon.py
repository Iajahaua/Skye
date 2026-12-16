"""Create Skye's Windows icon as a PNG-backed ICO, using only Python stdlib."""

from __future__ import annotations

import math
import struct
import zlib
from pathlib import Path


SIZE = 256
OUT = Path(__file__).with_name("skye.ico")
PREVIEW = Path(__file__).with_name("skye-icon-preview.png")


def segment_distance(px: float, py: float, a: tuple[float, float], b: tuple[float, float]) -> float:
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((px - a[0]) * dx + (py - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - (a[0] + t * dx), py - (a[1] + t * dy))


def rounded_box(x: float, y: float, radius: float) -> bool:
    cx = min(max(x, radius), SIZE - radius)
    cy = min(max(y, radius), SIZE - radius)
    return (x - cx) ** 2 + (y - cy) ** 2 <= radius * radius


def mix(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    t = max(0.0, min(1.0, t))
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b, strict=True))


def color_for(t: float) -> tuple[int, int, int]:
    return mix(mix((83, 224, 231), (92, 174, 255), min(1, t * 1.8)), (164, 137, 255), max(0, (t - 0.45) * 1.82))


def png() -> bytes:
    rows = bytearray()
    # Supersampling smooths the tile and the diagonal strokes.
    samples = ((0.2, 0.2), (0.6, 0.2), (0.2, 0.6), (0.6, 0.6))
    strokes = [
        ((78, 177), (116, 141)),
        ((116, 141), (174, 73)),
        ((174, 73), (194, 155)),
        ((89, 194), (119, 177)),
        ((103, 180), (130, 163)),
    ]
    for y in range(SIZE):
        rows.append(0)  # PNG filter: None
        for x in range(SIZE):
            rr = gg = bb = aa = 0
            for ox, oy in samples:
                px, py = x + ox, y + oy
                if not rounded_box(px, py, 62):
                    continue
                d = min(segment_distance(px, py, a, b) for a, b in strokes[:4])
                if d < 8.5:
                    t = (px + (255 - py)) / 510
                    cr, cg, cb = color_for(t)
                    alpha = 255 if d < 6.2 else round(255 * (8.5 - d) / 2.3)
                else:
                    # Midnight blue tile, with a subtle cool highlight near the arrow.
                    glow = max(0.0, 1.0 - math.hypot(px - 173, py - 100) / 175) * 0.2
                    cr, cg, cb = (round(17 + 25 * glow), round(27 + 36 * glow), round(46 + 61 * glow))
                    alpha = 255
                rr += cr * alpha
                gg += cg * alpha
                bb += cb * alpha
                aa += alpha
            count = len(samples)
            if aa:
                rows.extend((rr // aa, gg // aa, bb // aa, aa // count))
            else:
                rows.extend((0, 0, 0, 0))

    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    header = struct.pack(">IIBBBBB", SIZE, SIZE, 8, 6, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b"")


def main() -> None:
    image = png()
    PREVIEW.write_bytes(image)
    directory = struct.pack("<BBBBHHII", 0, 0, 0, 0, 1, 32, len(image), 22)
    OUT.write_bytes(struct.pack("<HHH", 0, 1, 1) + directory + image)
    print(f"wrote {OUT} and {PREVIEW}")


if __name__ == "__main__":
    main()
