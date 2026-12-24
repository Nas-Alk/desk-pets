"""The fox: pointed ears, a big brush with a white tip, dark socks, amber eyes. Flies with a kite, eats blueberries.
The bunny's sibling: same canvas, same outline. Head, ears and sitting body are text pictures; the brush, the long
body and the legs are drawn along a line by the helpers below, so they can bend in every frame."""
import math
from petlib import Pet, line, rows, flip, recolour

p = Pet("fox", "Fox", "Forest", "kite")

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


def brush(pts, radii=(1.5, 2.8, 3.4, 3.0, 1.0), tip=.36, fur="A", white="W", belly=False, edge="k", floor=0):
    """A fat soft line through pts (frame places), as thick as radii say from start to end. The last part
    (tip, 0 to 1) is white: all of it (a tail), or with belly=True only the under side (a chest).
    floor: nothing is drawn below this row, so a tail lies on the ground and not under it."""
    c = spline(pts)
    m, cell = len(c) - 1, {}
    for i, (x, y) in enumerate(c):
        t = i / m
        f = t * (len(radii) - 1)
        j = min(int(f), len(radii) - 2)
        r = radii[j] + (radii[j + 1] - radii[j]) * (f - j)
        x2, y2 = c[min(i + 1, m)]
        x1, y1 = c[max(i - 1, 0)]
        for py in range(int(math.floor(y - r - 1)), int(math.ceil(y + r + 2))):
            for px in range(int(math.floor(x - r - 1)), int(math.ceil(x + r + 2))):
                d = ((px - x) ** 2 + (py - y) ** 2) / (r * r + .25)
                if d <= 1 and (floor is None or py <= floor) and ((px, py) not in cell or d < cell[(px, py)][0]):
                    cell[(px, py)] = (d, t, (x2 - x1) * (py - y) - (y2 - y1) * (px - x))
    out = {}
    for (px, py), (d, t, side) in cell.items():
        w = t >= 1 - tip + (.03 if (px + py) % 2 else -.03) and (not belly or side > -.5)
        low = (px, py + 1) not in cell
        out[(px, py)] = (white.lower() if low else white) if w else ("s" if low and fur == "A" else fur)
    return grid(out, edge)


def grid(cells, edge=None):
    """{(dx, dy): letter} made into a layer for a frame."""
    x0, y0 = min(x for x, _ in cells), min(y for _, y in cells)
    x1, y1 = max(x for x, _ in cells), max(y for _, y in cells)
    return (["".join(cells.get((x, y), ".") for x in range(x0, x1 + 1)) for y in range(y0, y1 + 1)], x0, y0, edge)


def limb(hip, paw, far=False, sock=.55, thick=2, toe=1, edge=None):
    """A slim leg from hip to paw with a dark sock; far=True is a leg of the other side, a little darker."""
    (x0, y0), (x1, y1) = hip, paw
    n = max(1, int(max(abs(x1 - x0), abs(y1 - y0))))
    cells = {}
    for k in range(n + 1):
        f = k / n
        cx, cy = int(math.floor(x0 + (x1 - x0) * f + .5)), int(math.floor(y0 + (y1 - y0) * f + .5))
        for a in range(thick):
            cells[(cx + a, cy)] = ("D" if far else "S") if f >= 1 - sock else ("s" if far else "A")
    for a in range(toe):
        cells[(x1 + thick + a, y1)] = "D" if far else "S"
    return grid(cells, edge)


