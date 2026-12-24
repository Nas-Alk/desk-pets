"""The lamb: a ball of wool with a dark face, dark slim legs, small ears that stick out sideways and a wool tail.
It skips when it runs, rides on a small cloud and eats clover. The bunny's sibling: same canvas, same outline.
Head, ears and small things are text pictures; the wool and the legs are drawn by the helpers below."""
import math
from petlib import Pet, line, rows, flip

p = Pet("lamb", "Lamb", "Farm and desert", "cloud")


# ---------------------------------------------------------------- 1. helpers of this file only
def grid(cells, edge=None):
    """{(dx, dy): letter} made into a layer for a frame."""
    x0, y0 = min(x for x, _ in cells), min(y for _, y in cells)
    x1, y1 = max(x for x, _ in cells), max(y for _, y in cells)
    return (["".join(cells.get((x, y), ".") for x in range(x0, x1 + 1)) for y in range(y0, y1 + 1)], x0, y0, edge)


def clean(on):
    """No single pixels on the rim, they look like dirt."""
    for _ in range(2):
        on = on - {(x, y) for x, y in on if sum(q in on for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))) < 2}
    return on


CURLS = [(-.5, -.35), (.1, -.6), (-.05, .12), (.55, -.05), (-.6, .32)]


def wool(cx, cy, rx, ry, tilt=0, n=10, puff=2.9, turn=0.0, curls=CURLS, edge="d", floor=0):
    """A ball of wool: an ellipse with round tufts along its rim and little curls. tilt in degrees, + = front up."""
    a = math.radians(-tilt)
    ca, sa = math.cos(a), math.sin(a)
    place = lambda u, v: (cx + u * ca - v * sa, cy + u * sa + v * ca)
    tufts = [place((rx - puff + .5) * math.cos(t), (ry - puff + .5) * math.sin(t))
             for t in (2 * math.pi * (k + turn) / n for k in range(n))]
    on = set()
    for y in range(int(cy - rx - 4), int(cy + rx + 5)):
        for x in range(int(cx - rx - 4), int(cx + rx + 5)):
            u, v = (x - cx) * ca + (y - cy) * sa, -(x - cx) * sa + (y - cy) * ca
            if (u / (rx - 1.2)) ** 2 + (v / (ry - 1.2)) ** 2 <= 1 or any((x - tx) ** 2 + (y - ty) ** 2 <= puff ** 2 for tx, ty in tufts):
                if floor is None or y <= floor:
                    on.add((x, y))
    on = clean(on)
    out = {}
    for x, y in on:
        low = (x, y + 1) not in on or (x, y + 2) not in on or ((x - 1, y) not in on and y > cy)
        out[(x, y)] = "s" if low else "W"
    for u, v in curls:
        qx, qy = place(u * rx, v * ry)
        qx, qy = int(round(qx)), int(round(qy))
        for dx, dy in ((-1, 0), (0, 1), (1, 1), (2, 0)):
            if (qx + dx, qy + dy) in on:
                out[(qx + dx, qy + dy)] = "d"
    return grid(out, edge)


def leg(hip, hoof, far=False, knee=None, edge="k"):
    """A slim dark leg, 2 wide, with a hoof. far = a leg of the other side."""
    pts = [hip] + ([knee] if knee else []) + [hoof]
    cells = {}
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(1, int(max(abs(x1 - x0), abs(y1 - y0))))
        for k in range(n + 1):
            cx, cy = int(math.floor(x0 + (x1 - x0) * k / n + .5)), int(math.floor(y0 + (y1 - y0) * k / n + .5))
            flat = abs(x1 - x0) > abs(y1 - y0)
            cells[(cx, cy)] = cells[(cx, cy - 1) if flat else (cx + 1, cy)] = "f" if far else "F"
    x, y = hoof
    cells[(x, y)] = cells[(x, y - 1) if flat else (x + 1, y)] = "h"
    return grid(cells, None if far else edge)


