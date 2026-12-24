"""The unicorn: a small pony with a golden horn, a flowing striped mane and tail, golden hooves. Flies with small
sparkling wings, eats a cupcake. The bunny's sibling: same canvas, same outline. Head and sitting body are text
pictures; hair, long body and legs are drawn along a line by the helpers below, so they bend in every frame."""
import math
from petlib import Pet, flip

p = Pet("unicorn", "Unicorn", "Fantasy", "wings")

# ---------------------------------------------------------------- 1. helpers of this file only
def spline(pts, n=14):
    """A soft bend through the points."""
    pts = [(float(a), float(b)) for a, b in pts]
    if len(pts) < 3:
        (a, b), (c, d) = pts[0], pts[-1]
        return [(a + (c - a) * k / n, b + (d - b) * k / n) for k in range(n + 1)]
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


def fat(pts, radii, paint, edge="k", floor=0):
    """A fat soft line through pts, as thick as radii say from start to end. paint(t, side, low) gives the letter:
    t 0 to 1 along the line, side -1 to 1 across it, low = the pixel under it is empty."""
    c = spline(pts)
    m, cell = len(c) - 1, {}
    for i, (x, y) in enumerate(c):
        f = i / m * (len(radii) - 1)
        j = min(int(f), len(radii) - 2)
        r = radii[j] + (radii[j + 1] - radii[j]) * (f - j)
        x2, y2 = c[min(i + 1, m)]
        x1, y1 = c[max(i - 1, 0)]
        n = math.hypot(x2 - x1, y2 - y1) or 1
        for py in range(int(math.floor(y - r - 1)), int(math.ceil(y + r + 2))):
            for px in range(int(math.floor(x - r - 1)), int(math.ceil(x + r + 2))):
                d = ((px - x) ** 2 + (py - y) ** 2) / (r * r + .25)
                if d <= 1 and (floor is None or py <= floor) and ((px, py) not in cell or d < cell[(px, py)][0]):
                    side = ((x2 - x1) * (py - y) - (y2 - y1) * (px - x)) / n / max(r, .8)
                    cell[(px, py)] = (d, i / m, side)
    return grid({q: paint(t, s, (q[0], q[1] + 1) not in cell) for q, (d, t, s) in cell.items()}, edge)


def hair(pts, radii, edge="5", floor=0, turn=False):
    """Mane or tail: four coloured strands (letters 1 to 4) that run along the line."""
    def paint(t, s, low):
        s = -s if turn else s
        return "1234"[min(3, max(0, int((s + 1) * 2)))]
    return fat(pts, radii, paint, edge, floor)


def flesh(pts, radii, edge="k"):
    return fat(pts, radii, lambda t, s, low: "s" if low else "W", edge, None)


def leg(pts, far=False, thick=3, edge="k"):
    """A leg through hip, (knee,) hoof; the last two rows are the golden hoof. far=True: the other side, darker."""
    cells = {}
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(1, int(max(abs(x1 - x0), abs(y1 - y0))))
        for k in range(n + 1):
            cx, cy = (int(math.floor(a + (b - a) * k / n + .5)) for a, b in ((x0, x1), (y0, y1)))
            for a in range(thick):
                cells[(cx + a, cy)] = "s" if far or a == 0 else "W"
    x, y = pts[-1]
    for a in range(thick):
        for b in (0, 1):
            cells[(x + a, y - b)] = "D" if far else "S"
    return grid(cells, None if far else edge)