# ---------------------------------------------------------------- 2. the parts, as text
PARTS = {
    # side head, looking right: the snout with the black nose sticks out at the lower right
    "head": ["....AAAAAAAA....",
             "..AAAAAAAAAAA...",
             ".AAAeeeAAAeeeA..",
             ".AAAeGEAAAeGEA..",
             "AAAAeeEAAAeeEAA.",
             "AAAWEEEAAWEEEWWn",
             "WWWWWWAAWWWWWWWn",
             ".WWWWWWWWWWWWW..",
             "...WWWWWWWWWw...",
             ".....wwwwww....."],
    "front": ["....AAAAAAAA....",
              "..AAAAAAAAAAAA..",
              ".AAeeeAAAAeeeAA.",
              ".AAeGEAAAAeGEAA.",
              "AAAeeEAAAAeeEAAA",
              "AAWEEEWAAWEEEWAA",
              "WWWWWWWnnWWWWWWW",
              ".WWWWWWWWWWWWWW.",
              "...WWWWWWWWWW...",
              ".....wwwwww....."],
    "shut": ["AAA", "AAA", "eAe", "AeA"],
    "glad": ["AAA", "AeA", "eAe", "AAA"],
    "ear": ["S.....", "SS....", "SSA...", "APPA..", "APPPA.", "APPPAA", "AAAAAA"],
    "earBack": ["SSAA....", ".SPPAAA.", "..APPPAA", "...AAAAA"],
    "earFlick": ["......", "......", "SS....", "SSPA..", ".APPA.", ".APPAA", ".AAAAA"],
    "sitBody": ["....AAAAAWW..",
                "..AAAAAAAWWW.",
                ".AAAAAAAAWWWW",
                "AAAAAAAAAAWWW",
                "AAAAAAAAAAAWw",
                "AAAkkkAAAAAkA",
                "AAAAAAkAASSkS",
                "sAAAAAkASSSkS",
                ".sSSSSSkSSSkS"],
    "frontBody": ["..AAAWWWWAAA..",
                  ".AAAWWWWWWAAA.",
                  "AAAAWWWWWWAAAA",
                  "AAAAAWWWWAAAAA",
                  "AAAAAAWWAAAAAA",
                  "sAAAASSkSSAAAs",
                  "sAAkASSkSSAkAs",
                  ".SSSkSSkSSkSSS"],
    "hang": ["..AAWWWWAA..",
             ".AAWWWWWWAA.",
             ".AAWWWWWWAA.",
             ".AAAWWWWAAA.",
             ".AAAWWWWAAA.",
             "AAAAAWWAAAAA",
             "AAAAAAAAAAAA",
             "AAAAAAAAAAAA",
             "sAAAAAAAAAAs",
             ".sAAAAAAAAs."],
    "legDown": ["AAA", "ASS", "SSS", "SSS", ".SS"],
    "armDown": ["AAA", "ASS", "SSS", ".SS"],
    "pawUp": [".SS", "SSS", "SSA", ".AA"],
    "feet": ["SSS"],
    "mound": ["......AAAAAAAAA.....",
              "...AAAAAAAAAAAAAA...",
              "..AAAAAAAAAAAAAAAAA.",
              ".AAAAAAAAAAAAAAAAAAA",
              "AAAAAAAAAAAAAAAAAAAA",
              "AAAAAAAAAAAAAAAAAAAA",
              "AAAAAAAAAAAAAAAAAAAA",
              "sAAAAAAAAAAAAAAAAAAA",
              "sAAAAAAAAAAAAAAAAAAs",
              ".ssAAAAAAAAAAAAAAss."],
    "kite": ["....T....",
              "...TTY...",
              "..TTTYY..",
              ".TTTTYYY.",
              "TTTTTYYYY",
              ".YYYYTTT.",
              ".YYYYTTT.",
              "..YYYTT..",
              "..YYYTT..",
              "...YYT...",
              "...YYT...",
              "....T...."],
    # the food: blueberries with a leaf. U blue, u its darker side.
    "berries": ["....lLL...", "...UUUUL..", "..UGUUUu..", "..UUUUUu..", ".UUUuuUUU.", "UGUUuUGUUU", "UUUUuUUUUu", ".uuu..uuu."],
    "berry": [".lL..", ".UUU.", "UGUUu", "UUUUu", ".uuu."],
    "berryBit": [".UUU", "UGUu", "Uuu."],
    "pawHold": ["SSS", "SSS"],
    "kiteSmall": ["..T..", ".TTY.", "TTTYY", ".YYT.", ".YYT.", "..T.."],
}
for name, r in PARTS.items():
    p.part(name, r)