# ---------------------------------------------------------------- 2. the parts, as text
PARTS = {
    # the head looks right: wool cap and wool cheek at the left, dark face, lighter muzzle at the lower right
    "head": ["....WWW..WWW.....",
             "..WWWWWWWWWWWW...",
             ".WWWWWWWWWWWWWWW.",
             "WWWdWWWWdWWWWdWW.",
             "WWWWddWWWddWWWdd.",
             "WWWdFFddFFFddFFF.",
             ".WWFFLLFFFFFLLFF.",
             ".WdFGGeLFFFGGeLF.",
             ".WWFGeeLFFFGeeLFF",
             "..dFLeiLFFFLeiLnn",
             "...FPPFFFFMMMMMnM",
             "....FFFFFFMMhhMM.",
             "......ffffFFFFF.."],
    "front": ["....WWW.WWW....",
              "..WWWWWWWWWWW..",
              ".WWWWWWWWWWWWW.",
              "WWWdWWWWWWWdWWW",
              "WWWWddWWWddWWWW",
              "WWdFFFdddFFFdWW",
              ".dFLLFFFFFLLFd.",
              ".FGGeLFFFGGeLF.",
              ".FGeeLFFFGeeLF.",
              ".FLeiLMMMLeiLF.",
              ".FPPFMnnnMFPPF.",
              "..FFFMMnMMFFF..",
              "....ffFFFff...."],
    "shut": ["FFFF", "FFFF", "LFFL", "FLLF"],
    "glad": ["FFFF", "FLLF", "LFFL", "FFFF"],
    "lookUp": ["GGeL", "GeeL", "LeeL", "FLLF"],
    "earL": ["..FFFF", "FFPPFF", "FPPPF.", ".FFF.."],
    "earLUp": ["FFF...", "FPPFF.", ".FPPFF", "..FFFF"],
    "earLDown": ["...FFF", "..FPFF", ".FPPF.", "FPPF..", "FFF..."],
    "earR": ["FFF.", "FPFF", ".FFF"],
    "earRUp": [".FFF", "FFPF", "FPF.", "FF.."],
    "earRDown": ["FF.", "FPF", "FPF", ".FF"],
    "baa": ["MMMMMnM", "MMPPPM.", "FMPPPF.", ".FFFF.."],
    "tail": [".WWW.", "WWWWW", "sWWWW", ".sss."],
    "tailUp": [".WW..", "WWWW.", "WWWWW", ".sWWW", "..ss."],
    "hindFoot": [".FFFF", "FFFhh"],
    "hoofUp": ["FF..", "FFFF", ".FFh"],
    "clover": [".TT...TT.", "TTTT.TTTT", "TCTTlTTCT", ".TTClCTT.", "..lllll..", ".TTClCTT.", "TCTTlTTCT", "TTTTlTTTT", ".TT.l.TT.", "....ll..."],
}
for name, r in PARTS.items():
    p.part(name, r)


# ---------------------------------------------------------------- 3. one function puts ears and head together
def head(x, y, h="head", ear="mid", eyes=None, baa=False, mirror=False):
    """Layers of ears and head; x, y = top left corner of the head. mirror: it looks back over its shoulder."""
    front = h == "front"
    wide = len(PARTS[h][0])
    if front:
        ex, ey = (2, 9), 6
    else:
        ex, ey = (4, 11), 6
    l, r = {"mid": (("earL", -5, 5), ("earR", 16, 3)), "up": (("earLUp", -5, 2), ("earRUp", 15, 1)),
            "down": (("earLDown", -4, 6), ("earRDown", 16, 4)), "flick": (("earLUp", -5, 2), ("earR", 16, 3))}[ear]
    if front:
        r = {"mid": ("earL", 14, 5), "up": ("earLUp", 14, 2), "down": ("earLDown", 13, 6), "flick": ("earL", 14, 5)}[ear]
    ls = [(h, 0, 0, "d"), (r[0], r[1], r[2], "k" if front else "d", front), (l[0], l[1], l[2], "k", False)]
    if eyes:
        ls += [(eyes, dx, ey) for dx in ex]
    if baa:
        ls += [("baa", 10, 10)]
    out = []
    for q, dx, dy, *more in ls:
        part = rows(PARTS[q])
        edge, m = (more + [None, False])[:2] if len(more) < 2 else more[:2]
        if m:
            part = flip(part)
        if mirror:
            part, dx = flip(part), wide - dx - len(part[0])
        out.append((part, x + dx, y + dy, edge))
    return out


