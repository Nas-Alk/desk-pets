"""The hedgehog: a round coat of soft spines, a cream face with a pointed snout, small feet. It lands as a ball.
Flies holding a dandelion seed like a parachute, eats an apple.
Face, belly and paws are text pictures; the coat is drawn by coat() below, so every spine moves with the body.
Letters: A coat, D coat shadow, L light spine tips, F face, f face shadow, k inner line, E eye, e eye glow, G eye light,
n nose, N its shine, P ear and cheek, H paws, h far paws, R r apple, M leaf, V v fluff, t stem, K outline (added by itself)."""
import math
from petlib import Pet, line, flip

p = Pet("hedgehog", "Hedgehog", "Forest", "dandelion seed")


# ---------------------------------------------------------------- 1. helpers of this file only
def spline(pts, closed=False, n=16):
    """A soft bend through the points."""
    pts = [(float(a), float(b)) for a, b in pts]
    m = len(pts)
    at = (lambda i: pts[i % m]) if closed else (lambda i: pts[min(max(i, 0), m - 1)])
    out = []
    for i in range(m if closed else m - 1):
        a, b, c, d = at(i - 1), at(i), at(i + 1), at(i + 2)
        for q in range(n):
            t = q / n
            out.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t
                                   + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return out if closed else out + [pts[-1]]


def grid(cells, edge=None):
    """{(dx, dy): letter} made into a layer for a frame."""
    x0, y0 = min(x for x, _ in cells), min(y for _, y in cells)
    x1, y1 = max(x for x, _ in cells), max(y for _, y in cells)
    return (["".join(cells.get((x, y), ".") for x in range(x0, x1 + 1)) for y in range(y0, y1 + 1)], x0, y0, edge)


def inside(x, y, poly):
    ins, n = False, len(poly)
    for i in range(n):
        (ax, ay), (bx, by) = poly[i], poly[(i + 1) % n]
        if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
            ins = not ins
    return ins


def coat(mid, pts, n, size=3.4, lean=.45, closed=False, rings=((.74, .5), (.48, 0)), turn=0., floor=0, fat=1.7,
         fur="A", dark="D", tip="L", edge=None):
    """A coat of spines. pts: its edge from the brow over the back to the rump (frame places), mid: its middle.
    n spines stand on the edge, size long, leaning to the rump by lean; rings: rows of short spines on the coat,
    (how far out, shift). turn: the spines moved along by a part of one step (a rolling ball)."""
    c = spline(pts, closed)
    cells = {}
    poly = c if closed else c + [mid]
    for y in range(int(min(b for _, b in poly)) - 1, int(max(b for _, b in poly)) + 2):
        for x in range(int(min(a for a, _ in poly)) - 1, int(max(a for a, _ in poly)) + 2):
            if inside(x + .01, y + .01, poly):
                cells[(x, y)] = fur
    run = [0.]
    q = c + [c[0]] if closed else c
    for a, b in zip(q, q[1:]):
        run.append(run[-1] + math.dist(a, b))

    def at(s):
        s = s % run[-1] if closed else min(max(s, 0), run[-1])
        i = next((i for i in range(len(run) - 1) if run[i + 1] >= s), len(run) - 2)
        f = (s - run[i]) / ((run[i + 1] - run[i]) or 1)
        (x0, y0), (x1, y1) = q[i], q[i + 1]
        l = math.dist(q[i], q[i + 1]) or 1
        return x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, (x1 - x0) / l, (y1 - y0) / l
    step = run[-1] / n
    sign = 1 if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1])) > 0 else -1

    def way(tx, ty):
        ox, oy = ty * sign + tx * lean, -tx * sign + ty * lean
        l = math.hypot(ox, oy)
        return ox / l, oy / l
    shade = {}
    for i in range(n):                          # the spines on the edge: fat at the foot, a light tip
        x, y, tx, ty = at((i + .5 + turn) * step)
        ox, oy = way(tx, ty)
        for py in range(int(y) - 7, int(y) + 8):
            for px in range(int(x) - 7, int(x) + 8):
                u = (px - x) * ox + (py - y) * oy
                v = abs((px - x) * oy - (py - y) * ox)
                if -1.5 <= u <= size and v <= fat * (1 - max(u, 0) / size) + .45:
                    shade[(px, py)] = tip if u > size * .42 else shade.get((px, py), fur)
    cells.update(shade)
    for far, shift in rings:                    # the short spines on the coat: a light stroke with a shadow under it
        m = max(3, int(round(n * far)))
        for i in range(m):
            x, y, tx, ty = at((i + .5 + shift + turn) * run[-1] / m)
            ox, oy = way(tx, ty)
            x, y = mid[0] + (x - mid[0]) * far, mid[1] + (y - mid[1]) * far
            for u, l in ((-1, dark), (0, dark), (1, tip), (2, tip)):
                k = (int(round(x + ox * u)), int(round(y + oy * u)))
                if k in cells:
                    cells[k] = l
    if floor is not None:
        cells = {k: v for k, v in cells.items() if k[1] <= floor}
        for (x, y), v in list(cells.items()):
            if (x, y + 1) not in cells and v == fur:
                cells[(x, y)] = dark
    return grid(cells, edge)


