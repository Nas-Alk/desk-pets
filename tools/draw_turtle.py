"""The turtle: a domed shell with scutes and a light rim, stubby legs, a big round head on a neck that goes in and out.
Flies with a balloon tied to its shell, eats a lettuce leaf. The bunny's sibling: same canvas, same outline.
The head and the front body are text pictures; the shell is worked out (shell()), so it can lean without breaking."""
import math
from petlib import Pet, line

p = Pet("turtle", "Turtle", "Water", "balloon")


# ---------------------------------------------------------------- 1. helpers of this file only
def grid(cells, edge=None):
    """{(dx, dy): letter} made into a layer for a frame."""
    x0, y0 = min(x for x, _ in cells), min(y for _, y in cells)
    x1, y1 = max(x for x, _ in cells), max(y for _, y in cells)
    return (["".join(cells.get((x, y), ".") for x in range(x0, x1 + 1)) for y in range(y0, y1 + 1)], x0, y0, edge)


SEAMS = [[(-.34, .2), (-.52, .56), (-.3, .93), (.3, .93), (.52, .56), (.34, .2), (-.34, .2)],      # the middle scute
         [(-.34, .2), (-.42, -.1)], [(.34, .2), (.42, -.1)], [(-.52, .56), (-1.1, .5)], [(.52, .56), (1.1, .5)]]
FRONT = [[(-.32, .82), (-.4, 1.1)], [(.32, .82), (.4, 1.1)], [(-.6, .62), (-.95, .8)], [(.6, .62), (.95, .8)],  # seen from the front
         [(-.5, .36), (-1.1, .4)], [(.5, .36), (1.1, .4)]]


def shell(cx, cy, a=9.5, b=11, lean=0, rim=2, edge="k", seams=SEAMS):
    """The shell. cx, cy: middle of its lower edge; a: half its width, b: its height, lean: degrees the front is up."""
    t = math.radians(lean)
    co, si = math.cos(t), math.sin(t)
    dome, brim = set(), {}
    for y in range(int(cy - b - a), int(cy + a) + 2):
        for x in range(int(cx - a - b) - 1, int(cx + a + b) + 2):
            u, v = (x - cx) * co - (y - cy) * si, -(x - cx) * si - (y - cy) * co
            if -.5 <= v < rim - .5 and abs(u) <= a + (.9 if v < rim - 1.5 or rim < 2 else .5):
                brim[(x, y)] = v
            elif v >= rim - .5 and (abs(u) / a) ** 2.3 + (max(0, v - rim + 1) / (b - rim + 1)) ** 2.3 <= 1:
                dome.add((x, y))
    dome = {(x, y) for x, y in dome if (x - 1, y) in dome or (x + 1, y) in dome}      # no single pixel on top
    seam = set()
    for pts in seams:
        for (u0, v0), (u1, v1) in zip(pts, pts[1:]):
            q = []
            for u, v in ((u0, v0), (u1, v1)):
                u, v = u * a, rim - .5 + v * (b - rim)
                q.append((cx + u * co - v * si, cy - u * si - v * co))
            n = int(max(abs(q[1][0] - q[0][0]), abs(q[1][1] - q[0][1]))) + 1
            for k in range(n + 1):
                seam.add((int(math.floor(q[0][0] + (q[1][0] - q[0][0]) * k / n + .5)), int(math.floor(q[0][1] + (q[1][1] - q[0][1]) * k / n + .5))))
    out = {}
    for x, y in dome:
        if (x, y) in seam:
            out[(x, y)] = "q"
        elif (x, y - 1) not in dome or (x, y - 1) in seam:
            out[(x, y)] = "L"
        elif (x - 1, y) not in dome or (x - 1, y) in seam and (x - 2, y) not in dome:
            out[(x, y)] = "h"
        else:
            out[(x, y)] = "H"
    for (x, y), v in brim.items():
        out[(x, y)] = "r" if (x, y + 1) not in brim else "R"
    return grid(out, edge)


def leg(hip, foot, far=False, w=4, toe=1, edge="k", nail=True):
    """A stubby leg, w wide, from hip to foot (both: left end of the leg at that row)."""
    (x0, y0), (x1, y1) = hip, foot
    n = max(1, int(max(abs(x1 - x0), abs(y1 - y0))))
    c = {}
    for k in range(n + 1):
        cx, cy = int(math.floor(x0 + (x1 - x0) * k / n + .5)), int(math.floor(y0 + (y1 - y0) * k / n + .5))
        for i in range(w):
            c[(cx + i, cy)] = "s" if far or i == 0 else "A"
    for i in range(toe):
        c[(x1 + w + i, y1)] = "s" if far else "A"
    if nail:
        c[(x1 + w + toe - 1, y1)] = "b" if far else "B"
    return grid(c, None if far else edge)


