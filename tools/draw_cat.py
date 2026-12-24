"""The cat: a small tabby with a white chest and paws, a long swishing tail and green eyes.
It flies hanging on the string of a round red balloon; its food is a small fish. Sibling of the bunny (draw_bunny.py)."""
import json, math, os
from petlib import ANIMALS, ANIMS, BASE, H, MID, W, Pet, combine, flip, oval, rows, small, write

p = Pet("cat", "Cat", "Home", "balloon")

# Letters: A fur, s fur shadow, T stripes, d inner lines, C chest (white), W muzzle and paws (white), a ears and tail,
# b tail rings, E eye, e eye rim and shut eyes, G the light in the eye and on the balloon, P inner ear, n nose, R r balloon,
# F f k fish. K = outline, added by itself (also the balloon's string).

# ------------------------------------------------------------------------------------------------ 1. the parts
PARTS = {
    # heads: 15 wide, 10 high. "head" looks to the right (three quarter), "front" looks at you
    "head": ["....AATATAAA...",
             ".AAAAATATAAAAA.",
             "AAAAAAAAAAAAAAA",
             "TAAAeeeAAAeeeAA",
             "AAAAeGEAAAeGEAT",
             "TAAAeEEAAAeEEAA",
             "AAAAEEEWnWEEEAA",
             "sAPAAWWWWWWAAPA",
             ".sAAAAWWWWAAAA.",
             "...sAAAAAAAA..."],
    "front": ["...AATATATAA...",
              ".AAAATATATAAAA.",
              "AAAAAAAAAAAAAAA",
              "TAAeeeAAAeeeAAT",
              "AAAeGEAAAeGEAAA",
              "TAAeEEAAAeEEAAT",
              "AAAEEEWnWEEEAAA",
              "sAPAWWWWWWWAPAs",
              ".sAAAWWWWWAAAs.",
              "...sAAAAAAAs..."],
    "shut": ["AAA", "AAA", "eAe", "AeA"],
    "glad": ["AAA", "AeA", "eAe", "AAA"],
    "wide": ["eee", "eGe", "eEe", "EEE"],
    "beg": ["eee", "eGG", "eGE", "EEG"],
    "ear": [".a...", "aaa..", "aPaa.", "aPPaa", "aaPPa"],
    "earFlat": ["a.....", "aaaa..", ".aPPaa", "..aPPa", "...aaa"],
    "earOut": ["a....", "aaa..", "aPPa.", ".aPPa", "..aaa"],
    # bodies
    "sitBody": [".....AAACCCC.",
                "...AAAACCCCC.",
                "..TAAAACCCCCA",
                ".AAAAAAACCCAA",
                "TTAAAAAAACCAA",
                "AAATTTAAAAAAA",
                "TAAAAATAAAdAA",
                "sAAAAATAWWdWW",
                ".sAAAAATWWdWW"],
    "frontBody": ["...AAAAAAA...",
                  "..AAACCCAAA..",
                  ".AAACCCCCAAA.",
                  ".AAACCCCCAAA.",
                  "AAAACCCCCAAAA",
                  "AAAAACCCAAAAA",
                  "sAAdAAdAAdAAs",
                  "sAAdWWdWWdAAs",
                  ".sAdWWdWWdAs."],
    "long": ["...AAAAAAAAAAAA..",
             ".AAATAATAATAAAAA.",
             "AAAATAATAATAAAAAA",
             "AAAAAAAAAAAAAAAAA",
             "AAAAAAAAAAAAAAAAA",
             "sAAAAAAAAAAAAAAAA",
             ".sAAAAAAAAAAAAAA.",
             "..sssAAAAAAAAA..."],
    "arch": ["....AAAAAAAA...",
             "..AATAATAATAA..",
             ".AAATAATAATAAA.",
             "AAAAAAAAAAAAAAA",
             "AAAAAAAAAAAAAAA",
             "AAAAAAAAAAAAAAA",
             "sAAAAAAAAAAAAAA",
             ".sAAAAAAAAAAAA.",
             "..ssAAAAAAAA..."],
    "hang": ["..AAAAAAA..",
             ".AAACCCAAA.",
             ".AACCCCCAA.",
             ".AACCCCCAA.",
             ".AACCCCCAA.",
             ".AACCCCCAA.",
             ".AAACCCAAA.",
             ".AAACCCAAA.",
             "AAAAACAAAAA",
             "sAAAAAAAAAs",
             ".sAAAAAAAs."],
    "hangSide": ["..AAAACCC.",
                 ".AAAAACCCC",
                 ".TTAAACCCC",
                 ".AAAAACCCC",
                 ".TTAAAACCC",
                 ".AAAAAACCC",
                 "ATTAAAAACC",
                 "AAAAAAAAAC",
                 "sAAAAAAAAA",
                 ".sAAAAAAA."],
    "upBody": ["...AAACCCC.",
               "..AAAACCCCC",
               ".TTAAACCCCC",
               ".AAAAACCCCC",
               ".TTAAAACCCC",
               "AAAAAAACCCC",
               "ATTAAAAACCC",
               "AAAATTAAACA",
               "AAAAAATAAAA",
               "sAAAAATAAWW",
               ".sAAAAATWWW"],
    "fallBody": ["..AAAAAAA..",
                 ".AAACCCAAA.",
                 "AAACCCCCAAA",
                 "AAACCCCCAAA",
                 "AAACCCCCAAA",
                 "sAAACCCAAAs",
                 ".sAAAAAAAs.",
                 "..sAAAAAs.."],
    "curl": ["......AAAAAAAAAA......",
             "...AAATAATAATAATAAA...",
             "..AAAATAATAATAATAAAA..",
             ".AAAAAAAAAAAAAAAAAAAA.",
             "AAAAAAAAAAAAAAAAAAAAAA",
             "AAAAAAAAAAAAAAAAAAAAAA",
             "AAAAAAAAAAAAAAAAAAAAAA",
             "sAAAAAAAAAAAAAAAAAAAAA",
             "sAAAAAAAAAAAAAAAAAAAAs",
             ".sssAAAAAAAAAAAAAAsss."],
    "sleepHead": ["..AATATAAAA..",
                  ".AAAATAAAAAA.",
                  "AAAAAAAAAAAAA",
                  "AAeAAeAAeAAeA",
                  "TAAeeAWnWeeAA",
                  "sAPAAWWWWAAPA",
                  ".sAAAAWWAAAA.",
                  "...sAAAAAA..."],
    # small parts
    "paw": ["WWW.", "WWWW"],
    "pawBack": [".WWW", "WWWW"],
    "pawRound": ["WWW", "WWW"],
    "armUp": [".WW", "WWW", "AAW", "AA."],
    "armOut": ["...WW", ".AAWW", "AAAA.", "AAA.."],
    "legOut": ["AAA..", "AAAA.", ".AAWW", "...WW"],
    "armBeg": ["AAA..", "AAAWW", ".AAWW"],
    "armDown": ["AAA", "AAA", "AAA", "WWW", "WWW"],
    "legDown": ["AAA", "AAA", "AAA", "AAA", "WWW", "WWW"],
    "thigh": ["AAAA", "AAAAA", "sAAAA", ".sAA."],
    "balloon": combine([(oval(11, 12, "R", "r"), 0, 0), (["GG", "G."], 2, 2), (["RRR"], 4, 11), ([".R.", "RRR"], 4, 12)]),
    "balloonSmall": combine([(oval(6, 6, "R", "r"), 0, 0), (["G"], 1, 1), (["R"], 2, 6), (["R"], 3, 6)]),
    "fish": ["..FFFF...F",
             ".FFFFFF.FF",
             "FkFFFFFFFF",
             "fffffff.FF",
             ".fffff...F"],
    "fishHalf": ["FFF...F", "FFFF.FF", "FFFFFFF", "ffff.FF", "fff...F"],
    "fishTail": ["...F", "F.FF", "FFFF", "f.FF", "...F"],
}
for name, r in PARTS.items():
    p.part(name, r)