# ---------------------------------------------------------------- 2. the parts, as text
PARTS = {
    # side head, looking right: the soft muzzle with the nostril sticks out at the lower right
    "head": ["...WWWWWWWW.....",
             ".WWWWWWWWWWWW...",
             "WWWWWWWWWWWWWW..",
             "WWWWbbbWWWbbbW..",
             "WWWWbGBWWWbGBW..",
             "WWWWbBBWWWbBBW..",
             "WWWWBBBWWWBBBWW.",
             "WWccWWWWWWWMMMMM",
             ".WWccWWWWWMMMMnM",
             "..sWWWWWWWmMMMMM",
             "...ssWWWWWMmmMMM",
             "......ssssMMMMM."],
    "front": ["...WWWWWWWW...",
              ".WWWWWWWWWWWW.",
              "WWWWWWWWWWWWWW",
              "WWbbbWWWWbbbWW",
              "WWbGBWWWWbGBWW",
              "WWbBBWWWWbBBWW",
              "WWBBBWWWWBBBWW",
              "WccWMMMMMMWccW",
              ".WWMMMMMMMMWW.",
              "..WMMnMMnMMW..",
              "...MMMmmMMM...",
              "....MMMMMM...."],
    "shut": ["WWW", "WWW", "eWe", "WeW"],
    "glad": ["WWW", "WeW", "eWe", "WWW"],
    "eyeUp": ["bbbb", "bGGb", "bbBB", "BBGB", "BBBB"],
    "open": ["bbb", "bGB", "bBB", "BBB"],
    "horn": ["....H", "...HH", "...hH", "..HHh", "..HhH", ".HhHH", ".hHHh"],
    "hornFront": ["..H..", "..H..", ".HHh.", ".HhH.", ".hHH.", "HHHhH"],
    "ear": [".W...", ".WW..", "WPWW.", "WPPWW", "WPPPW", ".WPPW"],
    "earBent": [".....", ".....", "WWW..", "WPPWW", ".WPPW", "..WWW"],
    "earFar": ["..W", ".Ws", "WWs", "WWs", "WWs"],
    "sitBody": [".......WWWWWW.",
                "....WWWWWWWWWW",
                "..WWWWWWWWWWWW",
                ".WWWWWWWWWWWWW",
                "WWWWWWWWWWWWWs",
                "WWWWkkkWWWWkWs",
                "WWWWWWWkWWWkWs",
                "sWWWWWWkWWWkWs",
                "sWWWWSSSkSSkSS",
                ".ssWWSSSkSSkSS"],
    "begBody": ["...WWWWWWWW.",
                "..WWWWWWWWWW",
                ".WWWWWWWWWWW",
                "WWWWWWWWWWWW",
                "WWWWWWWWWWWW",
                "WWWWkkkkWWWs",
                "WWWWWWWWkWWs",
                "sWWWWWWWWkWs",
                "ssWWWWWWWSSSS",
                ".sssWWWWWSSSS"],
    "frontBody": ["..WWWWWWWWWW..",
                  ".WWWWWWWWWWWW.",
                  "WWWWWWWWWWWWWW",
                  "WWWWWWWWWWWWWW",
                  "WWWWWWkWWWWWWW",
                  "sWWWWWkWWWWWWs",
                  "sWkWWWkWWWkWWs",
                  "SSkSSSkSSSkSSS",
                  "SSkSSSkSSSkSSS"],
    "hang": ["..WWWWWWWW..",
             ".WWWWWWWWWW.",
             ".WWWWWWWWWW.",
             ".WWWWWWWWWW.",
             "WWWWWWWWWWWW",
             "WWWWWWWWWWWW",
             "WWWWWWWWWWWW",
             "sWWWWWWWWWWs",
             ".sWWWWWWWWs."],
    "legDown": ["WWW", "WWW", "sWW", "SSS", "SSS"],
    "armDown": ["WWW", "WWW", "sWW", "SSS", "SSS"],
    # lying down: the round rump with its thigh, a hind hoof peeps out
    "mound": ["......WWWWWWW.......",
              "...WWWWWWWWWWWWW....",
              "..WWWWWWWWWWWWWWWW..",
              ".WWWWWWWWWWWWWWWWWWW",
              "WWWWWWWWWWWWWWWWWWWW",
              "WWWWkkkWWWWWWWWWWWWW",
              "WWWWWWWkWWWWWWWWWWWW",
              "sWWWWWWWkWWWWWWWWWWW",
              "ssWWWSSSkWWWWWWWWWWW",
              ".ssssSSSkWWWWWWWWWWW"],
    # small feathered wings, the root at the lower right
    "wingUp": ["..VV........", ".VVVV.......", ".VGVVV......", "VVVvVVV.....", "vVVVvVGV....", ".vVVVvVVV...", "..VVVVvVVV..",
               "..vvVVVvVVV.", "....vVVVvVVV", ".....vvVVVVV", ".......vvVVV"],
    "wingMid": ["..VVVVV......", "VVGVVVVVVV...", "vVVvvvVVVGVV.", ".vVVVVvvVVVVV", "...vVVVVvVVVV", ".....vvVVVVV.", ".......vvv..."],
    "wingDown": ["....VVVVV", "..VVVVVVV", ".VVVVGVVV", ".VVVvVVVV", "VVVvVVVV.", "VVvVVVv..", "VvVVVv...", "vVVv.....", ".vv......"],
    "wingBud": ["VVV......", "VGVVV....", "vVVvVVV..", ".vVVvVVV.", ".vvVVvVVV", "...vvVVVV", ".....vvVV"],
    # sparkles, put on without an outline
    "star": ["..h..", "..H..", "hHYHh", "..H..", "..h.."],
    "spark": [".h.", "hYh", ".h."],
    "dot": ["h"],
    # the food: a cupcake. R r the cherry, F f the cream, U u the paper cup.
    "cupcake": ["....RR....", "....Rr....", "...FFFF...", "..FFGFFf..", ".FFFFFFff.", ".ffFFFfFF.", "FFFFffFFFf", "uUuUuUuUuU", ".UuUuUuUu.", ".UuUuUuUu."],
    "cake": ["...R..", ".FFFF.", "FGFFFf", "FFffFF", "UuUuUu", ".uUuU."],
    "cakeBit": ["...R..", "..FFF.", ".FFFFf", "..ffFF", ".uUuUu", ".uUuU."],
    "cakeLess": ["......", "......", "...FF.", "..fFFf", ".uUuUu", ".uUuU."],
}
for name, r in PARTS.items():
    p.part(name, r)


