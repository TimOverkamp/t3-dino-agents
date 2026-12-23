#!/usr/bin/env python3
"""Render the README images into assets/: <dino>.gif, states.gif and colors.png. Needs Pillow."""

from __future__ import annotations

from pathlib import Path

from PIL import Image

from dinos import COLORWAYS, DINOS, FRAMES, HEIGHT, STATES, WIDTH, frame, palette

ASSETS = Path(__file__).resolve().parents[1] / "assets"

SCALE = 4
PAD_X = 16
PAD_Y = 14
RADIUS = 10
BORDER_WIDTH = 2


def draw(dino: str, state: str, i: int, color: str, scale: int) -> Image.Image:
    rgba = {key: tuple(bytes.fromhex(value[1:])) + (255,) for key, value in palette(color).items()}
    image = Image.new("RGBA", (WIDTH, HEIGHT))
    image.putdata([rgba.get(key, (0, 0, 0, 0)) for row in frame(dino, state, i) for key in row])
    return image.resize((WIDTH * scale, HEIGHT * scale), Image.Resampling.NEAREST)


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


def save_gif(name: str, frames: list[Image.Image], duration: int) -> None:
    first, *rest = to_exact_palette_frames(frames)
    first.save(ASSETS / name, save_all=True, append_images=rest, duration=duration, loop=0,
               transparency=0, disposal=2, optimize=False)
    print(f"wrote assets/{name}")


def grid(cells: list[list[Image.Image]], gap: int = 12) -> Image.Image:
    """Lay equally sized sprites out on one black card."""
    w, h = cells[0][0].width + gap, cells[0][0].height + gap
    card = make_oled_card(len(cells[0]) * w + gap, len(cells) * h + gap, RADIUS, (40, 40, 40), BORDER_WIDTH)
    for y, row in enumerate(cells):
        for x, cell in enumerate(row):
            card.alpha_composite(cell, (gap + x * w, gap + y * h))
    return card


def main() -> None:
    for dino, color in DINOS.items():
        accent = bytes.fromhex(COLORWAYS[color][1][1:])
        border = tuple(int(24 * 0.55 + c * 0.45) for c in accent)
        card = make_oled_card(WIDTH * SCALE + PAD_X * 2, HEIGHT * SCALE + PAD_Y * 2, RADIUS, border, BORDER_WIDTH)
        frames = []
        for i in range(FRAMES):
            frames.append(card.copy())
            frames[-1].alpha_composite(draw(dino, "working", i, color, SCALE), (PAD_X, PAD_Y))
        save_gif(f"{dino}.gif", frames, STATES["working"])
    save_gif("states.gif", [grid([[draw(d, s, i, c, 3) for s in STATES] for d, c in DINOS.items()])
                            for i in range(FRAMES)], STATES["asking"])
    grid([[draw(d, "working", 0, c, 3) for c in COLORWAYS] for d in ("trex", "spinosaurus")]).save(ASSETS / "colors.png")
    print("wrote assets/colors.png")


if __name__ == "__main__":
    main()
