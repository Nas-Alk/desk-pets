"""The dinosaur: a small two-legged one with a big head, tiny arms, a thick tail, stripes and round plates on its back.
Flies hanging from a propeller hat, brushes its teeth, eats a big leaf. The bunny's sibling: same canvas, same outline.
Heads, hats and small things are text pictures; the tail, body and legs are drawn from points by the helpers below,
so they can bend in every frame. Places are frame places (dx from column 21, dy from row 37)."""
import math
from petlib import Pet, recolour, rows

p = Pet("dinosaur", "Dinosaur", "Fantasy", "propeller hat")
near = lambda v: int(math.floor(v + .5))


# ---------------------------------------------------------------- 1. helpers of this file only
def spline(pts, n=14):
    """A soft bend through the points; every point may carry more numbers (its thickness)."""
    at, out, m = (lambda i: pts[min(max(i, 0), len(pts) - 1)]), [], len(pts[0])
    for i in range(len(pts) - 1):
        a, b, c, d = at(i - 1), at(i), at(i + 1), at(i + 2)
        for k in range(n):
            t = k / n
            out.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t
                                   + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in range(m)))
    return out + [pts[-1]]


def grid(cells, edge=None):
    """{(dx, dy): letter} made into a layer for a frame."""
    x0, y0 = min(x for x, _ in cells), min(y for _, y in cells)
    x1, y1 = max(x for x, _ in cells), max(y for _, y in cells)
    return (["".join(cells.get((x, y), ".") for x in range(x0, x1 + 1)) for y in range(y0, y1 + 1)], x0, y0, edge)


def trunk(pts, belly=.6, bands=(), plates=(), floor=0, under=.35, edge=None):
    """Tail and body in one: pts = (dx, dy, thickness) from the tip of the tail to the neck. belly: from this part on
    (0 to 1) the under side is cream. bands: places of the dark stripes on the back; plates: (place, size) of the plates."""
    c = spline(pts)
    m, cell, out = len(c) - 1, {}, {}
    way = []
    for i in range(m + 1):
        a, b = c[max(i - 2, 0)], c[min(i + 2, m)]
        n = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        way.append(((b[0] - a[0]) / n, (b[1] - a[1]) / n))
    for i, (x, y, r) in enumerate(c):
        ux, uy = way[i]
        for py in range(near(y - r - 2), near(y + r + 3)):
            for px in range(near(x - r - 2), near(x + r + 3)):
                d = ((px - x) ** 2 + (py - y) ** 2) / (r * r + .25)
                if d <= 1 and (floor is None or py <= floor) and ((px, py) not in cell or d < cell[(px, py)][0]):
                    cell[(px, py)] = (d, i / m, (ux * (py - y) - uy * (px - x)) / r)
    for t, size in plates:
        i = near(t * m)
        (x, y, r), (ux, uy) = c[i], way[i]
        nx, ny = uy, -ux
        bx, by = near(x + nx * r), near(y + ny * r)
        for px in range(bx - 5, bx + 6):
            for py in range(by - 5, by + 6):
                up, s = (px - x) * nx + (py - y) * ny - r, abs((px - x) * ux + (py - y) * uy)
                if -1.5 <= up <= size and s <= (size - up) * .5 + .45 and (floor is None or py <= floor):
                    out[(px, py)] = "y" if up < .6 else "Y"
    for (px, py), (d, t, side) in cell.items():
        v = "s" if (px, py + 1) not in cell else "A"
        if t >= belly and side > under:
            v = "w" if (px, py + 1) not in cell else "W"
        elif side < -.3 and any(abs(t - b) < .022 * (1.1 - side) - .012 for b in bands):
            v = "D"
        out[(px, py)] = v
    return grid(out, edge)