# ---------------------------------------------------------------- 3. one function puts ears and head together
def head(x, y, h="head", ear="up", eyes=None):
    """Layers of ears and head; x, y = top left corner of the head."""
    e = lambda part, dx, dy, m=False: (part, x + dx, y + dy, "k", m)
    side = h != "front"
    es = {"up": [e("ear", 0, -6), e("ear", 8 if side else 10, -6, True)],
          "flick": [e("earFlick", -1, -6), e("ear", 8 if side else 10, -6, True)],
          "back": [e("earBack", -4, -2), e("earBack", 1, -3)],
          "none": []}[ear]
    ls = es + [(h, x, y, "k")] if ear != "back" else [(h, x, y, "k")] + es
    if eyes:
        ls += [(eyes, x + dx, y + 2) for dx in ((4, 10) if side else (3, 10))]
    return ls


TAIL = [(-5, -2), (-10, -2), (-12, -8), (-10, -15)]      # the brush standing behind the sitting fox
TAIL_L = [(-5, -2), (-10, -2), (-13, -8), (-13, -15)]
TAIL_R = [(-5, -2), (-10, -2), (-11, -8), (-7, -14)]


def sit(name, hy=-17, tail=TAIL, extra=(), dy=0, **o):
    p.frame(name, [brush(tail), ("sitBody", -6, -8, "k")] + head(-6, hy, **o) + list(extra), dy=dy)


def body(pts, radii=(3.1, 3.5, 3.3)):
    return brush(pts, radii, tip=.34, belly=True, floor=None)


def go(name, spine, hind, fore, hind2, fore2, tail, hd, hip=(-8, -5), sho=(3, -5), dy=0, over=(), under=(), behind=(), **o):
    """A fox on all fours. spine: points of the body from rump to chest; hind, fore: where the near paws are,
    hind2, fore2 the far ones; hip, sho: where the legs start; hd: the head's corner."""
    far = [limb((hip[0] + 1, hip[1]), hind2, far=True, toe=0), limb((sho[0] + 1, sho[1]), fore2, far=True, toe=0)]
    near = [limb(hip, hind, edge="k"), limb(sho, fore, edge="k")]
    p.frame(name, list(behind) + far + [brush(tail, floor=None), body(spine)] + near + head(*hd, **o), dy=dy, over=over, under=under)


# ---------------------------------------------------------------- 4. the frames
sit("sit")
sit("blink", eyes="shut")
sit("swish1", tail=TAIL_L)
sit("swish2", tail=TAIL_R, ear="flick")
sit("glad1", tail=TAIL_L, eyes="glad")
sit("glad2", tail=TAIL_R, eyes="glad", dy=-3)
sit("glad3", tail=TAIL_R, eyes="glad")
sit("wash1", eyes="shut", extra=[("pawUp", 6, -10, "k")])
sit("wash2", hy=-16, eyes="shut", tail=TAIL_L, extra=[("pawUp", 6, -11, "k")])
p.frame("front", [brush([(-4, -2), (-9, -2), (-12, -7), (-11, -13)]), ("frontBody", -7, -7)] + head(-8, -16, h="front"))

W_SP, W_TAIL = [(-7, -9), (-2, -9.4), (3, -9)], [(-9, -10), (-13, -8), (-18, -9)]
WALK = dict(hip=(-8, -6), sho=(3, -6))
go("walk1", W_SP, (-11, 0), (6, 0), (-5, 0), (0, 0), W_TAIL, (0, -20), **WALK)
go("walk2", W_SP, (-9, 0), (3, 0), (-6, -1), (5, -2), [(-9, -10), (-13, -9), (-18, -11)], (0, -21), **WALK)
go("walk3", W_SP, (-6, 0), (0, 0), (-10, 0), (7, 0), W_TAIL, (0, -20), **WALK)
go("walk4", W_SP, (-7, -2), (4, -2), (-8, 0), (3, 0), [(-9, -10), (-13, -7), (-18, -7)], (0, -21), **WALK)

go("run1", [(-7, -8), (-1, -8.6), (5, -8)], (-14, -3), (10, -4), (-12, -2), (8, -3), [(-9, -9), (-13, -9), (-18, -8)], (2, -19),
   hip=(-9, -6), sho=(5, -6), dy=-2, ear="back")
go("run2", [(-6, -8), (-1, -9.6), (3, -8)], (-4, 0), (0, 0), (-7, -1), (3, -2), [(-8, -10), (-12, -12), (-15, -16)], (0, -19),
   hip=(-7, -5), sho=(2, -5), ear="back")