def neck(a, b, w=5, edge=None):
    """The neck from the shell a to the head b, light in front."""
    n = max(1, int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))))
    c = {}
    for k in range(n + 1):
        cx, cy = int(math.floor(a[0] + (b[0] - a[0]) * k / n + .5)), int(math.floor(a[1] + (b[1] - a[1]) * k / n + .5))
        for i in range(w):
            c[(cx + i, cy)] = "s" if i < 1 else "A" if i < w - 2 else "B"
    return grid(c, edge)


# ---------------------------------------------------------------- 2. the parts, as text
PARTS = {
    # side head, looking right: round, with a small beak at the lower right
    "head": ["...AAaaaaaA...",
             ".AAAAaaaaaaa..",
             ".AAAeeeAAAeee.",
             "AAAAeGEAAAeGEA",
             "AAAAeEEAAAeEEA",
             "AAAAEEEAAAEEEA",
             "AAccAAAAnAnAcc",
             "sAAAAAmAAAmAA.",
             ".sAAAAAmmmAA..",
             "...ssAAAAA...."],
    "front": ["...AaaaaaaA...",
              ".AAAaaaaaaAAA.",
              ".AeeeAAAAeeeA.",
              "AAeGEAAAAeGEAA",
              "AAeEEAAAAeEEAA",
              "AAEEEAnnAEEEAA",
              "AccAAAAAAAAccA",
              "sAAAAmAAmAAAAs",
              ".sAAAAmmAAAAs.",
              "...ssAAAAss..."],
    "shut": ["AAA", "AAA", "eAe", "AeA"],
    "glad": ["AAA", "AeA", "eAe", "AAA"],
    "up": ["eGe", "GGe", "eEE", "EEG"],
        "tail": ["..AA", "AAAA", ".sss"],
    # the head pulled in: the face looks out from under the lip of the shell
    "hole": ["...LLLLLL...", "..LqqqqqqqL.", ".LqqAaaaaAqL", "LqAAaaaaaaAq", "LqeeeAAAeeeA", "LqeGEAAAeGEA", "LqeEEAAAeEEA", "LqEEEAAAEEEA", "LqccAmmmAccA"],
    "plate": [".BBBBBBBB.", "BBBBBBBBBB", "BBBBbBBBBB", "bbbbbbbbbb", "BBBBbBBBBB", "BBBBbBBBBB", "bbbbbbbbbb", ".BBBbBBBB.", "..bbbbbb.."],
    "footF": [".AAA.", "AAAAA", "BABAB"],
    "arm": [".AAA", "AAAA", "AAAs", "Ass."],
    "armUp": ["AA..", "AAA.", "AAAA", ".AAA"],
    "armDown": ["..AA", ".AAA", "AAAA", "sAA."],
    "legDown": ["AAAA", "AAAA", "sAAA", ".BAB"],
    "paw": ["AAA", "AAA", "sBB"],
    # balloon: O its colour, o the shade, Q the light spot
    "balloon": ["...OOOOO...", ".OOOOOOOOO.", ".OOQQOOOOO.", "OOQQOOOOOOO", "OOQOOOOOOOO", "OOOOOOOOOOO", "oOOOOOOOOOO", "oOOOOOOOOOo",
                ".oOOOOOOOo.", "..oOOOOOo..", "...ooOoo...", ".....o.....", "....ooo...."],
    "bow": ["OO.OO", ".OoO.", "oo.oo"],
    "balloonS": ["..OOO..", ".OQOOO.", "OQOOOOO", "OOOOOOO", "oOOOOOo", ".oOOOo.", "...o...", "..ooo.."],
    # the food: a lettuce leaf, frilly. V its green edge, v light green, w the pale rib.
    "leaf": ["..VV.VV.V.", ".VvVVVVvVV", "VVVvwVvVV.", ".VvVwwVvVV", "VVVvwwvVV.", ".VvvwwvvVV", ".VVvwwvVV.", "..VvwwvV..", "...wwww...", "....ww...."],
    "leafIn": ["....VV.V.", "...VvVVVV", ".VVVwvVv.", "VVvVwwVVV", ".VVvwwvV.", "..VVwwVVV", "...vwwv..", "....ww..."],
    "leafBit": ["....VV.V.", "....VVVVV", "...VVvVv.", "..VvwwVVV", "..VvwwvV.", "...VwwVVV", "...vwwv..", "....ww..."],
    "leafEnd": ["...VV.", "..VvVV", ".VwvV.", "..wwVV", "..ww.."],
    "bite": ["eee", "ece", ".e."],
    "toes": ["BAB"],
}
for name, r in PARTS.items():
    p.part(name, r)


