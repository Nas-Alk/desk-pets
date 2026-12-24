"""The axolotl: a wide smiling head with three feathery gills on each side, stubby legs, a long tail with a soft fin.
Flies in a bubble it blows itself, eats a shrimp. The bunny's sibling: same canvas, same outline.
Head and bodies are text pictures; gills, tail, legs and bubble are drawn by the helpers, so they bend in every frame."""
import math
from petlib import Pet, flip

p = Pet("axolotl", "Axolotl", "Water", "bubble")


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


def between(radii, t):
    f = t * (len(radii) - 1)
    j = min(int(f), len(radii) - 2)
    return radii[j] + (radii[j + 1] - radii[j]) * (f - j)


def swept(pts, radii):
    """{pixel: (place along the line 0 to 1, distance / radius)} of a fat soft line."""
    c, cell = spline(pts), {}
    for i, (x, y) in enumerate(c):
        t = i / (len(c) - 1)
        r = between(radii, t)
        for py in range(int(y - r - 2), int(y + r + 3)):
            for px in range(int(math.floor(x - r - 1)), int(math.ceil(x + r + 2))):
                d = math.hypot(px - x, py - y) / (r + .15)
                if d <= 1 and ((px, py) not in cell or d < cell[(px, py)][1]):
                    cell[(px, py)] = (t, d)
    return cell


def tail(pts, core=(2.4, 2.0, 1.5, 1.0, .4), fin=(1.8, 3.0, 3.7, 3.4, 1.4), floor=0, edge=None):
    """The tail: a strong middle and a pale fin with rays around it."""
    a, b = swept(pts, core), swept(pts, fin)
    out = {}
    for q, (t, d) in b.items():
        out[q] = "f" if int(t * 13) % 4 == 3 and d > .6 else "F"
    for q in a:
        out[q] = "s" if (q[0], q[1] + 1) not in a else "A"
    return grid({q: v for q, v in out.items() if floor is None or q[1] <= floor}, edge)


def trunk(pts, radii=(2.6, 3.4, 3.2), edge=None, floor=None):
    """The long body on all fours: pale belly, soft shadow."""
    a, out = swept(pts, radii), {}
    for (x, y) in a:
        low = next(k for k in range(1, 20) if (x, y + k) not in a)
        out[(x, y)] = "w" if low == 1 else "W" if low == 2 else "A"
    return grid({q: v for q, v in out.items() if floor is None or q[1] <= floor}, edge)


def leg(hip, foot, far=False, toes=1, edge="k"):
    """A stubby leg with a little hand; far=True is a leg of the other side, a little darker."""
    (x0, y0), (x1, y1) = hip, foot
    n, v, cells = max(1, abs(x1 - x0), abs(y1 - y0)), "s" if far else "A", {}
    for k in range(n + 1):
        cx, cy = round(x0 + (x1 - x0) * k / n), round(y0 + (y1 - y0) * k / n)
        for a in range(3 if not far else 2):
            cells[(cx + a, cy)] = v
    for a in range(3 + toes):
        cells[(x1 + a, y1)] = "k" if far else "s" if a % 2 else "A"
    return grid(cells, None if far else edge)


def ring(w, h, x=0, y=0):
    """The bubble: a thin double rim, x, y = its top left corner."""
    cells = {}
    for r in range(h):
        for c in range(w):
            d = math.hypot((c + .5 - w / 2) / (w / 2), (r + .5 - h / 2) / (h / 2))
            e = 2 / min(w, h)
            if d <= 1.005:
                if d > 1 - e:
                    cells[(x + c, y + r)] = "Q"
                elif d > 1 - 2 * e and (c + r > (w + h) * .62 or c + r < (w + h) * .36):
                    cells[(x + c, y + r)] = "q"
    return grid(cells)


