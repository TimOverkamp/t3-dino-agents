<div align="center">

# Dino Agents

**A pure-black OLED theme for T3 Code where every working agent gets a tiny pixel dinosaur at its own laptop.**

</div>

| ![Brachiosaurus librarian](sprites/brachiosaurus/brachiosaurus.gif) | ![Hovering pterodactyl](sprites/pterodactyl/pterodactyl.gif) | ![Ankylosaurus tinkerer](sprites/ankylosaurus/ankylosaurus.gif) | ![Stegosaurus with blue plates](sprites/stegosaurus/stegosaurus.gif) | ![Mint T-rex](sprites/trex/trex.gif) |
| :---: | :---: | :---: | :---: | :---: |
| **Brachiosaurus** | **Pterodactyl** | **Ankylosaurus** | **Stegosaurus** | **Mint T-Rex** |
| `Claude` | `Antigravity` | `Pi` | `Codex` | `Everything else` |
| Librarian with a stack of books | Hovering at a floating laptop | Club-tailing a sparky gadget | Typing with a gentle tail wag | Tiny arms, steady hustle |

While an agent works on a thread, its dinosaur taps away at a glowing cyan screen in that sidebar row. On thread cards the dino stands in the bottom-right corner next to the agent icon, its feet level with the icon; the title truncates just before it and the top line keeps its full width. Idle dinos fade back so the active ones stand out. Dark mode pairs T3 Code's stock palette with a pure `#000000` OLED background; light mode uses the stock light palette.

## Layout

- `sprites/<name>/` — one dino in one mood (`trex`, `trex-asking`, `trex-waiting`, `trex-failed`, `trex-sleeping`, …). The Python generators turn ASCII pixel grids into `<name>.svg` (frame strip), `preview.png` and `meta.json`. Run `python3 sprites/stegosaurus/stegosaurus.py` with Pillow installed to regenerate all five Codex poses together.
- `sprites/render_gifs.py` — renders the animated `<name>.gif` showcase cards from each sprite's `.svg` and `meta.json`.
- `agents.json` — which agent gets which sprite per state (`working`, `asking`, `waiting`, `failed`, `sleeping`). `match` is a CSS selector for that agent's icon in the sidebar row; add new agents before the `default` entry, which is the fallback.
- `theme/palette.json` — the theme colors.
- `build.py` — combines all of it into `theme/dino-agents.json`, embedding each sprite as a small PNG (themes cap CSS at 100k characters). That file is generated, so don't edit it by hand.

## Build and apply

```sh
python3 sprites/<name>/<name>.py   # after editing a sprite
python3 sprites/render_gifs.py     # refresh README showcase GIFs
python3 build.py
```

Then install it:

```sh
cp theme/dino-agents.json ~/.t3/userdata/themes/dino-agents.json
```

and switch T3 Code to the theme `dino-agents` (or ask an agent in T3 Code to switch to it; it calls `t3_theme_set` with `themeId: "dino-agents"`, which needs a full-access thread). If the change doesn't show, switch to another theme and back, or reload the window.

## How it detects agent state

T3 Code gives each sidebar row an accessible label like `Title, Working, Project`. The CSS matches `working` rows (`, Working`, `, Goal`), `asking` rows (`, Input`, `, Approval`, `, Request`), `waiting` rows (`, Done`, `, Waiting`, `, Woke`), `failed` rows (`, Failed`, `, Limited`), and `sleeping` card rows (`[data-testid="sidebar-row-card"]` without a status label), picking the sprite with `:has()` on the last icon in the agent group. T3 puts the most recently used agent there. Earlier icons are ignored, so an unrecognized last agent gets the default T-Rex. Missing state sprites are skipped by `build.py`. Neither is a stable theming API, so a T3 Code update can break it.