def sit(name, hx=-6, hy=-21, tail=("tail", -16, -8), turn=0.0, lift=0, extra=(), legs=None, dy=0, under=(), **o):
    ls = list(under) + [(tail[0], tail[1], tail[2], "d"), wool(-5, -7 - lift, 9, 7.4, turn=turn), ("hindFoot", -7, -1, "k")]
    ls += legs if legs is not None else [leg((2, -5), (2, 0), far=True), leg((5, -5), (5, 0))]
    p.frame(name, ls + head(hx, hy, **o) + list(extra), dy=dy)


def go(name, hind, fore, hind2, fore2, hd, c=(-4, -11), tilt=0, tail=("tail", -17, -14), hip=-10, sho=2, dy=0, turn=0.0, behind=(), **o):
    """On four legs. hind, fore: hooves of the near legs, hind2, fore2: of the far ones; c, tilt: the wool body."""
    t = math.tan(math.radians(tilt))
    at = lambda x: c[1] + 3 - (x - c[0]) * t
    p.frame(name, list(behind) + [leg((hip + 2, at(hip + 2)), hind2, far=True), leg((sho + 2, at(sho + 2)), fore2, far=True),
                                  leg((hip, at(hip)), hind), leg((sho, at(sho)), fore), (tail[0], tail[1], tail[2], "d"),
                                  wool(c[0], c[1], 10, 6.6, tilt=tilt, n=11, turn=turn, floor=None)] + head(*hd, **o), dy=dy)


# ---------------------------------------------------------------- 4. the frames
sit("sit")
sit("blink", eyes="shut")
sit("flick", ear="flick", tail=("tailUp", -16, -11))
sit("baa", hy=-22, baa=True)
sit("glad", eyes="glad", ear="up", tail=("tailUp", -16, -11))
sit("wash1", hx=-15, hy=-17, mirror=True, eyes="shut", extra=[(["nn", "nn"], -12, -5)])
sit("wash2", hx=-14, hy=-19, mirror=True, eyes="glad", ear="flick", tail=("tailUp", -16, -11))
p.frame("front", [wool(0, -6, 9, 7, n=11, turn=.25), leg((-4, -4), (-4, 0)), leg((3, -4), (3, 0))] + head(-7, -21, h="front"))

HD = (-1, -25)
go("walk1", (-13, 0), (6, 0), (-6, 0), (-1, -1), HD)
go("walk2", (-10, 0), (2, 0), (-9, -2), (5, -2), (-1, -26), c=(-4, -12), tail=("tailUp", -17, -16), ear="up")
go("walk3", (-7, 0), (0, 0), (-13, -1), (6, 0), (-1, -24), ear="down", tail=("tail", -17, -13))
go("walk4", (-11, -2), (5, -3), (-8, 0), (3, 0), (-1, -26), c=(-4, -12), tail=("tailUp", -17, -16), ear="up")

# the skip: push off, all four in the air, land on the front legs with the back kicked up
go("run1", (-15, 0), (9, -10), (-10, 0), (6, -5), (0, -28), c=(-4, -12), tilt=20, tail=("tail", -17, -10), ear="down")
go("run2", (-16, -5), (9, -5), (-12, 0), (5, 0), (0, -26), c=(-4, -11), tail=("tailUp", -17, -16), ear="up", dy=-4)
go("run3", (-17, -9), (2, 0), (-12, -3), (7, 0), (1, -21), c=(-4, -11), tilt=-18, tail=("tailUp", -17, -20), ear="up")
go("run4", (-5, 0), (1, -2), (-9, 0), (5, -4), (0, -24), c=(-4, -11), tail=("tail", -17, -13), ear="mid")

