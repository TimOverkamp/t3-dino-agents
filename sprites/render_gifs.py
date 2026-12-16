#!/usr/bin/env python3
"""Render animated pixel-art GIFs for the README from sprites/<name>/<name>.svg."""

from __future__ import annotations

import json
import re
from pathlib import Path
from PIL import Image

SPRITES_DIR = Path(__file__).resolve().parent

SCALE = 6
PAD_X = 16
PAD_Y = 14
RADIUS = 10
BORDER_WIDTH = 2

# Subtle border accent per dino matching its primary skin color.
ACCENTS: dict[str, tuple[int, int, int]] = {
    "brachiosaurus": (217, 119, 87),
    "pterodactyl": (140, 123, 209),
    "ankylosaurus": (77, 159, 138),
    "stegosaurus": (103, 170, 255),
    "trex": (74, 222, 128),
}
DEFAULT_ACCENT = (107, 133, 158)


def parse_svg_frames(svg_text: str, fw: int, fh: int, count: int) -> list[Image.Image]:
    """Rasterize horizontal SVG frame strip into RGBA images."""
    frames = [Image.new("RGBA", (fw, fh), (0, 0, 0, 0)) for _ in range(count)]
    for fill, d in re.findall(
        r'<path[^>]*fill=["\']#([0-9a-fA-F]{6})["\'][^>]*d=["\']([^"\']+)', svg_text
    ):
        rgba = tuple(int(fill[i : i + 2], 16) for i in (0, 2, 4)) + (255,)
        for x_s, y_s, n_s in re.findall(r"M(\d+) (\d+)h(\d+)", d):
            x, y, n = int(x_s), int(y_s), int(n_s)
            for i in range(n):
                gx = x + i
                frames[gx // fw].putpixel((gx % fw, y), rgba)
    return frames


def make_oled_card(
    w: int, h: int, r: int, border_rgb: tuple[int, int, int], bw: int
) -> Image.Image:
    """Create a pure-black OLED rounded card with hard 1-bit edges for clean GIF transparency."""
    card = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = card.load()
    fill = (0, 0, 0, 255)
    border = border_rgb + (255,)
    r2 = r * r
    inner_r2 = (r - bw) * (r - bw)

    for y in range(h):
        dy = (r - y - 0.5) if y < r else ((y - (h - r) + 0.5) if y >= h - r else 0.0)
        for x in range(w):
            dx = (r - x - 0.5) if x < r else ((x - (w - r) + 0.5) if x >= w - r else 0.0)
            dist2 = dx * dx + dy * dy
            if dist2 > r2:
                continue
            on_edge = x < bw or x >= w - bw or y < bw or y >= h - bw
            in_corner_ring = (dx > 0.0 or dy > 0.0) and dist2 > inner_r2
            px[x, y] = border if (on_edge or in_corner_ring) else fill
    return card


def to_exact_palette_frames(rgba_frames: list[Image.Image]) -> list[Image.Image]:
    """Convert RGBA frames with 1-bit alpha into exact-palette P-mode frames (no dithering)."""
    w, h = rgba_frames[0].size
    unique_colors = {
        p[:3] for frame in rgba_frames for p in frame.getdata() if p[3] > 0
    }
    colors = sorted(unique_colors)
    if len(colors) > 255:
        raise ValueError(f"GIF palette limit exceeded: {len(colors)} colors")

    sentinel = (255, 0, 255)
    while sentinel in unique_colors:
        sentinel = (sentinel[0], (sentinel[1] + 17) % 256, sentinel[2])

    palette = list(sentinel)
    color_to_idx: dict[tuple[int, int, int], int] = {}
    for idx, color in enumerate(colors, start=1):
        palette.extend(color)
        color_to_idx[color] = idx
    palette.extend([0] * (768 - len(palette)))

    p_frames: list[Image.Image] = []
    for frame in rgba_frames:
        pf = Image.new("P", (w, h), 0)
        pf.putpalette(palette)
        pf_px = pf.load()
        f_px = frame.load()
        for y in range(h):
            for x in range(w):
                r, g, b, a = f_px[x, y]
                if a > 0:
                    pf_px[x, y] = color_to_idx[(r, g, b)]
        p_frames.append(pf)
    return p_frames


def render_sprite_gif(folder: Path) -> Path | None:
    name = folder.name
    svg_path = folder / f"{name}.svg"
    meta_path = folder / "meta.json"
    if not (svg_path.exists() and meta_path.exists()):
        return None

    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    fw = meta["frameWidth"]
    fh = meta["frameHeight"]
    count = meta["frameCount"]
    dur = meta["suggestedFrameDurationMs"]

    svg_frames = parse_svg_frames(svg_path.read_text(encoding="utf-8"), fw, fh, count)
    cw, ch = fw * SCALE + PAD_X * 2, fh * SCALE + PAD_Y * 2

    accent = ACCENTS.get(name, DEFAULT_ACCENT)
    border_rgb = tuple(int(24 * 0.55 + accent[i] * 0.45) for i in range(3))
    base_card = make_oled_card(cw, ch, RADIUS, border_rgb, BORDER_WIDTH)

    rgba_frames: list[Image.Image] = []
    for sf in svg_frames:
        scaled = sf.resize((fw * SCALE, fh * SCALE), Image.Resampling.NEAREST)
        frame = base_card.copy()
        frame.alpha_composite(scaled, (PAD_X, PAD_Y))
        rgba_frames.append(frame)

    p_frames = to_exact_palette_frames(rgba_frames)
    out_path = folder / f"{name}.gif"
    p_frames[0].save(
        out_path,
        save_all=True,
        append_images=p_frames[1:],
        duration=dur,
        loop=0,
        transparency=0,
        disposal=2,
        optimize=False,
    )
    return out_path


def main() -> None:
    for entry in sorted(SPRITES_DIR.iterdir()):
        if entry.is_dir():
            out = render_sprite_gif(entry)
            if out is not None:
                print(f"wrote {out.relative_to(SPRITES_DIR.parent)} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
