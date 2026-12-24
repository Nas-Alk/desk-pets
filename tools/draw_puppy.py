"""The puppy: floppy ears, a wagging tail, a red collar with a gold tag, its tongue out when happy.
Flies with its ears spinning over its head like a propeller, eats a bone.
Head, ears and sitting body are text pictures; tail, long body and legs are drawn along a line by the helpers below."""
import math
from petlib import Pet, combine, flip, rows

p = Pet("puppy", "Puppy", "Home", "propeller ears")


# ---------------------------------------------------------------- 1. helpers of this file only
def spline(pts, n=14):
    """A soft bend through the points."""
    pts = [(float(a), float(b)) for a, b in pts]
    at, out = (lambda i: pts[min(max(i, 0), len(pts) - 1)]), []
    for i in range(len(pts) - 1):
        a, b, c, d = at(i - 1), at(i), at(i + 1), at(i + 2)
        for k in range(n):
            t = k / n
            out.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t
                                   + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return out + [pts[-1]]


def grid(cells, edge=None):
    """{(dx, dy): letter} made into a layer for a frame."""
    x0, y0 = min(x for x, _ in cells), min(y for _, y in cells)
    x1, y1 = max(x for x, _ in cells), max(y for _, y in cells)
    return (["".join(cells.get((x, y), ".") for x in range(x0, x1 + 1)) for y in range(y0, y1 + 1)], x0, y0, edge)