def leg(hip, foot, lift=0, far=False, thigh=(3.3, 3.6), toes=True):
    """A strong hind leg: a round thigh, a short shin and a broad foot. foot: the heel's place; lift 1 = toes hang down."""
    (hx, hy), (fx, fy) = hip, foot
    cells = {}
    for y in range(near(hy - 5), near(hy + 6)):
        for x in range(near(hx - 5), near(hx + 6)):
            if ((x - hx) / thigh[0]) ** 2 + ((y - hy) / thigh[1]) ** 2 <= 1.05:
                cells[(x, y)] = "A"
    n = max(1, near(max(abs(fx + 1 - hx), abs(fy - 1 - hy))))
    for k in range(n + 1):
        cx, cy = hx + (fx + 1 - hx) * k / n, hy + 1 + (fy - 2 - hy) * k / n
        for a in (-1, 0, 1):
            cells[(near(cx) + a, near(cy))] = "A"
    if lift:                                    # the heel is up, the toes point down
        shape = ["AAA.", "AAAA", ".AAG"]
        oy = fy - 1
    else:
        shape = ["AAAAA.", "AAAGAG"]
        oy = fy - 1
    for r, s in enumerate(shape):
        for q, v in enumerate(s):
            if v != ".":
                cells[(fx + q, oy + r)] = v
    if not toes:
        cells = {k: ("A" if v == "G" else v) for k, v in cells.items()}
    for (x, y), v in list(cells.items()):
        if v == "A" and ((x, y + 1) not in cells or far):
            cells[(x, y)] = "s"
    return grid(cells, "k")


# ---------------------------------------------------------------- 2. the parts, as text
PARTS = {
    # side head, looking right: a round skull, a long square snout with a nostril, a smile with a tooth
    "head": ["...AAADAADA.......",
             "..AAAADAADAAA.....",
             ".AAAAAAAAAAAAA....",
             ".AAAeeeAAAeeeAA...",
             "AAAAeGEAAAeGEAAAA.",
             "AAAAeeEAAAeeEAAnAA",
             "AAAAEEEAAAEEEAAAAA",
             "AAccAAAAAAAAAAAAAA",
             "AAccAkAAAAAAAAAAAk",
             "sAAAAAkkkkkkGkkGk.",
             ".sAAWWWWWWWWWWWW..",
             "...swwwwwwwwww...."],
    "roar": ["...AAADAADA.......",
             "..AAAADAADAAA.....",
             ".AAAAAAAAAAAAA....",
             ".AAAeeeAAAeeeAA...",
             "AAAAeGEAAAeGEAAAA.",
             "AAAAeeEAAAeeEAAnAA",
             "AAAAEEEAAAEEEAAAAA",
             "AAccAAAAAAAAAAAAAA",
             "AAccAkGkkGkkkGkkG.",
             "AAAAAkMMMMMMMMM...",
             "sAAAAWMMtttttM....",
             ".sAAWWWMttttW.....",
             "...swWWWWWWW......"],
    "front": ["....ADAAAADA....",
              "..AAADAAAADAAA..",
              ".AAAAAAAAAAAAAA.",
              ".AAeeeAAAAeeeAA.",
              "AAAeGEAAAAeGEAAA",
              "AAAeeEAAAAeeEAAA",
              "AAAEEEAAAAEEEAAA",
              "AccAAnAAAAnAAccA",
              "AccAAAAAAAAAAccA",
              "AAkAAAAAAAAAAkAA",
              ".AAkkGkkkkGkkAA.",
              "..sWWWWWWWWWWs..",
              "....wwwwwwww...."],
    "shut": ["AAA", "AAA", "eAe", "AeA"],
    "glad": ["AAA", "AeA", "eAe", "AAA"],
    "up": ["eGG", "eGG", "eee", "EEE"],
    "crest": [".YY.", "YYYY", "yyyy"],
    "crestBack": [".Yy", "YYy", "YYy", ".Yy"],
    "finBig": ["YYYY", "YYYy", "YYy.", "Yy.."],
    "finMid": ["YYY", "YYy", "Yy."],
    "arm": ["AAA.", "AAAG", ".sG."],
    "armUp": ["..G.", ".AAG", "AAA.", "AA.."],
    "armLong": ["...AAG", ".AAAA.", "AAA..."],
    "armFwd": ["AAAAG", "AAAG."],
    "footSit": ["AAAAA.", "AAAGAG"],
    "frontBody": ["...AAWWWWAA...",
                  "..AAWWWWWWAA..",
                  ".AAAWWWWWWAAA.",
                  "AAAWWWWWWWWAAA",
                  "AAAWWWWWWWWAAA",
                  "AAAWWWWWWWWAAA",
                  "sAAAWWWWWWAAAs",
                  ".sAAwwwwwwAAs."],
    "frontFoot": ["AAAAA", "AGAGA"],
    "hang": ["...AAWWWWAA...",
             "..AAWWWWWWAA..",
             "..AAWWWWWWAA..",
             ".AAWWWWWWWWAA.",
             ".AAWWWWWWWWAA.",
             "AAAWWWWWWWWAAA",
             "AAAWWWWWWWWAAA",
             "AAAAWWWWWWAAAA",
             ".sAAAwwwwAAAs."],
    "legHang": ["AAAA", "AAAA", "AAAA", "sAAA", "GAGA"],
    "hat": ["...UURR...", ".RRUURRBB.", "RRRUURRBBB", "HHHHHHHHHH"],
    # the propeller in half a turn: wide, the blue blade comes to the front (low), narrow, it goes on to the right
    "blade1": ["...............", "PPPPP.....UUUUU", "PPPPPPPQUUUUUUU", ".......Q......."],
    "blade2": [".......UUUU....", "...PPPPUUUU....", "...PPPPQ.......", ".......Q......."],
    "blade3": ["......UUU......", "......PPP......", "......PPP......", ".......Q......."],
    "blade4": ["....UUUU.......", "....UUUUPPPP...", ".......QPPPP...", ".......Q......."],
    "brush": ["GGG......", "BBBBBBBBB"],
    "foam": [".GG.", "GGGG", ".GG."],
    # the food: a big leaf, its stem at the lower left. L leaf, l its light vein.
    "leaf": ["......LLLL", "...LLLLLlL", "..LLLLLlLL", ".LLLLLlLLL", ".LLLLlLLL.", ".LLLlLLLL.", ".LLlLLLL..", "..lLLLL...", ".l........", "l........."],
    "leafBit": ["....L.", ".LLLlL", "LLLlLL", "LLlLL.", ".lLL..", "l....."],
    "leafEnd": [".LLL", "LLlL", "LlL.", "l..."],
}
for name, r in PARTS.items():
    p.part(name, r)


