"""The jerboa: a tiny round body, very big ears, very long hind legs, a long thin tail with a black and white tuft.
It hops on two legs, flies with its big ears as wings and eats a sunflower seed.
The bunny's sibling: same canvas, same outline. The heads are text pictures; ears, body, legs and tail are drawn
from a few numbers by the helpers below, so they can turn and bend in every frame."""
import math
from petlib import Pet

p = Pet("jerboa", "Jerboa", "Farm and desert", "big ears as wings")

# ---------------------------------------------------------------- 1. helpers of this file only
def grid(cells, edge=None):
    """{(dx, dy): letter} made into a layer for a frame."""
    x0, y0 = min(x for x, _ in cells), min(y for _, y in cells)
    x1, y1 = max(x for x, _ in cells), max(y for _, y in cells)
    return (["".join(cells.get((x, y), ".") for x in range(x0, x1 + 1)) for y in range(y0, y1 + 1)], x0, y0, edge)


def trim(cells):
    """Takes away single pixels that stick out: they became little spikes on ears and tuft."""
    n = lambda x, y: sum(q in cells for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
    return {q: c for q, c in cells.items() if n(*q) > 1}


def thin(pts, letter, edge="k"):
    """A one pixel line without corner-only steps, so a slanting leg stays one clear leg."""
    q, cells = [], {}
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(1, round(3 * max(abs(x1 - x0), abs(y1 - y0))))
        q += [(round(x0 + (x1 - x0) * k / n), round(y0 + (y1 - y0) * k / n)) for k in range(n + 1)]
    for (a, b), (c, d) in zip(q, q[1:] + q[-1:]):
        cells[(a, b)] = letter
        if a != c and b != d:
            cells[(a, d)] = letter
    return grid(cells, edge)


def ear(x, y, turn, long=11, wide=3.2, edge="k"):
    """A big paddle ear growing out of x, y. turn: 90 = straight up, 180 = to the left, 0 = to the right."""
    a, out = math.radians(turn), {}
    ca, sa = math.cos(a), -math.sin(a)
    for py in range(int(y) - 17, int(y) + 18):
        for px in range(int(x) - 17, int(x) + 18):
            t = ((px - x) * ca + (py - y) * sa) / long
            v = -(px - x) * sa + (py - y) * ca
            if not -.02 <= t <= 1:
                continue
            h = 1.5 + (wide - 1.5) * math.sin(math.pi / 2 * t / .58) if t < .58 else wide * math.sqrt(max(0, 1 - ((t - .58) / .44) ** 2))
            if abs(v) <= h and h > 1:
                out[(px, py)] = "P" if abs(v) < h - 1.25 and .1 < t < .86 else "A"
    return grid(trim(out), edge)


def egg(x, y, rx, ry, lean=0, belly=.25, edge="k"):
    """The body: an egg round x, y, leaning forward by lean degrees, white on the belly side (the lower right);
    belly="front": seen from the front, white in the middle."""
    a, out = math.radians(lean), {}
    for py in range(int(y - 12), int(y + 13)):
        for px in range(int(x - 12), int(x + 13)):
            dx, dy = px - x, py - y
            u, v = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
            if (u / rx) ** 2 + (v / ry) ** 2 <= 1.03:
                out[(px, py)] = ("W" if abs(dx) < 3.4 and dy > -4 else "A") if belly == "front" else "W" if belly is not None and u / rx * .8 + v / ry * .6 > belly else "A"
    for (px, py), c in list(out.items()):
        if (px, py + 1) not in out:
            out[(px, py)] = {"A": "s", "W": "w"}[c]
    return grid(out, edge)


def leg(pts, far=False, thigh=None):
    """A long thin hind leg: knee, heel, toe (and points between). thigh: (x, y, r) of the round upper leg."""
    ls = [thin(pts, "w" if far else "W")]
    if thigh:
        x, y, r = thigh
        ls.append(egg(x, y, r, r, belly=None))
    return ls


def tail(pts, tuft=9):
    """The long thin tail through pts, curved; the last tuft steps are the brush: black, then a white tip."""
    c = []
    at = lambda i: pts[min(max(i, 0), len(pts) - 1)]
    for i in range(len(pts) - 1):
        a, b, d, e = at(i - 1), at(i), at(i + 1), at(i + 2)
        for k in range(20):
            t = k / 20
            c.append(tuple(.5 * (2 * b[j] + (d[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * d[j] - e[j]) * t * t
                                 + (3 * b[j] - a[j] - 3 * d[j] + e[j]) * t ** 3) for j in (0, 1)))
    c.append(pts[-1])
    left, cells = 0, {}
    far = [0]
    for q, r in zip(c[::-1], c[-2::-1]):
        far.append(far[-1] + math.dist(q, r))
    far = far[::-1]                                 # how far each point still is from the tip
    for (x, y), f in zip(c, far):
        if f > tuft:
            cells.setdefault((round(x), round(y)), "A")
    for (x, y), f in zip(c, far):
        if f <= tuft:
            r = max(.6, 2.2 * math.sin(math.pi * ((f + .3) / (tuft + .6)) ** 1.1) ** .8)
            for py in range(round(y) - 3, round(y) + 4):
                for px in range(round(x) - 3, round(x) + 4):
                    if py <= 0 and (px - x) ** 2 + (py - y) ** 2 <= r * r:
                        cells[(px, py)] = "W" if f < tuft * .38 else "B"
    return grid(cells, "k")


# ---------------------------------------------------------------- 2. the parts, as text
PARTS = {
    # side head, looking right: a little pointed snout with a pink nose
    "head": ["....AAAAAA.....",
             "..AAAAAAAAAA...",
             ".AAAAAAAAAAAA..",
             ".AAAeeAAAAeeA..",
             "AAAeGeeAAeGeeA.",
             "AAAeeEeAAeeEeWn",
             "AWWWeeWWWWeeWWn",
             ".WccWWWWWWWWWW.",
             "..WWWWWWWWWWW..",
             "....wwwwwww...."],
    "front": ["....AAAAAAA....",
              "..AAAAAAAAAAA..",
              ".AAAAAAAAAAAAA.",
              ".AAeeAAAAAeeAA.",
              "AAeGeeAAAeGeeAA",
              "AAeeEeAAAeeEeAA",
              "AWWeeWnnnWeeWWA",
              "WccWWWWnWWWWccW",
              ".WWWWWWWWWWWWW.",
              "...wwwwwwwww..."],
    "plead": [".eG.", "eeGe", "eeEe", ".Ge."],
    "shut": ["AAAA", "AAAA", "eAAe", "WeeW"],
    "glad": ["AAAA", "AeeA", "eAAe", "WWWW"],
    "arm": ["AA..", ".AAW"],
    "paw": ["AA.", ".AA"],
    "armUp": ["..WW", "AAA."],
    "armOut": ["AAAW", "..WW"],
    "armDown": ["AA", "AA", "WW"],
    # the food: a striped sunflower seed
    "seed": ["...S...", "..SWS..", "..SWS..", ".WSWSW.", ".WSWSW.", "SWSWSWS", "SWSWSWS", "SWSWSWS", ".WSWSW.", "..SWS.."],
    "seedIn": ["..S..", ".SWS.", "SWSWS", "SWSWS", "SWSWS", ".SWS."],
    "seedBit": ["...S.", "..SWS", "SWSWS", "SWSWS", ".SWS."],
    "seedEnd": ["SWS", "SWS", ".S."],
    "cheek": [".WWWW", "cccWW", ".ccWW"],
}
for name, r in PARTS.items():
    p.part(name, r)


# ---------------------------------------------------------------- 3. one function puts the jerboa together
def ears(x, y, turns, front=False, base=None, **o):
    """Both ears of a head whose top left corner is x, y: the far one first."""
    a, b, d = base or ((3, 11, 2) if front else (3, 9.5, 2))
    return [ear(x + b, y + d, turns[1], **o), ear(x + a, y + d, turns[0], **o)]


def jer(name, body, head, far, near, tl, turns=(108, 76), h="head", eyes=None, arms=(("arm", 4, -8),), dy=0, over=(), behind=(), ear_o={}):
    x, y = head
    ls = [tail(tl)] + list(behind) + leg(*far[:1], far=True, thigh=far[1] if len(far) > 1 else None) + [egg(*body)]
    ls += leg(near[0], thigh=near[1]) if near else []
    es = ears(x, y, turns, h == "front", **ear_o)
    ls += es + [(h, x, y, "k")]
    if eyes:
        ls += [(eyes, x + dx, y + 3) for dx in ((2, 9) if h == "front" else (3, 9))]
    ls += [(a[0], a[1], a[2], "k" if h == "front" or a[0] == "armOut" else None) + tuple(a[3:]) for a in arms] + list(over)
    p.frame(name, ls, dy=dy)


S_BODY = (-1, -7, 5.7, 4.8, 20, .05)
S_FAR = ([(1, 0), (7, 0)],)
S_NEAR = ([(-1, -3), (-3, -2), (-5, -1), (-5, 0), (2, 0)], (-3, -5, 3.3))
TAIL = [(-5, -6), (-10, -2), (-14, -4), (-16, -10), (-13, -18)]
TAIL_L = [(-5, -6), (-10, -2), (-14, -3), (-17, -9), (-17, -18)]
TAIL_R = [(-5, -6), (-9, -2), (-13, -4), (-14, -10), (-9, -16)]


def sit(name, hy=-18, tl=TAIL, **o):
    o.setdefault("arms", (("arm", 2, -8),))
    jer(name, S_BODY, (-6, hy), S_FAR, S_NEAR, tl, **o)


# ---------------------------------------------------------------- 4. the frames
sit("sit")
sit("blink", eyes="shut")
sit("listen1", turns=(140, 76), tl=TAIL_L)
sit("listen2", turns=(100, 40), tl=TAIL_R)
sit("glad1", eyes="glad", tl=TAIL_L)
sit("glad3", eyes="glad", hy=-17, tl=TAIL_R, turns=(135, 50))
F_LEGS = dict(far=[(4, -3), (6, -1), (6, 0), (9, 0)], near=[(-4, -3), (-6, -1), (-6, 0), (-9, 0)])
def face(name, hy=-18, tl=((3, -3), (10, -1), (15, -4), (16, -11), (13, -16)), turns=(112, 68), body=(0, -6, 5.5, 4.9, 0, "front"), **o):
    o = dict(F_LEGS, **o)
    o.setdefault("arms", (("paw", -4, -7), ("paw", 2, -7, True)))
    far, near = o.pop("far"), o.pop("near")
    jer(name, body, (-7, hy), (far,), None, list(tl), turns=turns, h="front", behind=leg(near), **o)
face("front")

# the hop: gather, push off, in the air, touch down
jer("hop1", (-3, -7, 5.6, 4.6, 5), (-3, -17), ([(2, -3), (-2, -1), (-2, 0), (4, 0)],), ([(-1, -3), (-6, -2), (-6, 0), (0, 0)], (-4, -4, 3.3)),
    [(-7, -6), (-11, -3), (-15, -6), (-17, -12), (-15, -17)], turns=(118, 86), arms=(("arm", 4, -7),))
jer("hop2", (-2, -13, 5.8, 4.3, -20), (-1, -25), ([(-1, -9), (-3, -3), (-5, 0), (-2, 0)],), ([(-5, -6), (-8, -3), (-11, 0), (-8, 0)], (-5, -10, 3.3)),
    [(-7, -13), (-12, -11), (-16, -8), (-18, -4)], turns=(135, 104), arms=(("arm", 5, -14),))
jer("hop3", (-2, -10, 5.8, 4.4, -5), (-1, -21), ([(3, -5), (0, -3), (4, 0), (8, -1)],), ([(0, -5), (-4, -4), (-1, 0), (4, 0)], (-3, -7, 3.3)),
    [(-7, -10), (-12, -10), (-16, -13), (-18, -18)], turns=(128, 96), arms=(("armOut", 5, -10),), dy=-2)
jer("hop4", (-2, -8, 5.6, 4.6, 10), (-2, -19), ([(3, -5), (2, -2), (5, 0), (10, 0)],), ([(0, -5), (-3, -3), (0, 0), (6, 0)], (-3, -6, 3.3)),
    [(-7, -8), (-12, -7), (-15, -11), (-16, -17)], turns=(100, 70), arms=(("arm", 5, -9),))

# the run: long flat leaps, ears laid back
jer("run1", (-1, -10, 6.6, 3.9, -5), (2, -19), ([(-5, -7), (-9, -4), (-12, -2), (-15, -2)],), ([(-6, -8), (-9, -5), (-14, -4), (-17, -4)], (-5, -9, 3.3)),
    [(-7, -11), (-11, -13), (-15, -12), (-19, -14)], turns=(160, 142), arms=(("armOut", 7, -8),), dy=-2)
jer("run2", (-2, -8, 5.7, 4.6, 5), (0, -18), ([(4, -4), (2, -2), (5, 0), (10, 0)],), ([(1, -4), (-2, -2), (1, 0), (6, 0)], (-2, -6, 3.3)),
    [(-7, -9), (-11, -12), (-15, -17), (-16, -22)], turns=(145, 125), arms=(("arm", 6, -8),))
jer("run3", (-1, -12, 6.2, 4.1, -25), (1, -24), ([(-2, -8), (-4, -3), (-6, 0), (-3, 0)],), ([(-6, -6), (-9, -3), (-13, 0), (-10, 0)], (-5, -9, 3.3)),
    [(-7, -12), (-12, -11), (-16, -9), (-18, -6)], turns=(155, 135), arms=(("arm", 7, -13),))

jer("crouch", (-3, -5, 6.2, 4.1, 5), (-1, -13), ([(3, -2), (0, 0), (6, 0)],), ([(0, -2), (-6, -1), (-6, 0), (1, 0)], (-4, -4, 3.3)),
    [(-8, -4), (-12, -4), (-15, -9), (-14, -15)], turns=(158, 136), arms=(("arm", 6, -3),))
jer("air", (-2, -16, 6, 4.2, -40), (-1, -28), ([(-2, -11), (-2, -7), (-5, -3), (-3, 0)],), ([(-5, -11), (-7, -6), (-11, -2), (-9, 0)], (-5, -12, 3.3)),
    [(-6, -13), (-12, -11), (-15, -6), (-16, 0)], turns=(165, 145), arms=(("armUp", 5, -17),))
face("fall", hy=-21, body=(0, -8, 5.5, 4.9, 0, "front"), turns=(128, 52), arms=(("armOut", -9, -10, True), ("armOut", 6, -10)),
     far=[(4, -5), (8, -3), (7, 0), (10, 0)], near=[(-4, -5), (-8, -3), (-7, 0), (-10, 0)],
     tl=((3, -6), (11, -7), (16, -12), (15, -20)))
jer("land", (-2, -6, 6, 4.3, 10), (-2, -15), ([(4, -3), (2, -1), (4, 0), (9, 0)],), ([(1, -3), (-4, -2), (-3, 0), (3, 0)], (-3, -4, 3.3)),
    [(-7, -7), (-11, -8), (-15, -13), (-15, -19)], turns=(132, 48), arms=(("armDown", 6, -5),))

# flying: the ears are the wings, the long legs and the tail trail behind
WB = (2, 11, 2.5)
def fly(name, turns, tl, k=0, **o):
    jer(name, (-2, -7, 5.6, 4.2, -18), (-6, -18), ([(-3, -4), (-6, -1), (-11, 0 + k), (-14, 0 + k)],),
        ([(-5, -5), (-9, -3), (-13, -3 + k), (-16, -3 + k)], (-5, -5, 3.3)), tl, turns=turns,
        ear_o=dict(long=14, wide=3.9, base=WB), arms=(("armOut", 4, -6),), **o)
FT = lambda a, b: [(-7, -8), (-12, -8 + a), (-16, -8 + b), (-19, -9 + b)]
fly("fly1", (118, 62), FT(-1, 1))
fly("fly2", (158, 22), FT(0, 0), k=-1)
fly("fly3", (200, -20), [(-7, -7), (-12, -6), (-16, -6), (-20, -7)], k=1, dy=-2)
fly("glide", (170, 10), FT(0, 0), eyes="glad", dy=-1)
sit("wing1", turns=(135, 45), ear_o=dict(long=13, wide=3.4))
sit("wing2", turns=(170, 10), ear_o=dict(long=14, wide=3.9, base=WB), eyes="glad", hy=-19)

# a happy leap on the spot
face("glad2", hy=-23, eyes="glad", body=(0, -10, 5.5, 4.9, 0, "front"), turns=(140, 40), arms=(("armUp", -8, -14, True), ("armUp", 6, -14)),
     far=[(4, -7), (7, -4), (8, -1), (11, -1)], near=[(-4, -7), (-7, -4), (-8, -1), (-11, -1)],
     tl=((3, -8), (11, -8), (16, -13), (15, -20)), dy=-3)

# washing: it pulls its long tail to the front and combs the tuft
sit("wash1", eyes="shut", tl=[(3, -2), (9, -1), (13, -4), (13, -9), (8, -12)], arms=(("arm", 3, -9), ("armUp", 4, -6)))
sit("wash2", eyes="glad", hy=-17, turns=(118, 66), tl=[(3, -2), (10, -1), (15, -5), (14, -12), (9, -14)], arms=(("arm", 3, -7), ("armUp", 5, -9)))

# held up by the mouse pointer: long legs and tail swing
for n, s in (("dangle1", -1), ("dangle2", 1)):
    face(n, hy=-27, body=(s, -14, 5.4, 5.6, 0, "front"), turns=(150 + 6 * s, 30 + 6 * s), arms=(("armDown", -6 + s, -14, True), ("armDown", 5 + s, -14)),
         far=[(3 + s, -9), (4 + 2 * s, -5), (3 + 4 * s, -1), (5 + 4 * s, 0)],
         near=[(-3 + s, -9), (-3 + 2 * s, -5), (-4 + 4 * s, -1), (-6 + 4 * s, 0)],
         tl=((0, -10), (-6 * s, -7), (-10 * s, -2), (-15 * s, -3), (-17 * s, -8)))

# asleep: a ball, one ear folded down along the back, the long tail wrapped round the front as a pillow for the chin
for n, up in (("sleep1", 0), ("sleep2", 1)):
    p.frame(n, [egg(-4, -5 - up, 9, 5.2 + up * .8, 0, None), ("head", -2, -11 - up, "k"), ("shut", 1, -8 - up), ("shut", 7, -8 - up),
                ear(1, -9 - up, 176, 12, 3.1), tail([(-12, -4), (-10, -1), (-4, 0), (3, 0), (9, 0), (14, -2)], 11)])

def eat(name, seed, y, hy=-18, more=(), **o):
    """The seed at its mouth, held from below by both paws."""
    sit(name, hy=hy, arms=(("armUp", 3, -7),), over=[(seed, 7, y, "k"), (["WW"], 7, -6, "K"), (["AAA", "AAA"], 4, -6)] + list(more), **o)
eat("eat1", "seedIn", -11)
eat("eat2", "seedBit", -11, hy=-17, eyes="shut", tl=TAIL_L)
eat("eat3", "seedEnd", -9, eyes="glad", tl=TAIL_R, more=[("cheek", -6, -12)])
def beg(name, y, **o):
    jer(name, (-1, -8, 5, 5.2, 0), (-6, -20 + y), ([(3, -5), (1, -2), (2, 0), (7, 0)],), ([(0, -5), (-4, -3), (-4, 0), (2, 0)], (-2, -6, 3.3)), **o)
beg("beg1", 0, eyes="plead", tl=TAIL, arms=(("armUp", 3, -9), ("armUp", 5, -7)))
beg("beg2", 1, eyes="plead", tl=TAIL_L, turns=(140, 100), arms=(("arm", 3, -9), ("arm", 5, -7)))
p.food("Sunflower seed", "seed")

p.anim("sit", "sit")
p.anim("blink", "blink")
p.anim("idle2", "listen1 sit listen2 sit", 260)
p.anim("front", "front")
p.anim("happy", "glad1 glad2 glad3 glad2", 150)
p.anim("wash", "wash1 wash2")
p.anim("walk", "hop1 hop2 hop3 hop4", 120)
p.anim("run", "run1 run2 run3")
p.anim("crouch", "crouch")
p.anim("air", "air")
p.anim("fall", "fall")
p.anim("land", "land")
p.anim("takeoff", "wing1 wing2")
p.anim("fly", "fly1 fly2 fly3 fly2", 90)
p.anim("glide", "glide")
p.anim("dangle", "dangle1 dangle2")
p.anim("sleep", "sleep1 sleep2")
p.anim("eat", "eat1 eat2 eat3")
p.anim("beg", "beg1 beg2")

# ---------------------------------------------------------------- 5. the colours
p.colour("sand", "Sand", {"K": "#7a5230", "A": "#eec07e", "s": "#d9a35f", "k": "#b88148", "W": "#fff8ea", "w": "#ecd9bb",
                          "e": "#2e1a12", "E": "#8a4b22", "G": "#ffffff", "P": "#ffb9ac", "n": "#ee7480", "c": "#ffcdbd",
                          "B": "#3a2a26", "S": "#5f5262"})
p.colour("pale", "Pale", {"K": "#8a7a72", "A": "#fbeedd", "s": "#e8d5bf", "k": "#c9b09a", "W": "#ffffff", "w": "#ece2d8",
                          "E": "#a8443e", "e": "#40211f", "B": "#6b5a55"})
p.colour("brown", "Brown", {"K": "#633c24", "A": "#b47a4a", "s": "#9a6338", "k": "#784826", "W": "#fbe9d0", "w": "#dcc0a0",
                            "E": "#7a4a22", "e": "#24120a", "P": "#f2a898", "B": "#38221a"})
p.colour("grey", "Grey", {"K": "#48506a", "A": "#a9b1c2", "s": "#8f98ac", "k": "#6c7590", "W": "#f6f8fc", "w": "#d2d9e6",
                          "E": "#40609a", "e": "#1a2036", "P": "#ffbecb", "B": "#2e3348"})
p.save()
