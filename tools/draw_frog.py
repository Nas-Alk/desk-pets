"""The frog: two big golden eyes on top of its head, a wide mouth, a cream belly, long folded legs with round toes.
It hops instead of walking, blows up its throat when it idles, flies with a leaf as an umbrella and eats a fly.
The bunny's sibling: same canvas, same outline. Head, eyes and sitting body are text pictures; the stretched body and
the legs are drawn along lines by the helpers below."""
import math
from petlib import Pet, line, flip, recolour

p = Pet("frog", "Frog", "Water", "leaf")


# ---------------------------------------------------------------- 1. helpers of this file only
def grid(cells, edge=None):
    """{(dx, dy): letter} made into a layer for a frame."""
    x0, y0 = min(x for x, _ in cells), min(y for _, y in cells)
    x1, y1 = max(x for x, _ in cells), max(y for _, y in cells)
    return (["".join(cells.get((x, y), ".") for x in range(x0, x1 + 1)) for y in range(y0, y1 + 1)], x0, y0, edge)


def torso(rump, chest, r0=3.9, r1=4.4, belly=.30, spots=((.25, -.55), (.55, -.6)), edge="k"):
    """The stretched body from rump to chest (frame places), cream on its under side, two soft spots on its back."""
    (x0, y0), (x1, y1) = rump, chest
    n = math.hypot(x1 - x0, y1 - y0) or 1
    ux, uy = (x1 - x0) / n, (y1 - y0) / n
    cell = {}
    for py in range(-41, 6):
        for px in range(-21, 22):
            t = min(max(((px - x0) * ux + (py - y0) * uy) / n, 0), 1)
            r = r0 + (r1 - r0) * t
            dx, dy = px - x0 - (x1 - x0) * t, py - y0 - (y1 - y0) * t
            if dx * dx + dy * dy <= r * r + .3:
                cell[(px, py)] = (t, (ux * dy - uy * dx) / r)
    out = {}
    for (px, py), (t, side) in cell.items():
        v = "W" if side > belly and t > .12 else "A"
        if (px, py + 1) not in cell:
            v = "w" if v == "W" else "s"
        out[(px, py)] = v
    for t, side in spots:
        cx, cy = x0 + (x1 - x0) * t - uy * side * r0, y0 + (y1 - y0) * t + ux * side * r0
        for a, b in ((0, 0), (1, 0), (0, 1), (1, 1)):
            q = (int(math.floor(cx)) + a, int(math.floor(cy)) + b)
            if out.get(q) == "A":
                out[q] = "s"
    return grid(out, edge)


def leg(hip, knee, heel, toe, far=False, edge="k"):
    """A hind leg: fat thigh, slim shin, long foot with a pale round toe at its end."""
    c = "s" if far else "A"
    heel, (x, y) = (heel[0], heel[1] - 1), toe      # y of the toe = the lowest row of the foot, the line is 2 thick
    toe = (x, y - 1)
    a = line([hip, knee], c, 4, edge)
    b = line([knee, heel], c, 3 if not far else 2, edge)
    f = line([heel, toe], c, 2, edge)
    s = 1 if toe[0] >= heel[0] else -1
    return [b, f, a, (["yy"], x if s > 0 else x - 1, y)] if not far else [b, f, (["y"], x, y)]


def arm(sho, hand, far=False, edge="k"):
    c = "s" if far else "A"
    d = 1 if hand[0] >= sho[0] else -1
    x, y = hand[0], hand[1] - 1                     # y of the hand = its lowest row
    hand = (x, y)
    return [line([sho, hand], c, 2, None if far else edge), (["y"], x + 2 if d > 0 else x - 1, y), (["y"], x + (1 if d > 0 else 0), y + 1)]


