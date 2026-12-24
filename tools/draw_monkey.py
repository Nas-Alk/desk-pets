"""The monkey: a light heart-shaped face, round ears, long arms and a long tail with a curl. It scratches its head,
picks over its tail, flies hanging under a big leaf and eats a banana. The bunny's sibling: same canvas, same outline.
Heads and the sitting body are text pictures; tail, arms, legs and the long body bend along a line."""
import math
from petlib import Pet, combine, flip, line, oval, rows

p = Pet("monkey", "Monkey", "Forest", "leaf glider")


# ---------------------------------------------------------------- 1. helpers of this file only
def spline(pts, n=16):
    """A soft bend through the points."""
    pts = [(float(a), float(b)) for a, b in pts]
    if len(pts) == 2:
        (a, b), (c, d) = pts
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


def tube(pts, radii, fur="A", low="s", belly=False, edge="k", floor=0):
    """A soft fat line through pts, as thick as radii say from start to end; belly=True: light under side."""
    c = spline(pts)
    m, cell = len(c) - 1, {}
    for i, (x, y) in enumerate(c):
        f = i / m * (len(radii) - 1)
        j = min(int(f), len(radii) - 2)
        r = radii[j] + (radii[j + 1] - radii[j]) * (f - j)
        for py in range(int(y - r - 2), int(y + r + 3)):
            for px in range(int(x - r - 2), int(x + r + 3)):
                d = ((px - x) ** 2 + (py - y) ** 2) / (r * r + .25)
                if d <= 1 and (floor is None or py <= floor) and ((px, py) not in cell or d < cell[(px, py)][0]):
                    cell[(px, py)] = (d, i / m, (py - y) / r)
    out = {}
    for (px, py), (d, t, v) in cell.items():
        out[(px, py)] = "l" if belly and .15 < t < .9 and v > .45 else low if (px, py + 1) not in cell else fur
    return grid(out, edge)


def tail(pts):
    """The long thin tail, two pixels thick, a little darker below."""
    r, x, y, e = line(pts, "A", 2, curve=True)
    on = lambda a, b: 0 <= b < len(r) and 0 <= a < len(r[0]) and r[b][a] != "."
    return (["".join("." if not on(a, b) else "A" if on(a, b + 1) else "s" for a in range(len(r[0]))) for b in range(len(r))], x, y, None)


def limb(pts, far=False, hand=1, edge="k", thick=3):
    """An arm or leg, three pixels thick, ending in a light hand. hand 1: a round fist, 2: a flat foot to the right,
    3: a flat foot to the left, 0: no hand (hidden)."""
    r, x, y, e = line(pts, "s" if far else "A", thick, curve=len(pts) > 2)
    cells = {(x + a, y + b): v for b, q in enumerate(r) for a, v in enumerate(q) if v != "."}
    hx, hy = int(math.floor(pts[-1][0] + .5)), int(math.floor(pts[-1][1] + .5))
    light = "l" if far else "L"
    if hand == 1:
        for a, b in ((0, -1), (-1, 0), (0, 0), (1, 0), (0, 1), (1, 1), (-1, 1), (1, -1)):
            cells[(hx + a, hy + b)] = light
        cells[(hx - 1, hy + 1)] = "l"
        cells[(hx, hy + 1)] = "l"
    elif hand:
        s = 1 if hand == 2 else -1
        for a in range(-1, 3):
            cells[(hx + a * s, hy + 1)] = "l"
        for a in range(0, 2):
            cells[(hx + a * s, hy)] = light
    if far:
        return grid(cells)
    return grid(cells, edge)


