"""The falcon: a dark cap, the dark stripe through the eye and down the cheek, a hooked beak, a proud streaked chest,
long pointed wings and a long barred tail. Flies with its own wings; its glide is a fast dive with the wings folded back.
Eats a drumstick out of its claw. The bunny's sibling: same canvas, same outline.
The heads are text pictures; body, wings and tail are worked out by the helpers below, so they can lean in every pose."""
import math
from petlib import Pet, flip, line, recolour

p = Pet("falcon", "Falcon", "Birds", "wings")

# ---------------------------------------------------------------- 1. the parts
# A feathers, s their shadow, h their light, D the dark stripe, bars and wing tips, k lines inside, W face and chest,
# w their shadow, m the streaks on the chest, e eye and claws, E glow in the eye, G light in the eye,
# Y ring at the beak and round the eye, feet, y their shadow, B beak, L its light, R r H N the drumstick.
HEAD = ["....AAAAAAA.......",
        "..AAAhAAhAAA......",
        ".AAhAAAAAAAAA.....",
        "AAAAAAAhAAAAAA....",
        "AAAAAAAAAAAAAYY...",
        "AADDWWWWWWWWYYLB..",
        "ADDDWWWWWWWWYLBBB.",
        "ADDDWWWWWWWWyBBBB.",
        "AWWWWWWWWWWWWeeBB.",
        "AWWWWWWWWDDWWyB.B.",
        "sWWWWWWWDDDWW...e.",
        ".sWWWWWWDDDWW.....",
        "..wwWWWWDDww......",
        "....wwwwwwww......"]
FRONT = ["....AAAAAAAA....",
         "..AAhAAAAhAAAA..",
         ".AAAAAhhAAAAAAA.",
         "AAAAAAAAAAAAAAAA",
         "AWWWWWAAAAWWWWWA",
         "AWWWWWWYYWWWWWWA",
         "AWWWWWYLBYWWWWWA",
         "AWWWWWWBBWWWWWWA",
         "AWWWWWWeeWWWWWWA",
         "AWDDDWWWWWWDDDWA",
         "sWDDDWWWWWWDDDWs",
         ".sWDDWWWWWWDDWs.",
         "..wwDWWWWWWDww..",
         "....wwwwwwww...."]
EYE = {                                                     # side view, laid on at column 4, row 4: the brow cuts the top off,
    "open": [".eeee..", "eGGeee.", "eGGeee.", "eeeeeeY", "eeeEEeY", ".eeee..", "......."],     # a yellow ring in front
    "up": [".eeee..", "eeeGGe.", "eeeGGe.", "eeeeeeY", "eEEeeeY", ".eeee..", "......."],
    "down": [".eeee..", "eeeeee.", "eeeeee.", "eGGeeeY", "eGGEEeY", ".eeee..", "......."],
    "shut": [".......", ".......", ".......", "e....e.", "ee..ee.", ".eeee..", "......."],
    "glad": [".......", ".......", ".eeee..", "ee..ee.", "e....e.", ".......", "......."],
}
EYE5 = {                                                    # front view, 5 wide: column 1 and column 10, row 4
    "open": [".eee.", "eGGee", "eGGee", "eeeee", "eeEEe", "....."],
    "big": ["eeeee", "eGGee", "eGGee", "eeeee", "eeeGe", "....."],
    "down": [".eee.", "eeeee", "eGGee", "eGGee", "eeEEe", "....."],
    "shut": [".....", ".....", "e...e", "ee.ee", ".eee.", "....."],
    "glad": [".....", ".....", ".eee.", "ee.ee", "e...e", "....."],
}
PARTS = {
    "foot": ["YYYY.", "YyYyY"],
    "footF": [".YYY.", "YyYyY"],
    "footUp": ["YYY.", "yYYY", ".e.e"],
    "footBack": ["YYY..", "yYYYY", "..e.e"],
    "claws": [".YYY.", "YYyYY", "e.e.e"],
    "grip": ["YYYY", "yYyY"],
    # the food: a roasted drumstick, thick end up, the bone down to the right. R meat, r its shadow, H its shine, N bone.
    "drum": ["..RRRR....",
             ".RHHRRR...",
             "RHHRRRRR..",
             "RHRRRRRr..",
             "RRRRRRRr..",
             ".RRRRRrr..",
             "..rrrrNN..",
             "......NNNN",
             ".......NNN",
             ".......NN."],
}
for name, r in PARTS.items():
    p.part(name, r)