def fat(pts, radii, fur="A", low="s", tip=0, tipfur="W", tiplow="w", belly=False, edge="k", floor=None):
    """A fat soft line through pts, as thick as radii say. The last part (tip, 0 to 1) has another colour:
    all of it (tail tip, paw) or with belly=True only the under side (the chest). floor: nothing below this row."""
    c = spline(pts)
    m, cell = len(c) - 1, {}
    for i, (x, y) in enumerate(c):
        f = i / m * (len(radii) - 1)
        j = min(int(f), len(radii) - 2)
        r = radii[j] + (radii[j + 1] - radii[j]) * (f - j)
        (x1, y1), (x2, y2) = c[max(i - 1, 0)], c[min(i + 1, m)]
        for py in range(int(math.floor(y - r - 1)), int(math.ceil(y + r + 2))):
            for px in range(int(math.floor(x - r - 1)), int(math.ceil(x + r + 2))):
                d = ((px - x) ** 2 + (py - y) ** 2) / (r * r + .25)
                if d <= 1 and (floor is None or py <= floor) and ((px, py) not in cell or d < cell[(px, py)][0]):
                    cell[(px, py)] = (d, i / m, (x2 - x1) * (py - y) - (y2 - y1) * (px - x))
    near = lambda q: sum((q[0] + a, q[1] + b) in cell for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    for q in [q for q in cell if near(q) < 2]:          # no single pixels sticking out
        del cell[q]
    out = {}
    for (px, py), (d, t, side) in cell.items():
        w, under = tip and t >= 1 - tip and (not belly or side > -.3), (px, py + 1) not in cell
        out[(px, py)] = (tiplow if under else tipfur) if w else (low if under else fur)
    return grid(out, edge)


def leg(hip, paw, far=False, toe=1, edge=None):
    """A short thick leg with a light paw; far=True is a leg of the other side, darker."""
    (x0, y0), (x1, y1) = hip, paw
    n, cells = max(1, int(max(abs(x1 - x0), abs(y1 - y0)))), {}
    high = 2 if abs(x1 - x0) > abs(y1 - y0) + 1 else 1       # a stretched leg must not get thinner
    for k in range(n + 1):
        cx, cy = int(math.floor(x0 + (x1 - x0) * k / n + .5)), int(math.floor(y0 + (y1 - y0) * k / n + .5))
        for a in range(3):
            for b in range(high):
                cells[(cx + a, cy - b)] = ("w" if far else "W") if k >= n - 1 else ("s" if far else "A")
    for a in range(toe):
        cells[(x1 + 3 + a, y1)] = "w" if far else "W"
    return grid(cells, edge)


# ---------------------------------------------------------------- 2. the parts, as text
PARTS = {
    "head": ["....AAAAAAA.....",
             "..AAAAAAWWAAAA..",
             ".AAAeeeAWWAeeeA.",
             "AAAAeGEAWWAeGEAA",
             "AAAAeeEAWWAeeEAA",
             "AAAAEEEWWWWEEEAA",
             "AAAAWWWWnnnWWWWA",
             "sAAWWWkWWnWWkWWA",
             ".sAWWWWkkWkkWWW.",
             "..sAWWWWWWWWWw..",
             "....swwwwwwww..."],
    "front": ["....AAAAAAAA....",
              "..AAAAAWWAAAAA..",
              ".AAeeeAWWAeeeAA.",
              "AAAeGEAWWAeGEAAA",
              "AAAeeEAWWAeeEAAA",
              "AAAEEEWWWWEEEAAA",
              "AAWWWWnnnnWWWWAA",
              "sAWWWkWnnWkWWWAs",
              ".sWWWWkWWkWWWWs.",
              "..sWWWWWWWWWWs..",
              "....wwwwwwww...."],
    "shut": ["AAA", "AAA", "lAl", "AlA"],
    "glad": ["AAA", "AlA", "lAl", "AAA"],
    "plead": ["eGe", "eee", "eeE", "EEE"],
    "tongue": ["TtT", "TtT", "TTT"],
    "grin": ["knnnk"],
    "chew": ["WWWWWWW", "WWkkkWW"],
    # ears, all for the left side of the head; the right one is the same part mirrored
    "ear": ["...RR", "..RRR", ".RRRR", "RRRRr", "RRRRr", "RRRRr", "RRRR.", "RRRr.", ".rr.."],
    "earLift": [".....RR", "...RRRR", ".RRRRRR", "RRRRRr.", "RRRRr..", "RRRr...", ".rr...."],
    "earOut": ["..RRR....", ".RRRRRR..", "RRRRRRRRR", "RRRRRRRRR", "rRRRrrrRR", ".rrr....."],
    "earUp": [".RRR....", "RRRRR...", "RRRRRR..", "rRRRRR..", ".rRRRRR.", "...RRRRR", "....RRRR", ".....RRR"],
    "sitBody": ["....AAAAAAWW.",
                "..AAAAAAAWWW.",
                ".AAAAAAAAWWWW",
                "AAAAAAAAAWWWW",
                "AAAAAAAAAWWWW",
                "AAAkkAAAAAWWw",
                "AAAAAkAAAAAkA",
                "AAAAAAkAAAAkA",
                "sAAAAWkAWWWkW",
                ".ssWWWkWWWWkW"],
    "frontBody": ["..AAAWWWWAAA..",
                  ".AAAWWWWWWAAA.",
                  "AAAAWWWWWWAAAA",
                  "AAAAWWWWWWAAAA",
                  "AAAAWWWWWWAAAA",
                  "AAAAAWWWWAAAAA",
                  "sAAAAAkkAAAAAs",
                  "sAAkWWkkWWkAAs",
                  ".WWkWWkkWWkWW."],
    "hang": ["..AAWWWWAA..",
             ".AAWWWWWWAA.",
             ".AAWWWWWWAA.",
             ".AAWWWWWWAA.",
             ".AAWWWWWWAA.",
             "AAAWWWWWWAAA",
             "AAAAWWWWAAAA",
             "AAAAWWWWAAAA",
             "sAAAAWWAAAAs",
             ".sAAAAAAAAs."],
    "legDown": ["AAA", "AAA", "AAA", "WWW", ".Ww"],
    "armDown": ["AAA", "AAA", "WWW", ".Ww"],
    "pawBeg": [".AA", "AAA", "WWW", "WWw"],
    "begBody": ["..AAAAAAAA..",
                ".AAAAAAAAAA.",
                ".AAAAAAAAAA.",
                ".AAAAAAAAAA.",
                ".AAAAAAAAAA.",
                ".AAAWWWWAAA.",
                "AAAWWWWWWAAA",
                "AAAWWWWWWAAA",
                "AAAWWWWWWAAA",
                "AAAAWWWWAAAA",
                "sAAAAWWAAAAs",
                ".sAAAAAAAAs."],
    "pawHold": ["WWW", "wWW"],
    "foot": ["WWWW", "wWWW"],
    "collar": ["CCCCCCCCC"],
    "tag": ["YY", "Yy"],
    "moundHigh": ["......AAAAAAAAA.....",
                  "...AAAAAAAAAAAAAA...",
                  "..AAAAAAAAAAAAAAAAA.",
                  ".AAAAAAAAAAAAAAAAAAA",
                  "AAAAAAAAAAAAAAAAAAAA",
                  "AAAAAAAAAAAAAAAAAAAA",
                  "AAAAAAAAAAAAAAAAAAAA",
                  "AAAkkkAAAAAAAAAAAAAA",
                  "AAAAAAkAAAAAAAAAAAAA",
                  "sAAAAAAkAAAAAAAAAAAA",
                  "sAAAAAAkAAAAAAAAAAAs",
                  ".sssWWWkAAAAAAAAAss."],
    "mound": ["......AAAAAAAAA.....",
              "...AAAAAAAAAAAAAA...",
              "..AAAAAAAAAAAAAAAAA.",
              ".AAAAAAAAAAAAAAAAAAA",
              "AAAAAAAAAAAAAAAAAAAA",
              "AAAAAAAAAAAAAAAAAAAA",
              "AAAkkkAAAAAAAAAAAAAA",
              "sAAAAAkAAAAAAAAAAAAA",
              "sAAAAAAkAAAAAAAAAAAs",
              ".sssWWWkAAAAAAAAAss."],
    # the food: a bone. B its white, b its darker side.
    "bone": ["BB......BB", "BBB....BBB", ".BBBBBBBB.", ".bBBBBBBb.", "BBb....bBB", "bb......bb"],
    "boneBit": [".....BB", "B...BBB", "BBBBBB.", "bBBBBb.", ".b..bBB", ".....bb"],
    "boneEnd": ["..BB", ".BBB", "BBB.", "bBBB", "..bb"],
}
for name, r in PARTS.items():
    p.part(name, r)


# ---------------------------------------------------------------- 3. one function puts ears, face and tongue together
def head(x, y, h="head", ear="ear", eyes=None, tongue=None, tilt=0, far=None, chew=False):
    """One layer: the whole head; x, y = its top left corner without the ears. ear / far: the left and the right
    ear, as (part, dx, dy) or a name of EARS. tilt 1 or -1: the head leans, like a puppy that listens."""
    side = h != "front"
    o = 14                                       # room round the head for the ears
    a, b = EARS[ear], EARS[far or ear]
    wide = lambda part: len(p.parts[part][0])
    ls = [(h, o, o)]
    if eyes:
        ls += [(eyes, o + dx, o + 2) for dx in ((4, 11) if side else (3, 10))]
    if chew:
        ls += [("chew", o + 6, o + 7)]
    if tongue:
        ls += [(tongue, o + (8 if side else 7), o + 9, "k"), ("grin", o + (7 if side else 6), o + 8)]
    if a:
        ls += [(a[0], o + a[1], o + a[2], "k")]
    if b:
        ls += [(b[0], o + 17 - b[1] - wide(b[0]), o + b[2], "k", True)]
    r = combine([(p.parts[l[0]],) + tuple(l[1:]) for l in ls])
    if tilt:
        w, hh = len(r[0]), len(r)
        move = lambda c: tilt * (1 if c < o + 7 else 0 if c < o + 11 else -1)
        r = ["".join(r[y - move(c)][c] if 0 <= y - move(c) < hh else "." for c in range(w)) for y in range(-2, hh + 2)]
        return (r, x - o, y - o - 2, "k")
    return (r, x - o, y - o, "k")


EARS = {"ear": ("ear", -3, 2), "lift": ("earLift", -5, 1), "out": ("earOut", -7, 0), "up": ("earUp", -5, -5), "none": None}


def collar(x, y, n=9, tag=6):
    return [(["C" * n], x, y), ("tag", x + tag, y + 1, "k")]


TAIL = [(-6, -2), (-11, -2), (-14, -5), (-14, -9)]
TAIL_L = [(-6, -2), (-11, -1.5), (-15, -3), (-17, -6)]
TAIL_R = [(-6, -2), (-10, -2.5), (-13, -6), (-12, -11)]


def tail(pts):
    return fat(pts, (1.6, 1.9, 1.8, .8), tip=.3, floor=0)


def sit(name, hy=-20, t=TAIL, extra=(), dy=0, hx=-7, **o):
    p.frame(name, [tail(t), ("sitBody", -6, -9, "k")] + collar(-2, -8, 9) + [head(hx, hy, **o)] + list(extra), dy=dy)


def go(name, spine, hind, fore, hind2, fore2, t, hd, hip=(-9, -5), sho=(2, -5), dy=0, extra=(), under=(), **o):
    """A puppy on all fours. spine: points of the body from rump to chest; hind, fore: where the near paws are,
    hind2, fore2 the far ones; hip, sho: where the legs start; hd: the head's corner."""
    ls = [leg((hip[0] + 2, hip[1]), hind2, far=True, toe=0), leg((sho[0] + 2, sho[1]), fore2, far=True, toe=0), tail(t),
          fat(spine, (3.4, 3.6, 3.6), tip=.34, belly=True), leg(hip, hind, edge="k"), leg(sho, fore, edge="k")]
    p.frame(name, ls + collar(hd[0] + 4, hd[1] + 12, 7, 4) + [head(*hd, **o)] + list(extra), dy=dy, under=under)


# ---------------------------------------------------------------- 4. the frames
sit("sit")
sit("blink", eyes="shut")
sit("tilt1", t=TAIL_L, tilt=1)
sit("tilt2", t=TAIL_R, tilt=1, far="lift")
sit("glad1", t=TAIL_L, eyes="glad", tongue="tongue")
sit("glad2", t=TAIL_R, eyes="glad", tongue="tongue", ear="out", dy=-3)
sit("glad3", t=TAIL, eyes="glad", tongue="tongue", ear="lift")
# grooming the puppy's way: the hind leg scratches behind the ear
for n, knee, paw, e in (("wash1", (-12, -6), (-10, -11), "ear"), ("wash2", (-12, -7), (-9, -14), "lift")):
    sit(n, t=[(-6, -2), (-10, -1), (-13, -1), (-16, -2)], eyes="shut", tilt=1, ear=e, far="ear",
        extra=[fat([(-4, -3), knee, paw], (2.2, 1.7, 1.5), tip=.3)])
p.frame("front", [tail([(-4, -3), (-9, -3), (-11, -7), (-10, -11)]), ("frontBody", -7, -8)] + collar(-5, -8, 10, 4) + [head(-8, -20, h="front")])

SP = [(-7, -7.5), (-2, -8), (3, -8)]
UP = [(-10, -9), (-13, -11), (-15, -15)]
UP2 = [(-10, -9), (-12.4, -12), (-13, -17)]
go("walk1", SP, (-13, 0), (5, 0), (-6, 0), (-1, 0), UP, (-1, -20))
go("walk2", SP, (-10, 0), (2, 0), (-8, -1), (5, -2), UP2, (-1, -21))
go("walk3", SP, (-7, 0), (-1, 0), (-11, 0), (6, 0), UP, (-1, -20))
go("walk4", SP, (-9, -2), (4, -2), (-8, 0), (3, 0), UP2, (-1, -21))
RT = [(-10, -8), (-14, -9), (-18, -11)]
go("run1", SP, (-15, -3), (8, -4), (-12, -2), (6, -3), RT, (-1, -19), dy=-2, ear="out", far="lift", tongue="tongue")
go("run2", [(-6, -7), (-1, -8.6), (3, -8)], (-5, 0), (-1, 0), (-8, -1), (2, -2), [(-9, -8), (-13, -11), (-15, -15)], (0, -19), ear="ear", tongue="tongue")
go("run3", [(-7, -6), (-2, -8), (3, -9)], (-13, 0), (6, -5), (-10, 0), (4, -4), RT, (0, -21), ear="lift", tongue="tongue")
go("crouch", [(-7, -8), (-2, -6.5), (3, -4)], (-9, 0), (6, 0), (-7, 0), (4, 0), [(-9, -10), (-12, -14), (-11, -19)], (0, -14), sho=(3, -2))
go("air", [(-7, -8), (-3, -11), (1, -14)], (-12, -1), (9, -12), (-8, -2), (7, -10), [(-9, -9), (-13, -9), (-17, -7)], (-2, -26), hip=(-9, -6), sho=(3, -12), ear="ear")
p.frame("fall", [tail([(-3, -2), (-9, -1.5), (-13, -2.5), (-16, -5)]), leg((-5, -4), (-8, 0), toe=0), leg((3, -4), (6, 0), toe=0),
                 ("hang", -6, -11, "k"), fat([(-5, -7), (-9, -8), (-12, -11)], (1.5, 1.4, 1.5), tip=.4), fat([(4, -7), (8, -8), (11, -11)], (1.5, 1.4, 1.5), tip=.4)]
        + collar(-5, -9, 10, 4) + [head(-8, -21, h="front", ear="up")])
go("land", [(-7, -6), (-2, -6), (3, -5.5)], (-11, 0), (6, 0), (-8, 0), (4, 0), [(-9, -8), (-13, -10), (-16, -14)], (0, -17), hip=(-9, -4), sho=(3, -3), ear="lift")


def blades(cx, cy, left, right, blur=()):
    """The two ears as a propeller: they meet in a small twist on top of the head. left, right: where the tips are."""
    out = []
    for tip in (left, right):
        mx, my = cx + (tip[0] - cx) * .6, cy + (tip[1] - cy) * .6 - 1
        out.append(fat([(cx, cy), (mx, my), tip], (.9, 2.2, 2.0), fur="R", low="r"))
    return out + [(["RR", "Rr", "RR"], cx, cy)]


def whirl(cx, cy, *turns):
    """Short light strokes on the round way of the blades. turns: (from, to) in degrees."""
    cells = {}
    for a, b in turns:
        for d in range(a, b + 1, 2):
            cells[(int(round(cx + 14 * math.cos(math.radians(d)))), int(round(cy - 5 * math.sin(math.radians(d)))))] = "b"
    return [grid(cells)] if cells else []


def fly(name, turns, left, right, hind, fore, hind2, fore2, t, eyes=None, dy=0):
    go(name, [(-7, -5.5), (-3, -7.5), (2, -9)], hind, fore, hind2, fore2, t, (-3, -21), hip=(-9, -4), sho=(2, -7), ear="none",
       eyes=eyes, tongue="tongue", extra=blades(4, -24, left, right), under=whirl(5, -27, *turns), dy=dy)


FT = [(-9, -7), (-13, -8), (-17, -11)]
FT2 = [(-9, -7), (-13, -7), (-17, -6)]
fly("fly1", [(35, 72), (108, 145)], (-9, -26), (18, -26), (-13, 0), (6, -3), (-9, 0), (4, -2), FT)
fly("fly2", [(15, 60), (175, 215)], (-5, -29), (14, -23), (-11, 0), (5, -2), (-8, 0), (6, -4), FT2)
fly("fly3", [(-25, 25), (155, 205)], (0, -28), (10, -29), (-10, 0), (4, -2), (-12, 0), (6, -3), FT)
fly("glide", [], (-9, -28), (18, -28), (-14, 0), (7, -5), (-11, 0), (5, -4), FT2, eyes="glad")
sit("spin1", ear="up", t=TAIL_L)
p.frame("spin2", [tail(TAIL_R), ("sitBody", -6, -9, "k")] + collar(-2, -8, 9) + [head(-7, -20, ear="none", eyes="glad", tongue="tongue")] + blades(0, -23, (-10, -27), (11, -27)))

# held up by the mouse pointer: seen from the front, legs and tail swing
for n, s in (("dangle1", -1), ("dangle2", 1)):
    p.frame(n, [tail([(0, -6), (-6 * s, -4), (-10 * s, -5), (-13 * s, -9)]), ("legDown", -5 + 2 * s, -4), ("legDown", 2 + 2 * s, -4),
                ("hang", -6 + s, -13, "k"), ("armDown", -7 + s, -12, "k"), ("armDown", 4 + s, -12, "k", True)]
            + collar(-5 + s, -11, 10, 4) + [head(-8, -23, h="front", ear="ear" if s < 0 else "lift")])

# asleep: curled up, the chin on its paws
for n, m, my, hy, tp in (("sleep1", "mound", -9, -10, [(-11, -1), (-14, -1), (-17, -2), (-18, -4)]),
                         ("sleep2", "moundHigh", -11, -11, [(-11, -1), (-14, -1), (-17, -3), (-17, -6)])):
    p.frame(n, [tail(tp), (m, -13, my), ("foot", 5, -1, "k"), ("foot", 12, -1, "k"), head(0, hy, eyes="shut")])


def eat(name, bite, x, y, hy=-20, **o):
    """The bone lies across its mouth; bite by bite it gets shorter."""
    sit(name, hy=hy, extra=[(bite, x, hy + y, "K")], **o)


eat("eat1", "bone", 0, 8)
eat("eat2", "boneBit", 4, 7, hy=-19, eyes="shut", chew=True, far="lift", t=TAIL_L)
eat("eat3", "boneEnd", 5, 7, eyes="glad", chew=True, far="lift", t=TAIL_R)


def beg(name, hy, paw, t, **o):
    """Sitting up tall on its hind legs, both front paws hang before the chest: please?"""
    p.frame(name, [tail(t), ("begBody", -7, -12, "k"), ("foot", -7, -1, "k"), ("foot", 1, -1, "k")] + collar(-5, hy + 12, 8)[:1]
            + [head(-8, hy, eyes="plead", **o), ("pawBeg", -5, paw, "k"), ("pawBeg", 0, paw, "k", True)])


beg("beg1", -23, -9, TAIL_L)
beg("beg2", -23, -8, TAIL_R, tilt=1)
p.food("Bone", "bone")

p.anim("sit", "sit")
p.anim("blink", "blink")
p.anim("idle2", "tilt1 tilt2 tilt1 sit", 280)
p.anim("front", "front")
p.anim("happy", "glad1 glad2 glad3 glad2", 130)
p.anim("wash", "wash1 wash2", 130)
p.anim("walk", "walk1 walk2 walk3 walk4", 120)
p.anim("run", "run1 run2 run3")
p.anim("crouch", "crouch")
p.anim("air", "air")
p.anim("fall", "fall")
p.anim("land", "land")
p.anim("takeoff", "spin1 spin2")
p.anim("fly", "fly1 fly2 fly3 fly2", 70)
p.anim("glide", "glide")
p.anim("dangle", "dangle1 dangle2")
p.anim("sleep", "sleep1 sleep2")
p.anim("eat", "eat1 eat2 eat3")
p.anim("beg", "beg1 beg2")

# ---------------------------------------------------------------- 5. the colours
p.colour("golden", "Golden", {"K": "#70431f", "A": "#f3b856", "s": "#dc993c", "k": "#b9772c", "W": "#fff6e4", "w": "#eed9b4",
                              "R": "#c97b35", "r": "#a96126", "n": "#38231f", "e": "#2e1b13", "l": "#2e1b13", "E": "#84481c", "G": "#ffffff",
                              "T": "#ff7f97", "t": "#dc5474", "C": "#e5443f", "B": "#ffffff", "b": "#a9bbd8", "Y": "#ffdf57", "y": "#d9a52a"})
p.colour("brown", "Brown", {"K": "#41261a", "A": "#a26a40", "s": "#89552f", "k": "#6b3f23", "W": "#f6e3c8", "w": "#d9bd98",
                            "R": "#6f4128", "r": "#57311d", "n": "#2b1814", "e": "#21120c", "l": "#21120c", "E": "#5a2f16", "C": "#35a7d8"})
p.colour("blackwhite", "Black and white", {"K": "#8a93ae", "A": "#31343f", "s": "#262932", "k": "#5c6377", "W": "#ffffff", "w": "#d5dbe8",
                                           "B": "#ffe9b8", "b": "#dfb873", "R": "#22242d", "r": "#1a1c23", "n": "#1d1f27", "e": "#8a5420", "l": "#d5dbe8", "E": "#f0a640"})
p.colour("cream", "Cream", {"K": "#8b6a4a", "A": "#f8ead2", "s": "#e6d0ab", "k": "#c9ab80", "W": "#ffffff", "w": "#ece2d2",
                            "B": "#ffe3a8", "b": "#d9ab62", "R": "#e2bf90", "r": "#c99f6b", "n": "#46302a", "e": "#38251c", "l": "#38251c", "E": "#80563a", "C": "#3fb58a"})
p.save()