# ---------------------------------------------------------------- 2. the parts, as text
# A fur, H its light top, s shadow, k inner line, L light skin, l its shadow, P inner ear, c cheek, e and E eye,
# G the light in the eye, n nostril, m mouth. F f v leaf, t stalk. Y y banana, W its flesh.
PARTS = {
    "head": ["....HHHHHHH.....",
             "..AHHHHHHHAAAA..",
             ".AAAAAAAAAAAAAA.",
             "AAAAALLLAAALLLA.",
             "AAAALLLLLALLLLLA",
             "AAAALeeeLLLeeeLA",
             "AAAALeGeLLLeGeLA",
             "AAAALeEeLLLeEeLA",
             "sAALLEEELLLEEELL",
             ".sALccLLLnLLLccL",
             "..sLLLLmLLLmLLL.",
             "...lLLLLmmmLLL..",
             ".....llllllll..."],
    "front": ["....HHHHHHHH....",
              "..AHHHHHHHHHHA..",
              ".AAAAAAAAAAAAAA.",
              ".AALLLLAALLLLAA.",
              "AALLLLLLLLLLLLAA",
              "AALeeeLLLLeeeLAA",
              "AALeGeLLLLeGeLAA",
              "AALeEeLLLLeEeLAA",
              "sALEEELnnLEEELAs",
              ".ALccLLLLLLccLA.",
              "..LLLLmLLmLLLL..",
              "...LLLLmmLLLL...",
              ".....llllll....."],
    "shut": ["LLL", "LLL", "eLe", "LeL"],
    "glad": ["LLL", "LeL", "eLe", "LLL"],
    "up": ["eGe", "eee", "EeE", "EEE"],
    "tight": ["LLL", "eeL", "LLe", "eeL"],
    "open": ["LmmmL", "LmTmL", "LLmLL"],          # an open happy mouth, put over the smile
    "chew": ["LLLLL", "LmmmL", "LLLLL"],
    "ear": [".AAA..", "AAAAA.", "APPAAA", "APPPAA", "APPPAA", "sAPAA.", ".sAA.."],
    "tuft": [".H.H.", "HH.H.", ".HHHH"],
    "sitBody": ["....AAAAAA....",
                "...AAAAALLLA..",
                "..AAAAALLLLLA.",
                ".AAAAAALLLLLA.",
                ".AAAAAALLLLLLA",
                "AAAkkkkALLLLLA",
                "AAAAAAAkLLLLLA",
                "AAAAAAAAkLLLAA",
                "sAAAAAAAkAAAAs",
                ".ssAAAAAkAAss."],
    "frontBody": ["...AAAAAA...",
                  "..AALLLLAA..",
                  ".AALLLLLLAA.",
                  ".AALLLLLLAA.",
                  "AAALLLLLLAAA",
                  "AAALLLLLLAAA",
                  "AAAALLLLAAAA",
                  "sAAAAAAAAAAs",
                  ".ssAAAAAAss."],
    "foot": [".LLL.", "lLLLL"],
    # the food: a banana, and the same half peeled for eating
    "banana": ["........m.", ".......mm.", ".......YY.", "Y......YYy", "YY....YYYy", "YWYYYYYYYy", ".YWWYYYYy.", "..yYYYyy..", "....yyy..."],
    "peeled": ["..........m", "WWW....YYm.", "WWWWWYYYYY.", ".WWWWYYYYy.", "...YYYyyy..", "...Yy......"],
    "bitten": ["........m", ".....YYm.", "WWWYYYYY.", "WWWYYYYy.", ".YYYyyy..", ".Yy......"],
}
for name, r in PARTS.items():
    p.part(name, r)


# ---------------------------------------------------------------- 3. the head, always the same way
def head(x, y, h="head", eyes=None, ears=0, mouth=None):
    """Layers of ears, tuft and head; x, y = top left corner of the head. ears: how far they go up."""
    side = h == "head"
    ls = [("ear", x - 4, y + 3 - ears, "k"), ("ear", x + (13 if side else 14), y + 3 - ears, "k", True),
          ("tuft", x + (5 if side else 6), y - 2), (h, x, y, "k")]
    if eyes:
        ls += [(eyes, x + dx, y + 5) for dx in ((5, 11) if side else (3, 10))]
    if mouth:
        ls += [(mouth, x + (7 if side else 5), y + 10)]
    return ls


def curl(dx=0, dy=0):
    """The tail of the sitting monkey: along the ground, up, and a curl; dx, dy move the curl."""
    return [(-5, -1), (-10, -1), (-13 + dx / 2, -3 + dy / 2)] + [(x + dx, y + dy) for x, y in ((-12, -7), (-15, -11), (-18, -8), (-16, -6))]


TAIL, TAIL_L, TAIL_R = curl(), curl(-1, 2), curl(0, -2)
REST = [(-4, -7), (-4, -4), (-1, -3)]                 # the near arm on the knee


def sit(name, at=(-7, -20), tl=TAIL, arm=REST, far=None, extra=(), back=(), dy=0, **o):
    ls = [tail(tl)] + list(back) + ([limb(far, far=True)] if far else []) + [("sitBody", -7, -9, "k"), ("foot", 1, -1, "k")]
    p.frame(name, ls + head(*at, **o) + list(extra) + ([limb(arm)] if arm else []), dy=dy)


