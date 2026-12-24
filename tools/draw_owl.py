"""The owl: a round ball with very big eyes and ear tufts. It turns its head right round to you and over its shoulder,
tilts it when it begs, flies with its own barred wings and eats a seed cake off its wing.
The bunny's sibling: same canvas, same outline. Head = one picture put together from tufts, face, eyes and beak;
body and wings are worked out by the small helpers below, so they keep the same look in every pose."""
import math
from petlib import Pet, flip, line, recolour

p = Pet("owl", "Owl", "Birds", "wings")

# ---------------------------------------------------------------- 1. the parts
# A feathers, s their shadow, h their light, D dark bars and tufts, k lines inside, W face and belly, w their shadow,
# E iris, e pupil, G light in the eye, O beak and feet, o their shadow, C seed cake, q its side, S seeds, R its pale top.
FACE = {
    # a little from the side, looking right
    "side": ["...AAAAAAAAAAAA...",
             ".AAAADAADAADAAAAA.",
             ".AAAWWWWWAAWWWWWA.",
             "AAAWWWWWWWAWWWWWWA",
             "AAAWWWWWWWWWWWWWWA",
             "AAAWWWWWWWWWWWWWWA",
             "AAAWWWWWWWOOWWWWWA",
             "AAAWWWWWWWOOWWWWWA",
             "sAAAWWWWWWOoWWWWWA",
             "sAAAWWWWWWWoWWWWA.",
             ".sAAAwWWWWWWWWwAA.",
             "..ssAAAwwwwwwAAA..",
             "....ssssssssss...."],
    "front": ["...AAAAAAAAAAAA...",
              ".AAAADAADDAADAAAA.",
              ".AAWWWWWAAWWWWWAA.",
              "AAWWWWWWAAWWWWWWAA",
              "AWWWWWWWWWWWWWWWWA",
              "AWWWWWWWWWWWWWWWWA",
              "AWWWWWWWOOWWWWWWWA",
              "AWWWWWWWOOWWWWWWWA",
              "AWWWWWWWOoWWWWWWWA",
              "sAWWWWWWWoWWWWWWAs",
              ".sAAwWWWWWWWWwAAs.",
              "..ssAAAwwwwAAAss..",
              "....ssssssssss...."],
}
EYE = {                                                     # near eye 6 x 6; the far one is 5 wide in the side view
    "open": (".EEEE.", "EeeeeE", "EeGeeE", "EeeeeE", "EeeeeE", ".EEEE."),       # a whole yellow ring, one clean light
    "up": (".eeee.", "EeGeeE", "EeeeeE", "EeeeeE", "EEEEEE", ".EEEE."),
    "big": (".eeee.", "eGGeee", "eGGeee", "eeeeee", "EeeeGE", ".EEEE."),       # hungry: wide open, two lights
    "down": (".EEEE.", "EEEEEE", "EeeeeE", "EeGeeE", "EeeeeE", ".eeee."),
    "shut": ("......", "......", "e...e.", "e...e.", ".eee..", "......"),
    "glad": ("......", "......", ".eee..", "e...e.", "e...e.", "......"),
}
EYE5 = {
    "open": (".EEE.", "EeeeE", "EeGeE", "EeeeE", "EeeeE", ".EEE."),
    "up": (".eee.", "EeGeE", "EeeeE", "EeeeE", "EEEEE", ".EEE."),
    "down": (".EEE.", "EEEEE", "EeeeE", "EeGeE", "EeeeE", ".eee."),
    "shut": (".....", ".....", ".e..e", ".e..e", "..ee.", "....."),
    "glad": (".....", ".....", "..ee.", ".e..e", ".e..e", "....."),
}
TUFT = {                                                    # the left tuft; the right one is the mirror picture
    "up": ["D......", "DA.....", "AAA....", ".AhAA..", ".AAhAAA"],
    "perk": ["D......", "DD.....", "DAA....", ".AAA...", ".AhAA..", ".AAhAAA"],
    "low": [".......", ".......", "DD.....", "DAAAA..", "..AAhAA"],
    "back": [".......", ".......", "DDA....", ".DAAAA.", "...AhAA"],
}
PARTS = {
    "wing": ["...AAAA..",
             "..AhhAAA.",
             ".AhAAAAAA",
             ".AAAAAAAA",
             "AAWAAWAAA",
             "ADDADDADD",
             "AAAAAAAA.",
             "DDADDADD.",
             "AAAAAAA..",
             "sDADDA...",
             "sDDD....."],
    "wingF": [".AAA", "AhhA", "AhAA", "AAAA", "AWAW", "DDAD", "AAAA", "DADD", "AAA.", "sD.."],
    "tail": ["...AA", ".AAAA", "ADDAA", "AAADD", ".sDAA"],
    "foot": ["OOOO", "oOoO"],
    "footUp": [".OOO", "OOoO", "o..."],
    "footBack": ["OOO.", "oOOO", "..oO"],
    "footDown": [".OO.", "OOOO", "O.O."],
    # the food: a flat round seed cake, a pale top full of seeds and a baked side
    "cake": ["..RRRSRR..", "RSRRRRRRSR", "RRRRSRRRRR", "CRSRRRRSRC", "CCCRRRRCCC", "CCCCCCCCCq", "qCCCCCCqqq", ".qqqqqqqq."],
    # on the wing it is turned to you: a disc with a baked rim, and then the bites
    "cake1": ["..RRRR..", ".RRSRRR.", "RSRRRSRR", "RRRSRRRC", "RRRRRSRC", "CRSRRRCq", ".CCCCCq."],
    "cake2": ["....RR..", "...RRRR.", "R.RRRSRR", "RRRSRRRC", "RRRRRSRC", "CRSRRRCq", ".CCCCCq."],
    "cake3": [".....RR", "....RSR", "...RRRC", "RSRRSRC", "CCRRRCq", ".CCCCq."],
    "arm": ["...........AAA",               # the near wing folded forward, the cake stands on its tip
            "...AAAAAAAAAAA",
            ".AAhhhAAWAAWAA",
            "AAhAAAAAAAAAA.",
            "AAAADDADDADD..",
            "sAAAAAAAAAA...",
            ".sDDADDADD....",
            "...sDDD......."],
    "crumb": ["C"],
}
for name, r in PARTS.items():
    p.part(name, r)