def ring(cx, cy, rx, ry, n=10, start=-90):
    return [(cx + rx * math.cos(math.radians(start - 360 * i / n)), cy + ry * math.sin(math.radians(start - 360 * i / n))) for i in range(n)]


# ---------------------------------------------------------------- 2. the parts, as text
PARTS = {
    # side face, looking right: the pointed snout with the black nose sticks out
    "face": ["...FFFFFFFFF......",
             ".FFFFFFFFFFFFF....",
             "FFFFEEEFFFEEEF....",
             "FFFFEGEFFFEGEFF...",
             "FFFFEEEFFFEEEFFFNn",
             "FPPFEEeFFFEEeFFFnn",
             "FPPFFFFFFFFFFDFFF.",
             "fFFFFFFFFFFDDFf...",
             ".ffFFFFFFFFFFf....",
             "...ffffffff......."],
    # the same, the nose lifted: sniffing and begging
    "faceUp": ["...FFFFFFFFF......",
               ".FFFEEEFFFEEEF....",
               "FFFFEGEFFFEGEF..Nn",
               "FFFFEGEFFFEGEFFFnn",
               "FFFFEEeFFFEEeFFFF.",
               "FPPFFFFFFFFFFFFF..",
               "FPPFFFFFFFFFDFF...",
               "fFFFFFFFFFDDFf....",
               ".ffFFFFFFFFff.....",
               "...ffffffff......."],
    "front": ["...FFFFFFFFFF...",
              ".FFFFFFFFFFFFFF.",
              "FFFEEEFFFFEEEFFF",
              "FFFEGEFFFFEGEFFF",
              "FFFEEEFNnFEEEFFF",
              "FPPEEeFnnFEEePPF",
              "FPPFFFDFFDFFFPPF",
              "fFFFFFFDDFFFFFFf",
              ".ffFFFFFFFFFFff.",
              "...ffffffffff..."],
    "shut": ["FFF", "FFF", "EFE", "FEF"],
    "glad": ["FFF", "FEF", "EFE", "FFF"],
    "ear": [".HH.", "HPPH", "HPPH"],
    "belly": ["..FFFFFFFF..",
              ".FFFFFFFFFF.",
              "FFFFFFFFFFFF",
              "FFFFFFFFFFFF",
              "fFFFFFFFFFFF",
              "fFFFFFFFFFFf",
              ".fFFFFFFFFf.",
              "..ffffffff.."],
    "hang": ["..FFFFFFFF..",
             ".FFFFFFFFFF.",
             "FFFFFFFFFFFF",
             "FFFFFFFFFFFF",
             "FFFFFFFFFFFF",
             "FFFFFFFFFFFF",
             "fFFFFFFFFFFf",
             ".fFFFFFFFFf.",
             "..ffffffff.."],
    "foot": [".HHH.", "HHHHH"],
    "hand": ["HHH", "HHH"],
    "arm": ["HHH..", ".HHHH", "..HHH"],
    "handUp": [".HH", "HHH", "HH."],
    "leg": ["HH.", "HH.", "HH.", "HHH"],
    "legDown": ["HHH", "HHH", ".HH"],
    "apple": ["....tMM.", ".RR.tRR.", "RGRRRRRr", "RGRRRRRr", "RRRRRRRr", "RRRRRRrr", ".RRRRrr.", "..rr.r.."],
    "bite1": ["...tMM.", ".RRtRR.", "FFRRRRr", "FFFRRRr", "FFRRRRr", ".RRRrr.", "..rr..."],
    "bite2": ["...tMM.", "...tRR.", "..FFRRr", "..FFRRr", "..FFRRr", "...Rrr."],
}
for name, r in PARTS.items():
    p.part(name, r)