def front(name, at=(-8, -20), arms=((-8, -4), (7, -4)), feet=((-7, -1), (2, -1)), tl=TAIL, dy=0, extra=(), by=0, **o):
    """Seen from the front; arms: where the hands are, feet: their corners."""
    (ax, ay), (bx, by2) = arms
    A = [limb([(-5, -7 + by), ((-6 + ax) / 2 - 1.5, (-7 + by + ay) / 2), (ax, ay)]),
         limb([(4, -7 + by), ((5 + bx) / 2 + 1.5, (-7 + by + by2) / 2), (bx, by2)])]
    H = head(*at, h="front", **o)
    p.frame(name, [tail(tl), ("frontBody", -6, -8 + by, "k"), ("foot", *feet[0], "k", True), ("foot", *feet[1], "k")]
            + A + H + list(extra), dy=dy)


def go(name, spine, hind, fore, hind2, fore2, tl, hd, hip=(-7, -6), sho=(3, -6), radii=(3.2, 3.9, 3.6), feet=(2, 2, 2, 2), **o):
    """On all fours: near and far legs from hip and shoulder to where their feet are."""
    L = lambda a, b, far, h: limb([a, ((a[0] + b[0]) / 2 + (1 if a[0] < 0 else -1), (a[1] + b[1]) / 2), b], far=far, hand=h)
    p.frame(name, [tail(tl), L((hip[0] + 2, hip[1]), hind2, True, feet[2]), L((sho[0] + 1, sho[1]), fore2, True, feet[3]),
                   tube(spine, radii, belly=True, floor=None), L(hip, hind, False, feet[0]), L(sho, fore, False, feet[1])]
            + head(*hd, **o))


# ---------------------------------------------------------------- 4. the frames
sit("sit")
sit("blink", eyes="shut")
for n, hand, elbow, o in (("scratch1", (6, -21), 17, dict(eyes="up", tl=TAIL_L)), ("scratch2", (3, -21), 16, dict(eyes="shut")),
                          ("scratch3", (7, -20), 18, dict(eyes="glad", tl=TAIL_R))):
    # the arm goes behind the ear, only its hand lies on the head; the elbow points out
    sit(n, back=[limb([(4, -6), (12, -7), (elbow, -10), (elbow - 2, -15), (hand[0] + 5, -20), (hand[0] + 2, hand[1])], hand=0, edge=None)],
        extra=[limb([hand, hand])], **o)
front("front")
sit("glad1", eyes="glad", tl=TAIL_R)
front("glad2", arms=((-12, -21), (11, -21)), eyes="glad", mouth="open", dy=-3, ears=1, tl=TAIL_L)
front("glad3", arms=((-13, -11), (12, -11)), eyes="glad", mouth="open", tl=TAIL_R)

# grooming: the tail comes round the front, both hands go through its fur, one up while the other goes down
for n, near, far, c in (("wash1", -3, -12, 0), ("wash2", -5, -8, 1)):
    p.frame(n, [tail([(3, -1), (9, -1), (12, -4), (12, -11), (15, -15 + c), (18, -12 + c), (16, -10 + c)]), ("sitBody", -8, -9, "k"),
                ("foot", 0, -1, "k")] + head(-9, -20 + c, eyes="shut")
            + [limb([(4, -7), (8, (far - 7) / 2), (12, far)]), limb([(-4, -7), (0, -4), (11, near)])])

W_SP = [(-7, -9), (-2, -10), (4, -10)]
W_T1 = [(-9, -10), (-14, -10), (-16, -15), (-14, -20), (-17, -23), (-19, -20), (-17, -19)]
W_T2 = [(-9, -11), (-14, -12), (-15, -17), (-12, -21), (-15, -25), (-18, -22), (-16, -20)]
go("walk1", W_SP, (-12, -1), (7, -1), (-6, -1), (1, -1), W_T1, (0, -24))
go("walk2", [(x, y - 1) for x, y in W_SP], (-8, -4), (3, -1), (-7, -1), (7, -4), W_T2, (0, -25))
go("walk3", W_SP, (-6, -1), (1, -1), (-12, -1), (7, -1), W_T1, (0, -24))
go("walk4", [(x, y - 1) for x, y in W_SP], (-9, -1), (6, -4), (-6, -4), (2, -1), W_T2, (0, -25))
R_T = [(-9, -10), (-14, -12), (-16, -16), (-19, -18), (-20, -15), (-18, -14)]
go("run1", [(-8, -9), (-2, -10), (4, -10)], (-15, -4), (10, -4), (-12, -3), (12, -6), R_T, (0, -24))
go("run2", [(-6, -8), (-2, -11), (3, -9)], (-2, -1), (1, -1), (-5, -1), (-1, -3), W_T2, (-1, -23))
go("run3", [(-7, -8), (-2, -10), (4, -12)], (-9, -1), (8, -6), (-6, -1), (11, -8), W_T1, (0, -26))