# ---------------------------------------------------------------- 2. the parts, as text
PARTS = {
    # looking right: the mouth goes all the way round, the chin is cream
    "head": ["....AAAAAAAAAA...",
             "..AAAAAAAAAAAAAA.",
             ".AAAAAAAAAAAAAAAA",
             "AAAAAAAAAAnAAnAAA",
             "AAAmAAAAAAAAAAAmA",
             "APPAmmAAAAAAAmmPA",
             ".PPWWWmmmmmmmWWP.",
             "..WWWWWWWWWWWWW..",
             "....wwwwwwwwww..."],
    "front": ["...AAAAAAAAAAAA...",
              ".AAAAAAAAAAAAAAAA.",
              "AAAAAAAAAAAAAAAAAA",
              "AAAAAAAnAAnAAAAAAA",
              "AAmAAAAAAAAAAAAmAA",
              "APPmmAAAAAAAAmmPPA",
              ".PPWWmmmmmmmmWWPP.",
              "..WWWWWWWWWWWWWW..",
              "....wwwwwwwwww...."],
    # the eye balls sit on top of the head
    "eye": ["..HHA..", ".AYYYA.", "AYGeeYA", "AYeeeYA", "AYeeeYA", ".AYYYA."],
    "eyeUp": ["..YYA..", ".YeeeA.", "AYGeeYA", "AYeeeYA", "AYYYYYA", ".AYYYA."],
    "shut": ["..HHA..", ".AAAAA.", "AAAAAAA", "AeAAAeA", "AAeeeAA", ".AAAAA."],
    "glad": ["..HHA..", ".AAAAA.", "AAeeeAA", "AeAAAeA", "AAAAAAA", ".AAAAA."],
    "lid": ["..HHA..", ".AAAAA.", "AAAAAAA", "AAAAAAA", "AAAAAAA", ".AAAAA."],
    "sitBody": ["....AAAAAAWWWWW..",
                "...AAAAAAAWWWWWW.",
                "..AAssAAAAWWWWWW.",
                ".AAAssAAAAWWWWWW.",
                "AAAAAAAAAAWWWWWW.",
                "AAAAAAAAAAWWWWWW.",
                "AAAAAAAAAAAWWWWW.",
                "sAAAAAAAAAAWWWWw.",
                ".sAAAAAAAAAAwww.."],
    "thigh": ["...AHHHA...",
              ".AHHAAAAAA.",
              "AAAAAssAAAA",
              "AAssAssAAAA",
              "sAssAAAAAA.",
              ".ssAAAAss.."],
    "foot": ["AAAAAAAyAy"],
    "armSit": ["AAA..", "AAA..", "AAA..", ".AA..", ".AA..", ".AAyy"],
    "armFar": ["ss..", "ss..", "ss..", "ss..", "ssyy"],
    
    "handBeg": ["AA..", "AAA.", ".AAA", "..yy"],
    "frontBody": ["...AAWWWWWWAA...",
                  "..AAWWWWWWWWAA..",
                  "..AAWWWWWWWWAA..",
                  "AAAAWWWWWWWWAAAA",
                  "AAAAWWWWWWWWAAAA",
                  "AAAAAWWWWWWAAAAA",
                  "sAAAAWWWWWWAAAAs",
                  "yAyAAAwwwwAAAyAy"],
    "armFront": ["AA", "AA", "AA", "AA", "AA", "yy"],
    "hang": ["..AAWWWWAA..",
             ".AAWWWWWWAA.",
             ".AWWWWWWWWA.",
             ".AWWWWWWWWA.",
             ".AWWWWWWWWA.",
             ".AWWWWWWWWA.",
             ".AAWWWWWWAA.",
             "AAAAWWWWAAAA",
             "sAAAAwwAAAAs"],
    "sac1": [".WWWWWW.", "WWWWWWWW", "WWWWWWWw", ".wwwwww."],
    "sac2": ["..WWWWWW..", ".WGGWWWWW.", "WWGWWWWWWW", "WWWWWWWWWW", "WWWWWWWWWw", ".WWWWWWWw.", "..wwwwww.."],
    "mound": ["......AAAAAAAAA......",
              "...AAAAAssAAAAAAA....",
              "..AAAssAssAAAAAAAAA..",
              ".AAAAssAAAAAAAAAAAAA.",
              "AAAAAAAAAAAAAAAAAAAAA",
              "AAAAAAAAAAAAAAAAAAAAA",
              "sAAAAAAAAAAAAAAAAAAAs",
              ".ssAAAAAAAAAAAAAAsss."],
    # the umbrella leaf
    "leaf": ["..........l...........",
             "......LLLLlLLLL.......",
             "...LLLMMLLlLLLLLLL....",
             "..LLMMLLLLlLLLLlLLLL..",
             ".LLLLLlLLLlLLLlLLLLLL.",
             "LLLLLLLlLLlLLlLLLLLLLL",
             "LLLlLLLLllllLLLLLlLLLL",
             "LL.LLLl...l..LLLLL.LLL",
             ".l...ll.........ll..l."],
    "leafWide": ["...........l............",
                 "......LLLLLlLLLLL.......",
                 "...LLMMMLLLlLLLLLLLL....",
                 ".LLMMLLLlLLlLLlLLLLLLLL.",
                 "LLLLLLLLLlLlLlLLLLLLLLLL",
                 "LLlLLLLLLLlllLLLLLLLlLLL",
                 ".lLL.LLl...l..LLLL.LLLl."],
    "leafBud": ["..l..", ".LLl.", "LMLlL", "LMLlL", "LMLlL", "LLLlL", ".LLl.", "..l.."],
    "leafHalf": ["......l.......",
                 "...LLLlLLL....",
                 ".LLMLLlLLLLL..",
                 "LLMLLllLLLLLL.",
                 "LLLLlLlLlLLLLL",
                 "LL.LLllLL.LLLL",
                 ".l..l.l.l...l."],
    # the food: a fly. V v wings, F f body, R red eyes
    "fly": [".VVV..VVV.",
            "VVVVv.VVVv",
            "VVVVVvVVVv",
            ".VVVVvVVv.",
            "..FFFFRRR.",
            "FFFFFRRGRR",
            "fFvFvRRRRR",
            "fFvFvFRRR.",
            ".ffffff...",
            "..f.f.f..."],
    "flySide": ["VV.VV..", ".VVVV..", "FFVVRR.", "FFvFRGR", ".fffRR."],
    "wing": ["..VV.", ".VVVV", "FFVVv", "fvF.."],
}
for name, r in PARTS.items():
    p.part(name, r)