go("hop1", (-10, 0), (2, 0), (-7, 0), (5, 0), (-2, -21), c=(-4, -8), eyes="glad", ear="down", tail=("tail", -17, -10))
go("hop2", (-13, -2), (5, -2), (-10, -1), (8, -1), (-2, -27), c=(-4, -12), eyes="glad", ear="up", tail=("tailUp", -17, -17), dy=-5)
go("crouch", (-10, 0), (2, 0), (-7, 0), (5, 0), (-1, -18), c=(-4, -8), tail=("tail", -17, -9), ear="down")
go("air", (-14, -1), (9, -11), (-10, 0), (6, -6), (-1, -30), c=(-4, -13), tilt=25, tail=("tail", -17, -9), ear="down")
go("land", (-12, 0), (4, 0), (-9, 0), (7, 0), (0, -20), c=(-4, -8), tail=("tailUp", -17, -13), ear="up")
p.frame("fall", [leg((-5, -5), (-8, 0)), leg((4, -5), (7, 0)), wool(0, -9, 8.6, 6.6, turn=.25),
                 leg((-7, -9), (-12, -12)), leg((6, -9), (11, -12))] + head(-7, -24, h="front", ear="up"))


# the cloud: V light, v its shade
def cloud(cx, low, size=1.0, wave=0):
    """A round, puffy cloud: tufts on top and below, white on top, blue below. low = its lowest row.
    wave 0, 1, 2: the swelling runs from its back to its front."""
    b = [.8 * (wave == k) for k in range(3)]
    puffs = [(-10, -4.2, 3 + b[0]), (-4, -6 - b[1], 4.3 + b[1] / 2), (3, -4.5, 4), (9.5, -4.6, 3.3 + b[2]),
             (-6.5, -2.4, 2.6 + b[2] / 2), (0, -2.6, 2.9 + b[0] / 2), (6.5, -2.4, 2.6 + b[1] / 2)]
    on = {(x, y) for y in range(-20, 1) for x in range(-20, 21)
          if any((x - px * size) ** 2 + (y - py) ** 2 <= r * r + .4 for px, py, r in puffs)}
    on = clean(on)
    out = {}
    for x, y in on:
        top = (x, y - 1) not in on or (x, y - 2) not in on
        out[(cx + x, low + y)] = "v" if (x, y + 1) not in on or (x, y + 2) not in on else "G" if top and not -7 < x < 6 else "V"
    return grid(out, "v")


HOOF = [".FF", "FFF", "FFF", "hhh"]
PUFFS = [[(["VVV", "vvv"], -20, -4)], [([".V.", "VVV", "vvv"], -20, -8)], [(["VV", "vv"], -20, -1), (["V"], -19, -8)]]