# ---------------------------------------------------------------- 3. the head, with its plates or its hat
def head(x, y, h="head", eyes=None, hat=None, crest=True, hy=0):
    """x, y = top left corner of the head. hat: the name of the blades, "" = the hat with no blades."""
    f = h == "front"
    ls = []
    if hat is None and crest:
        ls += [("crest", x + 6, y - 3)] if f else [("crestBack", x - 2, y + 4), ("crest", x, y - 1), ("crest", x + 6, y - 3)]
    ls += [(h, x, y, "k")]
    if eyes:
        ls += [(eyes, x + dx, y + 3) for dx in ((3, 10) if f else (4, 10))]
    if hat is not None:
        hx = x + (3 if f else 2)
        ls += ([(hat, hx - 3, y - 7 + hy)] if hat else []) + [("hat", hx, y - 3 + hy, "k")]
    return ls


BANDS, PLATES = (.09, .27, .475, .68), ((.15, 1.8), (.36, 2.5), (.58, 3), (.8, 2.8))
TAIL = [(-16, -9, .6), (-14.5, -4, 1.7), (-9, -2.6, 3)]
TAIL_L = [(-18, -6, .6), (-15, -2.6, 1.7), (-9, -2.6, 3)]
TAIL_R = [(-13, -11, .6), (-14, -5, 1.7), (-9, -2.6, 3)]


LOW = 3


def sit(name, hd=(-5, -25), tail=TAIL, arm=("arm", 5, -12), extra=(), dy=0, **o):
    """Sitting, a hind foot forward. LOW: how much everything above the hip sits lower than its numbers say."""
    down = lambda l: (l[0], l[1], l[2] + LOW, *l[3:])
    hd, arm, extra = (hd[0], hd[1] + LOW), arm and down(arm), [down(l) for l in extra]
    body = trunk(tail + [(-2, -5, 5.2), (0, -8.4, 4.8), (1, -12, 4)], bands=(.1, .3, .57, .77), under=.1)
    p.frame(name, [("footSit", 3, -1), ("finBig", -7, -11), ("finMid", -11, -7), body, leg((-2, -3.6), (0, 0), thigh=(4, 3.6))] + head(*hd, **o)
            + ([(*arm, "k")] if arm else []) + list(extra), dy=dy)