# ---------------------------------------------------------------- 3. one function puts horn, ears, mane and head together
def head(x, y, h="head", ear="ear", eyes=None, sway=0, wind=0, long=14):
    """x, y = top left corner of the head. sway moves the end of the mane, wind blows it back (running, flying)."""
    if h == "front":
        ls = [("ear", x - 1, y - 6, "k"), ("ear", x + 9, y - 6, "k", True)]
        ls += [hair([(x + 11, y), (x + 14, y + 4), (x + 14, y + 9), (x + 14 + sway, y + 13)], (1.2, 2, 2, .8), floor=None),
               (h, x, y, "k"),
               hair([(x + 7, y - 1), (x + 2, y - 1), (x - 2.2, y + 4), (x - 2.2, y + 9), (x - 2 + sway, y + 14)], (1.3, 1.9, 2.2, 2.4, .8), floor=None, turn=True),
               ("hornFront", x + 5, y - 6, "k")]
        at = (2, 9)
    else:
        mane = [(x + 7, y - 1), (x + 2, y - 1), (x - 1.6 - wind * .5, y + 4 - wind * .3), (x - 2.6 - wind * 1.1, y + 9 - wind),
                (x - 4 + sway - wind * 1.7, y + long - wind * 1.4)]
        ls = [("earFar", x + 11, y - 4), (h, x, y, "k"), hair(mane, (1.3, 2.3, 2.8, 2.7, .8), turn=True),
              hair([(x + 5, y), (x + 7.3, y + 1.2), (x + 8, y + 3)], (1.3, 1.4, .5), None, turn=True),
              (ear, x, y - 6, "5"), ("horn", x + 6, y - 7, "k")]
        at = (4, 10)
    if h != "front" or eyes:
        eyes = eyes or "open"                   # always on top, so no hair falls into the eyes
        ls += [(eyes, x + dx, y + (2 if eyes == "eyeUp" else 3)) for dx in at]
    return ls


T_R = (1.4, 2.6, 3.0, 2.6, .8)
def tail(*pts, floor=0):
    return hair(pts, T_R, "5", floor, turn=True)


TAIL = [(-5, -3), (-10, -2.5), (-14, -4), (-15.5, -7), (-18, -10)]
TAIL_L = [(-5, -3), (-10, -2.5), (-14, -4.5), (-15.5, -8.5), (-17.5, -12)]
TAIL_R = [(-5, -3), (-10, -2.5), (-14, -3), (-16.5, -5), (-19, -7)]


def sit(name, hy=-21, hx=-7, t=TAIL, extra=(), behind=(), dy=0, over=(), **o):
    o.setdefault("long", 12)
    p.frame(name, [tail(*t)] + list(behind) + [flesh([(-2, -7), (hx + 4, hy + 9)], (4, 3.8), None), ("sitBody", -7, -9, "k")] + head(hx, hy, **o) + list(extra), dy=dy, over=over)