def ride(name, up, wave, trail, tail="tail", **o):
    """Sitting in the cloud: its front rim covers the feet, small puffs stay behind."""
    p.frame(name, PUFFS[trail] + [(tail, -14, -11 - up - (tail == "tailUp") * 2, "d"), wool(-3, -11 - up, 9, 7.2),
                                  leg((4, -9 - up), (4, -6))] + head(-4, -26 - up, **o)
            + [cloud(-1, 1, 1, wave), (HOOF, 2, -8 - up // 2, "k"), (HOOF, 6, -8 - up // 2, "k")])


sit("cloud1", under=[cloud(-4, 0, 1.25)], ear="up")
ride("cloud2", 0, 1, 0, ear="up")
ride("fly1", 0, 0, 0)
ride("fly2", 1, 1, 1, ear="up", tail="tailUp")
ride("fly3", 2, 2, 2, ear="down")
ride("glide", 0, 0, 1, eyes="glad", ear="up", tail="tailUp")

for n, s in (("dangle1", -1), ("dangle2", 1)):
    p.frame(n, [leg((-4 + s, -6), (-5 + 2 * s, 0)), leg((3 + s, -6), (3 + 3 * s, 0)), wool(s, -11, 8, 6.6, turn=.25),
                leg((-7 + s, -13), (-9 + 2 * s, -8)), leg((6 + s, -13), (8 + 2 * s, -8))] + head(-7, -27, h="front", ear="down" if s < 0 else "mid"))

for n, up in (("sleep1", 0), ("sleep2", 1)):
    p.frame(n, [("tail", -18, -5, "d"), wool(-5, -6 - up, 11, 7 + up, n=13, floor=0), ("hindFoot", -10, -1, "k")] + head(-1, -12, eyes="shut", ear="down"))

p.part("bite1", [".TT.TT.", "TCTlTCT", "TTClCTT", ".lllll.", "lTl....", "l......"])
p.part("bite2", ["..TT.", ".TCTT", "llTT.", "l...."])
sit("eat1", extra=[("bite1", 9, -11, "k")])
sit("eat2", hy=-20, eyes="shut", extra=[("bite2", 9, -9, "k")])
sit("eat3", eyes="glad", ear="up", extra=[("bite2", 9, -10, "k")])
p.part("hoofIn", ["FFF.", "FFFF", ".fFF", "..hh"])
sit("beg1", hy=-24, eyes="lookUp", ear="down", lift=2, legs=[("hindFoot", 0, -1, "k")], extra=[("hoofIn", -1, -10, "k"), ("hoofIn", 4, -10, "k")])
sit("beg2", hy=-23, eyes="lookUp", ear="mid", baa=True, lift=1, tail=("tailUp", -16, -11), legs=[("hindFoot", 0, -1, "k")],
    extra=[("hoofIn", -1, -7, "k"), ("hoofIn", 4, -7, "k")])
p.food("Clover", "clover")

p.anim("sit", "sit")
p.anim("blink", "blink")
p.anim("idle2", "flick sit baa sit", 280)
p.anim("front", "front")
p.anim("happy", "hop1 hop2 hop1 glad", 140)
p.anim("wash", "wash1 wash2", 220)
p.anim("walk", "walk1 walk2 walk3 walk4", 120)
p.anim("run", "run1 run2 run3 run4", 90)
p.anim("crouch", "crouch")
p.anim("air", "air")
p.anim("fall", "fall")
p.anim("land", "land")
p.anim("takeoff", "cloud1 cloud2")
p.anim("fly", "fly1 fly2 fly3 fly2", 150)
p.anim("glide", "glide")
p.anim("dangle", "dangle1 dangle2")
p.anim("sleep", "sleep1 sleep2")
p.anim("eat", "eat1 eat2 eat3")
p.anim("beg", "beg1 beg2")

# ---------------------------------------------------------------- 5. the colours
p.colour("white", "White", {"K": "#5f5a86", "W": "#ffffff", "s": "#dfe3f3", "d": "#b9bfdc", "k": "#7d779f",
                            "F": "#54465c", "f": "#3d3146", "h": "#2e2536", "M": "#917c90", "n": "#ff9db4",
                            "P": "#e08aa4", "T": "#58b84a", "L": "#ffeec4", "e": "#1f1728", "i": "#a8683f", "G": "#ffffff",
                            "V": "#cfe6ff", "v": "#94bff2", "l": "#2f8a3a", "C": "#b6ec94"})
p.colour("black", "Black", {"K": "#9d97bb", "W": "#38353f", "s": "#2c2933", "d": "#625c72", "k": "#8a83a0",
                            "F": "#6b5a66", "f": "#574853", "h": "#2b2430", "M": "#a08c98", "P": "#f09ab0"})
p.colour("cream", "Cream", {"K": "#80583f", "W": "#fdebc8", "s": "#ecd2a4", "d": "#d2b07e", "k": "#a37a58",
                            "F": "#734b38", "f": "#5e3b2c", "h": "#38221a", "M": "#ab8069", "P": "#eb9d92", "n": "#ff9f98"})
p.colour("grey", "Grey", {"K": "#5d6582", "W": "#b7bdcb", "s": "#9da4b6", "d": "#808899", "k": "#717a96",
                          "F": "#454b62", "f": "#363b50", "h": "#22263a", "M": "#7f869c"})
p.save()