# ------------------------------------------------------------------------------------------------ 2. helpers
def spline(points, steps=12):
    """The points made into a soft bend (the same curve as petlib's line)."""
    pts = [(float(a), float(b)) for a, b in points]
    if len(pts) < 3:
        return pts
    at, out = (lambda i: pts[min(max(i, 0), len(pts) - 1)]), []
    for i in range(len(pts) - 1):
        a, b, c, d = at(i - 1), at(i), at(i + 1), at(i + 2)
        for k in range(steps + 1):
            t = k / steps
            out.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t
                                   + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return out


BRUSH = {1: [(0, 0)], 2: [(0, 0), (1, 0), (0, 1), (1, 1)], 3: [(0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)]}


def stroke(points, letter, thick=3, ring=None, every=5, edge="d", curve=True):
    """A tail, leg or string through points in FRAME places, as a ready layer. ring: the letter of the rings,
    counted from the tip (the last point), so the tip is always dark."""
    pts = spline(points) if curve else [(float(a), float(b)) for a, b in points]
    walk, far = [], 0.0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(1, int(math.ceil(max(abs(x1 - x0), abs(y1 - y0)) * 2)))
        for k in range(n + 1):
            walk.append((x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n, far + math.hypot(x1 - x0, y1 - y0) * k / n))
        far += math.hypot(x1 - x0, y1 - y0)
    on = {}
    for x, y, at in walk:
        v = ring if ring and (far - at) % every < 2 else letter
        for a, b in BRUSH[thick]:
            on[(int(math.floor(x + .5)) + a, int(math.floor(y + .5)) + b)] = v
    x0, y0 = min(x for x, _ in on), min(y for _, y in on)
    x1, y1 = max(x for x, _ in on), max(y for _, y in on)
    return (["".join(on.get((x, y), ".") for x in range(x0, x1 + 1)) for y in range(y0, y1 + 1)], x0, y0, edge)


