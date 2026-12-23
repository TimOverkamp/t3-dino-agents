<div align="center">

# Dino Agents

**A pure-black OLED theme for T3 Code where every working agent gets a tiny pixel dinosaur at its own laptop.**

</div>

| ![Brachiosaurus at a desk with books](assets/brachiosaurus.gif) | ![Pterodactyl hovering at a floating laptop](assets/pterodactyl.gif) | ![Ankylosaurus with a club tail](assets/ankylosaurus.gif) | ![Stegosaurus with blue plates](assets/stegosaurus.gif) |
| :---: | :---: | :---: | :---: |
| **Brachiosaurus** | **Pterodactyl** | **Ankylosaurus** | **Stegosaurus** |
| Librarian with a stack of books | Hovering at a floating laptop | Club-tailing a sparky gadget | Typing with a gentle tail wag |

| ![Triceratops with a purple frill](assets/triceratops.gif) | ![Parasaurolophus with a long crest](assets/parasaurolophus.gif) | ![Spinosaurus with an orange sail](assets/spinosaurus.gif) | ![T-Rex with tiny arms](assets/trex.gif) |
| :---: | :---: | :---: | :---: |
| **Triceratops** | **Parasaurolophus** | **Spinosaurus** | **T-Rex** |
| Three horns and a studded frill | Perks up its crest to ask you something | Long snout, tall striped sail | Tiny arms, steady hustle |

Every dino comes in every color, and you decide who gets what when you install:

![The T-Rex and Spinosaurus in all eight colors](assets/colors.png)

`coral`, `lavender`, `sand`, `sky`, `mint`, `berry`, `teal`, `gold`

While an agent works on a thread, its dinosaur taps away at a glowing cyan screen in that sidebar row. On thread cards the dino stands in the bottom-right corner next to the agent icon, its feet level with the icon; the title truncates just before it and the top line keeps its full width. Idle dinos fade back so the active ones stand out. Dark mode pairs T3 Code's stock palette with a pure `#000000` OLED background; light mode uses the stock light palette.

## Install

You need Python 3.9 or newer, nothing else.

```sh
git clone https://github.com/TimOverkamp/t3-dino-agents.git
cd t3-dino-agents
python3 install.py
```

It asks two questions, one about dinos and one about colors. Both have the same answers:

- **random**: every chat gets its own.
- **same**: one for everything.
- **choose**: pick one for each agent, or leave some random.

Then pick the theme "Dino Agents" in T3 Code. If a change doesn't show, switch to another theme and back, or reload the window. Run the installer again whenever you want something else.

### The same dinos on all your machines

A random dino is random per chat, not per visit: it is picked from the chat's own ID, which is the same on every machine that shows the chat. So a chat keeps its dino everywhere, with nothing to sync.

T3 Code installs themes per machine, so run the installer on each one with the same answers. It ends by printing a command that repeats yours without asking, for example:

```sh
python3 install.py --dinos random --colors claude=coral,codex=sky
```

Agents you leave out of a list are random. This is also the way to let an agent install it for you.

## States

![Every dino in every state](assets/states.gif)

Left to right:

- **Working**: typing, with code moving on the screen.
- **Asking**: looks at you with a "?" bubble, because it needs your input or approval.
- **Waiting**: hands off the keys, screen dimmed with a green check.
- **Failed**: head down, a tear, and a red "!" screen.
- **Sleeping**: laptop closed, snoozing on the floor. The brachiosaurus rests its neck on the desk.

## Layout

- `install.py`: asks the questions, then writes the theme and one image with every dino in every color to `~/.t3/userdata/themes`.
- `agents.json`: the agents it asks about. `match` is a CSS selector for the agent's icon in the sidebar row; the entry without `match` covers every other agent.
- `sprites/dinos.py`: all the pixel art. The desk, laptop, face, outline, shading and signals are shared, so the dinos stay one pack. Each frame is 36×27 pixels and is shown at 1x, so pixels stay even. To add a color, add a line to `COLORWAYS`.
- `sprites/render_gifs.py`: renders the images in this README into `assets/`. Needs Pillow.
- `theme/palette.json`: the theme colors.

## How it detects agent state

T3 Code gives each sidebar row an accessible label like `Title, Working, Project`. The CSS matches `working` rows (`, Working`, `, Goal`), `asking` rows (`, Input`, `, Approval`, `, Request`), `waiting` rows (`, Done`, `, Waiting`, `, Woke`), `failed` rows (`, Failed`, `, Limited`), and `sleeping` card rows (`[data-testid="sidebar-row-card"]` without a status label), picking the sprite with `:has()` on the last icon in the agent group. T3 puts the most recently used agent there. Earlier icons are ignored. One-line rows show no agent icon, so they use your answer for "Every other agent". A random dino or color comes from the last characters of the row's `data-sidebar-row`, which holds the chat ID. None of this is a stable theming API, so a T3 Code update can break it.
