#!/usr/bin/env python3
"""Draw all five poses of the little Codex stegosaurus."""
import json
from itertools import groupby
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
WIDTH, HEIGHT = 24, 18
COLORS = {
    "O": "#20365C", "D": "#749ED5", "I": "#BFDEFF", "W": "#F7FCFF",
    "P": "#FF97AE", "L": "#6B859E", "C": "#38BDF8",
    "B": "#2868EB", "H": "#67AAFF",
    "Y": "#FFCB64", "F": "#9B2443", "Z": "#40567E",
}
# Plates are drawn behind the head. Each pair is a highlight and a base.
PLATES = [
    (10, 2, (".h.", "hhb", "hbb", ".bb", ".bb")),
    (13, 1, ("..h..", ".hhb.", ".hhbb", ".hbbb", ".hbbb", ".bbb.", ".bbb.")),
    (18, 4, ("...h", "..hb", ".hhb", ".hbb", "bbb.", "bb..")),
]
BODY = (
    "....OOOOO.....",
    "..OOIWWIIO....",
    ".OIIIIIIIIO...",
    "OIIIIIIDIIIO..",
    "OWIIIDIIIIIIO.",
    "OWWIIIIIIIIIO.",
    "OWWWIIIIIIDO..",
    "ODWWWWIIDDO...",
    "OIIOOOOIIO....",
    "OIIO..OIIO....",
    "OOOO..OOOO....",
)
HEAD = (
    "..OOOOOO..",
    ".OWWWWIIO.",
    "OIIIIIIIIO",
    "OIIIWOIIIO",
    "ODIIOOIIIO",
    "OIIIIIPPDO",
    ".OWWWWDDO.",
    "..OOOOOO..",
)
FRONT = (
    "..OOOOOO..",
    ".OWWWWIIO.",
    "OIIIIIIIIO",
    "OIWOIIWOIO",
    "OIOOIIOOIO",
    "OPIIOOIIPO",
    ".OWWWWWWO.",
    "..OOOOOO..",
)


def frame(state, i):
    grid = [["."] * WIDTH for _ in range(HEIGHT)]

    def draw(x, y, *rows):
        for dy, row in enumerate(rows):
            for dx, pixel in enumerate(row):
                if pixel != ".":
                    grid[y + dy][x + dx] = pixel

    asleep = state == "sleeping"
    alert = state in ("asking", "waiting")
    failed = state == "failed"
    dip = int(i in (3, 4, 5))
    blink = i == 4
    shading = str.maketrans("hb", "DZ" if asleep else "HB")
    for x, y, plate in PLATES:
        draw(x, y + (5 - dip if asleep else 0),
             *(row.translate(shading) for row in plate))

    # Tail spikes, round belly and stubby feet.
    wag = (0, -1, -1, 0, 1, 0)[i]
    if asleep or failed:
        draw(18, 13, "...H.H", "OO.IIO", "IIOIIO", "DIDDO", "OOOO")
    else:
        draw(18, 9 + wag, "...H.H", "...IIO", "..OIIO", ".OIIDO", "OIIDOO", "ODOO")
    if asleep:
        draw(8, 10 - dip, *BODY[:5 + dip])
        draw(9, 15, "OIIIWWWIIDO", "OIIDOODIIO", "OOOO..OOOO")
    else:
        draw(9, 7, *BODY)

    # The same small slate desk and laptop as the other agents.
    draw(0, 13, "OLLLLLLLO", "OOOOOOOOO", "OL.....LO", "OL.....LO", "OO.....OO")
    if asleep:
        draw(1, 12, "OOOOOOOO")
    elif failed:
        draw(0, 7, "OOOO", "OLFFF", "OLFYF", "OLFYF", "OLFFF", "OLFYF")
    else:
        draw(0, 8, "OOO", "OLCC", ".OLCC", ".OLCC", ".OLCC")

    face = list(FRONT if alert else HEAD)
    if asleep or blink:
        face[3] = "OIIIIIIIIO"
        face[4] = "OIOOIIOOIO" if alert else "ODIIOOOIIO"
    if asleep:
        draw(3, 6 - dip, *face)
        draw(6, 13, "OIIIO", ".OOO")
        draw(6, 0, "ZZZZ", "..Z", ".Z", "ZZZZ")
    elif alert:
        draw(5, 4 + dip, *face)
        draw(7, 11 + i % 2, ".OOO", "OIIO", "ODDIO", ".OOO")
        if state == "asking":
            draw(0, int(i in (2, 3)), ".WWW.", "WWOWW", "WWOWW", "WWWWW", "WWOWW", ".WWW.")
    elif failed:
        if not blink:
            face[2:5] = ["OIIIIIOIIO", "OIIIOOIIIO", "ODIIWOIIIO"]
        draw(5, 6 + dip, *face)
        draw(8, 13 + dip, ".OO", "OIIO", ".OO")
    else:
        draw(5, 5 + dip, *face)
        draw(6, 12 + i % 2, ".OOOO", "OIIIO", ".OOO")
    return grid


def generate(state, duration):
    name = "stegosaurus" + ("" if state == "working" else "-" + state)
    folder = ROOT / name
    folder.mkdir(exist_ok=True)
    frames = [frame(state, i) for i in range(6)]
    width = WIDTH * len(frames)
    preview = Image.new("RGB", (width, HEIGHT))
    paths = {key: [] for key in COLORS}
    for y in range(HEIGHT):
        x = 0
        for key, group in groupby(pixel for f in frames for pixel in f[y]):
            n = len(list(group))
            if key != ".":
                paths[key].append(f"M{x} {y}h{n}v1h-{n}z")
                preview.paste(COLORS[key], (x, y, x + n, y + 1))
            x += n
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {HEIGHT}" shape-rendering="crispEdges">']
    for key, runs in paths.items():
        if runs:
            svg.append(f'  <path fill="{COLORS[key]}" d="{"".join(runs)}"/>')
    (folder / f"{name}.svg").write_text("\n".join(svg + ["</svg>", ""]))
    preview.resize((width * 12, HEIGHT * 12), Image.Resampling.NEAREST).save(folder / "preview.png")
    meta = dict(frameWidth=WIDTH, frameHeight=HEIGHT, frameCount=len(frames),
                suggestedFrameDurationMs=duration)
    (folder / "meta.json").write_text(json.dumps(meta, indent=2) + "\n")


if __name__ == "__main__":
    for state, ms in (("working", 220), ("asking", 320), ("waiting", 320),
                      ("failed", 380), ("sleeping", 450)):
        generate(state, ms)