# ---------------------------------------------------------------- 3. head and sitting body
def head(x, y, h="head", eyes="eye", eye2=None, drop=0):
    """Head with its two eye balls; x, y = top left corner of the head."""
    a, b = (1, 10) if h != "front" else (0, 11)
    return [(h, x, y, "k"), (eyes, x + a, y - 4 + drop), (eye2 or eyes, x + b, y - 4 + drop)]


def sit(name, hy=-17, hx=-7, extra=(), arms=True, dy=0, mid=(), **o):
    ls = [("sitBody", -10, -9)]
    if arms:
        ls += ([("armFar", 6, -4)] if arms != "near" else []) + ([("armSit", 0, -5, "k")] if arms != "far" else [])
    ls += [("thigh", -12, -6, "k"), ("foot", -10, 0, "k")] + list(mid) + head(hx, hy, **o) + list(extra)
    p.frame(name, ls, dy=dy)


def go(name, rump, chest, hind, hind2, fore, fore2, hd, dy=0, behind=(), over=(), front=(), r0=3.9, r1=4.2, belly=.30, **o):
    """A frog in movement. hind = (hip, knee, heel, toe), fore = (shoulder, hand); the ones with 2 are the far side."""
    ls = list(behind) + leg(*hind2, far=True) + arm(*fore2, far=True) + [torso(rump, chest, r0, r1, belly)] + leg(*hind) + arm(*fore)
    p.frame(name, ls + head(*hd, **o) + list(front), dy=dy, over=over)


# ---------------------------------------------------------------- 4. the frames
sit("sit")
sit("blink", eyes="shut")
sit("puff1", extra=[("sac1", -2, -10, "k")])
sit("puff2", hy=-18, extra=[("sac2", -3, -11, "k")], eyes="shut")
sit("glad", eyes="glad")
def wipe(x, y):
    """The far arm lifted round the cheek, its round toes on the eye."""
    return [line([(6, -6), (9, -8), (9, -11), (x + 2, y + 2)], "A", 3, "k"), (["yAyA.", "AAAAy", ".AAAA"], x, y, "k")]


sit("wash1", hx=-8, eyes="shut", arms="near", extra=wipe(6, -14))
sit("wash2", hx=-8, hy=-16, eyes="shut", eye2="lid", arms="near", extra=wipe(3, -19))
p.frame("front", [("frontBody", -8, -7), ("armFront", -4, -5, "k"), ("armFront", 3, -5, "k")] + head(-9, -16, h="front"))

# the hop: gather, push off, stretched in the air, land
go("crouch", (-6, -5), (1, -5), ((-6, -4), (-9, -4), (-4, 0), (0, 0)), ((-4, -4), (-6, -3), (-3, 0), (1, 0)),
   ((3, -3), (5, 0)), ((6, -3), (9, 0)), (-3, -13), belly=9)
go("push", (-5, -8), (3, -12), ((-6, -7), (-9, -4), (-12, -1), (-9, 0)), ((-4, -6), (-6, -3), (-9, -1), (-6, 0)),
   ((4, -9), (6, -5)), ((7, -9), (9, -6)), (-1, -21))
go("hop", (-5, -9), (4, -11), ((-6, -8), (-11, -7), (-15, -4), (-18, -2)), ((-5, -7), (-9, -5), (-13, -3), (-15, -2)),
   ((5, -9), (10, -6)), ((7, -9), (12, -8)), (0, -21))