def go(name, spine, hind, fore, hind2, fore2, t, hd, hip=(-9, -6), sho=(2, -6), dy=0, over=(), far=(), near=(), radii=(3.4, 3.5, 3.4), **o):
    """A pony on all fours. hind, fore: the near legs (knees and hoof), hind2, fore2 the far ones; hd: the head's corner."""
    a = lambda h: [h] if isinstance(h[0], (int, float)) else list(h)
    fs = [leg([(hip[0] + 2, hip[1])] + a(hind2), far=True), leg([(sho[0] + 2, sho[1])] + a(fore2), far=True)]
    ns = [leg([hip] + a(hind)), leg([sho] + a(fore))]
    neck = flesh([(spine[-1][0] - 1.5, spine[-1][1]), (hd[0] + 4, hd[1] + 9)], (3.8, 3.9), None)
    p.frame(name, list(far) + fs + [tail(*t, floor=None), flesh(spine, radii)] + ns + [neck] + head(*hd, **o) + list(near), dy=dy, over=over)


# ---------------------------------------------------------------- 4. the frames
sit("sit")
sit("blink", eyes="shut")
sit("glint1", t=TAIL_L, over=[("spark", 2, -29)])
sit("glint2", t=TAIL_R, ear="earBent", sway=1, over=[("star", 1, -30), ("dot", 8, -24)])
p.frame("front", [tail((-4, -4), (-9, -8), (-13, -7), (-14, -3), (-16, 0)), ("frontBody", -7, -8)] + head(-7, -20, h="front"))
sit("glad1", eyes="glad", t=TAIL_L)
sit("wash1", eyes="shut", hy=-20, extra=[leg([(4, -5), (7, -6), (7, -10)])])
sit("wash2", eyes="shut", hy=-19, sway=-2, t=TAIL_L, extra=[leg([(4, -5), (8, -6), (9, -11)])])

SP, WT = [(-7, -9), (-2, -9), (3, -9)], [(-9, -11), (-13, -12), (-16, -9), (-16, -5), (-18, -2)]
WT2 = [(-9, -11), (-13, -11), (-15, -8), (-15, -4), (-15, -1)]
go("walk1", SP, (-12, 0), (6, 0), (-5, 0), (1, 0), WT, (0, -23))
go("walk2", SP, [(-8, -4), (-10, -3)], (3, 0), (-6, 0), [(6, -5), (6, -2)], [(-9, -11), (-13, -12), (-17, -9), (-17, -6), (-19, -4)], (0, -24), sway=1)
go("walk3", SP, (-6, 0), (0, 0), (-10, 0), (7, 0), WT, (0, -23))
go("walk4", SP, (-9, 0), [(6, -6), (7, -3)], [(-6, -4), (-6, -2)], (2, 0), WT2, (0, -24), sway=-1)

BT = [(-10, -11), (-13, -13), (-16, -12), (-18, -10), (-19, -9)]
go("run1", [(-7, -9), (-1, -9.5), (4, -9)], (-15, -3), (10, -4), (-12, -1), (8, -2), BT, (3, -23), dy=-2, sho=(3, -6), wind=3,
   far=[flesh([(1, -10), (2.5, -14)], (3, 2.6), None)])
go("run2", [(-6, -9), (-1, -10), (3, -9)], (-3, 0), (-1, 0), (-7, -1), (4, -2), [(-9, -11), (-12, -14), (-15, -14), (-17, -11), (-18, -8)], (1, -22),
   hip=(-8, -6), sho=(1, -6), wind=2)
go("run3", [(-7, -8), (-2, -9.5), (3, -11)], (-13, 0), [(6, -7), (8, -5)], (-10, 0), [(6, -7), (6, -4)], [(-9, -10), (-13, -11), (-16, -9), (-18, -7), (-19, -6)], (2, -25),
   sho=(3, -8), wind=2.4)
go("crouch", [(-7, -8), (-2, -7), (3, -6)], [(-10, -3), (-8, 0)], (6, 0), (-5, 0), (3, 0), [(-9, -10), (-13, -12), (-16, -10), (-16, -6), (-18, -3)], (1, -18),
   sho=(3, -3))
go("air", [(-7, -9), (-3, -12), (1, -15)], (-11, 0), [(6, -13), (8, -10)], (-7, -1), [(5, -12), (6, -8)], [(-9, -10), (-13, -9), (-16, -6), (-17, -3), (-18, -1)], (0, -28),
   sho=(1, -12), wind=1)
go("land", [(-6, -9), (-1, -8), (3, -7)], [(-10, -3), (-9, 0)], (7, 0), (-6, 0), (4, 0), [(-8, -11), (-12, -15), (-16, -14), (-17, -10), (-18, -8)], (1, -20),
   sho=(3, -4), sway=-1)