# ---------------------------------------------------------------- 3. the head and the whole turtle
def head(x, y, h="head", eyes=None):
    ls = [(h, x, y, "k")]
    if eyes:
        ls += [(eyes, x + dx, y + 2) for dx in ((4, 10) if h == "head" else (2, 9))]
    return ls


def sit(name, hx=0, hy=-21, extra=(), tail=(-16, -3), lean=10, a=9, b=12, dy=0, near=(0, 0), over=(), **o):
    """Sitting: the shell leans back a little, the light throat shows in front."""
    p.frame(name, [("tail", *tail), leg((2, -5), (4, 0), far=True), neck((-2, -5), (hx + 3, hy + 9), 7),
                   leg((-1, -5), near), shell(-5, -3, a, b, lean), leg((-13, -1), (-11, 0), w=5)] + head(hx, hy, **o) + list(extra), dy=dy, over=over)


def paw(a, b, toes=True):
    """A raised front leg from the shoulder a to the paw b."""
    return [line([a, b], "A", 4, "K")] + ([("toes", b[0] - 1, b[1] - 1)] if toes else [])


def go(name, hind, fore, hind2, fore2, hd=(3, -20), sh=(-5, -5, 0), tail=(-18, -6), hips=(-13, -1), b=11.5, a=9.5, ny=-7, dy=0, over=(), under=(), behind=(), **o):
    """On all fours. hind, fore: the near feet, hind2, fore2: the far ones; sh: middle, lower edge and lean of the shell."""
    cx, cy, lean = sh
    y = lambda x: int(round(cy - math.sin(math.radians(lean)) * (x - cx))) + 1
    h1, h2 = hips
    belly = line([(cx - 7, y(cx - 7)), (cx + 7, y(cx + 7))], "b")
    p.frame(name, list(behind) + [("tail", *tail), leg((h1 + 3, y(h1 + 3) - 1), hind2, far=True), leg((h2 + 3, y(h2 + 3) - 1), fore2, far=True), belly,
                                  leg((h1, y(h1) - 1), hind), leg((h2, y(h2) - 1), fore),
                                  neck((0, ny), (hd[0] + 3, hd[1] + 8), 6), shell(cx, cy, a, b, lean)] + head(*hd, **o), dy=dy, over=over, under=under)


