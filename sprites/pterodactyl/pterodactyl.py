#!/usr/bin/env python3
"""Generate an original animated pixel-art hovering Pterodactyl sprite strip for dark OLED UI."""

from __future__ import annotations

import json
import struct
import zlib
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent
PREVIEW_SCALE = 12
SUGGESTED_FRAME_DURATION_MS = 260

# 7-color palette tuned for a pure #000000 OLED background.
# Outline uses deep indigo-violet (#342B5E) instead of pure black so the silhouette stays crisp.
COLOR_MAP: dict[str, str] = {
    "O": "#342B5E",  # Deep indigo-violet outline & glossy eye pupil
    "P": "#8C7BD1",  # Cool periwinkle-purple main body & wing leading edge
    "D": "#604EA6",  # Deep violet wing membrane & crest shading
    "B": "#D3CCF8",  # Soft lavender-cream belly
    "W": "#F5F3FF",  # Crisp lavender-white eye catchlight, cursor & thruster core
    "L": "#6B859E",  # Cool slate-silver floating laptop casing
    "C": "#38BDF8",  # Glowing cyan laptop screen & antigravity hover sparks
}

# 6-frame calm hovering loop, each frame 24x18:
# - Pterodactyl hovers in mid-air while typing on a floating laptop (antigravity gag, no desk)
# - Whole scene gently floats 1px up (frames 0-2) and 1px down (frames 3-5)
# - Smooth wing flap cycle (mid -> up -> mid -> down -> down -> mid); calm blink on frame 4
# - Subtle antigravity hover sparks softly twinkle underneath the floating laptop
FRAMES: list[list[str]] = [
    # Frame 0 (dy=0): Scene UP, wing MID, paw UP
    [
        "...............OOO......",
        ".........OOOOOOPPPO.....",
        ".......OOPPPWOPPDO......",
        ".....OOPPPPPOOPO........",
        "......OOOOOPPPPO........",
        "..........OBPPO.OOOO....",
        ".OOO.....OOBBPPOOPPPPO..",
        ".OLCC....OOBBPPPPDDDO...",
        "..OLWC..OPPPBBPPPDDO....",
        "..OLCC...OOOBBPPPOO.....",
        "..OLLLLLLOOOBPPO........",
        "...OOOOOO..OPOOPO.......",
        "............OO.OO.......",
        "...C..W.................",
        ".....C..................",
        "........................",
        "........................",
        "........................",
    ],
    # Frame 1 (dy=0): Scene UP, wing UP, paw DOWN on floating keys
    [
        "...............OOO......",
        ".........OOOOOOPPPO.....",
        ".......OOPPPWOPPDO..OOO.",
        ".....OOPPPPPOOPO...OPPPO",
        "......OOOOOPPPPO..OPPPDO",
        "..........OBPPO..OPPPDO.",
        ".OOO.....OOBBPPOOPPDDO..",
        ".OLCC....OOBBPPPPDDDO...",
        "..OLCC...OOBBPPPPO......",
        "..OLWC.OPPPPBBPPPO......",
        "..OLLLLLLOOOBBPPO.......",
        "...OOOOOO..OPOOPO.......",
        "............OO.OO.......",
        "....W...................",
        "...C..C.................",
        "........................",
        "........................",
        "........................",
    ],
    # Frame 2 (dy=0): Scene UP, wing MID, paw UP
    [
        "...............OOO......",
        ".........OOOOOOPPPO.....",
        ".......OOPPPWOPPDO......",
        ".....OOPPPPPOOPO........",
        "......OOOOOPPPPO........",
        "..........OBPPO.OOOO....",
        ".OOO.....OOBBPPOOPPPPO..",
        ".OLCC....OOBBPPPPDDDO...",
        "..OLCC..OPPPBBPPPDDO....",
        "..OLWC...OOOBBPPPOO.....",
        "..OLLLLLLOOOBPPO........",
        "...OOOOOO..OPOOPO.......",
        "............OO.OO.......",
        "...C..C.................",
        "....W...................",
        "........................",
        "........................",
        "........................",
    ],
    # Frame 3 (dy=+1): Scene DOWN 1px, wing DOWN, paw DOWN on floating keys
    [
        "........................",
        "...............OOO......",
        ".........OOOOOOPPPO.....",
        ".......OOPPPWOPPDO......",
        ".....OOPPPPPOOPO........",
        "......OOOOOPPPPO........",
        "..........OBPPO.........",
        ".OOO.....OOBBPPOO.......",
        ".OLCC....OOBBPPPPOO.....",
        "..OLWC...OOBBPPPDDO.....",
        "..OLCC.OPPPPBBPPPDDO....",
        "..OLLLLLLOOOBBPP.ODDO...",
        "...OOOOOO..OPOOPO.OOO...",
        "............OO.OO.......",
        "....C.W.................",
        ".....C..................",
        "........................",
        "........................",
    ],
    # Frame 4 (dy=+1): Scene DOWN 1px, wing DOWN, calm BLINK, paw UP
    [
        "........................",
        "...............OOO......",
        ".........OOOOOOPPPO.....",
        ".......OOPPPPPPPDO......",
        ".....OOPPPPOOOPO........",
        "......OOOOOPPPPO........",
        "..........OBPPO.........",
        ".OOO.....OOBBPPOO.......",
        ".OLCC....OOBBPPPPOO.....",
        "..OLCW..OPPPBBPPPDDO....",
        "..OLWC...OOOBBPPPDDO....",
        "..OLLLLLLOOOBBPP.ODDO...",
        "...OOOOOO..OPOOPO.OOO...",
        "............OO.OO.......",
        ".....W..................",
        "...C..C.................",
        "........................",
        "........................",
    ],
    # Frame 5 (dy=+1): Scene DOWN 1px, wing MID, eye opens, paw DOWN on keys
    [
        "........................",
        "...............OOO......",
        ".........OOOOOOPPPO.....",
        ".......OOPPPWOPPDO......",
        ".....OOPPPPPOOPO........",
        "......OOOOOPPPPO........",
        "..........OBPPO.OOOO....",
        ".OOO.....OOBBPPOOPPPPO..",
        ".OLCC....OOBBPPPPDDDO...",
        "..OLCC...OOBBPPPPDDO....",
        "..OLCW.OPPPPBBPPPOO.....",
        "..OLLLLLLOOOBBPPO.......",
        "...OOOOOO..OPOOPO.......",
        "............OO.OO.......",
        "...C..C.................",
        "....W...................",
        "........................",
        "........................",
    ],
]