# ---------------------------------------------------------------- 2. helpers of this file only
def head(kind="side", eyes="open", tuft="up", beak=None):
    """Rows of a whole head: 18 wide, five rows of tufts, then 13 rows of face (tilt: two rows more)."""
    g = [["."] * 18 for _ in range(18)]

    def put(part, x, y):
        for r, s in enumerate(part):
            for c, v in enumerate(s):
                if v != ".":
                    g[y + r][x + c] = v
    side, left = kind in ("side", "left"), kind == "left"
    f = FACE["side" if side else "front"]
    t = TUFT[tuft]
    put(t, 0, 6 - len(t))
    put(flip(t), 11, 6 - len(t))
    put(flip(f) if left else f, 0, 5)
    if side:
        near, far = (EYE[eyes], 4), (EYE5[eyes], 12)
        if left:
            near, far = (EYE[eyes], 8), (EYE5[eyes], 1)
            if eyes in ("shut", "glad"):
                near, far = (flip(EYE[eyes]), 8), (flip(EYE5[eyes]), 1)
        for e, x in (near, far):
            put(e, x, 8)
    else:
        put(EYE[eyes], 2, 8)
        put(flip(EYE[eyes]) if eyes in ("shut", "glad") else EYE[eyes], 10, 8)
    if beak == "open":
        x = 8 if not side else 6 if left else 10
        put(["OO", "OO", "ee", "oo"], x, 11)
    if kind == "tilt":                                      # the left half up, the right half down
        out = [["."] * 18 for _ in range(20)]
        for r in range(18):
            for c in range(18):
                if g[r][c] != ".":
                    out[r + (0 if c < 8 else 1 if c < 10 else 2)][c] = g[r][c]
        g = out
    return ["".join(r) for r in g]


