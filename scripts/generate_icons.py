#!/usr/bin/env python3
"""
Pure-Python deterministic generator for PeriLens PNG and multi-resolution Windows ICO icons.
Zero external dependencies (uses only stdlib struct + zlib).
"""

from __future__ import annotations

import struct
import zlib
from pathlib import Path
from typing import List, Tuple

BG = (15, 23, 42, 255)
BORDER = (51, 65, 85, 255)
TILES: List[Tuple[int, int, Tuple[int, int, int, int]]] = [
    (0, 0, (59, 130, 246, 255)), (2, 0, (245, 158, 11, 255)),
    (0, 1, (34, 197, 94, 255)),  (1, 1, (6, 182, 212, 255)),   (2, 1, (239, 68, 68, 255)),
    (0, 2, (139, 92, 246, 255)), (1, 2, (236, 72, 153, 255)),  (2, 2, (234, 179, 8, 255)),
]


def _in_rrect(x: float, y: float, x0: float, y0: float, x1: float, y1: float, r: float) -> bool:
    if x < x0 or x >= x1 or y < y0 or y >= y1:
        return False
    cx = max(x0 + r, min(x, x1 - r))
    cy = max(y0 + r, min(y, y1 - r))
    return (x - cx) ** 2 + (y - cy) ** 2 <= r * r


def _png_chunk(tag: bytes, data: bytes) -> bytes:
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)


def render_png(size: int) -> bytes:
    s = float(size)
    outer_pad = s * 0.03125
    border_w = max(1.0, s * 0.02)
    outer_r = s * 0.18
    inner_r = max(1.0, outer_r - border_w)

    pad = s * 0.14
    gap = max(1.0, s * 0.0625)
    cell = (s - 2.0 * pad - 2.0 * gap) / 3.0
    tile_r = max(1.0, cell * 0.22)

    tile_rects = [
        (pad + c * (cell + gap), pad + r * (cell + gap), pad + c * (cell + gap) + cell, pad + r * (cell + gap) + cell, col)
        for c, r, col in TILES
    ]

    rows: List[bytes] = []
    for y in range(size):
        fy = y + 0.5
        row = bytearray([0])  # PNG filter type 0
        for x in range(size):
            fx = x + 0.5
            if not _in_rrect(fx, fy, outer_pad, outer_pad, s - outer_pad, s - outer_pad, outer_r):
                px = (0, 0, 0, 0)
            elif not _in_rrect(fx, fy, outer_pad + border_w, outer_pad + border_w, s - outer_pad - border_w, s - outer_pad - border_w, inner_r):
                px = BORDER
            else:
                px = BG
                for x0, y0, x1, y1, col in tile_rects:
                    if _in_rrect(fx, fy, x0, y0, x1, y1, tile_r):
                        px = col
                        break
            row.extend(px)
        rows.append(bytes(row))

    ihdr = struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)
    idat = zlib.compress(b"".join(rows), 9)
    return b"\x89PNG\r\n\x1a\n" + _png_chunk(b"IHDR", ihdr) + _png_chunk(b"IDAT", idat) + _png_chunk(b"IEND", b"")


def build_ico(sizes: Tuple[int, ...] = (16, 32, 48, 64, 128, 256)) -> bytes:
    """Build a Windows .ico container embedding PNG frames (supported since Windows Vista)."""
    frames = [(sz, render_png(sz)) for sz in sizes]
    header = struct.pack("<HHH", 0, 1, len(frames))
    entries = bytearray()
    offset = 6 + 16 * len(frames)
    for sz, png_bytes in frames:
        dim = 0 if sz >= 256 else sz
        entries.extend(struct.pack("<BBBBHHII", dim, dim, 0, 0, 1, 32, len(png_bytes), offset))
        offset += len(png_bytes)
    return header + bytes(entries) + b"".join(png for _, png in frames)


def main() -> None:
    assets_dir = Path(__file__).resolve().parent.parent / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)

    png_path = assets_dir / "perilens.png"
    ico_path = assets_dir / "perilens.ico"

    png_path.write_bytes(render_png(256))
    ico_path.write_bytes(build_ico())

    print(f"Wrote {png_path} ({png_path.stat().st_size:,} bytes)")
    print(f"Wrote {ico_path} ({ico_path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