go("run3", [(-7, -7), (-2, -8.5), (3, -10)], (-12, 0), (8, -5), (-10, 0), (6, -4), [(-9, -8), (-13, -6), (-18, -6)], (1, -21),
   hip=(-8, -4), sho=(4, -7), ear="back")

go("crouch", [(-6, -8), (-1, -6.5), (3, -5)], (-7, 0), (6, 0), (-5, 0), (4, 0), [(-8, -10), (-12, -13), (-13, -19)], (1, -14),
   hip=(-8, -5), sho=(3, -2))
go("air", [(-7, -9), (-3, -12), (1, -16)], (-10, -1), (8, -15), (-6, -2), (5, -12), [(-8, -10), (-13, -10), (-18, -7)], (-1, -27),
   hip=(-8, -7), sho=(3, -14), ear="back")
p.frame("fall", [brush([(-3, -5), (-10, -7), (-13, -14), (-10, -22)], floor=None),
                 limb((-4, -4), (-7, 0), toe=0), limb((3, -4), (6, 0), toe=0), ("hang", -6, -12, "k"),
                 limb((-6, -10), (-11, -12), toe=0, edge="k"), limb((5, -10), (10, -12), toe=0, edge="k")] + head(-8, -21, h="front"))
go("land", [(-6, -7), (-1, -7), (3, -6)], (-9, 0), (7, 0), (-6, 0), (5, 0), [(-8, -9), (-13, -11), (-16, -16)], (1, -16),
   hip=(-8, -4), sho=(3, -3))

# the kite: tied round the fox's middle, it carries the fox like a small glider
def ribbon(x, y, wave):
    """The kite's tail with two bows, from the kite's lowest point."""
    pts = [(x, y), (x - 2, y + 2 + wave), (x - 5, y + 2 - wave), (x - 7, y + 4 + wave)]
    return [line(pts, "t", curve=True), (["Y"], x - 3, y + 2), (["T"], x - 6, y + 3 + wave)]


def fly(name, ky, wave, hind, fore, hind2, fore2, tail, eyes=None):
    kx = -10
    go(name, [(-7, -9), (-1, -9.4), (5, -9)], hind, fore, hind2, fore2, tail, (2, -20), hip=(-9, -7), sho=(4, -7), eyes=eyes,
       behind=[("kite", kx, -36 + ky)] + ribbon(kx + 4, -24 + ky, wave),
       over=[line([(-6, -13), (-6, -7)], "t")], under=[line([(-6, -31 + ky), (-6, -12)], "t")])


fly("fly1", 0, 0, (-13, -4), (9, -5), (-11, -2), (7, -3), [(-9, -9), (-13, -8), (-18, -6)])
fly("fly2", 1, 1, (-10, -2), (6, -2), (-13, -4), (9, -5), [(-9, -9), (-13, -9), (-18, -9)])
fly("fly3", 2, 0, (-8, -1), (4, -1), (-10, -2), (6, -2), [(-9, -9), (-13, -10), (-18, -12)])
fly("glide", 1, 0, (-14, -5), (10, -6), (-12, -4), (8, -5), [(-9, -9), (-13, -9), (-18, -10)], eyes="glad")
p.frame("kite1", [("kiteSmall", -13, -28), brush(TAIL), ("sitBody", -6, -8, "k")] + head(-6, -17),
        under=[line([(-11, -23), (-11, -10)], "t")])
p.frame("kite2", [("kite", -14, -36)] + ribbon(-10, -24, 0) + [brush(TAIL_L), ("sitBody", -6, -8, "k")] + head(-6, -18, eyes="glad"),
        under=[line([(-10, -28), (-10, -8)], "t")])

# held up by the mouse pointer: seen from the front, the legs and the brush swing
for n, s in (("dangle1", -1), ("dangle2", 1)):
    p.frame(n, [brush([(0, -7), (-6 * s, -5), (-10 * s, -2), (-13 * s, -7)], radii=(1.5, 2.4, 2.9, 2.4, .8), floor=None),
                ("legDown", -5 + 2 * s, -4), ("legDown", 2 + 2 * s, -4), ("hang", -6 + s, -13, "k"),
                ("armDown", -7 + s, -12, "k"), ("armDown", 4 + s, -12, "k", True)] + head(-8, -22, h="front"))