# ---------------------------------------------------------------- 3. head and poses
def limb(pts, letter, edge=None, toe=True, thick=3):
    """A leg as a line with a real little foot at its end (a bare line ends in a point). toe=False: the sole turned back."""
    x, y = pts[-1]
    foot = [letter * 4, letter * 4] if toe else [letter * 3] * 3
    return [line(pts, letter, thick, edge), (foot, x - (1 if thick > 2 else 0), y - (0 if toe else 1))]


def head(x, y, h="face", eyes=None, ears=True):
    """Layers of ears and face; x, y = top left corner of the face."""
    es = {"face": ((-1, -1), (9, -3)), "faceUp": ((-1, 0), (8, -3)), "front": ((-1, -2), (13, -2))}[h]
    ls = [("ear", x + a, y + b, "D") for a, b in es] if ears else []
    ls.append((h, x, y, "D"))
    if eyes:
        for dx in ((3, 10) if h == "front" else (4, 10)):
            ls.append((eyes, x + dx, y + (1 if h == "faceUp" else 2)))
    return ls


SIT = [(7, -17), (2, -20), (-4, -19.5), (-9, -15.5), (-11, -9), (-10, -3), (-6, 0)]


def sit(name, hx=-4, hy=-17, grow=0., extra=(), over=(), dy=0, hands=True, **o):
    pts = [(x - grow * (i > 1) * .7, y - grow * (i < 5)) for i, (x, y) in enumerate(SIT)]
    ls = [coat((0, -5), pts, 9), ("belly", -5, -8, "D")] + head(hx, hy, **o)
    ls += [("foot", -4, -1, "k"), ("foot", 3, -1, "k")]
    if hands:
        ls += [("arm", -3, -6, "k"), (["HH", "HH"], 6, -5, "k")]
    p.frame(name, ls + list(extra), dy=dy, over=over)


WALK = [(9, -15), (5, -18), (-1, -18.5), (-7, -16.5), (-11, -12), (-12.5, -7), (-10.5, -4)]


def go(name, hind, fore, hind2, fore2, hd=(0, -15), pts=WALK, mid=(1, -5), dy=0, up=0, n=9, size=3.4, lean=.5, rump=0, legs=None, **o):
    """On all fours: the places of the near and far paws (top left of the little leg). up: body and head this much higher,
    rump: only the hind part. legs: for running, the four legs as lines (near hind, near fore, far hind, far fore)."""
    pts = [(x, y - up - (rump if x < -4 else 0)) for x, y in pts]
    if legs:
        a, b, c, d = legs
        p.frame(name, limb(c, "h") + limb(d, "h") + [(["FFFFFFFFFFFF", ".ffffffffff."], -8, -5 - up),
                       coat(mid, pts, n, size, lean, floor=None)] + limb(a, "H", "k", a[1][0] > -12) + limb(b, "H", "k") + head(hd[0], hd[1] - up, **o), dy=dy)
        return
    leg = ["hh.", "hh.", "hh.", "hhh"]
    under = [(["FFFFFFFFFFFFFF", "FFFFFFFFFFFFFF", ".ffffffffffff."], -9, -5 - up)]
    p.frame(name, [(leg, *hind2), (leg, *fore2)] + under + [coat(mid, pts, n, size, lean, floor=None)]
            + [("leg", *hind, "k"), ("leg", *fore, "k")] + head(hd[0], hd[1] - up, **o), dy=dy)