def tail(*points, thick=3):
    return stroke(points, "a", thick, ring="b")


def shear(part, k):
    """Every column moved up by k rows per column to the right (k below 0: the left side goes up)."""
    part = rows(part)
    w, h = len(part[0]), len(part)
    off = [int(round(k * x)) for x in range(w)]
    lo, hi = min(off), max(off)
    g = [["."] * w for _ in range(h + hi - lo)]
    for y in range(h):
        for x in range(w):
            if part[y][x] != ".":
                g[y + hi - off[x]][x] = part[y][x]
    return ["".join(r) for r in g]


def head(x, y, view="side", eyes=None, ears="up", mouth=False):
    """x, y = top left corner of the 15 x 10 head."""
    side = view == "side"
    ls = [("head" if side else "front", x, y, "d")]
    if ears == "up":
        ls += [("ear", x + (1 if side else 0), y - 4), ("ear", x + (9 if side else 10), y - 4, None, True)]
    elif ears == "flat":                         # both laid back, for speed
        ls += [("earFlat", x - 2, y - 3), ("earFlat", x + 6, y - 3)]
    elif ears == "wide":                         # out to the sides
        ls += [("earOut", x - 1, y - 3), ("earOut", x + 11, y - 3, None, True)]
    if eyes:
        ls += [(eyes, x + dx, y + 3) for dx in ((4, 10) if side else (3, 9))]
    if mouth:
        ls += [(["n"], x + (8 if side else 7), y + 8)]
    return ls


def leg(hip, paw, far=False, lift=0):
    """A walking leg from the hip (x, y) down to the paw's x; lift = rows above the ground."""
    hx, hy = hip
    return [stroke([(hx, hy), (paw, -2 - lift)], "s" if far else "A", 3, curve=False), ("paw", paw - 1, -1 - lift)]


# ------------------------------------------------------------------------------------------------ 3. sitting
SWISH = {0: [(-6, -1), (-11, -1), (-13, -4), (-12, -8), (-10, -10)],
         1: [(-6, -1), (-11, -1), (-13, -4), (-13, -8), (-13, -11)],
         2: [(-6, -1), (-11, -1), (-13, -4), (-14, -8), (-16, -10)],
         3: [(-6, -1), (-10, -1), (-12, -5), (-11, -10), (-9, -13)]}


def sit(name, sw=0, at=(-7, -17), over=(), behind=(), under=(), **o):
    p.frame(name, list(behind) + [tail(*SWISH[sw]), ("sitBody", -8, -8, "d")] + head(*at, **o) + list(over), under=under)


sit("sit")
sit("blink", eyes="shut")
sit("swish1", sw=1)
sit("swish2", sw=2)
sit("glad", sw=3, eyes="glad")
sit("wash1", eyes="shut", over=[("armUp", 3, -10, "d")])
sit("wash2", sw=1, eyes="shut", at=(-7, -16), over=[("armUp", 5, -13, "d")])
p.frame("front", [tail((-4, -1), (-9, -1), (-11, -4), (-10, -8)), ("frontBody", -6, -8, "d")] + head(-7, -17, "front"))