# ---------------------------------------------------------------- 2. the parts, as text
PARTS = {
    "head": [".....AAAAAAAAA....",
             "...AAAAAAAAAAAAA..",
             ".AAAAAAAAAAAAAAAA.",
             "AAAAbbbAAAAAbbbAAA",
             "AAAAbGBAAAAAbGBAAA",
             "AAAAbBBAAAAAbBBAAA",
             "AAAABBBAAAAABBBAAA",
             "sAccAAnAAAAAnAAccA",
             ".sAAAAAnnnnnAAAAA.",
             "..ssAAAAAAAAAAAA..",
             ".....sssssssss...."],
    "front": [".....AAAAAAAA.....",
              "...AAAAAAAAAAAA...",
              ".AAAAAAAAAAAAAAAA.",
              "AAAbbbAAAAAAbbbAAA",
              "AAAbGBAAAAAAbGBAAA",
              "AAAbBBAAAAAAbBBAAA",
              "AAABBBAAAAAABBBAAA",
              "AccAAAnAAAAnAAAccA",
              ".AAAAAAnnnnAAAAAA.",
              "..ssAAAAAAAAAAss..",
              ".....ssssssss....."],
    # the gills of the left side, root at the right: R stalk, r fluff. Each one in three places: rest, up, down
    "top0": [".rr.....", "rRr.r...", "rrRrr...", "..rRrr..", ".rrrRrr.", "...rrRrr", ".....rRR", "......rR"],
    "top1": [".rr...", "rRrr..", "rrRr..", ".rRrr.", "rrrRr.", "..rRrr", "...rRr", "...rrR"],
    "top2": ["rrr.r...", "rRRrrr..", ".rrRRrr.", "..rrrRRr", "...r.rRR", "......rr"],
    "mid0": ["..r.r...", "rrrrrrr.", "rRRRRRRR", ".rrrrrrr", "...r.r.."],
    "mid1": ["rr......", "rRrr.r..", ".rRRrrr.", "..rrRRRR", "..r.rrrr"],
    "mid2": ["...rrrr", ".rrrRRR", "rRRRrrr", ".rrr.r."],
    "low0": ["...rrrr", ".rrrRRR", "rrRRrr.", "rRrrr..", ".rr...."],
    "low1": ["..r.rrr", "rrrrRRR", "rRRRrrr", ".rrr.r."],
    "low2": ["....rrr", "..rrrRR", ".rrRRr.", "rrRrrr.", ".rrr..."],
    "shut": ["AAA", "eAe", "AeA", "AAA"],
    "glad": ["AAA", "AeA", "eAe", "AAA"],
    "up": ["bGB", "bBB", "BBB", "AAA"],
    "laugh": ["nnnnnnn", "AnTTTnA", "AAnnnAA"],
    "wide": ["AnnnnnA", "AnnnnnA", "AAnnnAA"],
    "chew": ["AAAAAAA", "AAnAnAA", "AAAnAAA"],
    "oh": ["AAAAAAA", "AAnnnAA", "AAnnnAA"],
    "sitBody": ["...AAAAAAAA.",
                "..AAAAAAWWW.",
                ".AAAAAAWWWWW",
                "AAAAAAAWWWWW",
                "AAkkkAAWWWWW",
                "AAAAAkAAWWWw",
                "sAAAAAkAwwAA",
                ".sAAAAkAsAsA"],
    "frontBody": ["..AWWWWWWA..",
                  ".AAWWWWWWAA.",
                  ".AAWWWWWWAA.",
                  "AAWWWWWWWWAA",
                  "AAWWWWWWWWAA",
                  "AAAWWWWWWAAA",
                  "AAAkwwwwkAAA",
                  "AsAsk..kAsAs"],
    "arm": ["AAA", "AAA", ".sA"],
    "armUp": [".AsA", "AAAA", "AAA.", "AA.."],
    "paw": [".WWW", "WAWA", "AAAA", "AAA.", "AAA.", "AAA."],
    "pawLong": [".WWW", "WAWA", "AAAA", ".AAA", ".AAA", "AAA.", "AAA.", "AAA."],
    "pawDown": ["AAA", "AAA", "AAA", "WWW"],
    "nook": ["kkkkk"] * 4,
    "hang": ["..AWWWWWWA..", ".AAWWWWWWAA.", ".AAWWWWWWAA.", ".AWWWWWWWWA.", ".AWWWWWWWWA.", "AAWWWWWWWWAA",
             "AAAWWWWWWAAA", "sAAAwwwwAAAs", ".sAAAAAAAAs."],
    "legDown": ["AAA", "AAA", "AAA", "AsA"],
    "armDown": ["AAA", "AAA", "AsA"],
    "mound": ["......AAAAAAAA......", "...AAAAAAAAAAAAAA...", "..AAAAAAAAAAAAAAAA..", ".AAAAAAAAAAAAAAAAAA.", "AAAAAAAAAAAAAAAAAAAA",
              "AAAAAAAAAAAAAAAAAAAA", "sAAAAAAAAAAAAAAAAAAA", ".ssWWWWWWWWWWWWWWss."],
    "drop": [".QQ.", "QG.Q", "Q..Q", ".QQ."],
    "dropBig": ["..QQQ..", ".Q...Q.", "Q.GG..Q", "Q.G...Q", "Q.....Q", ".Q..qQ.", "..QQQ.."],
    "dot": [".Q.", "Q.Q", ".Q."],
    # the food: a shrimp. O orange, o its darker side, I its pale rings, T its tail fan
    "shrimp": ["..OOOO....",
               ".OOIOOOO..",
               "OOIOOOObO.",
               "OIOOlll...",
               "OOOl......",
               "IIO.......",
               "OOOo....tt",
               "OIOOo.tttt",
               ".OOIOOOTTt",
               "..oOOO.ttt"],
    "bite1": ["OOl.....", "IIO.....", "OOOo..tt", "OIOOottt", ".OOIOOTt", "..oOO.tt"],
    "bite2": ["O....tt", "OOo.ttt", ".OIOOTt", "..oO.tt"],
}
for name, r in PARTS.items():
    p.part(name, r)