go("land", (-6, -8), (2, -7), ((-6, -6), (-10, -5), (-6, 0), (-2, 0)), ((-5, -6), (-7, -4), (-4, 0), (0, 0)),
   ((4, -5), (7, 0)), ((6, -5), (10, 0)), (-1, -16))
# the fast hop
go("run1", (-5, -9), (5, -10), ((-6, -8), (-11, -6), (-16, -5), (-19, -4)), ((-5, -7), (-9, -4), (-13, -3), (-16, -2)),
   ((6, -8), (11, -7)), ((8, -9), (14, -10)), (1, -20), dy=-1)
go("run2", (-6, -7), (2, -7), ((-6, -6), (-9, -5), (-5, 0), (0, 0)), ((-4, -5), (-6, -4), (-3, 0), (2, 0)),
   ((4, -5), (7, 0)), ((6, -5), (10, 0)), (0, -16))
go("run3", (-5, -8), (4, -11), ((-6, -7), (-10, -4), (-14, -1), (-11, 0)), ((-4, -6), (-7, -3), (-10, -1), (-7, 0)),
   ((5, -9), (3, -5)), ((8, -9), (7, -5)), (0, -21))
go("air", (-6, -11), (1, -17), ((-7, -10), (-9, -6), (-10, -2), (-12, 0)), ((-5, -9), (-6, -5), (-7, -2), (-8, 0)),
   ((3, -14), (6, -10)), ((6, -14), (10, -12)), (-3, -27))


def splay(name, s, hy=-21, dy=0, arms="up", knees=0, **o):
    """Seen from the front with arms and legs out."""
    ls = []
    hand = (10, -15) if arms == "up" else (12, -12)
    side = [line([(3, -6), (7, -6 + knees)], "A", 4), line([(7, -6 + knees), (7 + s, -1)], "A", 2),
            (["AAAy"], 6 + s, 0), line([(4, -10), hand], "A", 2), (["y"], hand[0], hand[1] - 1), (["y"], hand[0] + 1, hand[1])]
    for q, x, y, *_ in side:
        ls += [(q, x, y), (flip(q), -x - len(q[0]), y)]
    p.frame(name, ls + [("hang", -6, -12, "k")] + head(-9, hy, h="front", **o), dy=dy)


splay("fall", 0, arms="up")
splay("yay1", 0, dy=-5, eyes="glad", knees=-2)
splay("yay2", 0, dy=-2, eyes="glad", arms="low")


# held up by the mouse pointer: long legs swinging
for n, s in (("dangle1", -1), ("dangle2", 1)):
    ls = []
    for m in (-1, 1):
        ls += [line([(3 * m + s, -8), (4 * m + 2 * s, -4)], "A", 3), line([(4 * m + 2 * s, -4), (3 * m + 3 * s, 1)], "A", 2),
               (["yAy"], 3 * m + 3 * s - 1, 2)]
    ls += [("hang", -6 + s, -15, "k")]
    for m in (-1, 1):
        ls += [line([(5 * m + s, -13), (7 * m + s, -8)], "A", 2, "k"), (["yy"], 7 * m + s, -7)]
    p.frame(n, ls + head(-9, -23, h="front"), dy=-2)


# the leaf umbrella: one hand holds the stem, the legs paddle
def stem(top, hand):
    return line([top, (hand[0], hand[1] + 5)], "t", 1)


def fly(name, leafpart, lx, ly, hind, hind2, hd=(-8, -20), eyes="eye"):
    go(name, (-5, -8), (1, -11), hind, hind2, ((3, -9), (9, -11)), ((4, -8), (7, -6)), hd, r0=3.8, r1=4,
       behind=[(leafpart, lx, ly), stem((9, ly + 5), (9, -11))], eyes=eyes)


fly("fly1", "leaf", -1, -36, ((-6, -7), (-10, -6), (-13, -3), (-16, -2)), ((-4, -6), (-6, -3), (-8, 0), (-6, 1)))
fly("fly2", "leafWide", -2, -34, ((-6, -7), (-9, -4), (-12, -1), (-14, 0)), ((-4, -6), (-7, -4), (-10, -2), (-12, -1)))
fly("fly3", "leaf", -1, -36, ((-6, -7), (-8, -4), (-8, 0), (-6, 1)), ((-4, -6), (-9, -5), (-13, -3), (-15, -2)))
fly("glide", "leafWide", -2, -34, ((-6, -7), (-11, -7), (-15, -5), (-18, -5)), ((-4, -6), (-9, -5), (-13, -3), (-16, -3)), eyes="glad")
sit("leaf1", arms="far", mid=[line([(13, -12), (13, -3)], "t")], extra=[("leafBud", 11, -19, "k")] + arm((2, -5), (11, -5)))
sit("leaf2", arms="far", mid=[("leafHalf", 6, -32), line([(12, -26), (12, -5)], "t")], extra=arm((2, -5), (11, -7)), eyes="eyeUp")