def go(name, spine, nl, fl, hd, arm=("arm", 5, -14), dy=0, floor=0, extra=(), **o):
    """The dinosaur on its two legs. nl, fl: the near and the far leg, each (hip, heel[, lift])."""
    p.frame(name, [leg(*fl, far=True), trunk(spine, bands=BANDS, plates=PLATES, floor=floor), leg(*nl)]
            + head(*hd, **o) + ([(*arm, "k")] if arm else []) + list(extra), dy=dy)


# ---------------------------------------------------------------- 4. the frames
sit("sit")
sit("blink", eyes="shut")
sit("roar1", hd=(-5, -26), h="roar", tail=TAIL_R, arm=("armUp", 6, -13))
sit("roar2", hd=(-5, -25), h="roar", eyes="glad", tail=TAIL_L, arm=("armUp", 6, -12))
FT = trunk([(-14, -8, .7), (-14, -3, 1.6), (-8, -2.2, 2.6), (-3, -3, 3)], belly=2, bands=(.1, .4, .7), plates=((.25, 1.6), (.55, 2.4)))
p.frame("front", [FT, ("frontBody", -7, -8), ("frontFoot", -7, -1, "k"), ("frontFoot", 2, -1, "k")] + head(-8, -22, h="front")
        + [("arm", -8, -9, "k", True), ("arm", 4, -9, "k")])


def stand(tail, lean=0):
    return tail + [(-6, -8, 4.2), (-1 + lean, -9.8, 4.6), (2 + lean, -14, 3.8)]


# the tail swings down and up once in every four steps, so the two opposite steps differ in more than their legs
W1, W2 = [(-19, -10, .6), (-15.5, -8.6, 1.7), (-11, -7.8, 3)], [(-20, -6, .6), (-16, -6, 1.6), (-11, -7, 3)]
W3 = [(-18, -15, .6), (-15.8, -10, 1.7), (-11, -8, 3)]
go("walk1", stand(W3), ((-4, -6), (3, 0)), ((-2, -6), (-9, -1), 1), (-3, -25), arm=("arm", 5, -12))
go("walk2", stand(W1), ((-4, -6), (-4, 0)), ((-1, -6), (2, -3), 1), (-3, -26), arm=("armFwd", 5, -12))
go("walk3", stand(W2), ((-4, -6), (-12, -1), 1), ((0, -6), (4, 0)), (-3, -25), arm=("armFwd", 5, -11))
go("walk4", stand(W1), ((-3, -6), (1, -3), 1), ((-3, -6), (-5, 0)), (-3, -26), arm=("arm", 5, -12))

go("glad1", stand(W1), ((-4, -6), (-4, 0)), ((-1, -6), (3, -3), 1), (-3, -25), arm=("armUp", 6, -13), eyes="glad", h="roar")
go("glad2", stand(W3), ((-4, -6), (-7, -1), 1), ((-2, -6), (1, -1), 1), (-3, -26), arm=("armUp", 6, -14), eyes="glad", h="roar", dy=-4)
go("glad3", stand(W2), ((-3, -6), (1, -3), 1), ((-3, -6), (-5, 0)), (-3, -25), arm=("arm", 6, -12), eyes="glad", h="roar")

R = lambda ty: [(-19, ty, .7), (-15, ty + 1 if ty < -9 else ty, 1.6), (-10, -9, 2.8), (-5, -9, 4), (0, -10, 4.2), (4, -13, 3.6)]
go("run1", R(-15), ((-4, -7), (4, -2)), ((-4, -7), (-13, -3), 1), (1, -23), arm=("armFwd", 7, -10), dy=-2)
go("run2", R(-11), ((-4, -6), (-3, 0)), ((-3, -6), (-2, -3), 1), (0, -23), arm=("arm", 6, -10))
go("run3", R(-8), ((-4, -7), (-12, -3), 1), ((-4, -7), (5, -2)), (1, -23), arm=("armUp", 7, -11), dy=-2)
go("run4", R(-11), ((-4, -6), (-2, -3), 1), ((-3, -6), (-3, 0)), (0, -23), arm=("arm", 6, -10))

go("crouch", [(-16, -13, .7), (-14, -9, 1.6), (-10, -6, 2.8), (-5, -5.4, 4), (0, -6, 4.4), (3, -9, 3.6)],
   ((-4, -4), (-3, 0)), ((0, -4), (1, 0)), (0, -18), arm=("arm", 6, -6))