# ------------------------------------------------------------------------------------------------ 4. on four legs
def four(name, body=("long", -11, -11), hd=(2, -16), legs=(), tl=(), dy=0, behind=(), over=(), haunch=True, **o):
    """legs: (far back, far front, near back, near front), each (hip x, paw x, lift)."""
    bname, bx, by = body
    low = by + len(p.parts[bname] if isinstance(bname, str) else bname) - 2
    ls = list(behind) + [tail(*tl)]
    for (hx, px, lift) in legs[:2]:
        ls += leg((hx, low), px, True, lift)
    ls += [(bname, bx, by, "d")]
    for (hx, px, lift) in legs[2:]:
        ls += leg((hx, low), px, False, lift)
    ls += [(bname, bx, by)]                      # the body again: the near legs join it without a line
    if haunch:
        ls += [(["ddd.", "...d", "...d"], bx + 1, by + 4)]
    p.frame(name, ls + head(*hd, **o) + list(over), dy=dy)


STEP = [(3, 0), (0, 0), (-3, 0), (0, 2)]         # a paw: ahead, under, behind, lifted on its way ahead
for i in range(4):
    nb, nf = STEP[i], STEP[(i + 2) % 4]
    fb, ff = STEP[(i + 2) % 4], STEP[i]
    bob = -1 if i % 2 else 0
    four("walk%d" % (i + 1), body=("long", -11, -11 + bob), hd=(2, -16 + bob),
         legs=((-7, -7 + fb[0], fb[1]), (4, 4 + ff[0], ff[1]), (-9, -9 + nb[0], nb[1]), (2, 2 + nf[0], nf[1])),
         tl=[(-10, -8 + bob), (-13, -9), (-15, -13), (-14 - (i % 2), -16), (-12 - (1, 2, 4, 2)[i], -19)])

four("run1", body=("long", -11, -13), hd=(2, -19), ears="flat",
     legs=((-7, -13, 3), (4, 10, 4), (-9, -15, 2), (2, 8, 3)), tl=[(-10, -10), (-14, -11), (-17, -10), (-19, -11)])
four("run2", body=("arch", -9, -13), hd=(1, -17), ears="flat",
     legs=((-5, -2, 0), (3, 0, 1), (-7, -4, 0), (1, -2, 0)), tl=[(-8, -9), (-12, -9), (-15, -12), (-16, -15)])
four("run3", body=("long", -11, -12), hd=(2, -19), ears="flat",
     legs=((-7, -10, 0), (4, 8, 4), (-9, -12, 0), (2, 6, 3)), tl=[(-10, -9), (-14, -10), (-17, -12), (-19, -12)])
four("crouch", body=(shear(PARTS["long"], -.12), -11, -9), hd=(2, -13), ears="flat",
     legs=((-7, -7, 0), (4, 5, 0), (-9, -9, 0), (2, 3, 0)), tl=[(-10, -8), (-14, -8), (-17, -6), (-19, -7)])
four("air", body=(shear(PARTS["long"], .25), -11, -18), hd=(3, -25),
     legs=((-7, -12, 3), (4, 11, 11), (-9, -14, 2), (2, 9, 10)), tl=[(-10, -11), (-14, -9), (-17, -9), (-19, -7)])
four("land", body=("long", -11, -9), hd=(2, -14),
     legs=((-7, -6, 0), (4, 6, 0), (-9, -8, 0), (2, 4, 0)), tl=[(-10, -7), (-14, -9), (-16, -12), (-15, -16)])
p.frame("fall", [tail((-3, -6), (-8, -8), (-11, -13), (-10, -18)),
                 ("armOut", -11, -10, "d", True), ("armOut", 5, -10), ("legOut", -10, -3, "d", True), ("legOut", 4, -3),
                 ("fallBody", -6, -9, "d")] + head(-7, -18, "front", eyes="wide", ears="wide"))