# asleep: flat on the ground
p.frame("sleep1", [("mound", -14, -7), ("foot", -12, 0, "k")] + head(-3, -8, eyes="shut"))
p.frame("sleep2", [("mound", -14, -9), ("mound", -14, -7), ("foot", -12, 0, "k"), (["A" * 12], 0, 0)]
        + head(-3, -9, eyes="shut"))

# eating: the tongue catches the fly, half of it in the mouth, the wing still out while it chews
sit("eat1", extra=[line([(6, -11), (13, -11)], "T", 2), ("flySide", 13, -14)])
sit("eat2", hy=-16, eyes="shut", extra=[("flySide", 8, -13, "k")])
sit("eat3", eyes="glad", extra=[("wing", 8, -14, "k")])
# hungry
def beg(name, hy, hand, extra=()):
    """Up on its seat, both hands held before the cream belly, big eyes looking up."""
    p.frame(name, [("frontBody", -8, -7), (["AAWWWWWWAA", "AAWWWWWWAA"], -5, -9)] + head(-9, hy, h="front", eyes="eyeUp")
            + [("handBeg", -5, hand, "k"), (flip(PARTS["handBeg"]), 2, hand, "k")] + list(extra))


beg("beg1", -19, -9)
beg("beg2", -18, -6, [(["TTT", ".T."], 2, -12)])
p.food("Fly", "fly")

p.anim("sit", "sit")
p.anim("blink", "blink")
p.anim("idle2", "puff1 puff2 puff1 sit", 280)
p.anim("front", "front")
p.anim("happy", "glad yay2 yay1 yay2", 130)
p.anim("wash", "wash1 wash2")
p.anim("walk", "crouch push hop land", 120)
p.anim("run", "run3 run1 run2", 95)
p.anim("crouch", "crouch")
p.anim("air", "air")
p.anim("fall", "fall")
p.anim("land", "land")
p.anim("takeoff", "leaf1 leaf2")
p.anim("fly", "fly1 fly2 fly3 fly2", 120)
p.anim("glide", "glide")
p.anim("dangle", "dangle1 dangle2")
p.anim("sleep", "sleep1 sleep2")
p.anim("eat", "eat1 eat2 eat3", 200)
p.anim("beg", "beg1 beg2")

# ---------------------------------------------------------------- 5. the colours
p.colour("green", "Green", {"K": "#24592f", "A": "#62c64f", "H": "#a5ea7c", "s": "#46a740", "k": "#338537", "W": "#fbf8d4", "w": "#dfdca0",
                            "Y": "#ffcb2e", "e": "#1d2a1c", "G": "#ffffff", "m": "#2c6b33", "n": "#338537", "P": "#ff9f9a", "y": "#ffd873",
                            "T": "#ff6f8d", "L": "#9ddb3c", "l": "#5f9f22", "M": "#cdf27a", "t": "#7d9a2e",
                            "F": "#4b4f6b", "f": "#363950", "R": "#e8413c", "V": "#d3e9ff", "v": "#8fb6e8"})
p.colour("blue", "Blue", {"K": "#1d3a7d", "A": "#4b9cf5", "H": "#9fd2ff", "s": "#2f7bdc", "k": "#2461b8", "W": "#f3f8ff", "w": "#cbdcf4",
                          "m": "#214f9c", "n": "#2461b8", "e": "#15203f", "y": "#ffd35e", "P": "#ffa9c4"})
p.colour("orange", "Orange", {"K": "#8a3512", "A": "#ff8e33", "H": "#ffc878", "s": "#ea6d1c", "k": "#c55213", "W": "#fff4d9", "w": "#f0d5a4",
                              "m": "#9c3d10", "n": "#c55213", "e": "#33160a", "y": "#58b8f0", "P": "#ff7f7a", "Y": "#ffe04a"})
p.colour("brown", "Brown", {"K": "#4b2f1c", "A": "#ab7f50", "H": "#d8b37e", "s": "#8c6239", "k": "#70492a", "W": "#f6e8cb", "w": "#d8c19a",
                            "m": "#5b3820", "n": "#70492a", "e": "#24150c", "y": "#e9c48a", "P": "#ec9a80", "Y": "#ffbe3b"})
p.save()