def ball(name, cy=-8.5, r=7.5, turn=0., face=None, dy=0):
    """Rolled up: spines all round, only the shut eye, the nose and two paws peep out."""
    ls = [coat((0, cy), ring(0, cy, r + .9, r), 11, 3.6, .5, closed=True, turn=turn, rings=((.68, .5), (.3, 0)))]
    p.frame(name, ls + list(face or ()), dy=dy)


# ---------------------------------------------------------------- 4. the frames
sit("sit")
sit("blink", eyes="shut")
sit("sniff1", h="faceUp", hy=-18)
sit("sniff2", h="faceUp", hy=-17, hx=-3)
sit("glad1", eyes="glad")
sit("glad2", eyes="glad", hy=-18, grow=1, dy=-3, hands=False, extra=[("handUp", 7, -8, "k"), (["..HH", ".HHH", "HHH."], -2, -7, "k")])
sit("wash1", eyes="shut", hands=False, extra=[("handUp", 5, -9, "k"), ("handUp", 9, -10, "k")])
sit("wash2", eyes="shut", hy=-16, hands=False, extra=[("handUp", 6, -11, "k"), ("handUp", 10, -13, "k")])
FRONT = ring(0, -10.5, 10.6, 9.6, 16)
p.frame("front", [coat((0, -10), FRONT, 17, 3.6, closed=True, lean=0, turn=.5), ("belly", -6, -8, "D")] + head(-8, -16, h="front")
        + [("foot", -6, -1, "k"), ("foot", 1, -1, "k"), ("hand", -6, -5, "k"), ("hand", 3, -5, "k", True)])

go("walk1", (-11, -3), (5, -3), (-5, -3), (-1, -3))
go("walk2", (-7, -5), (2, -3), (-9, -3), (5, -5), up=1, hd=(0, -15))
go("walk3", (-5, -3), (-1, -3), (-11, -3), (6, -3), hd=(1, -15))
go("walk4", (-8, -3), (4, -5), (-5, -5), (1, -3), up=1, hd=(1, -15), rump=1)
RUN = [(x + 1, y) for x, y in WALK]
go("run1", 0, 0, 0, 0, hd=(2, -15), pts=RUN, dy=-2, lean=1, legs=([(-9, -5), (-15, -2)], [(4, -5), (11, -3)], [(-6, -4), (-11, 0)], [(3, -4), (7, -1)]))
go("run2", 0, 0, 0, 0, hd=(1, -14), lean=.7, rump=2, legs=([(-8, -5), (-4, -1)], [(4, -5), (1, -1)], [(-9, -5), (-9, -2)], [(5, -4), (6, -2)]))
go("run3", 0, 0, 0, 0, hd=(1, -16), lean=1, up=1, legs=([(-8, -5), (-11, -1)], [(3, -6), (8, -5)], [(-6, -4), (-5, -2)], [(5, -6), (11, -7)]))
go("crouch", (-10, -3), (5, -3), (-6, -3), (1, -3), hd=(1, -11), mid=(1, -3),
   pts=[(10, -11), (6, -14), (0, -14.5), (-6, -14), (-11, -11), (-13, -6), (-11, -3)])
p.frame("air", [(["hhh", "hhh", ".hh"], -7, -3), line([(3, -12), (9, -15)], "h", 2), line([(-5, -7), (2, -13)], "F", 7),
                coat((0, -13), [(7, -24), (2, -26), (-4, -25), (-9, -21), (-11.5, -15), (-12, -9), (-10, -5)], 9, lean=.9)]
        + head(-2, -23) + limb([(-8, -6), (-10, -2)], "H", "k", False) + [line([(3, -10), (10, -12)], "H", 2, "k")])
p.frame("fall", [coat((0, -11), ring(0, -12, 10.6, 9.6, 16), 17, 4.2, closed=True, lean=0, turn=.5), ("hang", -6, -9, "D")] + head(-8, -18, h="front")
        + [("legDown", -7, -2, "k"), ("legDown", 4, -2, "k", True), ("handUp", -11, -11, "k", True), ("handUp", 8, -11, "k")])