# ---------------------------------------------------------------- 3. gills, head, face
def head(x, y, h="head", eyes=None, mouth=None, gills=0, lift=0, tall=0):
    """Layers of gills and head; x, y = top left corner of the head. gills: 0 rest, 1 up, 2 down; lift: the lowest one higher."""
    side, ls = h == "head", []
    for n, (rx, ry) in (("low", (2, 6 - lift + (gills == 2))), ("top", (5, 2)), ("mid", (1, 4))):
        g = p.parts[n + str(gills)]
        wide, high = len(g[0]), len(g)
        gy = y + (ry - high + 1 if n == "top" else ry - (3, 4, 2)[gills] + 1 if n == "mid" else ry)
        ls += [(g, x + rx - wide + 1, gy, "k"), (g, x + 17 - rx - (1 if side else 0), gy, "k", True)]
    ls += [(h, x, y, "k")]
    if tall:                                    # breathing in: the head swells one row, the chin stays down
        ls += [(h, x, y + 1), (p.parts[h][0], x, y), (["A" * 16], x + 1, y + 2)]
    ex = (4, 12) if side else (3, 12)
    if eyes:
        ls += [(eyes, x + dx, y + 3 + tall) for dx in ex]
    if mouth:
        ls += [(mouth, x + (6 if side else 5), y + 7 + tall)]
    return ls


T0 = [(-4, -2), (-8, -2), (-11, -4), (-12, -9)]
TL = [(-4, -2), (-9, -2), (-14, -3), (-16, -7)]
TR = [(-4, -2), (-8, -2), (-11, -5), (-11, -10)]


def sit(name, hx=-7, hy=-18, t=T0, extra=(), dy=0, over=(), under=(), **o):
    p.frame(name, ([] if t is TL else [("nook", -8, -9)]) + [tail(t), ("sitBody", -6, -7, "k")] + head(hx, hy, **o) + list(extra),
            dy=dy, over=over, under=under)


