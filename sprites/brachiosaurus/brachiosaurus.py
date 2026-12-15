#!/usr/bin/env python3
"""Generate an original animated pixel-art Brachiosaurus librarian sprite strip for dark OLED UI."""

from __future__ import annotations

import json
import struct
import zlib
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent
PREVIEW_SCALE = 12
SUGGESTED_FRAME_DURATION_MS = 260

# 8-color palette tuned for a pure #000000 OLED background.
# Outline uses deep warm cocoa-clay (#5A2C20) instead of pure black so the silhouette stays crisp.
COLOR_MAP: dict[str, str] = {
    "O": "#5A2C20",  # Deep warm cocoa-clay outline & glossy eye pupil
    "M": "#D97757",  # Warm terracotta/clay orange main body
    "D": "#AE5032",  # Deep terracotta shadow, rear legs & bottom book cover
    "B": "#FBE5CE",  # Soft cream belly & book pages
    "W": "#FFF9F2",  # Crisp warm-white eye catchlight & code cursor
    "L": "#6B859E",  # Cool slate-silver laptop casing & desk
    "C": "#38BDF8",  # Glowing cyan laptop screen
    "K": "#5E9E8B",  # Muted sage-teal top book cover
}

# 6-frame calm librarian loop, each frame 24x18:
# - Brachiosaurus stands beside a library desk on the right end of a sidebar row (facing left)
# - Long slender neck arches gracefully over the laptop and gently bobs down 1px on frames 3-5
# - Slow calm blink on frame 4; cute stack of two staggered horizontal books sits on the desk
# - Front paw calmly lifts (1px) and taps down onto the keyboard while screen code updates
FRAMES: list[list[str]] = [
    # Frame 0: Head/neck UP, paw UP, tail neutral
    [
        "........................",
        "........OOOOO...........",
        ".......OMMMMMO..........",
        "......OMMWOMMMO.........",
        "......OMDMOOMMMO........",
        ".......OOOOOMMMO........",
        "...........OBMMO........",
        "...........OBMMO........",
        "OOOOO.OOO...OBMMO.......",
        "OKKKO.OLCC..OBMMMO......",
        "OKBBO..OLWC.OOBMMMO.....",
        ".ODDDO.OLCCOMMMBBMMO....",
        ".ODBBO.OLCC.OOBBMMMMOO..",
        "OLLLLLLLLLLLO.OBBMMMMMO.",
        "OOOOOOOOOOOOO.OBBMMMMOO.",
        "OL.........LO.OMMDOMMDO.",
        "OL.........LO.OMMO.OMMO.",
        "OO.........OO..OO...OO..",
    ],
    # Frame 1: Head/neck UP, paw DOWN on keys, tail tip lifts 1px
    [
        "........................",
        "........OOOOO...........",
        ".......OMMMMMO..........",
        "......OMMWOMMMO.........",
        "......OMDMOOMMMO........",
        ".......OOOOOMMMO........",
        "...........OBMMO........",
        "...........OBMMO........",
        "OOOOO.OOO...OBMMO.......",
        "OKKKO.OLCC..OBMMMO......",
        "OKBBO..OLCC.OOBMMMO.....",
        ".ODDDO.OLWC..OOBBMMOO...",
        ".ODBBO.OLCCOMOBBMMMMMO..",
        "OLLLLLLLLLLLO.OBBMMMMO..",
        "OOOOOOOOOOOOO.OBBMMMMO..",
        "OL.........LO.OMMDOMMDO.",
        "OL.........LO.OMMO.OMMO.",
        "OO.........OO..OO...OO..",
    ],
    # Frame 2: Head/neck UP, paw UP, tail neutral
    [
        "........................",
        "........OOOOO...........",
        ".......OMMMMMO..........",
        "......OMMWOMMMO.........",
        "......OMDMOOMMMO........",
        ".......OOOOOMMMO........",
        "...........OBMMO........",
        "...........OBMMO........",
        "OOOOO.OOO...OBMMO.......",
        "OKKKO.OLCC..OBMMMO......",
        "OKBBO..OLCC.OOBMMMO.....",
        ".ODDDO.OLWCOMMMBBMMO....",
        ".ODBBO.OLWC.OOBBMMMMOO..",
        "OLLLLLLLLLLLO.OBBMMMMMO.",
        "OOOOOOOOOOOOO.OBBMMMMOO.",
        "OL.........LO.OMMDOMMDO.",
        "OL.........LO.OMMO.OMMO.",
        "OO.........OO..OO...OO..",
    ],
    # Frame 3: Head/neck bobs DOWN 1px, paw DOWN on keys, tail lifts
    [
        "........................",
        "........................",
        "........OOOOO...........",
        ".......OMMMMMO..........",
        "......OMMWOMMMO.........",
        "......OMDMOOMMMO........",
        ".......OOOOOMMMO........",
        "...........OBMMO........",
        "OOOOO.OOO...OBMMO.......",
        "OKKKO.OLCC..OBMMMO......",
        "OKBBO..OLWC.OOBMMMO.....",
        ".ODDDO.OLCC..OOBBMMOO...",
        ".ODBBO.OLWCOMOBBMMMMMO..",
        "OLLLLLLLLLLLO.OBBMMMMO..",
        "OOOOOOOOOOOOO.OBBMMMMO..",
        "OL.........LO.OMMDOMMDO.",
        "OL.........LO.OMMO.OMMO.",
        "OO.........OO..OO...OO..",
    ],
    # Frame 4: Head/neck DOWN 1px, calm BLINK, paw UP, tail neutral
    [
        "........................",
        "........................",
        "........OOOOO...........",
        ".......OMMMMMO..........",
        "......OMMOOOMMO.........",
        "......OMDMMMMMMO........",
        ".......OOOOOMMMO........",
        "...........OBMMO........",
        "OOOOO.OOO...OBMMO.......",
        "OKKKO.OLCC..OBMMMO......",
        "OKBBO..OLCW.OOBMMMO.....",
        ".ODDDO.OLWCOMMMBBMMO....",
        ".ODBBO.OLCC.OOBBMMMMOO..",
        "OLLLLLLLLLLLO.OBBMMMMMO.",
        "OOOOOOOOOOOOO.OBBMMMMOO.",
        "OL.........LO.OMMDOMMDO.",
        "OL.........LO.OMMO.OMMO.",
        "OO.........OO..OO...OO..",
    ],
    # Frame 5: Head/neck DOWN 1px, eye opens, paw DOWN on keys, tail lifts
    [
        "........................",
        "........................",
        "........OOOOO...........",
        ".......OMMMMMO..........",
        "......OMMWOMMMO.........",
        "......OMDMOOMMMO........",
        ".......OOOOOMMMO........",
        "...........OBMMO........",
        "OOOOO.OOO...OBMMO.......",
        "OKKKO.OLCC..OBMMMO......",
        "OKBBO..OLCC.OOBMMMO.....",
        ".ODDDO.OLCW..OOBBMMOO...",
        ".ODBBO.OLCCOMOBBMMMMMO..",
        "OLLLLLLLLLLLO.OBBMMMMO..",
        "OOOOOOOOOOOOO.OBBMMMMO..",
        "OL.........LO.OMMDOMMDO.",
        "OL.........LO.OMMO.OMMO.",
        "OO.........OO..OO...OO..",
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
    (OUT_DIR / "brachiosaurus.svg").write_text(svg_text, encoding="utf-8")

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
