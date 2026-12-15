# Dino Agents

A T3 Code theme: while an agent is working on a thread, a little pixel dinosaur sits at the end of that thread's sidebar row and works at a tiny laptop. Each agent gets its own dino.

| Agent | Dino |
| --- | --- |
| Claude | Brachiosaurus librarian |
| Antigravity | Hovering pterodactyl |
| Pi | Ankylosaurus tinkerer |
| everything else | Mint T-rex |

The colors are T3 Code's stock dark palette with a pure-black (OLED) background, and the stock light palette in light mode.

## Layout

- `sprites/<name>/` — one dino: `<name>.py` holds the frames as ASCII pixel grids and writes `<name>.svg` (frame strip), `preview.png` and `meta.json`.
- `agents.json` — which agent gets which sprite. `match` is a CSS selector for that agent's icon in the sidebar row.
- `theme/palette.json` — the theme colors.
- `build.py` — combines all of it into `theme/dino-agents.json`.

## Build and apply

```sh
python3 sprites/<name>/<name>.py   # after editing a sprite
python3 build.py
```

Then install it:

```sh
cp theme/dino-agents.json ~/.t3/userdata/themes/dino-agents.json
```

and switch T3 Code to the theme `dino-agents` (or ask an agent in T3 Code to switch to it). If the change doesn't show, switch to another theme and back, or reload the window.

## How it detects a working agent

T3 Code gives each sidebar row an accessible label like `Title, Working, Project`. The CSS targets rows whose label contains `, Working` or `, Goal`, and picks the sprite with `:has()` on the agent icon inside the row. Neither is a stable theming API, so a T3 Code update can break it.
