#!/usr/bin/env python3
"""All dinos as pixel art: any dino, any state, any colorway.

frame() returns rows of one-letter color keys and palette() turns those into hex colors.
Desk, laptop, face, signals, outline and shading are shared, so the dinos stay one pack.
"""
WIDTH, HEIGHT, FRAMES = 36, 27, 6

# state -> milliseconds per frame
STATES = {"working": 260, "asking": 320, "waiting": 320, "failed": 380, "sleeping": 450}

# dino -> the colorway it wears in the README
DINOS = {
    "brachiosaurus": "coral",
    "pterodactyl": "lavender",
    "ankylosaurus": "sand",
    "stegosaurus": "sky",
    "trex": "mint",
    "triceratops": "berry",
    "parasaurolophus": "teal",
    "spinosaurus": "gold",
}

# o outline, b base, h light, d shade, c belly, a accent (plates, frill, crest, sail), e accent light
COLORWAYS = {
    "coral": ("#5A2A1E", "#EE8A66", "#FFB496", "#C4623F", "#FFE9D2", "#4FA08B", "#8AD3BD"),
    "lavender": ("#372B62", "#A08CEB", "#CDBFFF", "#7560C4", "#EDE7FF", "#F2A24B", "#FFD08A"),
    "sand": ("#533A1C", "#DDB273", "#F6D9A6", "#B08345", "#FFF3D8", "#96603A", "#C98F5C"),
    "sky": ("#20365C", "#A9D1FF", "#E4F2FF", "#749ED5", "#F7FCFF", "#2868EB", "#67AAFF"),
    "mint": ("#1B4A3C", "#5BE08E", "#A6F7C0", "#2FA765", "#E2FFE9", "#1F9B72", "#4CCB9B"),
    "berry": ("#5A1C46", "#EE78B8", "#FFB0DA", "#BD4688", "#FFE6F3", "#8E4BD0", "#BE8AF2"),
    "teal": ("#123F4A", "#3EC6C6", "#8EECE6", "#1F8F98", "#DDFBF6", "#F0719A", "#FFA9C3"),
    "gold": ("#5B3A0C", "#FBCB3C", "#FFE88C", "#D0962A", "#FFF7D6", "#EA6A35", "#FFA064"),
}

# props and signals look the same on every dino
SHARED = {
    "w": "#FFFFFF",  # eye glint, code
    "i": "#FFF8E4",  # horns and spikes
    "l": "#7E98B2",  # desk and laptop
    "k": "#4C6078",  # desk and laptop, shaded
    "s": "#38BDF8",  # screen
    "x": "#22394B",  # screen, dimmed
    "g": "#4ADE80",  # done check
    "r": "#B4232F",  # screen, failed
    "y": "#FFCB45",  # speech bubble, warning, sparks
    "z": "#D5E2F5",  # Zzz, smoke
}

SCREENS = {
    "asking": ("sssss", "sssss", "sssss", "sssss", "sssss"),
    "waiting": ("xxxxx", "xxxxg", "xgxgx", "xxgxx", "xxxxx"),
    "failed": ("rryrr", "rryrr", "rryrr", "rrrrr", "rryrr"),
}
CODE = ("swwss", "swsss", "swwws", "swsws")

# wing shapes, anchored at the shoulder: raised, level, lowered
WINGS = {
    "up": (-10, (
        "..........bb.", "........bbbb.", ".......bbbbb.", "......bbbbbbb", ".....bbbbbbbb", "....bbbbbbbbb",
        "...bbbbbbbbbb", "..bbbbbb.bbbb", ".bbbbbb...bb.", "bbbbb......b.")),
    "level": (-3, (
        "bbb..........", "bbbbbbbbb....", "bbbbbbbbbbbb.", ".bbbbbbbbbbbb", "..bbbbb.bbbbb", "...bbb...bbb.", "....b.....b..")),
    "down": (-2, (
        "bbbb.......", "bbbbbbb....", ".bbbbbbbb..", ".bbbbbbbbb.", "..bbbbbbbb.", "...bb.bbbbb", ".......bbbb", "........bb.")),
}