def go(name, spine, hind, fore, hind2, fore2, t, hd, hip=(-8, -3), sho=(2, -3), dy=0, over=(), under=(), **o):
    p.frame(name, [leg((hip[0] + 2, hip[1]), hind2, far=True), leg((sho[0] + 2, sho[1]), fore2, far=True), tail(t, floor=None), trunk(spine)]
            + [leg(hip, hind), leg(sho, fore)] + head(*hd, **o), dy=dy, over=over, under=under)


# ---------------------------------------------------------------- 4. the frames
sit("sit")
sit("blink", eyes="shut")
sit("idle1", gills=1, t=TL, mouth="oh", under=[("dot", 17, -9)])
sit("idle3", gills=2, t=TR, under=[("drop", 14, -25)])
sit("glad1", eyes="glad", mouth="laugh", gills=1, t=TL)
p.frame("glad2", [tail([(-3, -3), (-8, -3), (-12, -5), (-13, -10)], floor=None), ("frontBody", -6, -7)]
        + head(-9, -18, h="front", eyes="glad", mouth="laugh", gills=1) + [("armUp", -10, -8, "k", True), ("armUp", 6, -8, "k")], dy=-4)
sit("wash1", eyes="shut", extra=[("paw", 4, -10, "K")], gills=2)
sit("wash2", eyes="shut", extra=[("pawLong", 5, -14, "K")], gills=1, t=TL)
p.frame("front", [("nook", -8, -9), tail([(-3, -2), (-8, -2), (-12, -4), (-13, -9)]), ("frontBody", -6, -7)] + head(-9, -18, h="front"))

SP = [(-8, -6), (-3, -6.6), (3, -7)]
def wt(a, b, c): return [(-8, -6), (-12, -6 + a), (-15, -5 + b), (-17, -5 + c)]
WK = dict(hip=(-8, -4), sho=(2, -4))
go("walk1", SP, (-11, 0), (6, 0), (-3, 0), (-1, 0), wt(0, -2, -5), (-3, -19), **WK)
go("walk2", SP, (-8, 0), (2, 0), (-6, -2), (5, -2), wt(-1, -1, -2), (-3, -20), gills=1, **WK)
go("walk3", SP, (-5, 0), (-2, 0), (-11, 0), (7, 0), wt(0, 1, 1), (-3, -19), **WK)
go("walk4", SP, (-7, -2), (4, -2), (-9, 0), (3, 0), wt(1, -1, -2), (-3, -20), gills=2, **WK)

go("run1", [(-8, -7), (-2, -7.4), (4, -7)], (-13, -1), (9, -2), (-10, 0), (6, 0), wt(0, 0, 1), (-1, -19), dy=-2, gills=2, hip=(-9, -5), sho=(3, -5))
go("run2", [(-7, -5), (-2, -6.6), (3, -6)], (-4, 0), (-1, 0), (-6, 0), (1, 0), wt(-2, -4, -7), (-3, -18), gills=1)
go("run3", [(-8, -4), (-2, -5.6), (3, -7)], (-12, 0), (6, -3), (-9, 0), (4, -2), wt(1, 1, 0), (-2, -20), gills=2)

go("crouch", [(-8, -5), (-3, -4), (3, -3)], (-9, 0), (5, 0), (-6, 0), (3, 0), wt(-2, -6, -10), (-3, -13), sho=(2, -1), gills=2)
go("air", [(-8, -6), (-4, -9), (0, -13)], (-11, -1), (6, -12), (-7, -1), (4, -10), wt(1, 2, 2), (-5, -26), hip=(-9, -5), sho=(1, -11), gills=2)
p.frame("fall", [tail([(-2, -4), (-8, -5), (-12, -10), (-12, -17)], floor=None), ("legDown", -7, -3), ("legDown", 4, -3), ("hang", -6, -10, "k"),
                 ("armUp", -10, -10, "k", True), ("armUp", 6, -10, "k")] + head(-9, -21, h="front", mouth="oh", gills=1))