go("air", [(-16, -1, .7), (-14, -4, 1.6), (-10, -7, 2.8), (-5, -11, 4.2), (-1, -15, 4.4), (2, -19, 3.6)],
   ((-4, -9), (-7, -1), 1), ((-2, -9), (-1, -3), 1), (-3, -31), arm=("armUp", 6, -19), floor=None)
p.frame("fall", [trunk([(-14, -20, .7), (-14, -15, 1.6), (-10, -10, 2.6), (-4, -8, 3)], belly=2, bands=(.1, .4, .7), plates=((.25, 1.6), (.55, 2.4))),
                 ("frontBody", -7, -11), ("frontFoot", -9, -4, "k"), ("frontFoot", 4, -4, "k")] + head(-8, -25, h="front")
        + [("armUp", -11, -13, "k", True), ("armUp", 7, -13, "k")], dy=1)
go("land", [(-16, -15, .7), (-15, -10, 1.6), (-11, -7, 2.8), (-6, -6.4, 4.2), (-1, -7.6, 4.6), (2, -11, 3.8)],
   ((-4, -4.4), (-4, 0)), ((1, -4), (2, 0)), (-2, -21), arm=("armFwd", 5, -8))

# teeth: the brush goes from left to right, with foam
sit("wash1", hd=(-5, -26), extra=[("brush", 8, -18, "k"), ("foam", 6, -17), ("armLong", 8, -15, "k"), (["G"], 13, -23)], arm=None)
sit("wash2", hd=(-5, -26), eyes="glad", tail=TAIL_R, arm=None,
    extra=[("brush", 4, -18, "k"), ("foam", 2, -17), ("foam", 8, -17), ("armLong", 5, -15, "k"), (["GG", "GG"], 15, -25), (["G"], 12, -28)])

# the propeller hat
sit("hat1", hat="blade3")
sit("hat2", hd=(-5, -26), hat="blade1", eyes="glad", h="roar", arm=("armUp", 6, -13), tail=TAIL_R)


def fly(name, blade, tail, nl, fl, arm, y=-28, **o):
    """It hangs from its hat: the body slants down behind the head, legs and tail trail and kick."""
    go(name, tail + [(-6, -10, 4), (-2, -13, 4.6), (1, -16, 3.8)], nl, fl, (-4, y), arm=arm, hat=blade, floor=None, **o)
F1, F2, F3 = ([(-18, -9, .6), (-15.5, -6.6, 1.6), (-11, -7.6, 2.8)], [(-17, -4, .6), (-14.5, -5.4, 1.6), (-10.5, -7.4, 2.8)],
              [(-19, -3, .6), (-15, -3.6, 1.6), (-10.5, -7, 2.8)])
fly("fly1", "blade1", F1, ((-4, -8), (-10, -3), 1), ((-1, -8), (-2, -1), 1), ("armFwd", 5, -16))
fly("fly2", "blade2", F2, ((-4, -8), (-7, -2), 1), ((-1, -8), (-4, -1), 1), ("armFwd", 5, -16))
fly("fly3", "blade3", F3, ((-3, -8), (-2, -1), 1), ((-3, -8), (-9, -2), 1), ("arm", 5, -15))
fly("fly4", "blade4", F2, ((-3, -8), (-6, -2), 1), ((-1, -8), (-5, -1), 1), ("arm", 5, -16))
fly("glide", "blade2", F1, ((-4, -8), (-10, -3), 1), ((-2, -8), (-6, -2), 1), ("armFwd", 5, -16), eyes="glad")

for n, s in (("dangle1", -1), ("dangle2", 1)):
    p.frame(n, [trunk([(-13 * s, -7, .7), (-12 * s, -3, 1.6), (-8 * s, -3, 2.6), (-2 * s, -6, 3)], belly=2, floor=None),
                ("legHang", -6 + 2 * s, -4), ("legHang", 2 + 2 * s, -4), ("hang", -7 + s, -12, "k")] + head(-8, -26, h="front")
            + [("arm", -8 + s, -12, "k", True), ("arm", 4 + s, -12, "k")])