def validate_frames(frames: list[list[str]], color_map: dict[str, str]) -> tuple[int, int]:
    if not frames:
        raise ValueError("FRAMES must not be empty")
    height = len(frames[0])
    width = len(frames[0][0])
    for idx, frame in enumerate(frames):
        if len(frame) != height:
            raise ValueError(f"Frame {idx} height {len(frame)} != {height}")
        for r_idx, row in enumerate(frame):
            if len(row) != width:
                raise ValueError(f"Frame {idx} row {r_idx} width {len(row)} != {width}")
            for ch in row:
                if ch != "." and ch not in color_map:
                    raise ValueError(f"Unknown color symbol {ch!r} in frame {idx} row {r_idx}")
    return width, height


def hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def build_svg(frames: list[list[str]], color_map: dict[str, str], fw: int, fh: int) -> str:
    total_w = fw * len(frames)
    paths: list[str] = []

    for sym, hex_color in color_map.items():
        segs: list[str] = []
        for y in range(fh):
            x = 0
            while x < total_w:
                frame_idx = x // fw
                local_x = x % fw
                if frames[frame_idx][y][local_x] == sym:
                    start_x = x
                    run_len = 0
                    while x < total_w:
                        fi = x // fw
                        lx = x % fw
                        if frames[fi][y][lx] != sym:
                            break
                        run_len += 1
                        x += 1
                    segs.append(f"M{start_x} {y}h{run_len}v1h-{run_len}z")
                else:
                    x += 1
        if segs:
            paths.append(f'  <path fill="{hex_color}" d="{"".join(segs)}"/>')

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'viewBox="0 0 {total_w} {fh}" width="{total_w}" height="{fh}" '
        f'shape-rendering="crispEdges">\n'
        + "\n".join(paths)
        + "\n</svg>\n"
    )


def write_png(path: Path, width: int, height: int, rgb_rows: list[bytes]) -> None:
    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    raw = b"".join(b"\x00" + row for row in rgb_rows)
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    idat = zlib.compress(raw, level=9)
    png_bytes = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")
    path.write_bytes(png_bytes)


def build_preview_png(
    path: Path,
    frames: list[list[str]],
    color_map: dict[str, str],
    fw: int,
    fh: int,
    scale: int,
) -> None:
    rgb_map = {sym: bytes(hex_to_rgb(hx)) for sym, hx in color_map.items()}
    bg = b"\x00\x00\x00"
    total_w = fw * len(frames)
    rgb_rows: list[bytes] = []

    for y in range(fh):
        row_pixels = bytearray()
        for x in range(total_w):
            ch = frames[x // fw][y][x % fw]
            px = rgb_map.get(ch, bg)
            row_pixels.extend(px * scale)
        row_bytes = bytes(row_pixels)
        for _ in range(scale):
            rgb_rows.append(row_bytes)

    write_png(path, total_w * scale, fh * scale, rgb_rows)


def main() -> None:
    fw, fh = validate_frames(FRAMES, COLOR_MAP)
    svg_text = build_svg(FRAMES, COLOR_MAP, fw, fh)
    (OUT_DIR / "pterodactyl.svg").write_text(svg_text, encoding="utf-8")

    build_preview_png(OUT_DIR / "preview.png", FRAMES, COLOR_MAP, fw, fh, PREVIEW_SCALE)

    meta = {
        "frameWidth": fw,
        "frameHeight": fh,
        "frameCount": len(FRAMES),
        "suggestedFrameDurationMs": SUGGESTED_FRAME_DURATION_MS,
    }
    (OUT_DIR / "meta.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
