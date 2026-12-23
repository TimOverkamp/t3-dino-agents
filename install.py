#!/usr/bin/env python3
"""Ask which dinos and colors you want, then install the theme into T3 Code.

Skip the questions with --dinos and --colors: a name for everything, "random" for one per chat,
or a list such as claude=trex,codex=random (agents left out are random).
"""
import argparse
import json
import os
import struct
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "sprites"))
from dinos import COLORWAYS, DINOS, FRAMES, HEIGHT, SHARED, STATES as DURATIONS, WIDTH, frame, palette  # noqa: E402

THEMES = Path(os.environ.get("T3CODE_HOME") or Path.home() / ".t3") / "userdata" / "themes"
AGENTS = json.loads((ROOT / "agents.json").read_text())["agents"]
RANDOM = "random"

ROW = "[data-sidebar-row]"
LABEL = lambda *words: ":is(" + ", ".join(f'[aria-label*=", {w}"]' for w in words) + ")"
WORKING_WORDS = ("Working", "Goal")
ASKING_WORDS = ("Input", "Approval", "Request")
WAITING_WORDS = ("Done", "Waiting", "Woke")
FAILED_WORDS = ("Failed", "Limited")
STATES = {
    "working": ROW + LABEL(*WORKING_WORDS),
    "asking": ROW + LABEL(*ASKING_WORDS),
    "waiting": ROW + LABEL(*WAITING_WORDS),
    "failed": ROW + LABEL(*FAILED_WORDS),
    # asleep: full card rows (they show the agent icon) with no status label
    "sleeping": ROW + '[data-testid="sidebar-row-card"]'
    + f":not({LABEL(*WORKING_WORDS, *ASKING_WORDS, *WAITING_WORDS, *FAILED_WORDS)[4:-1]})",
}
ANY = ":is(" + ", ".join(STATES.values()) + ")"
CARD = '[data-testid="sidebar-row-card"]'
# the card's agent-icon slot (bottom line, right end): the dino sits just right of it
AGENT_SLOT = 'span[aria-hidden="true"].pointer-events-none.inline-flex.shrink-0'
# T3 renders previous providers first, then the current icon (possibly wrapped).
LAST_ICON = f"{AGENT_SLOT} > span > :last-child"
CURRENT_AGENT = f":is({LAST_ICON}, {LAST_ICON} *)"
# the card line just above the agent-icon line (the title): the raised dino reaches into its right end
TITLE_LINE = 'div.flex.min-w-0:has(+ div.flex.min-w-0 ' + AGENT_SLOT + ')'


HEX = "0123456789abcdef"
STRIP = WIDTH * FRAMES


def ask(prompt: str, options: list[str]) -> str:
    """A number or a name from options; Enter takes the first."""
    while True:
        answer = input(f"{prompt} [{options[0]}]: ").strip().lower() or options[0]
        if answer in options:
            return answer
        if answer.isdecimal() and 1 <= int(answer) <= len(options):
            return options[int(answer) - 1]
        print(f"  Please type a number from 1 to {len(options)}, or a name.")


def choose(kind: str, names: list[str]) -> dict[str, str]:
    """Ask for one name per agent id."""
    ways = [RANDOM, "same", "choose"]
    print(f"\nWhich {kind}?\n  1) random: every chat gets its own\n  2) same: one {kind} for everything"
          f"\n  3) choose: pick one for each agent")
    way = ask("Your pick", ways)
    if way == RANDOM:
        return {agent["id"]: RANDOM for agent in AGENTS}
    options = names if way == "same" else [RANDOM, *names]
    print("\n" + "\n".join(f"  {n}) {name}" for n, name in enumerate(options, 1)))
    if way == "same":
        name = ask(f"The {kind}", options)
        return {agent["id"]: name for agent in AGENTS}
    return {agent["id"]: ask(agent["name"], options) for agent in AGENTS}


def parse(kind: str, text: str, names: list[str]) -> dict[str, str]:
    """The same answers from a --dinos or --colors value."""
    ids = [agent["id"] for agent in AGENTS]
    picks = dict(part.partition("=")[::2] for part in text.split(",")) if "=" in text else dict.fromkeys(ids, text)
    for agent, name in picks.items():
        if agent not in ids:
            sys.exit(f"Unknown agent {agent!r}, pick from: {', '.join(ids)}")
        if name not in (RANDOM, *names):
            sys.exit(f"Unknown {kind} {name!r}, pick from: {', '.join((RANDOM, *names))}")
    return dict.fromkeys(ids, RANDOM) | picks


def flag(picks: dict[str, str]) -> str:
    """The shortest value parse() turns back into picks."""
    names = set(picks.values())
    return names.pop() if len(names) == 1 else ",".join(f"{agent}={name}" for agent, name in picks.items())


