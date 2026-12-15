#!/usr/bin/env python3
"""Generate an original animated pixel-art Ankylosaurus tinkerer sprite strip for dark OLED UI."""

from __future__ import annotations

import json
import struct
import zlib
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent
PREVIEW_SCALE = 12
SUGGESTED_FRAME_DURATION_MS = 260

# 8-color palette tuned for a pure #000000 OLED background.
# Uses a cool pine-teal (#4D9F8A) family so it is clearly distinct from the mint T-rex.
COLOR_MAP: dict[str, str] = {
    "O": "#1D4240",  # Deep pine-teal outline & glossy eye pupil
    "T": "#4D9F8A",  # Cool teal-green main body & armor carapace
    "D": "#2C6B5C",  # Deep sea-teal shadow, armor recesses & rear legs
    "B": "#A8E0D1",  # Pale seafoam belly, armor ridges & horn highlights
    "W": "#F2FFFC",  # Crisp ice-white eye catchlight, screen cursor & spark core
    "L": "#6B859E",  # Cool slate-silver laptop casing, desk & gadget housing
    "C": "#38BDF8",  # Glowing cyan laptop screen & gadget core
    "S": "#FBBF24",  # Warm amber-gold impact sparks on gadget
}

# 6-frame calm tinkerer loop, each frame 24x18:
# - Low, wide armored chibi ankylosaurus stands at a desk on the right end of a row (facing left)
# - Horned brow, bumpy armored carapace scutes, seafoam underbelly, and 4 sturdy legs
# - Chunky club tail calmly lifts and taps down onto a tiny gadget behind it, emitting crisp sparks
# - Head gently bobs 1px on frames 3-5 with a slow blink on frame 4; screen code updates
FRAMES: list[list[str]] = [
    # Frame 0: Head UP, club tail MID (ready)
    [
        "........................",
        "........................",
        "........................",
        "........................",
        "........................",
        "........................",
        ".......OOOOOO...........",
        "......OTTTTTBO..........",
        ".OOO..OTTWOTTTBBO.......",
        ".OLCC.ODTOOTTDTTBO..OOO.",
        "..OLWC.OTTTTTTTTTTOOTBTO",
        "..OLCC..OOOOOBTTTTTTTTDO",
        "..OLCC...OOBBBTTTTOOOOO.",
        ".OLLLLLO.OBBBBTTTTO.....",
        ".OOOOOOO.OTTDOTTDTO.OOO.",
        ".OL...LO.OTTO.OTTO.OLCLO",
        ".OL...LO.OTTO.OTTO.OLLLO",
        ".OO...OO..OO...OO..OOOOO",
    ],
    # Frame 1: Head UP, club tail LIFTS 1px up
    [
        "........................",
        "........................",
        "........................",
        "........................",
        "........................",
        "........................",
        ".......OOOOOO...........",
        "......OTTTTTBO..........",
        ".OOO..OTTWOTTTBBO...OOO.",
        ".OLCC.ODTOOTTDTTBO.OTBTO",
        "..OLCC.OTTTTTTTTTTOOTDTO",
        "..OLWC..OOOOOBTTTTOOOOO.",
        "..OLCC...OOBBBTTTTO.....",
        ".OLLLLLO.OBBBBTTTTO.....",
        ".OOOOOOO.OTTDOTTDTO.OOO.",
        ".OL...LO.OTTO.OTTO.OLCLO",
        ".OL...LO.OTTO.OTTO.OLLLO",
        ".OO...OO..OO...OO..OOOOO",
    ],
    # Frame 2: Head UP, full 2px club tail STRIKES gadget + sparks!
    [
        "........................",
        "........................",
        "........................",
        "........................",
        "........................",
        "........................",
        ".......OOOOOO...........",
        "......OTTTTTBO..........",
        ".OOO..OTTWOTTTBBO.......",
        ".OLCC.ODTOOTTDTTBO......",
        "..OLCC.OTTTTTTTTTTOO....",
        "..OLWC..OOOOOBTTTTTTOOO.",
        "..OLWC...OOBBBTTTTOOTBTO",
        ".OLLLLLO.OBBBBTTTTOOTDTO",
        ".OOOOOOO.OTTDOTTDTOSOOOW",
        ".OL...LO.OTTO.OTTO.OLSLO",
        ".OL...LO.OTTO.OTTO.OLLLO",
        ".OO...OO..OO...OO..OOOOO",
    ],
    # Frame 3: Head bobs DOWN 1px, club rebounds to MID, fading spark
    [
        "........................",
        "........................",
        "........................",
        "........................",
        "........................",
        "........................",
        "........................",
        ".......OOOOOO...........",
        ".OOO..OTTTTTBO..........",
        ".OLCC.OTTWOTTTBBO...OOO.",
        "..OLWC.ODTOOTTDTTTOOTBTO",
        "..OLCC.OTTTTTTTTTTTTTDTO",
        "..OLWC..OOOBBBTTTTOOOOO.",
        ".OLLLLLO.OBBBBTTTTO....S",
        ".OOOOOOO.OTTDOTTDTO.OOO.",
        ".OL...LO.OTTO.OTTO.OLCLO",
        ".OL...LO.OTTO.OTTO.OLLLO",
        ".OO...OO..OO...OO..OOOOO",
    ],
    # Frame 4: Head DOWN 1px, calm BLINK, club rests at MID
    [
        "........................",
        "........................",
        "........................",
        "........................",
        "........................",
        "........................",
        "........................",
        ".......OOOOOO...........",
        ".OOO..OTTTTTBO..........",
        ".OLCC.OTTTTTTTBBO...OOO.",
        "..OLCW.ODTOOOTDTTTOOTBTO",
        "..OLWC.OTTTTTTTTTTTTTDTO",
        "..OLCC..OOOBBBTTTTOOOOO.",
        ".OLLLLLO.OBBBBTTTTO.....",
        ".OOOOOOO.OTTDOTTDTO.OOO.",
        ".OL...LO.OTTO.OTTO.OLCLO",
        ".OL...LO.OTTO.OTTO.OLLLO",
        ".OO...OO..OO...OO..OOOOO",
    ],
    # Frame 5: Head DOWN 1px, eye opens, club rests at MID
    [
        "........................",
        "........................",
        "........................",
        "........................",
        "........................",
        "........................",
        "........................",
        ".......OOOOOO...........",
        ".OOO..OTTTTTBO..........",
        ".OLCC.OTTWOTTTBBO...OOO.",
        "..OLCC.ODTOOTTDTTTOOTBTO",
        "..OLCW.OTTTTTTTTTTTTTDTO",
        "..OLCC..OOOBBBTTTTOOOOO.",
        ".OLLLLLO.OBBBBTTTTO.....",
        ".OOOOOOO.OTTDOTTDTO.OOO.",
        ".OL...LO.OTTO.OTTO.OLCLO",
        ".OL...LO.OTTO.OTTO.OLLLO",
        ".OO...OO..OO...OO..OOOOO",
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
    (OUT_DIR / "ankylosaurus.svg").write_text(svg_text, encoding="utf-8")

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