PEEP = ["..FFFFF....", ".FFFFFFFF..", "FFEFEFFFFNn", "FPFEFFFFFnn", ".fFFFFFFf..", ".HHH.HHH..."]
ball("land", face=[(PEEP, -1, -6, "D")])
ball("ball2", turn=.5, dy=-3, face=[([x[::-1] for x in PEEP[:5]][::-1], -9, -14, "D")])


def seed(cx, cy, paw, grow=1.):
    """The dandelion seed. cx, cy: where its fine hairs start; they open like an umbrella, each with a soft tuft.
    The stem goes down to the paw, the brown seed hangs under it."""
    cells, tufts = {}, {}
    fan = (12, 38, 64, 90, 116, 142, 168)
    for y in range(-14, 2):                     # the pale cloth between the hairs
        for x in range(-14, 15):
            a, d = math.degrees(math.atan2(-y, x)) if x or y else 90, math.hypot(x / 1.12, y)
            if d <= 6.2 * grow and 6 <= a <= 174:
                cells[(cx + x, cy + y)] = "v"
    for a in fan:
        ca, sa = math.cos(math.radians(a)) * 1.12, -math.sin(math.radians(a))
        for q in range(0, int(17 * grow)):
            cells[(int(round(cx + ca * q / 2)), int(round(cy + sa * q / 2)))] = "V"
        tx, ty = int(round(cx + ca * 7.6 * grow)), int(round(cy + sa * 7.6 * grow))
        for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, -1)) + (((0, 1),) if grow > .8 else ()):
            tufts[(tx + dx, ty + dy)] = "V"
    cells.update(tufts)
    return grid(cells), line([(cx, cy), paw], "t"), (["D", "D", "D"], paw[0], paw[1] + 3)


def fly(name, cx, cy, swing, legs, **o):
    """It hangs on the stem and swings: swing moves the body, legs are the ends of its two legs."""
    s, stem, nut = seed(cx, cy, (12, -10))
    x = -2 + swing
    pts = [(a + x, b) for a, b in SIT]
    pts[-1] = (x - 6, -1)
    p.frame(name, [s, nut] + limb([(x + 4, -2), legs[1]], "h", thick=2) + [coat((x, -5), pts, 9, floor=-1), ("belly", x - 5, -9, "D")]
            + head(x - 6, -17, **o) + limb([(x - 2, -3), legs[0]], "H", "k", thick=2) + [line([(x + 5, -5), (11, -8)], "H", 3, "k")],
            over=[stem, (["HH", "HH"], 11, -9)])


fly("fly1", 6, -26, -1, ((-9, 0), (-2, 1)))
fly("fly2", 6, -27, 0, ((-5, 1), (2, 1)))
fly("fly3", 6, -26, 1, ((-1, 1), (6, -1)))
fly("glide", 6, -27, 1, ((-3, 0), (4, 1)), eyes="glad")
for n, sd, e in (("seed1", (12, -22, (13, -9), .55), None), ("seed2", (10, -26, (13, -9), 1), "glad")):
    s, stem, nut = seed(*sd)
    sit(n, hx=-6, hands=False, eyes=e, extra=[s, nut, line([(4, -5), (12, -7)], "H", 3, "k")], over=[stem, (["HH", "HH"], 12, -8)])

for n, s in (("dangle1", -1), ("dangle2", 1)):
    p.frame(n, [coat((s, -14), ring(0, -15, 10.6, 9.6, 16), 17, 3.6, closed=True, lean=0, turn=.5),
                ("legDown", -5 + 3 * s, -2), ("legDown", 2 + 3 * s, -2, None, True), ("hang", -6 + s, -11, "D")] + head(-8, -21, h="front")
            + [("handUp", -7 + s, -9 - s, "k", True), ("handUp", 4 + s, -9 + s, "k")])

for n, up in (("sleep1", 0), ("sleep2", 2)):
    p.frame(n, [coat((0, -2), [(8, -9 - up * .5), (3, -13 - up), (-3, -13.5 - up), (-9, -10 - up), (-11.5, -5), (-9, 0)], 8)]
            + head(-2, -9, eyes="shut") + [("hand", 2, -1, "k"), ("hand", 6, -1, "k")])