go("crouch", [(-7, -6), (-2, -6), (3, -5)], (-8, -1), (6, -1), (-4, -1), (8, -1), W_T1, (0, -17), hip=(-7, -4), sho=(3, -4))
go("air", [(-6, -8), (-3, -12), (1, -16)], (-10, -1), (12, -22), (-6, -2), (15, -18), [(-7, -8), (-13, -9), (-17, -7), (-20, -10), (-17, -13), (-15, -11)],
   (-4, -29), sho=(3, -13), feet=(3, 1, 3, 1), eyes="up")
front("fall", at=(-8, -23), by=-3, arms=((-15, -23), (14, -23)), feet=((-9, -3), (4, -3)), mouth="open", ears=1,
      tl=[(-4, -4), (-11, -4), (-14, -9), (-16, -14), (-19, -12), (-17, -10)], dy=1)
go("land", [(-7, -7), (-2, -7), (3, -6)], (-9, -1), (7, -1), (-4, -1), (4, -1), W_T2, (0, -18), hip=(-7, -4), sho=(3, -4), eyes="tight")


# the big leaf: a long glider bent over the monkey, its point in front
def leaf(w, bend, t, lean=0):
    """w wide, bent down by bend at the ends, t thick in the middle, the front end lean lower."""
    c = {}
    for x in range(w):
        u = (x + .5 - w / 2) / (w / 2)
        mid = bend * u * u + lean * u / 2
        th = max(.7, t / 2 * (1 - abs(u) ** 2.4) ** .7)
        lo, hi = int(math.floor(mid - th + .5)), int(math.floor(mid + th + .5))
        for y in range(lo, max(hi, lo + 1)):
            rib = int(math.floor(mid + .5))
            c[(x, y)] = "v" if y == rib and th > 1 else "f" if y > rib and (x + y) % 5 == 0 or y == hi - 1 and y > rib else \
                "f" if y < rib and (x - y) % 5 == 0 else "F"
        if x < 1:
            c[(-1, int(mid))] = c[(-2, int(mid))] = "t"
    y0 = min(y for _, y in c)
    return grid({(x + 2, y - y0): v for (x, y), v in c.items()})[0]


p.part("leafA", leaf(31, 4, 7))
p.part("leafB", leaf(29, 6, 7))
p.part("leafC", leaf(33, 2, 7))
p.part("leafBud", leaf(13, 2, 5))


def fly(name, part, lx, ly, spine, hind, hind2, tl, hd, eyes=None, mouth=None):
    """Both arms up at the leaf, body and legs trailing behind."""
    hx, hy = hd
    p.frame(name, [tail(tl), (part, lx, ly), limb([(hx + 15, hy + 10), (hx + 17, hy + 4), (hx + 15, hy - 3)], far=True),
                   limb([(-6, -6), hind2], far=True, hand=3), tube(spine, (3, 3.6, 3.4), belly=True, floor=None),
                   limb([(-8, -6), hind], hand=3)] + head(hx, hy, eyes=eyes, mouth=mouth)
            + [limb([(hx + 1, hy + 13), (hx - 5, hy + 8), (hx - 5, hy + 2), (hx - 2, hy - 3)])])


F_SP = [(-9, -7), (-4, -9), (1, -11)]
fly("fly1", "leafA", -14, -36, F_SP, (-15, -4), (-12, -2), [(-10, -8), (-14, -12), (-16, -17), (-19, -15), (-17, -13)], (0, -24))
fly("fly2", "leafB", -13, -36, F_SP, (-13, -2), (-15, -5), [(-10, -8), (-15, -11), (-17, -15), (-20, -13), (-18, -11)], (0, -23))
fly("fly3", "leafC", -15, -36, F_SP, (-11, -1), (-14, -3), [(-10, -8), (-13, -13), (-15, -19), (-18, -17), (-16, -15)], (0, -25))
fly("glide", "leafC", -15, -35, F_SP, (-16, -5), (-14, -3), [(-10, -8), (-15, -11), (-17, -15), (-20, -13), (-18, -11)], (0, -24), eyes="glad")
sit("leaf1", arm=[(-3, -7), (-10, -9), (-12, -16), (-9, -24)], extra=[("leafBud", -14, -29)], eyes="up")
p.frame("leaf2", [tail(TAIL), ("leafB", -16, -34), limb([(7, -8), (12, -12), (9, -24)], far=True), ("sitBody", -7, -9, "k"), ("foot", 1, -1, "k")]
        + head(-7, -20, eyes="glad", mouth="open") + [limb([(-3, -7), (-11, -9), (-12, -16), (-9, -23)])])