# dino -> head x, y, radius x, y and body x, y, radius x, y
SHAPES = {
    "brachiosaurus": (16, 5, 4.2, 3.3, 24, 18.5, 6.6, 4.9),
    "pterodactyl": (17, 8, 4.3, 3.6, 20, 16, 4, 4.6),
    "ankylosaurus": (14, 14, 4.4, 3.6, 23, 18.5, 7.2, 5),
    "stegosaurus": (15, 12, 4.4, 3.6, 24, 18.5, 7, 5.4),
    "trex": (18, 6.5, 5.2, 4.4, 22, 17.5, 5.8, 6.4),
    "triceratops": (15, 12, 4.6, 3.8, 25, 18.5, 6.6, 5.3),
    "parasaurolophus": (17, 9, 4.4, 3.6, 24, 18.5, 6.4, 5.2),
    "spinosaurus": (17, 9, 4.4, 3.6, 24, 18.5, 6.6, 5.2),
}

# dino -> snout x, y (from the head's center), radius x, y
SNOUTS = {
    "pterodactyl": (-3, 1, 2, 1.8),
    "brachiosaurus": (-3, 1, 3.4, 2.2),
    "ankylosaurus": (-3, 1, 3, 2.3),
    "stegosaurus": (-4, 1, 3.2, 1.9),
    "trex": (-5.5, 1.5, 5.2, 3.1),
    "triceratops": (-4, 1, 2.9, 2.2),
    "parasaurolophus": (-5, 1.5, 3.4, 1.6),
    "spinosaurus": (-6, 1.5, 4.4, 1.7),
}


def palette(color):
    return dict(zip("obhdcae", COLORWAYS[color])) | SHARED


def oval(cx, cy, rx, ry):
    return {(x, y) for x in range(WIDTH) for y in range(HEIGHT)
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1}


def limb(x0, y0, x1, y1, r0, r1):
    """A tapered stroke, used for necks, tails, arms, wings and crests."""
    return {p for t in range(25) for p in oval(*(a + (b - a) * t / 24 for a, b in (
        (x0, x1), (y0, y1), (r0, r1), (r0, r1))))}


def shaded(points, base="b", light="h", shade="d"):
    return {(x, y): light if (x, y - 1) not in points else shade if (x, y + 1) not in points else base
            for x, y in points}


def accent(points):
    return shaded(points, "a", "e", "a")


def stamp(x, y, *rows):
    return {(x + dx, y + dy): c for dy, row in enumerate(rows) for dx, c in enumerate(row) if c != "."}