# ---------------------------------------------------------------- 2. helpers of this file only
def grid(cell, edge="k"):
    """{(dx, dy): letter} made into a layer for a frame."""
    x0, y0 = min(x for x, _ in cell), min(y for _, y in cell)
    x1, y1 = max(x for x, _ in cell), max(y for _, y in cell)
    return (["".join(cell.get((x, y), ".") for x in range(x0, x1 + 1)) for y in range(y0, y1 + 1)], x0, y0, edge)


def way(angle):
    a = math.radians(angle)
    return math.cos(a), -math.sin(a)


def torso(cx, cy, L, T, angle, low=-1, full=False):
    """The body: an egg, thick at the chest. angle = where the chest points (90 up, 0 right); the light, streaked
    chest is on its front side. Nothing is drawn below row low."""
    dx, dy = way(angle)
    nx, ny = -dy, dx
    cell = {}
    for y in range(-38, 1):
        for x in range(-21, 23):
            u, v = (x - cx) * dx + (y - cy) * dy, (x - cx) * nx + (y - cy) * ny
            f = u / (L / 2)
            wide = T / 2 * (1 + .16 * f)
            if abs(f) > 1 or y > low or abs(f) ** 2.3 + abs(v / wide) ** 2.3 > 1.02:
                continue
            q = v / wide
            if full or q > -.22:
                a, b = int(math.floor(u + 40)), int(math.floor(v + 40))
                on = a % 3 == 0 and (b + (a // 3 % 2) * 2) % 4 == 0 and f < .62
                cell[(x, y)] = "m" if on and abs(q) < .86 else "w" if f < -.62 or (q > .9 or full and q < -.9) and f < .3 else "W"
            else:
                cell[(x, y)] = "s" if q < -.8 else "A"
    return grid(cell)


def wing(root, a1, a2, L1=7, L2=10, C=8, side=1, edge="k", far=False):
    """A long pointed wing: the arm (direction a1, length L1), then the hand bent back (a2, L2) to a sharp dark tip.
    C = how deep it is at the body. side 1: the wing on the left, -1: the one on the right."""
    d1, d2 = way(a1), way(a2)
    wrist = (root[0] + d1[0] * L1, root[1] + d1[1] * L1)
    tot, cell = L1 + L2, {}
    n = max(24, int(tot * 5))
    for i in range(n + 1):
        t = i / n
        d = t * tot
        k = min(1, max(0, (d - L1 + 3) / 6))                # the bend is soft
        ax, ay = d1[0] * (1 - k) + d2[0] * k, d1[1] * (1 - k) + d2[1] * k
        m = math.hypot(ax, ay)
        nx, ny = ay / m * side, -ax / m * side
        bx, by = ((root[0] + d1[0] * d, root[1] + d1[1] * d) if d <= L1 else
                  (wrist[0] + d2[0] * (d - L1), wrist[1] + d2[1] * (d - L1)))
        c = C * (.82 + .18 * math.sin(math.pi * min(1, t * 1.6))) if t < .42 else C * max(0, 1 - ((t - .42) / .62) ** 1.35)
        if t > .3 and int(d) % 4 == 3:
            c -= 1
        lead = -1.2 * math.sin(math.pi * min(1, t * 1.1))
        v = lead
        while v <= c:
            x, y = int(math.floor(bx + nx * v + .5)), int(math.floor(by + ny * v + .5))
            f = (v - lead) / max(1, C - lead)
            if t > .72:
                l = "D"
            elif v < lead + 1:
                l = "A" if far else "h"
            elif f < .42:
                l = "h" if int(d) % 4 == 1 and .22 < f < .36 and not far else "s" if far else "A"
            elif f < .56:
                l = "s"
            elif int(d) % 4 == 3:
                l = "s"
            else:
                l = "D" if f > .82 or t > .55 and int(d) % 2 == 0 else "s" if far else "A"
            if (x, y) not in cell or cell[(x, y)][0] > f:
                cell[(x, y)] = (f, l)
            v += .33
    return grid({k: l for k, (f, l) in cell.items()}, edge)


def folded(x, y, angle=234, L=14, T=7):
    """The wing lying on the side: a round shoulder, a long point. x, y = the shoulder."""
    dx, dy = way(angle)
    nx, ny = dy, -dx
    cell = {}
    for py in range(int(y) - 18, 1):
        for px in range(-21, 23):
            u, v = (px - x) * dx + (py - y) * dy, (px - x) * nx + (py - y) * ny
            t = u / L
            if not -.16 <= t <= 1:
                continue
            half = T / 2 * (math.sqrt(max(0, 1 - ((t - .2) / .36) ** 2)) if t < .2 else (1 - ((t - .2) / .82) ** 1.5))
            if abs(v) > half + .2:
                continue
            row = int(math.floor(u + 20)) % 3
            cell[(px, py)] = ("D" if t > .74 else "h" if t < .1 or row == 0 and int(math.floor(v + 20)) % 2 == 0
                              else "s" if row == 1 and t > .3 or v > half - 1 and t > .2 else "A")
    return grid(cell)


def tail(x, y, angle, L=10, T=5, fan=0):
    """The long tail with dark bars and a light end; fan makes it wider at the end."""
    dx, dy = way(angle)
    nx, ny = dy, -dx
    cell = {}
    for py in range(-38, 1):
        for px in range(-21, 23):
            u, v = (px - x) * dx + (py - y) * dy, (px - x) * nx + (py - y) * ny
            if 0 <= u <= L and abs(v) <= (T + fan * u / L) / 2 - (.7 if u > L - 1 else 0):
                b = L - u
                cell[(px, py)] = "w" if b < 1.2 else "D" if int(b - 1.2) % 3 == 0 else "A"
    return grid(cell)


def tilted(g, a, b):
    """The left part up, the right part down: the head held at an angle. a, b: the columns where it steps."""
    n = len(g[0])
    out = [["."] * n for _ in range(len(g) + 2)]
    for r, s in enumerate(g):
        for c, v in enumerate(s):
            if v != ".":
                out[r + (0 if c < a else 1 if c < b else 2)][c] = v
    return ["".join(r) for r in out]


def head(kind="side", eyes="open", beak=None):
    side = kind in ("side", "left", "cock")
    g = [list(r) for r in (HEAD if side else FRONT)]
    if side and eyes in ("shut", "glad"):                   # the stripe behind the eye stays clear of the lid
        for r in (5, 6, 7):
            g[r][2:4] = "WW"
    if beak == "open":
        if side:
            for r, c, v in ((8, 13, "e"), (8, 14, "e"), (9, 13, "R"), (9, 14, "."), (10, 13, "B"), (10, 14, "B"), (9, 12, "R"), (10, 12, "y")):
                g[r][c] = v
        else:
            for r, s in ((8, "ee"), (9, "RR"), (10, "BB")):
                g[r][7], g[r][8] = s
    for x, e in (((4, EYE[eyes]),) if side else ((1, EYE5[eyes]), (10, EYE5[eyes]))):
        for r, s in enumerate(e):
            for c, v in enumerate(s):
                if v != ".":
                    g[r + 4][x + c] = v
    g = ["".join(r) for r in g]
    return flip(g) if kind == "left" else tilted(g, 6, 10) if kind == "tilt" else tilted(g, 4, 11) if kind == "cock" else g


def H(x, y, kind="side", eyes="open", beak=None):
    """The head as a layer; x, y = its top left corner."""
    return (head(kind, eyes, beak), x, y, "k")


def leg(hip, foot, kind="foot", far=False):
    """Feathered trousers, a yellow shank and the foot; foot = the foot's corner."""
    f, k = p.parts[kind], recolour
    ankle = (foot[0] + 1, foot[1])
    mid = ((hip[0] * .45 + ankle[0] * .55), (hip[1] * .45 + ankle[1] * .55))
    return [line([mid, ankle], "y", 2), line([hip, mid], "w" if far else "W", 3, None if far else "k"),
            (k(f, {"Y": "y"}) if far else f, foot[0], foot[1], "k")]


# ---------------------------------------------------------------- 3. standing poses
FEET = [("foot", -4, -1, "k"), ("foot", 1, -1, "k")]


def sit(name, hx=-6, hy=-27, body=(1, -8.5, 17, 15, 80), low=-1, near=None, tl=(-4, -5, 204, 13), feet=FEET, behind=(), extra=(), dy=0, **o):
    p.frame(name, list(behind) + [tail(*tl), torso(*body, low=low)] + list(feet) + [near or folded(-3, -12), H(hx, hy, **o)] + list(extra), dy=dy)


ARMS = lambda a=250, x=6, y=-13, L=13, T=6: [folded(-x, y, a, L, T), mirror(folded(-x, y, a, L, T))]


def mirror(l):
    """A layer on the left put on the right side of the middle line."""
    return (flip(l[0]), -l[1] - len(l[0][0]), l[2], l[3])


def front(name, hx=-8, hy=-27, body=(-.5, -8.5, 17, 15, 90), arms=None, feet=(("footF", -5, -1, "k"), ("footF", 0, -1, "k")), kind="front",
          extra=(), behind=(), dy=0, **o):
    p.frame(name, list(behind) + [torso(*body, full=True)] + list(feet) + list(arms or ARMS()) + [H(hx, hy, kind, **o)] + list(extra), dy=dy)


def pair(root, a1, a2, L1=6, L2=9, C=7, x=0):
    w = wing(root, a1, a2, L1, L2, C)
    return [w, mirror(w)]


sit("sit")
sit("blink", eyes="shut")
sit("bob1", hx=-4, hy=-25)                                   # a falcon bobs its head to measure how far you are
sit("bob2", hx=-7, hy=-28, eyes="up")
sit("cock", hx=-6, hy=-28, kind="cock")
front("front")

sit("glad1", eyes="glad", near=wing((-3, -13), 185, 215, 5, 8, 7))
front("glad2", eyes="glad", dy=-4, arms=pair((-6, -13), 150, 110, 6, 8, 7), feet=(("claws", -6, -2, "k"), ("claws", 0, -2, "k")))
front("glad3", eyes="glad", hy=-26, arms=pair((-6, -12), 195, 230, 6, 8, 6))

sit("wash1", kind="left", hx=-12, hy=-25, eyes="shut", near=wing((-3, -11), 200, 215, 6, 9, 7))
sit("wash2", kind="left", hx=-13, hy=-23, eyes="shut", near=wing((-3, -10), 190, 205, 6, 9, 7))


# ---------------------------------------------------------------- 4. on its legs
def go(name, legs, body=(0, -11, 17, 13, 55), hx=-3, hy=-28, near=None, tl=(-6, -8, 205, 12), behind=(), dy=0, low=-3, **o):
    """legs: far leg first, each (hip, foot, kind)."""
    f, n = legs
    p.frame(name, list(behind) + [tail(*tl)] + leg(*f, far=True) + [torso(*body, low=low)] + leg(*n) + [near or folded(-3, -15, 212), H(hx, hy, **o)], dy=dy)


go("walk1", [((1, -6), (5, -1), "foot"), ((-3, -6), (-9, -2), "footBack")])
go("walk2", [((1, -6), (0, -1), "foot"), ((-2, -6), (-3, -4), "footUp")], hy=-29, hx=-4, tl=(-6, -8, 199, 12))
go("walk3", [((0, -6), (-7, -2), "footBack"), ((-1, -6), (4, -1), "foot")])
go("walk4", [((1, -6), (3, -4), "footUp"), ((-2, -6), (-3, -1), "foot")], hy=-29, hx=-2, tl=(-6, -8, 211, 11))

RUN = dict(body=(-1, -11, 17, 12, 38), tl=(-7, -9, 188, 11))
go("run1", [((1, -7), (7, -3), "footUp"), ((-4, -7), (-12, -2), "footBack")], hx=0, hy=-26, near=wing((-2, -14), 160, 175, 6, 9, 7), **RUN)
go("run2", [((1, -7), (2, -1), "foot"), ((-3, -7), (-3, -1), "foot")], hx=-1, hy=-25, near=wing((-2, -14), 185, 200, 6, 9, 7), **RUN)
go("run3", [((0, -7), (-9, -2), "footBack"), ((-1, -7), (6, -3), "footUp")], hx=0, hy=-26, near=wing((-2, -14), 210, 225, 6, 8, 7), **RUN)

sit("crouch", hx=-1, hy=-19, body=(-1, -6.5, 18, 12, 30), near=folded(-2, -9, 200, 16, 7), tl=(-7, -5, 176, 11), eyes="up")
sit("land", hx=-3, hy=-21, body=(0, -7, 17, 13, 50), near=wing((-3, -11), 160, 135, 6, 9, 7), behind=[wing((-1, -13), 125, 105, 7, 9, 6, far=True)],
    tl=(-5, -4, 190, 11, 6, 3), eyes="down", feet=[("foot", -5, -1, "k"), ("foot", 3, -1, "k")])


# ---------------------------------------------------------------- 5. in the air
def fly(name, near, far, hy=-26, hx=0, eyes="open", body=(-2, -13, 19, 12, 22), tl=(-9, -11, 190, 10, 5, 2), feet=[("footBack", -9, -6, "k")], dy=0):
    p.frame(name, [wing(*far, far=True), tail(*tl)] + feet + [torso(*body), wing(*near), H(hx, hy, eyes=eyes)], dy=dy)


fly("fly1", ((-3, -15), 120, 135, 7, 11, 9), ((1, -17), 98, 115, 8, 9, 7), hy=-23)
fly("fly2", ((-2, -15), 172, 194, 7, 9, 8), ((0, -18), 148, 162, 8, 10, 6), hy=-25)
fly("fly3", ((1, -14), 262, 232, 7, 10, 8, -1), ((5, -13), 285, 262, 6, 7, 6, -1), hy=-27, dy=-2, feet=[])
# the dive: head first down to the right, wings folded back, everything in one line
p.frame("glide", [folded(1, -20, 143, 19, 5), tail(-9, -20, 145, 11, 5), torso(-2, -15, 20, 12, -36), folded(-1, -17, 154, 17, 8),
                  H(1, -16, eyes="down")])
sit("open1", near=wing((-3, -13), 190, 220, 5, 9, 7))
sit("open2", hy=-28, near=wing((-3, -14), 150, 128, 7, 10, 8), behind=[wing((-2, -16), 118, 105, 8, 9, 7, far=True)])
p.frame("air", [wing((5, -15), -35, -60, 5, 8, 6, -1, far=True), tail(-5, -7, 235, 8, 5), ("claws", -5, -4, "k"), ("claws", 0, -4, "k"), torso(-1, -13, 18, 13, 65),
                wing((-3, -17), 215, 235, 6, 10, 8), H(-4, -32, eyes="up")])
front("fall", hy=-28, eyes="down", arms=pair((-6, -14), 150, 125, 7, 9, 8), feet=(("claws", -6, -2, "k"), ("claws", 0, -2, "k")), body=(-.5, -10, 17, 14, 90))
for n, s in (("dangle1", -1), ("dangle2", 1)):
    a, b = folded(-6 + s, -20, 246 + 6 * s, 14, 6), mirror(folded(-6 - s, -20, 246 - 6 * s, 14, 6))
    front(n, hy=-34, body=(-.5 + s, -15, 18, 14, 90 - 8 * s), eyes="down", arms=[a, b],
          behind=[tail(0 - s, -9, 270 + 14 * s, 9, 5), line([(-3, -8), (-4 + 2 * s, -3)], "y", 2), line([(2, -8), (1 + 2 * s, -3)], "y", 2)],
          feet=(("claws", -6 + 3 * s, -2, "k"), ("claws", 0 + 3 * s, -2, "k")))

# ---------------------------------------------------------------- 6. asleep, eating, begging
for n, u in (("sleep1", 0), ("sleep2", 2)):                  # a fluffed up ball, the chin on the chest, the feet inside
    sit(n, hx=-3, hy=-13 - u, body=(-3, -5.5 - u / 2, 22, 12 + u, 14), near=folded(-6, -8 - u, 196, 12, 8), tl=(-10, -3, 180, 8), eyes="shut",
        feet=[], low=0, extra=[(["wwwwwwwwwwww", ".WWWWWWWWWW."], -2, -1)] if u else ())

DRUM1 = p.parts["drum"]                                     # held up to the beak, the bone sticks out in front
DRUM2 = ["..........", ".....R....", ".R.RRRRR..", "RRRRRRRr..", "RRRRRRRr..", ".RRRRRrr..", "..rrrrNN..", "......NNNN", ".......NNN", ".......NN."]
DRUM3 = ["..........", "..........", "..R.RR....", ".RHRRRr...", ".RRRRRr...", "..RRRrr...", "..rrrrNN..", "......NNNN", ".......NNN", ".......NN."]


def eat(name, food, x, y, hy=-27, extra=(), **o):
    sit(name, hy=hy, feet=FEET[:1], extra=[(food, x, y, "k"), line([(4, -3), (x + 1, y + 7)], "W", 2, "w"), ("grip", x + 1, y + 6, "k")] + list(extra), **o)


eat("eat1", DRUM1, 6, -17, beak="open")
eat("eat2", DRUM2, 5, -17, hy=-26, eyes="shut")
eat("eat3", DRUM3, 6, -16, eyes="glad")
front("beg1", kind="tilt", eyes="big", beak="open", hy=-28)
front("beg2", eyes="big", hy=-26, beak="open", arms=pair((-6, -12), 200, 235, 6, 7, 6))
p.food("Drumstick", "drum")

# ---------------------------------------------------------------- 7. the moves
p.anim("sit", "sit")
p.anim("blink", "blink")
p.anim("idle2", "bob1 bob2 cock bob2", 300)
p.anim("front", "front")
p.anim("happy", "glad1 glad2 glad3 glad2", 150)
p.anim("wash", "wash1 wash2", 230)
p.anim("walk", "walk1 walk2 walk3 walk4", 125)
p.anim("run", "run1 run2 run3 run2", 90)
p.anim("crouch", "crouch")
p.anim("air", "air")
p.anim("fall", "fall")
p.anim("land", "land")
p.anim("takeoff", "open1 open2")
p.anim("fly", "fly1 fly2 fly3 fly2", 85)
p.anim("glide", "glide")
p.anim("dangle", "dangle1 dangle2")
p.anim("sleep", "sleep1 sleep2")
p.anim("eat", "eat1 eat2 eat3", 210)
p.anim("beg", "beg1 beg2", 340)

# ---------------------------------------------------------------- 8. the colours
p.colour("brown", "Brown", {"K": "#4f3220", "A": "#a06c40", "s": "#80522e", "h": "#c99a66", "D": "#55341f", "k": "#6a4327",
                            "W": "#fff5e2", "w": "#ecd5b0", "m": "#b98455", "e": "#21140f", "E": "#a8622c", "G": "#ffffff",
                            "Y": "#ffc93a", "y": "#e09a1e", "B": "#6b7c98", "L": "#a9b8cd", "R": "#d9813a", "r": "#a9561f", "H": "#f7b878", "N": "#fff9ee"})
p.colour("white", "White", {"K": "#56678f", "A": "#f5f8fd", "s": "#d3ddec", "h": "#b5c1d8", "D": "#7f8dac", "k": "#a4b3d0",
                            "W": "#ffffff", "w": "#dde6f3", "m": "#b3bfd6", "e": "#1d2436", "E": "#5a6f9c"})
p.colour("grey", "Grey", {"K": "#38425a", "A": "#7f8ca6", "s": "#66728c", "h": "#a5b1c7", "D": "#3d475f", "k": "#505b75",
                          "W": "#f6f8fc", "w": "#d3dbe8", "m": "#8f9bb3", "e": "#171b27", "E": "#7a5a3c"})
p.colour("dark", "Dark", {"K": "#8e7f78", "A": "#463a38", "s": "#382e2d", "h": "#6b5a55", "D": "#241c1c", "k": "#5f504c",
                          "W": "#d9bd98", "w": "#b9997a", "m": "#6e5242", "e": "#120d0d", "E": "#a8622c"})
p.save()