# rearing up for joy
def rear(name, a, b, t, over, dy=0, **o):
    go(name, [(-6, -7), (-4, -10), (-1, -14)], (-8, 0), a, (-3, 0), b, t, (-3, -27), hip=(-8, -5), sho=(1, -12), eyes="glad", over=over, dy=dy, **o)
rear("glad2", [(5, -11), (8, -12)], [(5, -9), (8, -7)], [(-8, -7), (-12, -9), (-15, -6), (-15, -3), (-17, -2)], [("spark", 13, -20), ("star", -16, -25)])
rear("glad3", [(5, -10), (8, -8)], [(5, -12), (9, -13)], [(-8, -7), (-12, -10), (-16, -9), (-17, -5), (-19, -3)], [("star", 14, -26), ("spark", -15, -20)], dy=-2, sway=-1)

p.frame("fall", [tail((-3, -6), (-10, -9), (-13, -14), (-14, -19), (-16, -23), floor=None), leg([(-5, -3), (-7, 0)]), leg([(3, -3), (5, 0)]),
                 ("hang", -6, -10, "k"),]
        + head(-7, -22, h="front") + [leg([(-6, -7), (-11, -11)]), leg([(4, -7), (10, -11)])])


def fly(name, near, far, legs, t, hy=-23, eyes=None, wind=2, over=(), dy=0, long=14):
    go(name, [(-7, -9), (-1, -9.5), (4, -9)], *legs, t, (3, hy), sho=(3, -6), eyes=eyes, wind=wind, long=long, over=over, dy=dy, far=[far], near=[near + ("k",)])


L1 = ((-13, -3), [(6, -6), (8, -4)], (-10, -2), [(6, -5), (6, -2)])
L2 = ((-12, -2), [(6, -5), (7, -3)], (-9, -1), [(5, -4), (4, -1)])
L3 = ((-11, -1), [(5, -5), (6, -2)], (-7, -1), [(5, -4), (3, -1)])
FT = lambda k: [(-9, -11), (-13, -12 - k), (-16, -10 - k), (-18, -7 + k), (-19, -5 + k)]
fly("fly1", ("wingUp", -11, -22), ("wingUp", -8, -26), L1, FT(1), long=11, over=[("spark", -15, -26), ("dot", -18, -19), ("dot", -2, -29)])
fly("fly2", ("wingMid", -12, -16), ("wingMid", -12, -20), L2, FT(0), hy=-24, over=[("star", -16, -25), ("dot", -7, -27)])
fly("fly3", ("wingDown", -9, -11), ("wingDown", -5, -13), L3, FT(-1), hy=-25, over=[("spark", -13, -22), ("dot", -8, -19), ("dot", -17, -26)])
fly("glide", ("wingMid", -12, -17), ("wingMid", -12, -21), L1, FT(0), eyes="glad", over=[("spark", -16, -24), ("dot", -9, -26)])
sit("wings1", extra=[("wingBud", -16, -14, "5")], over=[("spark", -17, -20)])
sit("wings2", behind=[("wingUp", -13, -23)], extra=[("wingUp", -17, -18, "k")], hy=-22, over=[("star", -18, -27), ("dot", -12, -28), ("spark", 9, -27)])

for n, s in (("dangle1", -1), ("dangle2", 1)):
    p.frame(n, [tail((0, -6), (-6 * s, -6), (-10 * s, -5), (-12 * s, -2), (-14 * s, -1), floor=None),
                ("legDown", -5 + 2 * s, -4), ("legDown", 2 + 2 * s, -4), ("hang", -6 + s, -11, "k"),
                ("armDown", -7 + s, -10, "k"), ("armDown", 4 + s, -10, "k", True)] + head(-7, -22, h="front", sway=s))

M = p.parts["mound"]
for n, up in (("sleep1", 0), ("sleep2", 2)):    # breathing in: the back goes up two rows, the thigh stays
    p.frame(n, [tail((-11, -4), (-14, -4.5 - up / 2), (-16, -3), (-17, -1), (-19, 0)), (M[:4] + [M[3]] * up + M[4:], -13, -9 - up),
                (["W" * 8], 1, 0)] + head(2, -11, eyes="shut", long=10))


def eat(name, bite, cx, cy, hoof, **o):
    sit(name, extra=[leg([(4, -5), hoof]), (bite, cx, cy, "k")], **o)
eat("eat1", "cake", 7, -13, (9, -5))
eat("eat2", "cakeBit", 6, -12, (9, -4), hy=-20, eyes="shut")
eat("eat3", "cakeLess", 6, -13, (9, -5), eyes="glad", t=TAIL_R)