def frame(dino, state, i):
    grid = {}

    def put(pixels, outline=True):
        if outline:
            grid.update({near: "o" for x, y in pixels
                         for near in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)) if near not in pixels})
        grid.update(pixels)

    working, asking, failed, asleep = (state == s for s in ("working", "asking", "failed", "sleeping"))
    front = state in ("asking", "waiting")
    limp = failed or asleep
    flying = dino == "pterodactyl" and not asleep
    dip = int(i > 2)
    wag = 0 if limp else (0, -1, -1, 0, 1, 0)[i]

    hx, hy, hw, hh, bx, by, bw, bh = SHAPES[dino]
    if asleep:
        by, bh = 21.5, 3.9
        hx, hy = (7, 13) if dino == "brachiosaurus" else (15, 21.5)  # the long neck rests on the desk
        hy -= dip if dino != "brachiosaurus" else 0
        bh += dip * .6
    else:
        hy += dip + 2 * failed
        by += dip * flying
    back = by - bh

    # desk and laptop, with a stack of books for the librarian
    left = 4 if dino == "brachiosaurus" else 1
    if flying:
        desk = 11 + dip
        put(stamp(1, desk + 9, "s..w..s." if i % 2 else ".w..s..w"), False)
    else:
        desk = 12
        put(stamp(0, 19, "l" * (10 + left), "k" * (10 + left)))
        put({(x, y): "k" if y == 25 else "l" for x in (1, 8 + left) for y in range(22, 26)})
        if left > 1:
            put(stamp(0, 14, "aaa", "eee", "rrr", "iii", "aaa"))
    if asleep:
        put(stamp(left, 17, "llllllll"))
    else:
        rows = SCREENS.get(state) or ("sssss", CODE[i % 4], "sssss", CODE[(i + 2) % 4], "sssss")
        put(stamp(left, desk, *("l" + row for row in rows), "llllllll"))

    turn = .6 if front else 1  # facing you shortens the snout
    x, y, w, h = SNOUTS[dino]
    head = oval(hx, hy, hw, hh) | oval(hx + x * turn, hy + y, w, h)

    # tail, plates, sail and wing go behind the body
    if flying:
        lift, wing = WINGS["down" if failed or i > 3 else "level" if i in (0, 3) else "up"]
        put(shaded(set(stamp(int(bx) + 2, int(by) + lift, *wing))))
        put(stamp(int(bx) - 2, int(by) + 4, "bb.bb", "dd.dd"))
    elif dino == "pterodactyl":
        put(shaded(limb(bx + 1, 20, 33, 23, 3, .8)))
    elif dino == "ankylosaurus":
        cx, cy = (32, 22) if limp else (32, (12, 9, 8, 13, 19, 15)[i] if working else 11 + wag)
        if not limp:
            put(stamp(29, 23, "llllll", "lsylsl", "kkkkkk"))
        put(shaded(limb(28, 20, cx, cy, 1.8, 1.1)))
        put(accent(oval(cx, cy, 2.9, 2.7)))
        if working and i == 4:
            put(stamp(27, 19, "y.......", "........", ".w.....y"), False)
    else:
        tx, ty = (33, 23) if limp else (33, 14 + wag)
        put(shaded(limb(28, 21, tx, ty, 2.8 if dino == "trex" else 2.2, .8)))
        if dino == "stegosaurus":
            put(stamp(tx - 2, ty - 3, "i..i", ".i.i"))
    if dino == "stegosaurus":
        top = int(back)
        put(stamp(30, top - 1, "..e.", ".ea.", "eeaa", "eeaa", ".aa."))
        put(stamp(25, top - 6, "..e..", ".eea.", ".eea.", "eeaaa", "eeaaa", "eeaaa", ".aaa."))
        put(stamp(20, top - 6, "..e..", ".eea.", ".eea.", "eeaaa", "eeaaa", "eeaaa", ".aaa."))
    elif dino == "spinosaurus":
        sail = {p for p in oval(25, back + 3, 7, 7 if asleep else 11) if p[1] < by}
        put({(x, y): "e" if x % 3 == 0 else "a" for x, y in sail})

    # body, belly and stubby feet
    body = oval(bx, by, bw, bh)
    if dino == "brachiosaurus" and asleep:
        body |= limb(bx - 2, by, hx + 2, hy + 1, 3.2, 2.4)
    elif dino == "trex" and not asleep:
        for n in range(5):
            put(accent(oval(hx + 5 + n * .9, hy - 2 + n * 3, 1.8, 1.2)))
        body |= head | limb(bx, by, hx + 1.5, hy + 1, 4.4, 3.6)
    else:
        body |= limb(bx - 3, by - 1, hx + 1.5, hy + 1.5, 3.2, 2.3)
    if not asleep and not flying:
        body |= {(int(bx) + dx, y) for dx in (-4, -3, -2, 3, 4, 5) for y in range(int(by), 26)}
    put(shaded(body))
    put({p: "c" for p in oval(bx - bw * .45, by + 1.5, bw * .45, bh * .6) & body}, False)
    if dino == "ankylosaurus":
        put(accent({p for p in oval(bx + 1, by - .5, bw, bh + .6) if p[1] <= by}))
        for n, x in enumerate((19, 23, 27)):
            put(stamp(x, int(back) - 1 - 2 * (n == 1), ".i.", "iii"))
            put(stamp(x + 2 * (n < 2), int(by) - 2, "ee"), False)

    # arms: tapping the keys, or off them
    if working:
        reach = 13 if dino == "trex" else 10 + left // 2
        put(shaded(limb(bx - 4, by - 1, reach, desk + 4 + i % 2, 1.1, 1.1)))
    elif not asleep:
        put(shaded(oval(bx - 5, by + 1 - asking * (i % 2), 1.8, 1.4)))

    # frill, crests and spikes behind the head
    if dino == "triceratops":
        fx = hx + (1.5 if front else 3)
        frill = oval(fx, hy - 1.5, 7.2, 6)
        put(accent(frill))
        put({p: "i" for p in frill - oval(fx, hy - 1.5, 6.2, 5) if (p[0] + p[1]) % 3 == 0}, False)
    elif dino == "parasaurolophus":
        tip = (29, hy + 2) if limp else (22, 1 + dip) if asking else (28, hy - 5)
        put(accent(limb(hx + 1, hy - 1.5, *tip, 2.1, 1.2)))
    elif dino == "pterodactyl":
        head |= limb(hx - 3, hy + 1, hx - (7 if front else 9), hy + 3, 1.9, .6)
        head |= limb(hx + 1, hy - 1.5, 27, hy + 2 if limp else hy - 5, 2.2, .7)

    # head
    if dino != "trex" or asleep:
        put(shaded(head))
    if dino == "triceratops":
        top = int(hy - hh)
        for x, lean in ((hx - 4, -1), (hx + 1, 1)) if front else ((hx - 4, -1), (hx, -1)):
            put(stamp(x, top - 3, *(("i...", "ii..", ".ii.", ".ii.") if lean < 0 else ("..i.", ".ii.", "ii..", "ii.."))))
    face(put, state, hx, int(hy), blink=i == 4, front=front, tear=i // 2 % 2, dino=dino)
    if dino == "triceratops":
        put(stamp(hx - (5 if front else 6), int(hy) - 1, "i", "i"))

    # speech bubble, Zzz, smoke
    if asking and i < 4:
        put(stamp(1, 1 + int(i in (1, 2)), ".yyyyy.", "yyoooyy", "yoyyyoy", "yyyyooy", "yyyooyy", "yyyyyyy",
                  "yyyooyy", ".yyyyy.", "..yy..."))
    elif asleep:  # always there, drifting one pixel at a time so it never pops
        put(stamp(17 if dino == "brachiosaurus" else 4, 5 - (0, 1, 2, 2, 1, 0)[i], "zzzzz", "...zz", "..zz.", ".zz..", "zzzzz"))
    elif failed and i in (1, 2, 3):
        put(stamp(3 + i % 2, desk - 1 - 2 * i, "zz", "z."))
    return ["".join(grid.get((x, y), ".") for x in range(WIDTH)) for y in range(HEIGHT)]


def face(put, state, x, y, blink, front, tear, dino):
    closed = blink or state == "sleeping"
    eye = ("..", "oo") if closed else ("wo", "oo", "oo") if dino == "trex" else ("wo", "oo")
    for ex in (x - 3, x + 1) if front else (x - 2,):
        put(stamp(ex, y - 1, *eye), False)
    if state == "failed":
        put(stamp(x - 2, y + 1 + tear, "s"), False)
    if dino == "trex":
        put(stamp(x - (7 if front else 9), y + 1, "d"), False)
    if dino == "pterodactyl" or state == "sleeping":
        return
    if state == "failed":
        put(stamp(x - 6, y + 2, "ooo.", "...o"), False)
    elif dino != "trex":
        put(stamp(x - (4 if front else 7), y + 1, "...o", "ooo."), False)