def back(cx, cy, w=22, h=19):
    """The shell seen from the front when the turtle stands up: a round back, its light rim and the belly plates."""
    c = {}
    for y in range(h):
        for x in range(w):
            d = lambda k: ((x + .5 - w / 2) / (w / 2 - k)) ** 2 + ((y + .5 - h / 2) / (h / 2 - k)) ** 2
            if d(0) <= 1.03:
                v = "R" if d(3) > 1 else "B"
                if d(2) > 1:
                    v = "L" if y < h * .45 else "h" if x < w / 2 or y > h * .8 else "H"
                elif v == "R" and y > h * .7:
                    v = "r"
                elif v == "B" and (y in (h // 2 - 1, h // 2 + 4)):
                    v = "b"
                c[(cx - w // 2 + x, cy + y)] = v
    return grid(c, "k")


def up(name, hd, arms, legs, s=0, dy=0, over=(), **o):
    """Upright, seen from the front. arms, legs: layers; s: the body swings by s."""
    p.frame(name, list(legs) + [back(s, -20)] + list(arms) + head(*hd, h="front", **o), dy=dy, over=over)


def inside(name, b=12, feet=True, peek=None, a=11):
    """Head and legs pulled in: only the shell on the ground, two eyes in the dark opening."""
    p.frame(name, ([("tail", -19, -2)] if feet else []) + [shell(-2, 0, a, b, 0), ("hole", -2, -10)] + ([(peek, 0, -6), (peek, 6, -6)] if peek else []))


# ---------------------------------------------------------------- 4. the frames
sit("sit")
sit("blink", eyes="shut")
p.frame("duck", [("tail", -18, -2), leg((-12, -2), (-11, 0), w=5), leg((0, -3), (2, 0))] + head(2, -12) + [shell(-5, -1, 10, 12.5, 0)])
inside("in1")
inside("in2", peek="shut")
sit("wash1", eyes="shut", extra=paw((6, -9), (9, -12)))
sit("wash2", hy=-20, eyes="shut", extra=paw((7, -9), (11, -16)))
p.frame("front", [shell(0, -2, 12, 19, seams=FRONT), ("plate", -5, -8), leg((-9, -4), (-9, 0), toe=0), leg((5, -4), (5, 0), toe=0)] + head(-7, -15, h="front"))

go("walk1", (-15, 0), (3, 0), (-8, 0), (-3, 0))
go("walk2", (-12, -2), (0, 0), (-10, 0), (2, -2), hd=(4, -21), tail=(-18, -7))
go("walk3", (-10, 0), (-4, 0), (-13, 0), (4, 0))
go("walk4", (-13, 0), (0, -2), (-10, -2), (1, 0), hd=(4, -19), tail=(-18, -5))
go("run1", (-17, -1), (5, -2), (-14, 0), (3, -1), hd=(6, -18), dy=-2)
go("run2", (-9, 0), (-5, 0), (-12, 0), (-1, 0), hd=(5, -19), tail=(-18, -6))
go("run3", (-15, 0), (3, -2), (-12, 0), (0, -1), hd=(6, -17), sh=(-5, -5, 5))
go("crouch", (-13, 0), (0, 0), (-9, 0), (3, 0), hd=(2, -12), sh=(-5, -1, 0), tail=(-18, -2), ny=-4)
go("air", (-14, 0), (3, -6), (-10, 0), (6, -9), hd=(1, -26), sh=(-5, -8, 35), tail=(-15, -2), ny=-14)
UPLEGS = [("legDown", -8, -3), ("legDown", 4, -3)]
up("fall", (-7, -25), [("armUp", -13, -19, "k"), ("armUp", 9, -19, "k", True)], UPLEGS, dy=0)
inside("land", b=11, feet=True, a=12)
up("cheer1", (-7, -25), [("armUp", -13, -19, "k"), ("armUp", 9, -19, "k", True)], UPLEGS, eyes="glad", dy=-3)
up("cheer2", (-7, -24), [("armDown", -13, -14, "k"), ("armDown", 9, -14, "k", True)], UPLEGS, eyes="glad")
up("cheer3", (-6, -25), [("armUp", -12, -19, "k"), ("armDown", 10, -14, "k", True)], [("legDown", -8, -3), ("legDown", 5, -4)], s=1, eyes="glad")
p.frame("sleep1", [("tail", -18, -2), leg((-13, -1), (-14, 0), w=5), shell(-5, -1, 10, 11)] + head(2, -9, eyes="shut"))
p.frame("sleep2", [("tail", -18, -2), leg((-13, -1), (-14, 0), w=5), shell(-5, -1, 10.5, 13)] + head(2, -9, eyes="shut"))


def fly(name, by, hind, fore, hind2, fore2, hd=(3, -21), eyes=None, bx=0, dy=0):
    go(name, hind, fore, hind2, fore2, hd=hd, sh=(-5, -6, 0), tail=(-18, -7), ny=-9, eyes=eyes, behind=[("balloon", -10 + bx, -36 + by)],
       over=[line([(-5 + bx, -23 + by), (-5, -19)], "t"), ("bow", -7, -18)])


fly("fly1", 0, (-17, -4), (4, -4), (-12, -3), (1, -2), bx=-1)
fly("fly2", 0, (-14, -1), (1, -1), (-9, -1), (4, -1))
fly("fly3", 0, (-11, -1), (-4, -1), (-7, -3), (0, -2), hd=(3, -20), bx=1)
fly("glide", 1, (-18, -5), (5, -6), (-14, -4), (2, -4), eyes="glad", bx=-2)
sit("tie1", extra=[("balloonS", -9, -25)], over=[line([(-6, -17), (-6, -16)], "t"), ("bow", -8, -15)])
sit("tie2", hy=-22, eyes="glad", extra=[("balloon", -11, -36)], over=[line([(-6, -23), (-6, -16)], "t"), ("bow", -8, -15)])
for n, s in (("dangle1", -1), ("dangle2", 1)):
    up(n, (-7, -25), [("armDown", -13 + s, -14, "k"), ("armDown", 9 + s, -14, "k", True)], [("legDown", -8 + 3 * s, -3), ("legDown", 4 + 3 * s, -3)], s=s)

sit("eat1", extra=[("bite", 7, -14), ("leafIn", 10, -16, "K"), line([(7, -9), (12, -9)], "A", 3, "K")])
sit("eat2", hy=-20, eyes="shut", extra=[("leafBit", 8, -14, "K"), line([(6, -8), (11, -7)], "A", 3, "K")])
sit("eat3", eyes="glad", extra=[("bite", 7, -14), ("leafEnd", 9, -14, "K"), line([(6, -9), (10, -8)], "A", 3, "K")])


def beg(name, hy, ay, **o):
    p.frame(name, [("tail", -16, -2), ("footF", 1, -2), shell(-5, -9, 9.5, 9.5, 68), neck((-1, -11), (-1, -15), 8), ("plate", -4, -11, "R"), ("footF", -5, -2, "k")] + head(-4, hy, **o)
            + [("paw", 1, ay, "k"), ("paw", 5, ay, "k")])
beg("beg1", -23, -11, eyes="up")
beg("beg2", -22, -9, eyes="up")
p.food("Lettuce leaf", "leaf")

p.anim("sit", "sit")
p.anim("blink", "blink")
p.anim("idle2", "duck in1 in2 duck", 420)
p.anim("front", "front")
p.anim("happy", "cheer2 cheer1 cheer3 cheer1", 160)
p.anim("wash", "wash1 wash2")
p.anim("walk", "walk1 walk2 walk3 walk4", 190)
p.anim("run", "run1 run2 run3", 105)
p.anim("crouch", "crouch")
p.anim("air", "air")
p.anim("fall", "fall")
p.anim("land", "land", 160)
p.anim("takeoff", "tie1 tie2", 190)
p.anim("fly", "fly1 fly2 fly3 fly2", 150)
p.anim("glide", "glide")
p.anim("dangle", "dangle1 dangle2")
p.anim("sleep", "sleep1 sleep2")
p.anim("eat", "eat1 eat2 eat3", 210)
p.anim("beg", "beg1 beg2")

# ---------------------------------------------------------------- 5. the colours
p.colour("green", "Green", {"K": "#1f4a36", "A": "#a5dc62", "a": "#c1ec84", "s": "#7dba48", "k": "#3f7a3a", "B": "#fbf0c0", "b": "#dcc583",
                            "H": "#2f9c68", "L": "#58c288", "h": "#24835a", "q": "#1b6148", "R": "#f3d27a", "r": "#cf9f4c",
                            "e": "#2a1c14", "E": "#74441f", "G": "#ffffff", "c": "#ffa48c", "n": "#5d9438", "m": "#3f7a3a",
                            "O": "#ff5a5f", "o": "#d3384a", "Q": "#ffd0cd", "t": "#8a93a8", "V": "#3fa535", "v": "#a4e45c", "w": "#f4ffd2"})
p.colour("brown", "Brown", {"K": "#432a18", "A": "#d3a46c", "a": "#e8c490", "s": "#b07f4b", "k": "#7a5230", "B": "#fff0cf", "b": "#dfc193",
                            "H": "#8a4b2a", "L": "#b9703f", "h": "#733c22", "q": "#54290f", "R": "#f0b95a", "r": "#c78836",
                            "e": "#23140c", "E": "#5a3216", "c": "#f58f73", "n": "#8f6236", "m": "#7a5230",
                            "O": "#4fa3f0", "o": "#2f7bcb", "Q": "#d5ebff"})
p.colour("teal", "Teal", {"K": "#17465a", "A": "#66dccb", "a": "#9af0e0", "s": "#3fb7ab", "k": "#1f7f80", "B": "#fff6dc", "b": "#d9cfa8",
                          "H": "#2a7fb0", "L": "#55a9d8", "h": "#1f6a98", "q": "#174f78", "R": "#ffe08a", "r": "#d9ae52",
                          "e": "#14253f", "E": "#2d4f8c", "c": "#ff9fae", "n": "#2f9a92", "m": "#1f7f80",
                          "O": "#ffc53a", "o": "#e09a1c", "Q": "#fff3c9"})
p.colour("sand", "Sand", {"K": "#6b4a2c", "A": "#f6e0ac", "a": "#fff2cf", "s": "#dfc085", "k": "#ab8450", "B": "#fffaea", "b": "#e3d0a6",
                          "H": "#d49a56", "L": "#ecbb7b", "h": "#bd8242", "q": "#935f2c", "R": "#fff0c4", "r": "#d9bb80",
                          "e": "#2f1f16", "E": "#6d4526", "c": "#ffad94", "n": "#bf9860", "m": "#ab8450",
                          "O": "#8d6be8", "o": "#6b4ac4", "Q": "#e2d8ff"})
p.save()