# asleep: curled up, the brush round the front, its white tip at the chin
for n, up in (("sleep1", 0), ("sleep2", 1)):
    p.frame(n, ([("mound", -14, -9 - up)] if up else []) + [("mound", -14, -9)] + head(-2, -9, eyes="shut")
            + [brush([(-12, -3), (-8, -2), (-2, -2), (4, -2)], radii=(1.8, 2.4, 2.6, 2.2, .8), tip=.4)])

# eating blueberries out of its paw, and asking for them
def eat(name, bite, bx, by, hy=-17, **o):
    low = by + len(p.parts[bite]) - 1
    sit(name, hy=hy, extra=[(bite, bx, by, "k"), ("pawHold", bx - 2, low, "k"), ("pawHold", bx + 3, low, "k")], **o)
eat("eat1", "berry", 3, -9)
eat("eat2", "berryBit", 3, -9, hy=-16, eyes="shut")
eat("eat3", "berryBit", 3, -10, eyes="glad", tail=TAIL_R)
def beg(name, hy, paw, tail, **o):
    """Up on its hind legs, both front paws at the chest."""
    p.frame(name, [brush(tail), ("hang", -7, -11, "k"), ("pawHold", -6, -1, "k"), ("pawHold", 1, -1, "k")] + head(-7, hy, **o)
            + [("pawUp", -4, paw, "k"), ("pawUp", 2, paw, "k")])
beg("beg1", -20, -10, TAIL)
beg("beg2", -19, -8, TAIL_L, ear="flick")
p.food("Blueberries", "berries")

p.anim("sit", "sit")
p.anim("blink", "blink")
p.anim("idle2", "swish1 sit swish2 sit", 240)
p.anim("front", "front")
p.anim("happy", "glad1 glad2 glad3 glad2", 130)
p.anim("wash", "wash1 wash2")
p.anim("walk", "walk1 walk2 walk3 walk4", 120)
p.anim("run", "run1 run2 run3")
p.anim("crouch", "crouch")
p.anim("air", "air")
p.anim("fall", "fall")
p.anim("land", "land")
p.anim("takeoff", "kite1 kite2")
p.anim("fly", "fly1 fly2 fly3 fly2", 110)
p.anim("glide", "glide")
p.anim("dangle", "dangle1 dangle2")
p.anim("sleep", "sleep1 sleep2")
p.anim("eat", "eat1 eat2 eat3")
p.anim("beg", "beg1 beg2")

# ---------------------------------------------------------------- 5. the colours
p.colour("red", "Red", {"K": "#80401f", "A": "#ee7a30", "s": "#d2601f", "k": "#b34d19", "W": "#fff8ee", "w": "#ecd9c4",
                        "S": "#532e20", "D": "#44251a", "E": "#ffc21f", "e": "#3a1d10", "G": "#ffffff", "n": "#4a2620", "P": "#ffd9b8",
                        "T": "#2fb6a8", "Y": "#ffd34d", "t": "#8a93a8",
                        "U": "#5577e6", "u": "#3450ad", "L": "#58b84a", "l": "#2f8a3a"})
p.colour("arctic", "Arctic white", {"K": "#5c6f96", "A": "#f7fafe", "s": "#d9e3f2", "k": "#aebcd6", "W": "#ffffff", "w": "#d9e3f2",
                                    "S": "#c3cfe4", "D": "#aebcd6", "E": "#ffb81f", "e": "#33405e", "n": "#46536f", "P": "#ffc9d6",
                                    "T": "#ff5c7f"})
p.colour("silver", "Silver grey", {"K": "#59647e", "A": "#8a93a6", "s": "#727b8f", "k": "#5b6478", "W": "#f4f6fa", "w": "#cfd6e2",
                                   "S": "#363c4d", "D": "#2b303e", "E": "#ffb81f", "e": "#1c202b", "n": "#3c4458", "P": "#e9c7cf",
                                   "T": "#8a63e8"})
p.save()