# ------------------------------------------------------------------------------------------------ 5. the balloon
def hangs(name, bal=(3, -36), body=0, legs=(0, 0), tl=(), eyes=None):
    """The cat holds the string with both paws over its head; body: how far it swings to the side."""
    bx, by = bal
    knot = (bx + 5, by + 14)
    hand = (6 + body, -17)
    hx, hy = -11 + body, -20
    string = stroke([knot, ((knot[0] + hand[0]) / 2.0 + 1, (knot[1] + hand[1]) / 2.0), (hand[0], hand[1] - 1)], "K", 1, edge=None)
    ls = [tail(*[(x + body, y) for x, y in tl]),
          ("legDown", -7 + body + legs[0], -3), ("legDown", -2 + body + legs[1], -3, "d"),
          ("hangSide", -8 + body, -12, "d"),
          stroke([(1 + body, -9), (6 + body, -13), hand], "A", 3, curve=False)]
    ls += head(hx, hy, eyes=eyes) + [stroke([(-1 + body, -10), (4 + body, -12), (hand[0], hand[1] + 1)], "A", 3, curve=False),
                                     ("pawRound", hand[0] - 1, hand[1] - 1, "d")]
    p.frame(name, [("balloon", bx, by)] + ls, under=[string])


hangs("fly1", bal=(3, -36), body=0, legs=(0, 0), tl=[(-6, -4), (-10, -3), (-13, -5), (-14, -8)])
hangs("fly2", bal=(4, -35), body=1, legs=(1, 2), tl=[(-6, -4), (-10, -3), (-13, -2), (-15, 0)])
hangs("fly3", bal=(2, -35), body=-1, legs=(-1, -2), tl=[(-6, -4), (-10, -4), (-12, -7), (-12, -11)])
hangs("glide", bal=(5, -36), body=0, legs=(-2, -3), tl=[(-6, -4), (-10, -5), (-13, -4), (-15, -5)])
sit("takeoff1", sw=1, behind=[("balloonSmall", 11, -24)], over=[("armUp", 5, -10, "d")],
    under=[stroke([(13, -16), (12, -13), (8, -10)], "K", 1, edge=None)])
p.frame("takeoff2", [("balloon", 4, -36), tail((-6, -1), (-11, -2), (-13, -6), (-12, -10)), ("thigh", -8, -3),
                     ("upBody", -7, -11, "d"), stroke([(1, -8), (5, -12), (6, -17)], "A", 3, curve=False)]
        + head(-9, -21) + [("pawRound", 5, -18, "d")], under=[stroke([(9, -22), (8, -20), (6, -19)], "K", 1, edge=None)])

# ------------------------------------------------------------------------------------------------ 6. held, asleep
for n, s in (("dangle1", -1), ("dangle2", 1)):
    p.frame(n, [tail((-3 * s, -6), (-8 * s, -5), (-10 * s, -2), (-9 * s, 1)), ("legDown", -5 + s, -5), ("legDown", 2 + s, -5),
                ("hang", -6 + (s > 0), -15, "d"), ("armDown", -7 + (s > 0), -13, "d"), ("armDown", 4 + (s > 0), -13, "d")]
            + head(-7, -24, "front", ears="wide"))
for n, up in (("sleep1", 0), ("sleep2", 1)):
    p.frame(n, [("curl", -12, -9 - up), ("curl", -12, -9)] + [("sleepHead", -1, -9, "d"), ("ear", -1, -13), ("ear", 7, -13, None, True),
                                                             tail((-10, -3), (-8, -1), (-3, -1), (3, -1))])

# ------------------------------------------------------------------------------------------------ 7. happy
p.frame("cheer", [tail((-6, -1), (-11, -3), (-12, -8), (-10, -13)), ("thigh", -8, -3), ("upBody", -7, -11, "d"),
                  ("armBeg", 3, -12, "d"), ("armBeg", -1, -11, "d")] + head(-8, -21, eyes="glad"), dy=-3)

# ------------------------------------------------------------------------------------------------ 8. eat, beg, food
sit("eat1", at=(-6, -16), over=[("fish", 5, -9, "d")])
sit("eat2", sw=1, at=(-6, -15), eyes="shut", over=[("fishHalf", 6, -8, "d")])
sit("eat3", at=(-6, -16), eyes="glad", over=[("fishTail", 6, -9, "d")])
for n, k in (("beg1", 0), ("beg2", 1)):
    p.frame(n, [tail(*SWISH[1 + k]), ("thigh", -8, -3), ("upBody", -7, -10, "d"), ("armBeg", 3, -11 + k, "d"), ("armBeg", -1, -10 + k, "d")]
            + head(-8, -20 + k, eyes="beg", mouth=bool(k)))