def H(x, y, kind="side", eyes="open", tuft="up", beak=None):
    """The head as a layer; x, y = the corner of its face, the tufts stand above it."""
    return (head(kind, eyes, tuft, beak), x, y - 5 - (1 if kind == "tilt" else 0), "k")


def body(w, h, belly=2.0, n=2.4, rx=.36):
    """The round body: feathers, and a light belly with little arrow marks (belly = how far it sits to the right)."""
    on = lambda x, y: 0 <= x < w and 0 <= y < h and abs((x + .5 - w / 2) / (w / 2)) ** n + abs((y + .5 - h / 2) / (h / 2)) ** n <= 1.03
    cx = w / 2 + belly
    lit = lambda x, y: on(x, y) and x >= cx - w * rx + 4 - y and ((x + .5 - cx) / (w * rx)) ** 2 + ((y + .5 - h * .5) / (h * .56)) ** 2 <= 1
    out = []
    for y in range(h):
        r = ""
        for x in range(w):
            if not on(x, y):
                r += "."
            elif lit(x, y):
                mark = (h - y) % 3 == 1 and (x - int(cx) + (2 if ((h - y) // 3) % 2 else 0)) % 4 == 0
                r += "m" if mark else "w" if not on(x, y + 1) or not on(x, y + 2) else "W"
            else:
                r += "s" if y > h * .5 and (not on(x - 1, y) or not on(x, y + 1)) else "A"
        out.append(r)
    return out


def wing(root, angle, L=15, C=9, side=1, edge="k"):
    """An open wing from its root (frame place) in a direction (0 = right, 90 = up), L long, C deep.
    side 1: the wing on the left, -1: the one on the right. Soft top feathers, light spots, dark bars, fingers."""
    a = math.radians(angle)
    dx, dy = math.cos(a), -math.sin(a)
    nx, ny = dy * side, -dx * side
    cell = {}
    for y in range(-42, 6):
        for x in range(-24, 25):
            u = (x - root[0]) * dx + (y - root[1]) * dy
            v = (x - root[0]) * nx + (y - root[1]) * ny
            if not -.5 <= u <= L:
                continue
            t = max(0, u / L)
            c = C * (.7 + .3 * min(1, t / .5)) if t < .6 else C * math.sqrt(max(0, 1 - ((t - .6) / .42) ** 2))
            if int(u + .5) % 4 == 3 and v > C * .5:
                c -= 1.3                                    # the gaps between the feathers
            lead = -1.6 * math.sin(math.pi * min(1, t * 1.05))
            if not lead <= v <= c:
                continue
            f = v / C
            seam = int(u + .5) % 4 == 3
            if f < .30:
                l = "h" if v < lead + 1 else "A"
            elif f < .42:
                l = "W" if int(u + .5) % 4 in (1, 2) else "A"
            elif seam:
                l = "s"
            elif .58 < f < .72 or f > .88:
                l = "D"
            else:
                l = "A"
            cell[(x, y)] = l
    x0, y0 = min(x for x, _ in cell), min(y for _, y in cell)
    x1, y1 = max(x for x, _ in cell), max(y for _, y in cell)
    return (["".join(cell.get((x, y), ".") for x in range(x0, x1 + 1)) for y in range(y0, y1 + 1)], x0, y0, edge)


def leg(hip, foot, kind="foot", far=False):
    """A short feathered leg, two wide, and its foot."""
    f = recolour(p.parts[kind], {"O": "o", "o": "D"}) if far else p.parts[kind]
    return [line([hip, (foot[0] + 1, foot[1])], "s" if far else "A", 2), (f, foot[0] - (0 if kind != "footBack" else 1), foot[1], "k")]


# ---------------------------------------------------------------- 3. standing poses
FEET = [("foot", -5, -1), ("foot", 1, -1)]


def sit(name, hx=-8, hy=-22, bw=17, bh=13, near=("wing", -10, -12), tail=("tail", -13, -5), feet=FEET, behind=(), extra=(), dy=0, **o):
    x = -(bw // 2)
    ls = list(behind) + ([tail] if tail else []) + [(body(bw, bh), x, -bh)] + ([near + ("k",)] if near and len(near) == 3 else [near] if near else [])
    p.frame(name, ls + [f + ("k",) for f in feet] + [H(hx, hy, **o)] + list(extra), dy=dy)


def front(name, hy=-22, bw=17, bh=13, arms=(("wingF", -10, -11, "k"), ("wingF", 7, -11, "k", True)), feet=(("foot", -5, -1), ("foot", 2, -1, "k", True)),
          kind="front", dy=0, extra=(), sway=0, **o):
    p.frame(name, [f if len(f) > 3 else f + ("k",) for f in feet] + [(body(bw, bh, 0), -(bw // 2) + sway, -bh - (0 if hy > -23 else hy + 22) * 0)] + list(arms)
            + [H(-9, hy, kind=kind, **o)] + list(extra), dy=dy)


sit("sit")
sit("blink", eyes="shut")
sit("turn1", kind="front", hx=-9)
sit("turn2", kind="left", hx=-10)
sit("turn3", kind="left", hx=-10, eyes="shut", tuft="low")
front("front")

sit("glad1", eyes="glad", tuft="perk")
front("glad2", eyes="glad", tuft="perk", dy=-4, arms=[wing((-7, -10), 140, 11, 7), wing((7, -10), 40, 11, 7, -1)], feet=(("footDown", -5, -1), ("footDown", 2, -1)))
front("glad3", eyes="glad", hy=-21, bw=19, bh=12, arms=[wing((-7, -10), 200, 10, 6), wing((7, -10), -20, 10, 6, -1)])

# preening: the head goes over the shoulder down to the lifted wing
sit("wash1", kind="left", hx=-11, hy=-20, eyes="shut", near=wing((-5, -9), 208, 11, 6))
sit("wash2", kind="left", hx=-12, hy=-19, eyes="shut", tuft="low", near=wing((-5, -8), 200, 12, 6))
sit("wash3", kind="left", hx=-11, hy=-20, eyes="glad", near=wing((-5, -8), 185, 12, 6))

# ---------------------------------------------------------------- 4. on its legs
def go(name, legs, y=-3, hx=-5, hy=-25, bw=17, bh=12, near=("wing", -11, 1), tail=("tail", -14, 7), behind=(), extra=(), dy=0, **o):
    """legs: far leg first, each (hip x, foot x, foot y, foot kind); y = the lowest row of the body."""
    top = y - bh + 1
    ls = list(behind) + [(tail[0], tail[1], top + tail[2])]
    f, n = legs
    ls += leg((f[0], y - 1), (f[1], f[2]), f[3], True) + [(body(bw, bh), -(bw // 2) - 1, top)] + leg((n[0], y - 1), (n[1], n[2]), n[3])
    ls += [(near[0], near[1], top + near[2], "k") if isinstance(near[0], str) else near]
    p.frame(name, ls + [H(hx, hy, **o)] + list(extra), dy=dy)


go("walk1", [(1, 5, -1, "foot"), (-5, -9, -2, "footBack")], y=-4, hx=-5, hy=-25)
go("walk2", [(0, 0, -1, "foot"), (-4, -3, -4, "footUp")], y=-5, hy=-27, hx=-6, tail=("tail", -14, 6))
go("walk3", [(-3, -7, -2, "footBack"), (-1, 5, -1, "foot")], y=-4, hx=-5, hy=-25, near=("wing", -12, 0), tail=("tail", -15, 6))
go("walk4", [(1, 3, -4, "footUp"), (-3, -4, -1, "foot")], y=-5, hy=-27, hx=-4, near=("wing", -12, 0), tail=("tail", -14, 8))

go("run1", [(2, 7, -2, "footUp"), (-6, -12, -2, "footBack")], y=-4, hx=-3, hy=-24, bh=11, tuft="back", near=wing((-5, -12), 160, 13, 7), dy=0)
go("run2", [(0, 1, -1, "foot"), (-4, -4, -4, "footUp")], y=-4, hx=-4, hy=-23, bh=11, tuft="back", near=wing((-5, -11), 185, 13, 7))
go("run3", [(-4, -11, -2, "footBack"), (1, 5, -2, "footUp")], y=-4, hx=-3, hy=-24, bh=11, tuft="back", near=wing((-5, -12), 203, 12, 6), dy=0)
go("run4", [(1, 3, -4, "footUp"), (-4, -3, -1, "foot")], y=-4, hx=-4, hy=-24, bh=11, tuft="back", near=wing((-5, -11), 178, 13, 7))

sit("crouch", hx=-6, hy=-17, bw=20, bh=10, near=("wing", -12, -11), tail=("tail", -15, -7), eyes="up", tuft="low", feet=[("foot", -6, -1), ("foot", 2, -1)])
sit("land", hx=-7, hy=-18, bw=20, bh=10, near=wing((-7, -9), 165, 12, 7), behind=[wing((7, -9), 25, 12, 7, -1)], tail=("tail", -15, -6), eyes="down",
    feet=[("foot", -7, -1), ("foot", 3, -1)])

# ---------------------------------------------------------------- 5. in the air
def fly(name, a, b, hy=-25, eyes="open", tuft="back", feet="footBack", L=15, C=9, dy=-2, tail=-8, foot=-7):
    """Leaning forward, tail and feet behind; a = the near wing's direction, b = the far one's."""
    p.frame(name, [wing((7, -13), b, L - 1, C - 1, -1), ("tail", -17, tail), (feet, -12, -3), (feet, foot, -2), (body(18, 12, 2.5), -12, -14),
                   wing((-6, -13), a, L, C), H(-4, hy, eyes=eyes, tuft=tuft)], dy=dy)


fly("fly1", 125, 38, hy=-23, C=11)
fly("fly2", 175, 8, hy=-25, L=13)
fly("fly3", 225, -42, hy=-26, foot=-4)
fly("glide", 166, 17, eyes="glad", L=13, C=8)
sit("open1", near=wing((-6, -10), 200, 11, 7), tuft="perk")
sit("open2", hy=-23, near=wing((-6, -11), 125, 14, 8), behind=[wing((7, -11), 50, 13, 8, -1)], tuft="perk")
p.frame("air", [wing((5, -14), -30, 13, 7, -1), ("tail", -14, -5), ("footDown", -8, -1), ("footDown", -3, -1), (body(16, 15, 2.2), -10, -17),
                wing((-6, -15), 228, 14, 8), H(-6, -28, eyes="up", tuft="back")])
front("fall", hy=-23, eyes="down", tuft="perk", bh=14, arms=[wing((-7, -12), 135, 13, 8), wing((7, -12), 45, 13, 8, -1)],
      feet=(("footDown", -6, -1), ("footDown", 3, -1)))
for n, s in (("dangle1", -1), ("dangle2", 1)):
    p.frame(n, [("tail", -2 - 2 * s, -7, None, s < 0), line([(-4 + 2 * s, -6), (-5 + 4 * s, -3)], "A", 2), line([(2 + 2 * s, -6), (2 + 4 * s, -3)], "A", 2),
                ("footDown", -6 + 4 * s, -2, "k"), ("footDown", 1 + 4 * s, -2, "k"),
                (body(15, 9, 0), -7 + 3 * s, -12), (body(15, 14, 0), -7 + s, -18),
                ("wingF", -10 + s, -15 + (s > 0), "k"), ("wingF", 6 + s, -15 + (s < 0), "k", True), H(-9, -27, kind="front", eyes="down")])

# ---------------------------------------------------------------- 6. asleep, eating, begging
for n, u in (("sleep1", 0), ("sleep2", 2)):
    sit(n, hx=-7, hy=-15 - u, bw=20 + u // 2, bh=10 + u, near=("wing", -12, -11 - u // 2), tail=("tail", -15, -5), eyes="shut", tuft="low")


def eat(name, cake, x, y, hy=-22, arm=-8, **o):
    """The cake on the tip of its folded wing, held up to the beak."""
    sit(name, hy=hy, near=("arm", -9, arm), extra=[(cake, x, y, "k")] + list(o.pop("bits", ())), **o)


eat("eat1", "cake1", 3, -14, beak="open")
eat("eat2", "cake2", 3, -13, hy=-21, eyes="shut")
eat("eat3", "cake3", 3, -12, eyes="glad", bits=[("crumb", 6, -4), ("crumb", 7, -2)])
front("beg1", kind="tilt", eyes="big", tuft="perk", beak="open")
front("beg2", kind="front", eyes="big", tuft="low", hy=-21, arms=[wing((-7, -9), 215, 9, 6), wing((7, -9), -35, 9, 6, -1)])
p.food("Seed cake", "cake")

# ---------------------------------------------------------------- 7. the moves
p.anim("sit", "sit")
p.anim("blink", "blink")
p.anim("idle2", "turn1 turn2 turn3 turn1", 330)
p.anim("front", "front")
p.anim("happy", "glad1 glad2 glad3 glad2", 150)
p.anim("wash", "wash1 wash2 wash3 wash2", 210)
p.anim("walk", "walk1 walk2 walk3 walk4", 130)
p.anim("run", "run1 run2 run3 run4", 90)
p.anim("crouch", "crouch")
p.anim("air", "air")
p.anim("fall", "fall")
p.anim("land", "land")
p.anim("takeoff", "open1 open2")
p.anim("fly", "fly1 fly2 fly3 fly2", 95)
p.anim("glide", "glide")
p.anim("dangle", "dangle1 dangle2")
p.anim("sleep", "sleep1 sleep2")
p.anim("eat", "eat1 eat2 eat3", 220)
p.anim("beg", "beg1 beg2", 360)

# ---------------------------------------------------------------- 8. the colours
p.colour("brown", "Brown", {"K": "#674227", "A": "#a8713f", "s": "#8a5830", "h": "#c79058", "D": "#6e4425", "k": "#75492a",
                            "W": "#fff1d8", "w": "#ecd2a8", "m": "#c08a55", "E": "#ffc02e", "e": "#2a1a12", "G": "#ffffff",
                            "O": "#ff9a2e", "o": "#d86f18", "C": "#e9b356", "q": "#c07f35", "S": "#5c3a22", "R": "#ffe7a6"})
p.colour("snowy", "Snowy white", {"K": "#56678f", "A": "#f3f7fd", "s": "#cfdaec", "h": "#ffffff", "D": "#8d9cbc", "k": "#a4b3d0",
                                  "W": "#ffffff", "w": "#dde6f3", "m": "#a9b7d2", "e": "#1d2436", "E": "#ffcf33"})
p.colour("grey", "Grey", {"K": "#444d63", "A": "#8f99ad", "s": "#747e94", "h": "#b1bacb", "D": "#566078", "k": "#5d677e",
                          "W": "#f1f4f9", "w": "#cdd5e2", "m": "#8f99ad", "E": "#ff9f2e", "e": "#1b1f2b"})
p.colour("tawny", "Tawny", {"K": "#7a3d1c", "A": "#d98a45", "s": "#bb6c2e", "h": "#f0ae6b", "D": "#9a4f22", "k": "#a65826",
                            "W": "#fff3df", "w": "#f3d3ab", "m": "#dd9a5c", "E": "#a8641f", "e": "#24140c"})
p.save()
