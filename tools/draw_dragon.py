"""The baby dragon: chubby, two little horns, cheek frills, small bat wings, a tail with a spade tip, a puff of smoke.
Flies with its own wings, eats a chilli pepper. The bunny's sibling: same canvas, same outline.
Head, sitting body and paws are text pictures; tail, long body, legs and wings are drawn from points by the
helpers below, so they can bend in every frame. Places are frame places (dx from column 21, dy from row 37)."""
import math
from petlib import Pet, recolour, rows

p = Pet("dragon", "Baby dragon", "Fantasy", "wings")
near = lambda v: int(math.floor(v + .5))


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


def tube(pts, radii, belly=None, spikes=(), side=1, floor=None, edge="k"):
    """A round soft shape along pts, as thick as radii say. belly: how far under the middle the cream belly begins.
    spikes: places (0 to 1) of the little back spikes; side 1 = on the left of the way, -1 = on the right."""
    c = spline(pts)
    m, cell, out = len(c) - 1, {}, {}

    def at(t):
        i = min(int(t * m), m - 1)
        f = t * (len(radii) - 1)
        j = min(int(f), len(radii) - 2)
        a, b = c[max(i - 1, 0)], c[min(i + 2, m)]
        n = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        return c[i], radii[j] + (radii[j + 1] - radii[j]) * (f - j), ((b[0] - a[0]) / n, (b[1] - a[1]) / n)
    for i in range(m + 1):
        (x, y), r, (ux, uy) = at(i / m)
        for py in range(int(math.floor(y - r - 1)), int(math.ceil(y + r + 2))):
            for px in range(int(math.floor(x - r - 1)), int(math.ceil(x + r + 2))):
                d = ((px - x) ** 2 + (py - y) ** 2) / (r * r + .25)
                if d <= 1 and (floor is None or py <= floor) and ((px, py) not in cell or d < cell[(px, py)][0]):
                    cell[(px, py)] = (d, i / m, (ux * (py - y) - uy * (px - x)) * side)
    for t in spikes:
        (x, y), r, (ux, uy) = at(t)
        nx, ny = uy * side, -ux * side
        for up, half in ((0, 1), (1, 1), (2, 0)):
            for s in range(-half, half + 1):
                q = (near(x + nx * (r + up) + ux * s), near(y + ny * (r + up) + uy * s))
                if floor is None or q[1] <= floor:
                    out[q] = "S"
    for (px, py), (d, t, s) in cell.items():
        low = (px, py + 1) not in cell
        v = "A"
        if belly is not None and s > belly:
            v = "y" if low or px % 4 == 0 else "Y"
        elif low:
            v = "s"
        out[(px, py)] = v
    return grid(out, edge)


SPADE = {"up": ["...S...", "..SSS..", ".SSSSS.", "SSSSSSS", ".SS.SS."],
         "left": ["...S.", "..SSS", ".SSSS", "SSSS.", ".SSSS", "..SSS", "...S."],
         "flat": ["SS...", "SSSS.", "SSSSS", "SSSS.", "SS..."]}
SPADE["right"] = [r[::-1] for r in SPADE["left"]]
SPADE["down"] = SPADE["up"][::-1]
# where the tail's end sits inside the spade picture
JOIN = {"up": (3, 4), "left": (4, 3), "right": (0, 3), "down": (3, 0), "flat": (0, 2)}


def tail(pts, tip, spikes=(), side=-1, floor=0, radii=(3.2, 2.4, 1.5, .9), edge="k"):
    """The tail from the body out to its spade tip: two layers."""
    x, y = pts[-1]
    jx, jy = JOIN[tip]
    return [tube(pts, radii, spikes=spikes, side=side, floor=floor, edge=edge), (SPADE[tip], near(x) - jx, near(y) - jy, edge)]