p.frame("food", [("fish", -5, -4)])

# ------------------------------------------------------------------------------------------------ 9. the moves
MOVES = {"sit": "sit", "blink": "blink", "idle2": ("swish1 swish2 swish1 sit", 240), "front": "front",
         "happy": ("glad cheer glad", 170), "wash": ("wash1 wash2", 210), "walk": ("walk1 walk2 walk3 walk4", 130),
         "run": ("run1 run2 run3", 85), "crouch": "crouch", "air": "air", "fall": "fall", "land": "land",
         "takeoff": "takeoff1 takeoff2", "fly": ("fly1 fly2 fly1 fly3", 170), "glide": "glide", "dangle": "dangle1 dangle2",
         "sleep": "sleep1 sleep2", "eat": ("eat1 eat2 eat3", 200), "beg": ("beg1 beg2", 320)}
USUAL = dict({k: v[2] for k, v in ANIMS.items()}, eat=200, beg=320)
for a, f in MOVES.items():
    f, ms = (f, USUAL[a]) if isinstance(f, str) else f
    p.anim(a, f, ms)
FOOD = "Fish"

# ------------------------------------------------------------------------------------------------ 10. the colours
ORANGE = {"K": "#7a4420", "A": "#f5a44c", "s": "#dd8636", "T": "#c96a22", "d": "#a8531a", "C": "#fff8ec", "W": "#fff8ec",
          "a": "#f5a44c", "b": "#c96a22", "E": "#5fd06a", "e": "#1f6a3c", "G": "#ffffff", "P": "#ffb3c0", "n": "#e8607c",
          "R": "#ff5468", "r": "#d93a55", "F": "#5aa9e6", "f": "#dff1ff", "k": "#1d3f63"}
p.colour("orange", "Orange tabby", ORANGE)
p.colour("black", "Black", {"K": "#8f98b3", "A": "#2b2d38", "s": "#20222b", "T": "#22232c", "d": "#555b70", "C": "#34374a", "W": "#2b2d38",
                            "a": "#2b2d38", "b": "#20222b", "E": "#ffd83a", "e": "#b07a00", "P": "#8a4a5c", "n": "#ff7d95"})
p.colour("grey", "Grey", {"K": "#3d4557", "A": "#a9b1bf", "s": "#8f98a8", "T": "#778296", "d": "#5f6a7e", "C": "#f7f9fc", "W": "#f7f9fc",
                          "a": "#a9b1bf", "b": "#778296", "E": "#f2b441", "e": "#8a5a10"})
p.colour("white", "White", {"K": "#4d5f8c", "A": "#ffffff", "s": "#dfe7f5", "T": "#eef2fa", "d": "#b7c5e0", "C": "#ffffff", "W": "#ffffff",
                            "a": "#ffffff", "b": "#e3e9f5", "E": "#5fd06a", "e": "#1f6a3c"})
p.colour("cream", "Cream, dark face", {"K": "#54392a", "A": "#f3e3c8", "s": "#dcc7a6", "T": "#e8d5b5", "d": "#b79b78", "C": "#fbf3e2",
                                       "W": "#8a6248", "a": "#8a6248", "b": "#6d4b37", "E": "#58b4ff", "e": "#1b4fa8",
                                       "P": "#c98f8f", "n": "#3a2418"})

# ------------------------------------------------------------------------------------------------ 11. save
if hasattr(p, "food"):
    p.food(FOOD, "fish")
p.save()
path = os.path.join(ANIMALS, "cat.json")
d = json.load(open(path, encoding="utf-8"))
todo = [a for a in ("eat", "beg") if a not in d["anims"]]
if todo or "food" not in d or "food" not in d["frames"]:     # petlib without eat, beg and food: put them in here
    for a in todo:
        d["anims"][a] = p.anims[a]
        for f in p.anims[a]["frames"]:
            d["frames"][f] = p.frames[f]
    d["frames"]["food"] = p.frames["food"]
    d["food"] = {"title": FOOD, "frame": "food"}
    used = sorted(set("".join("".join(r) for r in d["frames"].values())) - {"."})
    d["colours"] = [dict(c, palette={l: c["palette"][l] for l in used}) for c in p.colours]
    write("cat", d)
    print("eat, beg and food added by draw_cat itself")