# held up by the mouse pointer: long arms, legs and tail hang down and swing
for n, s in (("dangle1", -1), ("dangle2", 1)):
    p.frame(n, [tail([(0, -11), (-6 * s, -10), (-10 * s, -7), (-10 * s, -2), (-13 * s, 0), (-15 * s, -3), (-13 * s, -4)]),
                limb([(-3, -9), (-3 + s, -5), (-4 + 2 * s, -1)]), limb([(2, -9), (2 + s, -5), (3 + 2 * s, -1)]), ("frontBody", -6, -16, "k"),
                limb([(-5, -15), (-8, -11), (-8 + 2 * s, -6)]), limb([(4, -15), (7, -11), (7 + 2 * s, -6)])]
            + head(-8, -28, h="front", eyes="up"))

# asleep on its arms, the tail curled up behind it
for n, up in (("sleep1", 0), ("sleep2", 2)):
    p.frame(n, [tail([(-9, -1), (-13, -1), (-14, -5), (-16, -9), (-19, -7), (-17, -5)]), (oval(17, 10 + up, "A", "s"), -11, -9 - up)]
            + head(0, -12, eyes="shut") + [limb([(3, -1), (8, -1)])])


def eat(name, part, x, y, hx, at=(-7, -20), **o):
    """The banana's tip is at the mouth, the hand holds it from below."""
    sit(name, at=at, extra=[limb([(-2, -6), (3, -4), (hx, y + 6)]), (part, x, y, "k")], arm=None, **o)


eat("eat1", "peeled", 3, -11, 10, eyes="up")
eat("eat2", "bitten", 4, -10, 9, at=(-7, -19), eyes="shut", mouth="chew")
eat("eat3", "bitten", 6, -11, 11, eyes="glad", mouth="chew", tl=TAIL_R)
# asking: one hand on its tummy, the other held out
front("beg1", eyes="up", arms=((-3, -4), (13, -8)))
front("beg2", eyes="up", arms=((-3, -5), (13, -11)), at=(-8, -21), ears=1, mouth="open", tl=TAIL_R)
p.food("Banana", "banana")

p.anim("sit", "sit")
p.anim("blink", "blink")
p.anim("idle2", "scratch1 scratch2 scratch3 scratch2", 170)
p.anim("front", "front")
p.anim("happy", "glad1 glad3 glad2 glad3", 140)
p.anim("wash", "wash1 wash2", 230)
p.anim("walk", "walk1 walk2 walk3 walk4", 120)
p.anim("run", "run1 run2 run3", 90)
p.anim("crouch", "crouch")
p.anim("air", "air")
p.anim("fall", "fall")
p.anim("land", "land")
p.anim("takeoff", "leaf1 leaf2")
p.anim("fly", "fly1 fly2 fly1 fly3", 120)
p.anim("glide", "glide")
p.anim("dangle", "dangle1 dangle2")
p.anim("sleep", "sleep1 sleep2")
p.anim("eat", "eat1 eat2 eat3", 220)
p.anim("beg", "beg1 beg2")

# ---------------------------------------------------------------- 5. the colours
p.colour("brown", "Brown", {"K": "#5a2f18", "A": "#a5673a", "H": "#bb7c49", "s": "#87502b", "k": "#6e3f22", "L": "#fbdcb2", "l": "#e6b98a",
                            "P": "#f0a98c", "c": "#ffae94", "e": "#2b1610", "E": "#7a4526", "G": "#ffffff", "n": "#8f5136", "m": "#8f4632",
                            "T": "#f2718f", "F": "#6cc04a", "f": "#3f9440", "v": "#c0ea86", "t": "#8d6e3b",
                            "Y": "#ffd93b", "y": "#e3a21c", "W": "#fff6d2"})
p.colour("golden", "Golden", {"K": "#7d4a14", "A": "#f0b03f", "H": "#fbc963", "s": "#d18f28", "k": "#ad701a", "L": "#fff0d6", "l": "#ecd0a4",
                              "P": "#f7ae94", "Y": "#fff04f", "y": "#cfb42a"})
p.colour("grey", "Grey", {"K": "#3d4557", "A": "#98a1b2", "H": "#b0b8c7", "s": "#7c8699", "k": "#636d82", "L": "#fbe3d3", "l": "#dfbfb0",
                          "P": "#eeb0ae", "E": "#4f5d7c", "e": "#1f2433"})
p.colour("black", "Black", {"K": "#8088a0", "A": "#34363f", "H": "#454853", "s": "#282a32", "k": "#5b6072", "L": "#f3d3b5", "l": "#cfa787",
                            "P": "#c98d80", "E": "#6a4028", "e": "#1d1216"})
p.save()