def wing(shoulder, wrist, tips, base, far=False, edge="k", mirror=False):
    """A small bat wing: the arm from shoulder to wrist, a finger to every tip, skin with scallops between them."""
    m = (lambda q: (-1 - q[0], q[1])) if mirror else (lambda q: q)
    shoulder, wrist, base, tips = m(shoulder), m(wrist), m(base), [m(t) for t in tips]
    poly = [shoulder, wrist, tips[0]]
    for a, b in zip(tips, tips[1:] + [base]):
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        mx, my = mx + (wrist[0] - mx) * .22, my + (wrist[1] - my) * .22
        poly += [((1 - t) ** 2 * a[0] + 2 * t * (1 - t) * mx + t * t * b[0],
                  (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * my + t * t * b[1]) for t in (.25, .5, .75, 1)]
    xs, ys, cells = [q[0] for q in poly], [q[1] for q in poly], {}
    for y in range(int(min(ys)) - 1, int(max(ys)) + 2):
        for x in range(int(min(xs)) - 1, int(max(xs)) + 2):
            ins = False
            for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
                if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
                    ins = not ins
            if ins:
                cells[(x, y)] = "w" if far else "W"

    def bone(a, b, v):
        n = max(1, int(math.ceil(max(abs(b[0] - a[0]), abs(b[1] - a[1])))))
        for k in range(n + 1):
            cells[(near(a[0] + (b[0] - a[0]) * k / n), near(a[1] + (b[1] - a[1]) * k / n))] = v
    if far:                                     # the far wing is one plain darker shape, or it clutters the near one
        return grid(cells, edge)
    for t in tips[1:]:
        bone(wrist, t, "w")
    bone(wrist, tips[0], "A")
    bone(shoulder, wrist, "A")
    cells[(near(wrist[0]), near(wrist[1]) - 1)] = "H"
    return grid(cells, edge)


def leg(hip, foot, far=False, edge="k", toe=1):
    """A short fat leg, three wide, with two claws."""
    (x0, y0), (x1, y1) = hip, foot
    n, cells = max(1, abs(x1 - x0), abs(y1 - y0)), {}
    for k in range(n + 1):
        cx, cy = near(x0 + (x1 - x0) * k / n), near(y0 + (y1 - y0) * k / n)
        for a in range(3):
            cells[(cx + a, cy)] = "s" if far else "A"
    if toe:
        cells[(x1 + 3, y1)] = "h" if far else "H"
        cells[(x1 + 1, y1)] = "h" if far else "H"
    return grid(cells, None if far else edge)


# ---------------------------------------------------------------- 2. the parts, as text
PARTS = {
    "head": ["....AAAAAAA.....",
             "..AAAAAAAAAAA...",
             ".AAAAAAAAAAAAA..",
             ".AAAeeeAAAeeeA..",
             "AAAAeGEAAAeGEAA.",
             "AAAAeEEAAAeEEAAa",
             "AAAAeeeaaaeeeana",
             "AAccAAaaaaaaaaaa",
             ".AAAAAakaaaaaka.",
             "..sAAAaakkkkka..",
             "....ssAaaaaa...."],
    "front": ["....AAAAAAAA....",
              "..AAAAAAAAAAAA..",
              ".AAAAAAAAAAAAAA.",
              ".AAeeeAAAAeeeAA.",
              "AAAeGEAAAAeGEAAA",
              "AAAeEEAAAAeEEAAA",
              "AAAeeeaaaaeeeAAA",
              "AAccaanaanaaccAA",
              ".AAaakaaaakaaAA.",
              "..sAaakkkkaaAs..",
              "....saaaaaas...."],
    "shut": ["AAA", "AAA", "eAe", "AeA"],
    "glad": ["AAA", "AeA", "eAe", "AAA"],
    "plead": ["eGe", "eeE", "eEG", "eee"],
    "horn": ["H...", "HH..", "hHH.", ".hHH", "..hH"],
    "frill": ["A....", "aA...", "aaaA.", ".aaaA", "..aaa"],
    "frillLow": [".Aaaa", "Aaaaa", "aaaA.", "aA..."],
    "sitBody": ["....AAAAAYYY..",
                "..AAAAAAAYYYY.",
                ".AAAAAAAAyyyyy",
                "AAAAAAAAAYYYYY",
                "AAAAAAAAAYYYYY",
                "AAAkkkkAAAyyyy",
                "AAkAAAAkAAYYY.",
                "AAAAAAAAkAAkAA",
                "sAAAAAAAkAAkAA",
                ".ssAHAHAkAHAHA"],
    "frontBody": ["..AAAYYYYYYAAA..",
                  ".AAAYYYYYYYYAAA.",
                  "AAAAyyyyyyyyAAAA",
                  "AAAAYYYYYYYYAAAA",
                  "AAAAYYYYYYYYAAAA",
                  "AkAAAyyyyyyAAAkA",
                  "sAkAAYYYYYYAAkAs",
                  "sAAkAAkYYkAAkAAs",
                  ".HAHAkkkkkkAHAH."],
    "hang": ["...AAAYYYYAAA...",
             "..AAAYYYYYYAAA..",
             "..AAAyyyyyyAAA..",
             "..AAAYYYYYYAAA..",
             ".AAAAYYYYYYAAAA.",
             ".AAAAyyyyyyAAAA.",
             ".AAAAYYYYYYAAAA.",
             ".sAAAAYYYYAAAAs.",
             "..sAAAyyyyAAAs..",
             "...ssAAAAAAss..."],
    "footDown": ["AAAA", "AAAA", "AAAA", "HAHA"],
    "armDown": ["AAA", "AAA", "sAA", "HAH"],
    "pawUp": ["H.H.", "AAAA", "AAAs", "AAs."],
    "pawWipe": ["H.H.", "aaaa", "aaaa", "AAAs", ".AAs"],
    "tongue": ["cc"],
    "pawHold": ["AAH", "sAA"],
    "mound": [".......AAAAAAA......",
              "....AAAAAAAAAAAA....",
              "..AAAAAAAAAAAAAAA...",
              ".AAAAAAAAAAAAAAAAA..",
              "AAAAAAAAAAAAAAAAAAA.",
              "AAAAAAAAAAAAAAAAAAAA",
              "AAAAAAAAAAAAAAAAAAAA",
              "AAAAAAAAAAAAAAAAAAAA",
              "sAAAAAAAAAAAAAAAAAAs",
              ".sssAAAAAAAAAAAAsss."],
    # smoke has its own soft rim (q), not the pet's outline
    "puff1": [".qqq.", "qQQQq", "qQQQq", ".qqq."],
    "puff2": ["..qqq..", ".qQQQq.", "qQQQQQq", "qQQqQQq", ".qq.qq."],
    "puff3": ["...qqq...", "..qQQQqq.", ".qQQQQQQq", "qQQQQQQQq", "qQQqqQQq.", ".qq..qq.."],
    # the food: a red chilli with a green stem
    "chilli": ["ll........", ".lL.......", ".LLL......", ".RRRR.....", ".RGRRR....", ".rRGRRR...", "..rRRRRR.R", "...rRRRRRR", ".....rrRr."],
    "chilliIn": ["........ll", "RRRRRRRLl.", "RGGRRRRRL.", "rRRRRRRR..", ".rrrrrr..."],
    "chilliBit": ["......ll", "R.RRRLl.", "RRRRRRL.", ".RRRRR..", "..rrr..."],
    "pawBeg": ["AAA", "AAA", "HAH"],
}
for name, r in PARTS.items():
    p.part(name, r)


# ---------------------------------------------------------------- 3. head, body and wings put together
def head(x, y, h="head", horns="up", frill="up", eyes=None):
    """Layers of horns, frills and head; x, y = top left corner of the head."""
    e = lambda part, dx, dy, m=False: (part, x + dx, y + dy, "k", m)
    side = h != "front"
    ls = []
    if horns == "up":
        ls += [e("horn", 2, -4), e("horn", 8, -4)] if side else [e("horn", 1, -4), e("horn", 11, -4, True)]
    else:
        ls += [e("horn", 0, -3), e("horn", 6, -4)]
    fr, fy = ("frill", 1) if frill == "up" else ("frillLow", 5)
    ls += [e(fr, -4 if frill == "up" else -3, fy)] + ([] if side else [e(fr, 15 if frill == "up" else 14, fy, True)])
    ls.append((h, x, y, "k"))
    if eyes:
        ls += [(eyes, x + dx, y + 3) for dx in ((4, 10) if side else (3, 10))]
    return ls


T_MID = dict(pts=[(-3, -3), (-9, -1.5), (-14, -2), (-16, -6)], tip="up")
T_OUT = dict(pts=[(-3, -3), (-8, -1.5), (-12, -2), (-15, -3)], tip="left")
T_IN = dict(pts=[(-3, -3), (-9, -1), (-13, -1), (-16, -3)], tip="up")
# folded, half open, open: shoulder, wrist, finger tips, where the skin joins the body
W_FOLD = [(-5, -8), (-9, -16), [(-15, -13), (-11, -8)], (-5, -6)]
W_HALF = [(-5, -8), (-10, -19), [(-18, -17), (-16, -11), (-11, -8)], (-5, -6)]
W_OPEN = [(-5, -8), (-10, -22), [(-18, -26), (-19, -18), (-14, -11)], (-4, -5)]


def sit(name, hy=-20, t=T_MID, w=W_FOLD, extra=(), dy=0, over=(), hx=-6, **o):
    p.frame(name, tail(**t) + [wing(*w), ("sitBody", -6, -9, "k")] + head(hx, hy, **o) + list(extra), dy=dy, over=over)


def go(name, spine, hind, fore, hind2, fore2, t, hd, w, w2=None, hip=(-8, -5), sho=(2, -5), dy=0, over=(), radii=(3.6, 4.4, 4.0),
       spikes=(), **o):
    """The dragon on all fours. spine: points from rump to chest; hind, fore: the near feet, hind2, fore2 the far ones."""
    far = [leg((hip[0] + 2, hip[1]), hind2, far=True), leg((sho[0] + 2, sho[1]), fore2, far=True)]
    ls = ([wing(*w2, far=True)] if w2 else []) + far + tail(**t) + [tube(spine, radii, belly=1.6, spikes=spikes)]
    ls += [leg(hip, hind), leg(sho, fore), wing(*w)] + head(*hd, **o)
    p.frame(name, ls, dx=2, dy=dy, over=over)


def shift(w, dx, dy):
    f = lambda q: (q[0] + dx, q[1] + dy)
    return [f(w[0]), f(w[1]), [f(q) for q in w[2]], f(w[3])]


# ---------------------------------------------------------------- 4. the frames
sit("sit")
sit("blink", eyes="shut")
sit("flap1", w=W_HALF, t=T_OUT)
sit("flap2", w=W_OPEN, t=T_IN, hy=-21, eyes="glad")
sit("glad1", eyes="glad", t=T_OUT, w=W_HALF, over=[("puff1", 11, -16)])
sit("glad2", eyes="glad", t=T_IN, w=W_OPEN, dy=-3, over=[("puff2", 11, -19)])
sit("glad3", eyes="glad", t=T_OUT, w=W_HALF, over=[("puff3", 11, -26)])
sit("wash1", eyes="shut", extra=[("pawWipe", 5, -11, "K"), ("tongue", 5, -11)])
sit("wash2", eyes="shut", hy=-19, t=T_OUT, extra=[("pawWipe", 4, -17, "K")])
p.frame("front", tail([(2, -3), (8, -1.5), (12, -2), (15, -3)], "right", side=1)
        + [wing(*shift(W_FOLD, 1, 0)), wing(*shift(W_FOLD, 1, 0), mirror=True), ("frontBody", -8, -8, "k")] + head(-8, -19, h="front"))

SP = [(-6, -8), (-1, -8), (3, -9)]
T_W = [dict(pts=[(-8, -8), (-12, -6), (-16, -6), (-18, -10)], tip="up", floor=None),
       dict(pts=[(-8, -8), (-12, -7), (-15, -8), (-16, -13)], tip="up", floor=None),
       dict(pts=[(-8, -8), (-12, -6), (-15, -5), (-17, -8)], tip="up", floor=None),
       dict(pts=[(-8, -8), (-11, -6), (-14, -5), (-17, -5)], tip="left", floor=None)]
BACK = [(-1, -11), (-5, -17), [(-11, -14), (-8, -10)], (-2, -9)]
go("walk1", SP, (-11, 0), (5, 0), (-3, 0), (0, 0), T_W[0], (0, -22), BACK)
go("walk2", SP, (-8, -2), (2, 0), (-6, 0), (4, -2), T_W[1], (0, -23), shift(BACK, 0, -1))
go("walk3", SP, (-5, 0), (-1, 0), (-10, 0), (6, 0), T_W[2], (0, -22), BACK)
go("walk4", SP, (-8, 0), (3, -2), (-6, -2), (2, 0), T_W[3], (0, -23), shift(BACK, 0, -1))

RB = [(-1, -11), (-7, -16), [(-14, -15), (-11, -10)], (-3, -9)]
go("run1", [(-6, -8), (-1, -8), (4, -8)], (-13, -2), (8, -3), (-10, -1), (6, -2),
   dict(pts=[(-8, -8), (-12, -8), (-15, -8), (-17, -8)], tip="left", floor=None), (2, -20), RB, dy=-2, horns="back")
go("run2", [(-5, -8), (-1, -9.5), (3, -8)], (-3, 0), (-1, 0), (-6, -1), (3, -1),
   dict(pts=[(-7, -8), (-11, -9), (-14, -12), (-15, -15)], tip="up", floor=None), (0, -20), shift(BACK, 0, -1), horns="back")
go("run3", [(-6, -7), (-1, -8), (3, -10)], (-11, 0), (7, -4), (-8, 0), (5, -5),
   dict(pts=[(-8, -7), (-12, -6), (-15, -6), (-17, -5)], tip="left", floor=None), (1, -22), shift(RB, 0, -1), horns="back")

go("crouch", [(-6, -7), (-1, -6), (3, -5)], (-8, 0), (5, 0), (-5, 0), (3, 0),
   dict(pts=[(-8, -7), (-12, -8), (-15, -11), (-15, -14)], tip="up", floor=None), (0, -15), shift(BACK, -1, 2), hip=(-8, -3), sho=(3, -2), frill="low")
UP = [(-2, -13), (-9, -22), [(-18, -24), (-17, -17), (-11, -12)], (-3, -10)]
go("air", [(-6, -8), (-3, -11), (1, -14)], (-10, -1), (7, -13), (-6, -2), (5, -10),
   dict(pts=[(-7, -7), (-11, -6), (-15, -6), (-16, -4)], tip="down", floor=None), (-1, -28), UP, hip=(-9, -5), sho=(3, -11), horns="back")
go("land", [(-6, -7), (-1, -6.5), (3, -7)], (-9, 0), (6, 0), (-5, 0), (4, 0),
   dict(pts=[(-8, -6), (-12, -4), (-15, -5), (-18, -5)], tip="left", floor=None), (0, -18), shift(UP, 1, 4), hip=(-9, -3), sho=(3, -3))

FALLW = [(-5, -10), (-13, -20), [(-19, -23), (-19, -15), (-13, -10)], (-5, -8)]
p.frame("fall", tail([(3, -4), (8, -3), (12, -3), (14, -4)], "right", side=1, floor=None)
        + [wing(*FALLW), wing(*FALLW, mirror=True), ("footDown", -7, -3), ("footDown", 3, -3, None, True), ("hang", -8, -12, "k"),
           ("pawUp", -10, -10, "K"), ("pawUp", 6, -10, "K", True)] + head(-8, -23, h="front"))

sit("open1", w=W_HALF, t=T_OUT, hy=-19)
sit("open2", w=[(-5, -7), (-10, -23), [(-18, -29), (-20, -20), (-15, -11)], (-4, -5)], t=T_IN, hy=-21)

F_SP = [(-6, -9), (-1, -9), (4, -10)]
FLAP = {"up": [(-1, -12), (-6, -25), [(-14, -33), (-18, -25), (-14, -16)], (-5, -11)],
        "mid": [(-1, -12), (-8, -20), [(-20, -22), (-19, -15), (-13, -12)], (-5, -10)],
        "down": [(-1, -12), (-9, -14), [(-20, -7), (-15, -2), (-8, -3)], (-2, -8)]}
def fly(name, w, hind, fore, hind2, fore2, t, dy=0, **o):
    go(name, F_SP, hind, fore, hind2, fore2, t, (2, -23), FLAP[w], shift(FLAP[w], 4, -3), hip=(-9, -6), sho=(3, -6), dy=dy, **o)
F_T = [dict(pts=[(-8, -9), (-12, -7), (-15, -5), (-17, -4)], tip="left", floor=None, spikes=()),
       dict(pts=[(-8, -9), (-12, -8), (-15, -7), (-17, -7)], tip="left", floor=None, spikes=()),
       dict(pts=[(-8, -9), (-12, -10), (-15, -13), (-16, -16)], tip="up", floor=None, spikes=())]
fly("fly1", "up", (-11, -2), (5, -2), (-7, -1), (7, -3), F_T[0])
fly("fly2", "mid", (-12, -3), (6, -3), (-8, -2), (8, -4), F_T[1], dy=-1)
fly("fly3", "down", (-12, -2), (6, -3), (-8, -1), (8, -4), F_T[2], dy=-3)
fly("glide", "mid", (-13, -4), (7, -4), (-9, -3), (9, -5), F_T[1], eyes="glad")

# held up by the mouse pointer: legs, wings and tail hang and swing
DROOP = [(-5, -11), (-11, -13), [(-14, -6), (-10, -4)], (-6, -7)]
for n, s in (("dangle1", -1), ("dangle2", 1)):
    p.frame(n, tail([(0, -5), (-6 * s, -3), (-11 * s, -2), (-14 * s, -3)], "right" if s < 0 else "left", side=-s, floor=None)
            + [wing(*shift(DROOP, s, 0)), wing(*shift(DROOP, -s, 0), mirror=True),
               ("footDown", -6 + 2 * s, -3), ("footDown", 2 + 2 * s, -3, None, True), ("hang", -8 + s, -13, "k"),
               ("armDown", -7 + s, -11, "k"), ("armDown", 4 + s, -11, "k", True)] + head(-8, -23, h="front", frill="low"))

# asleep: curled up, the wing as a blanket, the tail round the front
for n, up in (("sleep1", 0), ("sleep2", 1)):
    p.frame(n, tail([(-8, -2), (-12, -1), (-14, -2), (-15, -3)], "left", radii=(2, 1.7, 1.4, 1)) + ([("mound", -14, -9 - up)] if up else []) + [("mound", -14, -9),
            wing((-2, -8 - up), (-6, -11 - up * 2), [(-14, -8 - up), (-12, -3), (-6, -3)], (-1, -4))]
            + head(0, -10, eyes="shut", horns="back", frill="low"))

# eating the chilli, and asking for it
def eat(name, bite, bx, by, **o):
    sit(name, extra=[(bite, bx, by, "K"), ("pawHold", bx + 2, by + 4, "k")], **o)
eat("eat1", "chilliIn", 6, -13)
eat("eat2", "chilliBit", 6, -12, hy=-19, eyes="shut", t=T_OUT)
eat("eat3", "chilliBit", 7, -10, eyes="glad", t=T_IN, w=W_HALF, over=[("puff1", 11, -19)])
def beg(name, hy, paw, t, w, **o):
    """Up on its hind legs, both paws at the chest, looking up."""
    p.frame(name, tail(**t) + [wing(*w), ("footDown", -7, -3, "k"), ("hang", -9, -12, "k"), ("footDown", 1, -3, "k")] + head(-7, hy, eyes="plead", **o)
            + [("pawBeg", -5, paw, "k"), ("pawBeg", 2, paw, "k")])
beg("beg1", -23, -11, T_MID, shift(W_FOLD, 0, -3))
beg("beg2", -22, -9, T_OUT, [(-7, -9), (-11, -18), [(-19, -16), (-17, -10), (-12, -7)], (-6, -6)], frill="low")
p.food("Chilli pepper", "chilli")

p.anim("sit", "sit")
p.anim("blink", "blink")
p.anim("idle2", "flap1 flap2 flap1 sit", 200)
p.anim("front", "front")
p.anim("happy", "glad1 glad2 glad3", 170)
p.anim("wash", "wash1 wash2")
p.anim("walk", "walk1 walk2 walk3 walk4", 120)
p.anim("run", "run1 run2 run3")
p.anim("crouch", "crouch")
p.anim("air", "air")
p.anim("fall", "fall")
p.anim("land", "land")
p.anim("takeoff", "open1 open2")
p.anim("fly", "fly1 fly2 fly3 fly2", 90)
p.anim("glide", "glide")
p.anim("dangle", "dangle1 dangle2")
p.anim("sleep", "sleep1 sleep2")
p.anim("eat", "eat1 eat2 eat3")
p.anim("beg", "beg1 beg2")

# ---------------------------------------------------------------- 5. the colours
p.colour("green", "Green", {"K": "#22603a", "A": "#5fc65c", "a": "#93e283", "s": "#45a84c", "k": "#2f8442", "Y": "#fff1bd", "y": "#efcf83",
                            "H": "#fff6dc", "h": "#d8bb85", "W": "#ffab57", "w": "#e07a2e", "S": "#ff8f3d", "E": "#8b52e0", "e": "#2f1a5c",
                            "G": "#ffffff", "c": "#ffa08c", "n": "#2f8442", "Q": "#f4f6fa", "q": "#98a2b6",
                            "R": "#f0382f", "r": "#b81f27", "L": "#6fcf4e", "l": "#2f8a3a"})
p.colour("red", "Red", {"K": "#7a1f26", "A": "#e8504a", "a": "#ff8a78", "s": "#c93a3c", "k": "#a32a33", "W": "#ffc85c", "w": "#e0962e",
                        "S": "#ffb63d", "E": "#ffc63a", "e": "#4a1420", "c": "#ffb09c", "n": "#a32a33"})
p.colour("purple", "Purple", {"K": "#4a2a80", "A": "#9a6be0", "a": "#c19cf5", "s": "#7f50c6", "k": "#6640a8", "W": "#ff9ccb", "w": "#dd6aa4",
                              "S": "#ff86bd", "E": "#1fb6a0", "e": "#241246", "c": "#ffa8cf", "n": "#6640a8"})
p.colour("blue", "Blue", {"K": "#214a86", "A": "#4a9fe8", "a": "#86c8fb", "s": "#3582cb", "k": "#2a69ac", "W": "#ffe07a", "w": "#e0ae3c",
                          "S": "#ffd04a", "E": "#e0722a", "e": "#14264d", "c": "#ffb3c0", "n": "#2a69ac"})
p.save()