def eat(name, bite, bx, by, hy=-17, **o):
    sit(name, hy=hy, hands=False, extra=[(bite, bx, by, "k"), (["HH", "HHH"], bx - 1, by + 5, "D"), (["HH"], bx + 5, by + 6)], **o)
eat("eat1", "apple", 9, -11)
eat("eat2", "bite1", 9, -10, hy=-16, eyes="shut")
eat("eat3", "bite2", 7, -10, eyes="glad")
sit("beg1", h="faceUp", hy=-18, hands=False, extra=[("handUp", 0, -8, "D"), ("handUp", 5, -8, "D")])
sit("beg2", h="faceUp", hy=-19, grow=1, hands=False, extra=[("handUp", 1, -10, "D"), ("handUp", 6, -10, "D")])
p.food("Apple", "apple")

# ---------------------------------------------------------------- 5. which frames make which move
p.anim("sit", "sit")
p.anim("blink", "blink")
p.anim("idle2", "sniff1 sniff2 sniff1 sit", 230)
p.anim("front", "front")
p.anim("happy", "glad1 glad2 ball2 glad2", 140)
p.anim("wash", "wash1 wash2")
p.anim("walk", "walk1 walk2 walk3 walk4", 120)
p.anim("run", "run1 run2 run3")
p.anim("crouch", "crouch")
p.anim("air", "air")
p.anim("fall", "fall")
p.anim("land", "land", 140)
p.anim("takeoff", "seed1 seed2")
p.anim("fly", "fly1 fly2 fly3 fly2", 150)
p.anim("glide", "glide")
p.anim("dangle", "dangle1 dangle2")
p.anim("sleep", "sleep1 sleep2")
p.anim("eat", "eat1 eat2 eat3")
p.anim("beg", "beg1 beg2")

# ---------------------------------------------------------------- 6. the colours
p.colour("brown", "Brown", {"K": "#5a3520", "A": "#94613c", "D": "#6e4326", "L": "#dcb283", "F": "#fbe6c8", "f": "#e6c69c", "k": "#a8703f",
                            "E": "#2b170d", "e": "#8a5530", "G": "#ffffff", "n": "#54291c", "N": "#d99a82", "P": "#f5a898", "H": "#e9a679", "h": "#a86d45",
                            "R": "#e8443a", "r": "#b3262b", "M": "#58b84a", "t": "#6f9a4a", "V": "#ffffff", "v": "#b9c9e4"})
p.colour("grey", "Grey", {"K": "#3b4256", "A": "#7c869b", "D": "#596279", "L": "#cdd5e3", "F": "#f4f1ee", "f": "#d3d0d4", "k": "#9a9dae",
                          "E": "#1c2130", "e": "#4c6390", "n": "#465070", "N": "#b4bed6", "P": "#f3aeb8", "H": "#d6a7a4", "h": "#a47c80"})
p.colour("cream", "Cream", {"K": "#8a6444", "A": "#e6c79c", "D": "#c79f70", "L": "#fffaf0", "F": "#fffdf8", "f": "#ecdcc6", "k": "#cfae88",
                            "E": "#5a2430", "e": "#c0485a", "n": "#d9707c", "N": "#ffe0e0", "P": "#ffb9bf", "H": "#f6b9a4", "h": "#d59783"})
p.colour("dark", "Dark", {"K": "#8d86a6", "A": "#3c3a4c", "D": "#292838", "L": "#a7a3bd", "F": "#eadfd6", "f": "#c2b5b4", "k": "#7d7480",
                          "E": "#1a1822", "e": "#7a5aa8", "n": "#3a3448", "N": "#c4bbd4", "P": "#e8969e", "H": "#cfa09c", "h": "#96727a"})
for fr in p.frames.values():                    # a single clear pixel shut in on four sides is a speck of desktop: close it
    for y in range(1, len(fr) - 1):
        for x in range(1, len(fr[y]) - 1):
            if fr[y][x] == "." and "." not in (fr[y][x - 1], fr[y][x + 1], fr[y - 1][x], fr[y + 1][x]):
                fr[y] = fr[y][:x] + "K" + fr[y][x + 1:]
p.save()