def beg(name, hy, knee, hoof, t, **o):
    """Sitting up straight, both front hooves held out, looking up."""
    a, b = hoof
    p.frame(name, [tail(*t), leg([(4, -8), (knee[0] + 2, knee[1] - 2), (a + 3, b - 2)], far=True), flesh([(-1, -6), (-2, hy + 9)], (4.4, 3.8), None), ("begBody", -7, -9)]
            + head(-7, hy, eyes="eyeUp", long=12, **o) + [leg([(2, -6), knee, hoof])])
beg("beg1", -22, (5, -5), (6, -5), TAIL)
beg("beg2", -23, (6, -6), (7, -8), TAIL_L, ear="earBent", sway=1)
p.food("Cupcake", "cupcake")

p.anim("sit", "sit")
p.anim("blink", "blink")
p.anim("idle2", "glint1 glint2 glint1 sit", 240)
p.anim("front", "front")
p.anim("happy", "glad1 glad2 glad3 glad2", 150)
p.anim("wash", "wash1 wash2", 240)
p.anim("walk", "walk1 walk2 walk3 walk4", 120)
p.anim("run", "run1 run2 run3")
p.anim("crouch", "crouch")
p.anim("air", "air")
p.anim("fall", "fall")
p.anim("land", "land")
p.anim("takeoff", "wings1 wings2")
p.anim("fly", "fly1 fly2 fly3 fly2", 90)
p.anim("glide", "glide")
p.anim("dangle", "dangle1 dangle2")
p.anim("sleep", "sleep1 sleep2")
p.anim("eat", "eat1 eat2 eat3")
p.anim("beg", "beg1 beg2")

# ---------------------------------------------------------------- 5. the colours: 1 to 4 the hair, H h the horn, S D the hooves
p.colour("white", "White, pink mane", {
    "K": "#6a4f86", "W": "#ffffff", "s": "#e4dcf3", "k": "#b9a5d6", "M": "#ffe3ea", "m": "#d98aa6", "n": "#b0647f", "c": "#ffc4d6", "P": "#ffb3c7",
    "1": "#ffc2e2", "2": "#ff8fc8", "3": "#f268b0", "4": "#c94f9f", "5": "#a03c8c", "b": "#4a2a8c", "B": "#8a55e0", "G": "#ffffff", "e": "#5a3c80",
    "H": "#ffd24a", "h": "#e09a2a", "Y": "#fff6cf", "S": "#e9b04a", "D": "#b98535", "V": "#cfeaff", "v": "#8cc0f5",
    "R": "#ff4d5e", "r": "#c92840", "F": "#ff9fca", "f": "#ea6fa8", "U": "#4cc7bd", "u": "#2a948f"})
p.colour("lilac", "Lilac", {
    "K": "#4f3a82", "W": "#cdb4f5", "s": "#b397e3", "k": "#8f72c6", "M": "#ead9ff", "m": "#8f5fb5", "n": "#6d4596", "c": "#f3a6d8", "P": "#f7b6dc",
    "1": "#c9f3ff", "2": "#86dcf5", "3": "#5aa9ee", "4": "#4a76d6", "5": "#3450ad", "b": "#2b1c66", "B": "#5a3cc0", "e": "#3c2670", "V": "#fff0fa", "v": "#f0a8d6"})
p.colour("mint", "Mint", {
    "K": "#2b6b66", "W": "#bdf2dc", "s": "#94dcc2", "k": "#62b59c", "M": "#e6fff3", "m": "#4f9d88", "n": "#357a6a", "c": "#ffc0c4", "P": "#ffc4cf",
    "1": "#fff2b0", "2": "#ffc98a", "3": "#ff9a8a", "4": "#ee6f8e", "5": "#c04a78", "b": "#0f4a52", "B": "#1f9aa0", "e": "#1f5a58", "V": "#ffffff", "v": "#a9c9f5"})
p.colour("rainbow", "Black, rainbow mane", {
    "K": "#8d8fb8", "W": "#33344a", "s": "#272838", "k": "#5b5d7e", "M": "#4a4b68", "m": "#a3a5cc", "n": "#c9cbe8", "c": "#7a4668", "P": "#b56a92",
    "1": "#ff5a6e", "2": "#ffc63d", "3": "#4fd07a", "4": "#4a9dff", "5": "#8a5cf0", "b": "#6a3ad0", "B": "#b98aff", "e": "#d9c8ff", "V": "#e9dcff", "v": "#a98af0"})
p.save()