def sprite_sheet() -> bytes:
    """One PNG with everything: a column per color and frame, a row per dino and state."""
    colors = ["#000000", *SHARED.values()]
    keys = []
    for color in COLORWAYS:
        keys.append({".": 0} | {key: n for n, key in enumerate(SHARED, 1)})
        for key, value in palette(color).items():
            if key not in SHARED:
                keys[-1][key] = len(colors)
                colors.append(value)
    raw = b""
    for dino in DINOS:
        for state in DURATIONS:
            for rows in zip(*(frame(dino, state, i) for i in range(FRAMES))):
                raw += b"\0" + bytes(key[pixel] for key in keys for pixel in "".join(rows))
    chunk = lambda t, data: struct.pack(">I", len(data)) + t + data + struct.pack(">I", zlib.crc32(t + data))
    size = struct.pack(">IIBBBBB", STRIP * len(COLORWAYS), HEIGHT * len(DURATIONS) * len(DINOS), 8, 3, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", size) + chunk(b"PLTE", bytes.fromhex("".join(c[1:] for c in colors)))
            + chunk(b"tRNS", b"\0") + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def build_css(dinos: dict[str, str], colors: dict[str, str]) -> str:
    css = [f"""/* Dino Agents: a little dinosaur at the end of each sidebar thread row: working while the agent runs,
   asking you with a bubble when it needs input or approval, content with a check when it is done, sad when it failed, asleep otherwise.
   Generated by install.py. The dinos are in the image next to this theme file. */
@keyframes dino {{
  from {{ background-position-x: calc(var(--dino-color) * -{STRIP}px); }}
  to {{ background-position-x: calc(var(--dino-color) * -{STRIP}px - {STRIP}px); }}
}}
{ANY} {{ position: relative !important; }}
{ANY}::after {{
  content: ""; position: absolute; right: 4px; top: 50%; transform: translateY(-50%); width: {WIDTH}px; height: {HEIGHT}px;
  background: var(--theme-background-image) 0 calc((var(--dino) * {len(DURATIONS)} + var(--dino-state)) * -{HEIGHT}px) no-repeat;
  animation: dino var(--dino-time) steps({FRAMES}) infinite;
  image-rendering: pixelated; pointer-events: none; z-index: 2; transition: opacity .15s, filter .15s;
}}
/* one-line rows: dino at the end of the row */
{ANY}:not({CARD}) {{ padding-inline-end: {WIDTH + 10}px !important; }}
/* cards: dino at the bottom right, its feet level with the agent icon just left of it; the title truncates before it, the top line keeps its full width */
{ANY}{CARD}::after {{ top: auto; bottom: 10px; right: 6px; transform: none; }}
{ANY}{CARD} {TITLE_LINE} {{ padding-inline-end: {WIDTH - 2}px; }}
{ANY}{CARD} {AGENT_SLOT} {{ padding-inline-end: {WIDTH}px; }}
/* asleep: fade back so working, asking and failed dinos stand out; full strength on hover or keyboard focus */
{STATES["sleeping"]}::after {{ opacity: .5; filter: grayscale(.6); }}
{STATES["sleeping"]}:is(:hover, :focus-visible)::after {{ opacity: .85; filter: none; }}
@media (prefers-reduced-motion: reduce) {{ {ANY}::after {{ animation-play-state: paused !important; }} }}"""]
    for n, (state, ms) in enumerate(DURATIONS.items()):
        css.append(f"{STATES[state]} {{ --dino-state: {n}; --dino-time: {ms * FRAMES}ms; }}")

    # Random but fixed per chat: a row's id ends in the chat's own random id, which is the same on every machine.
    # The last hex digit picks the dino, the one before it the color.
    ends = {"dino": lambda digit: [digit], "color": lambda digit: [digit + last for last in HEX]}
    for kind, picks, names in (("dino", dinos, DINOS), ("color", colors, COLORWAYS)):
        if RANDOM in picks.values():
            for n in range(len(names)):
                rows = [f'{ROW[:-1]}$="{end}"]' for digit in HEX[n::len(names)] for end in ends[kind](digit)]
                css.append(f"{', '.join(rows)} {{ --random-{kind}: {n}; }}")
    for agent in sorted(AGENTS, key=lambda a: "match" in a):  # the fallback first, so the others override it
        value = lambda kind, name, names: f"var(--random-{kind}, 0)" if name == RANDOM else list(names).index(name)
        row = ROW + (f":has({agent['match']}{CURRENT_AGENT})" if "match" in agent else "")
        css.append(f"/* {agent['name']} */ {row} {{ --dino: {value('dino', dinos[agent['id']], DINOS)}; "
                   f"--dino-color: {value('color', colors[agent['id']], COLORWAYS)}; }}")
    return "\n".join(css)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dinos", help=f"{RANDOM}, {', '.join(DINOS)}, or a list per agent")
    parser.add_argument("--colors", help=f"{RANDOM}, {', '.join(COLORWAYS)}, or a list per agent")
    args = parser.parse_args()
    if not THEMES.parent.is_dir():
        sys.exit(f"No T3 Code data in {THEMES.parent}. Start T3 Code once, or set T3CODE_HOME.")
    try:
        dinos = parse("dino", args.dinos, list(DINOS)) if args.dinos else choose("dino", list(DINOS))
        colors = parse("color", args.colors, list(COLORWAYS)) if args.colors else choose("color", list(COLORWAYS))
    except (EOFError, KeyboardInterrupt):
        sys.exit("\nNothing installed. Answer the questions in a terminal, or pass --dinos and --colors.")

    theme = json.loads((ROOT / "theme" / "palette.json").read_text())
    theme |= {"version": 1, "css": build_css(dinos, colors)}
    assert len(theme["css"]) < 100_000, f"CSS too long for a T3 theme: {len(theme['css'])}"
    THEMES.mkdir(exist_ok=True)
    (THEMES / "dino-agents.png").write_bytes(sprite_sheet())
    (THEMES / "dino-agents.json").write_text(json.dumps(theme, indent=2) + "\n")
    print(f"\nInstalled in {THEMES}. Pick the theme \"Dino Agents\" in T3 Code.\n"
          f"For the same dinos on another machine, or after an update, run:\n\n"
          f"  python3 install.py --dinos {flag(dinos)} --colors {flag(colors)}\n")


if __name__ == "__main__":
    main()