go("land", [(-8, -4), (-3, -4), (3, -4)], (-10, 0), (6, 0), (-6, 0), (4, 0), wt(-1, -4, -8), (-3, -14), sho=(2, -2), gills=1)


# the bubble: it blows one, then rides in it, paddling
def ride(name, w, h, t, hind, fore, hx=-6, hy=-25, shine=0, **o):
    """hind, fore: how far the two feet and the two hands are up while it paddles."""
    x, y = -(w // 2) + 2, -36 + (40 - h) // 2
    p.frame(name, [tail(t, floor=None), ("legDown", -3, hy + 18 - hind[0], "k"), ("legDown", 4, hy + 18 - hind[1]), ("hang", -4, hy + 10, "k"),
                   ("armDown", -6, hy + 12 - fore[0], "k"), ("armDown", 7, hy + 12 - fore[1], "k")] + head(hx, hy, **o),
            under=[(["...GGG", ".GGG..", ".GG...", "GG....", "G....."], x + 5 + shine, y + 5 - shine), (["G", "G"], x + 3, y + 13),
                   (["..G", ".GG", "GG."], x + w - 9, y + h - 9), ring(w, h, x, y)])


def rt(k): return [(-1, -9), (-6, -7), (-9, -7 - k), (-10, -11 - k)]
ride("fly1", 40, 38, [(-1, -9), (-5, -8), (-8, -9), (-9, -12)], (0, 2), (2, 0), gills=0)
ride("fly2", 39, 39, [(-1, -10), (-6, -10), (-8, -10), (-10, -9)], (1, 1), (1, 1), hy=-26, gills=1)
ride("fly3", 38, 40, rt(2), (2, 0), (0, 2), hy=-26, gills=2)
ride("glide", 40, 38, [(-1, -10), (-5, -9), (-8, -10), (-10, -13)], (1, 1), (2, 2), eyes="glad", mouth="laugh")
sit("bubble1", mouth="oh", gills=2, over=[("dropBig", 14, -12)])
ride("bubble2", 40, 38, rt(1), (2, 2), (3, 3), hy=-23, eyes="glad", gills=2)

for n, s in (("dangle1", -1), ("dangle2", 1)):
    p.frame(n, [tail([(0, -6), (-5 * s, -4), (-10 * s, -3), (-13 * s, -7)], floor=None), ("legDown", -5 + 2 * s, -3), ("legDown", 2 + 2 * s, -3),
                ("hang", -6 + s, -11, "k"), ("armDown", -7 + s, -10, "k"), ("armDown", 4 + s, -10, "k")]
            + head(-9, -22, h="front", mouth="oh", gills=1 if s < 0 else 2))

for n, up in (("sleep1", 0), ("sleep2", 1)):
    p.frame(n, [tail([(-10, -3), (-14, -2), (-17, -4), (-17, -9)]), trunk([(-9, -3.6 - up), (-5, -4.2 - 1.5 * up), (0, -3.6 - up)], (3.4, 4.1 + 1.5 * up, 3.4 + up), floor=0),
                (["AAAA", "sAsA"], -11, -1, "k")] + head(-2, -10 - up, eyes="shut", gills=up, lift=2, tall=up)
            + [(["AAAA", "AsAs"], -5, -1, "k")],
            under=[("drop", 17, -20)] if up else [("dot", 18, -17)])


def eat(name, bite, bx, by, ax=(0, 7), hy=-18, **o):
    sit(name, hy=hy, extra=[(bite, bx, by, "k")] + [("arm", a, -5, "k") for a in ax], **o)
eat("eat1", "shrimp", -1, -9, ax=(-4, 8), mouth="wide", gills=1)
eat("eat2", "bite1", 0, -8, ax=(-3, 7), hy=-18, eyes="shut", mouth="wide", gills=2)
eat("eat3", "bite2", 0, -6, ax=(-3, 7), eyes="glad", mouth="chew", gills=1, t=TR)


def beg(name, hy, paw, t, **o):
    p.frame(name, [("nook", -9, -9)] * (t is T0) + [tail(t), ("hang", -7, -9, "k"), (["AAAA", "AsAs"], -7, -1, "k"), (["AAAA", "AsAs"], 1, -1, "k")] + head(-9, hy, **o)
            + [("pawDown", -6, paw, "K"), ("pawDown", 0, paw, "K")])
beg("beg1", -20, -8, T0, eyes="up", mouth="oh")
beg("beg2", -21, -10, TL, eyes="up", mouth="laugh", gills=1)
p.food("Shrimp", [("shrimp", -5, -9)], over=[([".o", "o."], 3, -9)])

p.anim("sit", "sit")
p.anim("blink", "blink")
p.anim("idle2", "idle1 sit idle3 sit", 280)
p.anim("front", "front")
p.anim("happy", "glad1 glad2", 170)
p.anim("wash", "wash1 wash2")
p.anim("walk", "walk1 walk2 walk3 walk4", 130)
p.anim("run", "run1 run2 run3")
p.anim("crouch", "crouch")
p.anim("air", "air")
p.anim("fall", "fall")
p.anim("land", "land")
p.anim("takeoff", "bubble1 bubble2", 190)
p.anim("fly", "fly1 fly2 fly3 fly2", 150)
p.anim("glide", "glide")
p.anim("dangle", "dangle1 dangle2")
p.anim("sleep", "sleep1 sleep2")
p.anim("eat", "eat1 eat2 eat3", 190)
p.anim("beg", "beg1 beg2")

# ---------------------------------------------------------------- 5. the colours
p.colour("pink", "Pink", {"K": "#94406b", "A": "#ffb9d0", "s": "#f596b8", "k": "#dd6f9b", "W": "#fff0f3", "w": "#ffd9e3",
                          "R": "#d92f6e", "r": "#ff6d9d", "F": "#ffe0ea", "f": "#ffa9c6", "b": "#3a1a3e", "B": "#6b3a7a", "G": "#ffffff",
                          "e": "#6e2a55", "c": "#ff8db0", "n": "#b03a68", "T": "#ff8f9f", "l": "#ffb27a", "t": "#e8473c",
                          "O": "#ff8a3d", "o": "#dd5a1f", "I": "#fff0d8", "Q": "#62b4ee", "q": "#bfe6ff"})
p.colour("gold", "Gold", {"K": "#8a5418", "A": "#ffd45e", "s": "#f2b53a", "k": "#cf8c22", "W": "#fff8dc", "w": "#ffe9a6",
                          "R": "#dd5a22", "r": "#ff9350", "F": "#fff0b8", "f": "#ffcf6b", "b": "#3a2210", "B": "#7a4a20",
                          "e": "#6e3f12", "c": "#ffab6b", "n": "#a8501c", "O": "#ff7452", "o": "#d8432c", "I": "#fff0e0"})
p.colour("dark", "Dark", {"K": "#8f87b8", "A": "#4c4868", "s": "#3d3a56", "k": "#7a739e", "W": "#77719a", "w": "#655f86",
                          "R": "#a83aa0", "r": "#e070c8", "F": "#6d6792", "f": "#8b84b3", "b": "#16141f", "B": "#49d6c8",
                          "e": "#d9d2f5", "c": "#9a5a8c", "n": "#e8b8e0", "T": "#ff8fb8"})
p.colour("blue", "Blue", {"K": "#2f5590", "A": "#93cbf8", "s": "#6fb0ea", "k": "#4a8bd0", "W": "#eef9ff", "w": "#cbe8fc",
                          "R": "#3457c8", "r": "#6f8dfa", "F": "#d6efff", "f": "#9ccaf5", "b": "#14264e", "B": "#2f56a0",
                          "e": "#264a86", "c": "#ffb0c8", "n": "#2f5ca0", "Q": "#5fc4d8", "q": "#c4f2f4"})
p.save()
