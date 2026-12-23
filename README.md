<div align="center">

# Dino Agents

**A pure-black OLED theme for T3 Code where every working agent gets a tiny pixel dinosaur at its own laptop.**

</div>

| ![Brachiosaurus librarian](assets/brachiosaurus.gif) | ![Hovering pterodactyl](assets/pterodactyl.gif) | ![Ankylosaurus tinkerer](assets/ankylosaurus.gif) | ![Stegosaurus with blue plates](assets/stegosaurus.gif) |
| :---: | :---: | :---: | :---: |
| **Brachiosaurus** | **Pterodactyl** | **Ankylosaurus** | **Stegosaurus** |
| `Claude` | `Antigravity` | `Pi` | `Codex` |
| Librarian with a stack of books | Hovering at a floating laptop | Club-tailing a sparky gadget | Typing with a gentle tail wag |

| ![Triceratops with a purple frill](assets/triceratops.gif) | ![Parasaurolophus with a long crest](assets/parasaurolophus.gif) | ![Spinosaurus with an orange sail](assets/spinosaurus.gif) | ![Mint T-Rex](assets/trex.gif) |
| :---: | :---: | :---: | :---: |
| **Triceratops** | **Parasaurolophus** | **Spinosaurus** | **T-Rex** |
| `OpenCode` | `Kiro` | `Grok Build` | `Everything else` |
| Three horns and a studded frill | Perks up its crest to ask you something | Long snout, tall striped sail | Tiny arms, steady hustle |

These are only the defaults: [any agent can have any dino in any color](#pick-your-own-dinos).

While an agent works on a thread, its dinosaur taps away at a glowing cyan screen in that sidebar row. On thread cards the dino stands in the bottom-right corner next to the agent icon, its feet level with the icon; the title truncates just before it and the top line keeps its full width. Idle dinos fade back so the active ones stand out. Dark mode pairs T3 Code's stock palette with a pure `#000000` OLED background; light mode uses the stock light palette.

## States

![Every dino in every state](assets/states.gif)

Left to right:

- **Working**: typing, with code moving on the screen.
- **Asking**: looks at you with a "?" bubble, because it needs your input or approval.
- **Waiting**: hands off the keys, screen dimmed with a green check.
- **Failed**: head down, a tear, and a red "!" screen.
- **Sleeping**: laptop closed, snoozing on the floor. The brachiosaurus rests its neck on the desk.

## Pick your own dinos

Edit `agents.json`, one line per agent, then [build and apply](#build-and-apply):

```json
{ "id": "claude", "dino": "triceratops", "color": "mint", "match": "..." }
```

- `dino`: `brachiosaurus`, `pterodactyl`, `ankylosaurus`, `stegosaurus`, `trex`, `triceratops`, `parasaurolophus` or `spinosaurus`.
- `color`: any colorway below. Leave it out for the dino's own color.
- `match`: a CSS selector for that agent's icon in the sidebar row. To add an agent, add a line with its selector. The entry without `match` is the fallback for every other agent.

![The T-Rex and Spinosaurus in all eight colorways](assets/colors.png)

Colorways, left to right: `coral`, `lavender`, `sand`, `sky`, `mint`, `berry`, `teal`, `gold`. To add your own, add a line to `COLORWAYS` in `sprites/dinos.py`.

## Layout

- `agents.json`: which dino and color each agent gets.
- `sprites/dinos.py`: all the pixel art. The desk, laptop, face, outline, shading and signals are shared, so the dinos stay one pack. Each frame is 36×27 pixels and is shown at 1x, so pixels stay even.
- `sprites/render_gifs.py`: renders the images in this README into `assets/`.
- `theme/palette.json`: the theme colors.
- `build.py`: combines all of it into `theme/dino-agents.json`, embedding one small PNG sheet per agent (themes cap CSS at 100k characters). That file is generated, so don't edit it by hand.

## Build and apply

```sh
python3 build.py                   # after editing agents.json, the art or the palette
python3 sprites/render_gifs.py     # only to refresh the README images, needs Pillow
```

Then install it:

```sh
cp theme/dino-agents.json ~/.t3/userdata/themes/dino-agents.json
```

and switch T3 Code to the theme `dino-agents` (or ask an agent in T3 Code to switch to it; it calls `t3_theme_set` with `themeId: "dino-agents"`, which needs a full-access thread). If the change doesn't show, switch to another theme and back, or reload the window.

## How it detects agent state

T3 Code gives each sidebar row an accessible label like `Title, Working, Project`. The CSS matches `working` rows (`, Working`, `, Goal`), `asking` rows (`, Input`, `, Approval`, `, Request`), `waiting` rows (`, Done`, `, Waiting`, `, Woke`), `failed` rows (`, Failed`, `, Limited`), and `sleeping` card rows (`[data-testid="sidebar-row-card"]` without a status label), picking the sprite with `:has()` on the last icon in the agent group. T3 puts the most recently used agent there. Earlier icons are ignored, so an unrecognized last agent gets the default T-Rex. Neither the labels nor the icon markup is a stable theming API, so a T3 Code update can break it.