for n, up in (("sleep1", 0), ("sleep2", 1)):
    p.frame(n, [trunk([(-16, -1, .7), (-14, -1.4, 1.6), (-10, -3, 2.9), (-5, -4.6 - up, 4.4 + up), (1, -4.4 - up, 4.2 + up), (5, -4, 3.4)],
                      belly=2, bands=BANDS, plates=PLATES)]
            + [leg((-5, -3), (-4, 0), thigh=(3.8, 3.4))] + head(1, -11, eyes="shut"))


def eat(name, bite, bx, by, **o):
    sit(name, arm=None, extra=[(bite, bx, by, "k"), ("armFwd", 5, -12, "k")], **o)
eat("eat1", "leaf", 9, -21, h="roar")
eat("eat2", "leafBit", 9, -18, hd=(-5, -24), eyes="shut")
eat("eat3", "leafEnd", 9, -16, eyes="glad", tail=TAIL_R)
FAR = {"A": "s"}
def beg(name, up, **o):
    """Both small arms reach out, the far one darker behind the near one; up: how high they are."""
    sit(name, eyes="up", arm=None, extra=[(recolour(PARTS["armUp"], FAR), 8, -13 - up, "k"), ("armUp", 4, -12 - up, "k")], **o)
beg("beg1", 1, hd=(-5, -26))
beg("beg2", -1, hd=(-5, -25), h="roar", tail=TAIL_R)
p.food("Big leaf", "leaf")

p.anim("sit", "sit")
p.anim("blink", "blink")
p.anim("idle2", "roar1 roar2 roar1 sit", 240)
p.anim("front", "front")
p.anim("happy", "glad1 glad2 glad3 glad2", 140)
p.anim("wash", "wash1 wash2")
p.anim("walk", "walk1 walk2 walk3 walk4", 130)
p.anim("run", "run1 run2 run3 run4")
p.anim("crouch", "crouch")
p.anim("air", "air")
p.anim("fall", "fall")
p.anim("land", "land")
p.anim("takeoff", "hat1 hat2")
p.anim("fly", "fly1 fly2 fly3 fly4", 80)
p.anim("glide", "glide")
p.anim("dangle", "dangle1 dangle2")
p.anim("sleep", "sleep1 sleep2")
p.anim("eat", "eat1 eat2 eat3")
p.anim("beg", "beg1 beg2")

# ---------------------------------------------------------------- 5. the colours
p.colour("green", "Green", {"K": "#3b6b2a", "A": "#9bd64a", "s": "#76b334", "k": "#5a942c", "D": "#5fa336", "W": "#fff6cf", "w": "#ecdca2",
                            "Y": "#ff9d4d", "y": "#e87a30", "E": "#b5561c", "e": "#33210f", "G": "#ffffff", "c": "#ffb09a", "n": "#4c7f27",
                            "M": "#9c2f3e", "t": "#ff8c9c", "L": "#1f9d62", "l": "#a8ecb4",
                            "R": "#ff5a5a", "B": "#3f8cff", "H": "#c93a45", "P": "#3f8cff", "U": "#ffd34d", "Q": "#8a93a8"})
p.colour("orange", "Orange", {"K": "#8a4316", "A": "#ffa647", "s": "#ea8528", "k": "#c0651c", "D": "#dc6a1e", "W": "#fff3d6", "w": "#f0d5a4",
                              "Y": "#3fc1b0", "y": "#279485", "E": "#1f8f80", "e": "#3a1d10", "c": "#ff8a78", "n": "#9c4a12"})
p.colour("blue", "Blue", {"K": "#24548f", "A": "#5fb4f5", "s": "#3f94dc", "k": "#2f74b8", "D": "#2f7fd0", "W": "#eefaff", "w": "#c2dcef",
                          "Y": "#ffd34d", "y": "#e0a52a", "E": "#f08a24", "e": "#14264a", "c": "#ffb3c7", "n": "#24548f"})
p.colour("purple", "Purple", {"K": "#573594", "A": "#b48af0", "s": "#976ad8", "k": "#7850b8", "D": "#8556cc", "W": "#fbf0ff", "w": "#dfcbef",
                              "Y": "#ff8fc0", "y": "#dd6199", "E": "#2fa89a", "e": "#2a1850", "c": "#ff9ec4", "n": "#573594"})
p.save()
