"""The little ghost: a soft white sheet with a wavy hem, a curl on its head, round eyes and two small hands. It has no
legs: it bobs and its hem ripples. It flies by itself, the hem twirled into a tail with a swirl of air round it, and
eats a sweet. The bunny's sibling: same canvas, same outline. The sheet, the curl and the hands are drawn by the
helpers below, so they bend in every frame; the face, the sweet and the sparks are text pictures."""
import math
from petlib import Pet

p = Pet("ghost", "Little ghost", "Fantasy", "swirl")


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


def stroke(pts, radii):
    """The pixels of a soft line through pts (frame places), as thick as radii say from start to end."""
    c, cells = spline(pts), set()
    for i, (x, y) in enumerate(c):
        f = i / (len(c) - 1) * (len(radii) - 1)
        j = min(int(f), len(radii) - 2)
        r = radii[j] + (radii[j + 1] - radii[j]) * (f - j)
        for py in range(int(y - r - 2), int(y + r + 2)):
            for px in range(int(x - r - 2), int(x + r + 2)):
                if (px + .5 - x) ** 2 + (py + .5 - y) ** 2 <= r * r + .2:
                    cells.add((px, py))
    return cells


def grid(cells, edge=None):
    """{(dx, dy): letter} made into a layer for a frame."""
    x0, y0 = min(x for x, _ in cells), min(y for _, y in cells)
    x1, y1 = max(x for x, _ in cells), max(y for _, y in cells)
    return (["".join(cells.get((x, y), ".") for x in range(x0, x1 + 1)) for y in range(y0, y1 + 1)], x0, y0, edge)


def shaded(on, top=.45, folds=()):
    """Letters for the sheet: light from the upper right, soft shade along the lower left, darker in the folds."""
    y0, y1 = min(y for _, y in on), max(y for _, y in on)
    out = {}
    for x, y in on:
        u = (y - y0) / max(1, y1 - y0)
        v = "W"
        if u > top - .2 and ((x - 1, y) not in on or (x - 2, y + 1) not in on):
            v = "s"
        if u > top and ((x, y + 1) not in on or (x, y + 2) not in on or (x - 3, y + 1) not in on):
            v = "s"
        if u > top and (x - 1, y) not in on:
            v = "d"
        out[(x, y)] = v
    for c, v in folds:
        if c in out:
            out[c] = v
    return out


def cloth(h, w, cx=0, base=0, lean=0, trail=0, lobes=3, depth=3, phase=0, flare=1.0, tilt=0, dome=.52, sway=0, power=2.3):
    """The sheet: h rows high, w wide, standing on row base. lean: the head this far forward; trail: the hem this far
    behind; phase 0 to 1 moves the waves of the hem; tilt lifts its left side; flare: how much wider at the hem."""
    on, fold, dh = set(), [], max(3.0, w * dome)
    for i in range(h):
        y, u = base - h + 1 + i, (i + .5) / h
        half = w / 2
        if i + .5 < dh:
            half *= max(0, 1 - ((dh - i - .5) / dh) ** power) ** (1 / power)
        half += flare * u ** 2
        c = cx + lean * (1 - u) - trail * u ** 2 + sway * math.sin(u * 5)
        for x in range(int(c - half) - 2, int(c + half) + 3):
            if abs(x + .5 - c) > half:
                continue
            s = (x + .5 - c + half) / (2 * half)
            wave = abs(math.sin(math.pi * (s * lobes + phase))) ** .75
            lift = depth * (1 - wave) + tilt * (1 - s)
            if y <= base - lift + .5:
                on.add((x, y))
                if wave < .4 and .1 < s < .93 and y > base - lift - 3.5:
                    fold.append(((x, y), "d" if y > base - lift - 1.5 else "s"))
    low = base - max(y for _, y in on)           # the lowest wave always touches row base
    return {(x, y + low) for x, y in on}, [((x, y + low), v) for (x, y), v in fold]


def curl(x, y, kind="up"):
    """The curl of cloth on top of the head, from x, y."""
    path = {"up": [(0, 2), (0, -1), (-1.5, -3.2), (-4.2, -3)], "back": [(1, 2), (-1, 0), (-4, -1.4), (-7, -.6)],
            "high": [(0, 2), (.4, -2), (0, -4.6), (-2.6, -5.4)], "low": [(1, 2), (-1, 0), (-4.4, -1), (-9, .2)],
            "fwd": [(-1, 2), (0, -1), (1.8, -3), (4.4, -2.4)], "pinch": [(0, 3), (0, 0), (0, -2), (0, -4)]}[kind]
    r = (3, 2.4, 1.6, 1.5) if kind == "pinch" else (3, 2, 1.4, .8)
    return stroke([(x + a, y + b) for a, b in path], r)


SMALL = (1.5, 1.4, 1.3)


def hand(*pts, r=(1.6, 1.5, 1.4)):
    """A small hand of cloth, from the shoulder to its tip. ghost() draws its line, open at the shoulder."""
    return ("hand", stroke(pts, r), pts[0], pts[-1])


def hand_layer(cells, at, tip, on):
    """The hand on the sheet (its pixels: on): a soft line round it, but none where it grows out of the sheet
    and none at all when the hand points away from the sheet."""
    out = {(x, y): "s" if (x, y + 1) not in cells and (x, y) not in on else "W" for x, y in cells}
    for x, y in cells if (int(math.floor(tip[0])), int(math.floor(tip[1]))) in on else ():
        for c in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if c not in cells and c in on and (c[0] + .5 - at[0]) ** 2 + (c[1] + .5 - at[1]) ** 2 > 4.5:
                out[c] = "k"
    return grid(out)


def neat(on):
    """Only pixels that belong to a block of 2 by 2: no threads and no crumbs on the hem."""
    full = {(x, y) for x, y in on if {(x + 1, y), (x, y + 1), (x + 1, y + 1)} <= on}
    return {(x + a, y + b) for x, y in full for a in (0, 1) for b in (0, 1)}


# ---------------------------------------------------------------- 2. the parts, as text
PARTS = {
    "eye": [".ee.", "eGGe", "eGee", "eeee", "eEEe", ".ee."],
    "eyeUp": [".ee.", "eGGe", "eGGe", "eeee", "eEEe", ".ee."],
    "shut": ["e..e", ".ee."],
    "glad": [".ee.", "e..e"],
    "cheek": ["cc"],
    "smile": ["m..m", ".mm."],
    "tiny": ["mm"],
    "open": ["mmmm", "mrrm", ".mm."],
    "oh": [".mm.", "mrrm", "mrrm", ".mm."],
    "ooh": ["mm", "mm"],
    # the food: a wrapped sweet, a swirl of pink and cream. R pink, u its darker side, Q cream.
    "sweet": ["...RRRR...", "Q.RQQQRR.Q", "QqQRRRQRqQ", ".QRRQRQRQ.", "QqRQRRQRqQ", "Q.uRQQRu.Q", "...uuuu..."],
    "bit": ["..........", "Q..QQ.RR.Q", "QqRRRQRRqQ", ".QRRQRQRQ.", "QqRQRRQRqQ", "Q.uRQQRu.Q", "...uuuu..."],
    "end": ["...R..Q", ".QRRRqQ", "RRQRRQ.", "RQRRRqQ", ".uuuu.Q"],
    # the near hand hanging on the sheet, open at the top where it grows out of it
    "mitt": ["k....", "kWWWk", "kWWWk", ".kkk."],
    "paws": ["..kk.kk..", ".kWWkWWk.", "kWWWkWWWk", "kWWk.kWWk", ".kk...kk."],
    "spark": [".V.", "VVV", ".V."],
}
for name, r in PARTS.items():
    p.part(name, r)


# ---------------------------------------------------------------- 3. one function puts the ghost together
def face(x, y, eyes="eye", mouth="smile", side=True, cheeks=True, gap=6):
    """Eyes, cheeks and mouth; x = the middle of the face, y = the top row of the eyes."""
    low = {"eye": 0, "eyeUp": -1, "shut": 3, "glad": 2}[eyes]
    a, b = x - (gap + 4) // 2, x - (gap + 4) // 2 + gap
    ls = [(eyes, a, y + low), (eyes, b, y + low)]
    if cheeks:
        ls += [("cheek", a - 2, y + 6), ("cheek", b + (3 if side else 4), y + 6)]
    if mouth:
        m = p.parts[mouth]
        ls.append((mouth, (a + b + 4) // 2 - len(m[0]) // 2, y + (5 if mouth in ("open", "oh") else 6)))
    return ls


def ghost(name, body, top=None, look=None, hands=(), behind=(), front=(), dy=0):
    """body: cloth(...) or (pixels, folds); top: curl(...); look: face(...)."""
    on, fold = body
    on = neat(on | (top or set()))
    low = max(y for _, y in on)
    on, fold = {(x, y - low) for x, y in on}, [((x, y - low), v) for (x, y), v in fold]     # still on the ground
    box = [(x, y) for x in range(-20, 22) for y in range(-36, 1)]       # a clear dot between curl and head is filled
    on |= {(x, y) for x, y in box if sum(c in on for c in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))) == 4}
    high = min(y for _, y in on)                 # no single pixel sticking out on top
    if sum(y == high for _, y in on) == 1:
        on = {c for c in on if c[1] > high}
    ex, ey = look[1][1], look[-1][2] - 9 if len(look) > 2 else look[1][2] - 5
    lit = [([v], x, y) for v, x, y in (("H", ex + 1, ey), ("H", ex + 2, ey), ("H", ex + 3, ey + 1), ("H", ex + 3, ey + 2)) if (x, y) in on]
    p.frame(name, list(behind) + [grid(shaded(on, folds=fold), "K")] + lit + list(look or [])
            + [hand_layer(h[1], h[2], h[3], on) if h[0] == "hand" else h for h in hands] + list(front), dy=dy)
    fr, seen = p.frames[name], set()             # a small pocket of the desktop inside the outline is closed; a ring of air stays open
    out = [list(r) for r in fr]
    for y in range(42):
        for x in range(44):
            if fr[y][x] != "." or (x, y) in seen:
                continue
            seen.add((x, y))
            spot = [(x, y)]
            for a, b in spot:
                for c in ((a - 1, b), (a + 1, b), (a, b - 1), (a, b + 1)):
                    if 0 <= c[0] < 44 and 0 <= c[1] < 42 and c not in seen and fr[c[1]][c[0]] == ".":
                        seen.add(c)
                        spot.append(c)
            if len(spot) < 5:
                for a, b in spot:
                    out[b][a] = "K"
    p.frames[name] = ["".join(r) for r in out]


# standing: about 21 wide and 26 high with the curl
L0, R0 = ("mitt", -7, -8), hand((8.6, -5.6), (10.4, -5), (11.4, -3.8), r=SMALL)      # hands at rest


def stand(name, h=21, w=19, phase=0, top="up", eyes="eye", mouth="smile", hands=None, fx=2, fy=None, front=(), dy=0, lean=0, trail=0, behind=(), **o):
    cl = {k: o.pop(k) for k in ("flare", "depth", "tilt", "sway", "lobes", "cx") if k in o}
    ghost(name, cloth(h, w, phase=phase, lean=lean, trail=trail, **cl), curl(lean, -h + 1, top) if top else None,
          face(fx, (-h + 6) if fy is None else fy, eyes, mouth, **o), [L0, R0] if hands is None else hands, front=front, dy=dy, behind=behind)


# ---------------------------------------------------------------- 4. the frames
stand("sit")
stand("blink", eyes="shut")
# peek-a-boo: it hides behind its hands, peeks, and: boo!
BIG = (1.8, 2, 2.4)
stand("hide", h=20, eyes="shut", mouth="smile", fy=-15, top="low", hands=[hand((-7, -6), (-6, -9), (-2.6, -11.5), r=BIG), hand((9.5, -6), (9, -9), (6.4, -11.5), r=BIG)])
stand("peek", h=20, phase=.25, mouth=None, top="low", cheeks=False, hands=[hand((-7, -4), (-5, -5.5), (-2, -6), r=BIG), hand((9.5, -4), (8.5, -5.5), (6, -6), r=BIG)])
UP = [hand((-9, -9), (-12, -12), (-13, -15.5)), hand((10, -9), (12.6, -12), (13.6, -15.5))]
stand("boo", h=23, phase=.75, mouth="oh", top="high", hands=UP)
stand("front", fx=0, side=False, hands=[hand((-8.6, -5.6), (-10.4, -5), (-11.4, -3.8), r=SMALL), hand((8.6, -5.6), (10.4, -5), (11.4, -3.8), r=SMALL)])

# happy: it hops up and twirls once
SP = lambda *at: [("spark", x, y) for x, y in at]
stand("glad1", h=19, w=20, phase=.2, eyes="glad", mouth="open", top="low")
stand("glad2", h=22, w=18, flare=3, phase=0, eyes="glad", mouth="open", top="high", hands=UP, front=SP((-17, -25), (16, -28)), dy=-4)
stand("glad3", h=22, w=17, flare=4.5, phase=.5, lobes=4, eyes="glad", mouth="open", fx=0, side=False, top="fwd", front=SP((-15, -27), (14, -21)), dy=-6,
      hands=[hand((-8, -9), (-12, -9.5), (-15, -11)), hand((8, -9), (12, -9.5), (15, -11))])

# grooming: it strokes its cheek, its head, and shakes the sheet straight
stand("wash1", eyes="shut", mouth="tiny", hands=[L0, hand((10, -3), (11, -6), (7.4, -7.4), r=(1.6, 1.8, 2))])
stand("wash2", h=20, phase=.1, eyes="shut", mouth="tiny", top="low", hands=[L0, hand((9.8, -7), (12, -11), (10.6, -15), (6.4, -16), r=(1.6, 1.6, 1.8))])
stand("wash3", h=21, sway=1.4, phase=.8, flare=2.5, eyes="glad", top="fwd", hands=[hand((-8, -7), (-11, -6), (-13, -7), r=SMALL), hand((9, -7), (12, -6), (14, -7), r=SMALL)])

# walking: a gliding bob, the waves of the hem run from front to back
for n, h, ph, top, lift, tl, sw in (("walk1", 20, 0, "low", 0, 2, 1), ("walk2", 21, .25, "back", -1, 3, 0), ("walk3", 22, .5, "up", -2, 4, -1), ("walk4", 21, .75, "back", -1, 3, 0)):
    stand(n, h=h, phase=ph, top=top, dy=lift, lean=2, trail=tl, tilt=1, flare=1.5, fx=3,
          hands=[("mitt", -6 + 2 * sw, -8 + sw), hand((9, -7), (11, -6 - sw / 2), (13, -5 - sw), r=(1.6, 1.6, 1.7))])
# running: gathered, stretched out long and flat, then up; the sheet streams behind and the hands paddle
stand("run1", h=20, phase=0, top="back", lean=5, trail=6, tilt=3, flare=2, fx=5, fy=-14, mouth="open",
      hands=[("mitt", -7, -9), hand((10, -6), (12.6, -6), (14.6, -8), r=SMALL)])
stand("run2", h=18, w=21, phase=.4, top="low", dy=-3, lean=8, trail=10, tilt=6, flare=2, fx=7, fy=-12, mouth="open",
      hands=[("mitt", -3, -8), hand((12, -5), (15, -5), (17.4, -6), r=(1.6, 1.6, 1.7))])
stand("run3", h=21, w=19, phase=.7, top="up", dy=-1, lean=4, trail=8, tilt=5, flare=2, fx=4, fy=-15, mouth="open",
      hands=[("mitt", -4, -8), hand((10, -7), (12, -6.4), (14, -5), r=(1.6, 1.6, 1.7))])

stand("crouch", h=14, w=22, flare=2, top="low", mouth="tiny", fy=-10, hands=[hand((-7, -3), (-8, -2), (-9, -1), r=SMALL), hand((10, -4), (12, -3), (13, -1), r=SMALL)])
stand("air", h=27, w=16, flare=-1, phase=.2, depth=4, top="low", mouth="open", trail=2, lean=1, hands=[hand((-6, -13), (-8, -10), (-9, -7)), hand((9, -14), (11.5, -17), (12.5, -20))])
stand("fall", h=21, w=18, flare=5, depth=4, lobes=4, phase=0, top="high", mouth="oh", fx=0, side=False,
      hands=[hand((-9, -8), (-13, -11), (-15, -15)), hand((9, -8), (13, -11), (15, -15))])
stand("land", h=13, w=23, flare=4, depth=2, lobes=4, top="fwd", eyes="shut", mouth="tiny", fy=-10, hands=[hand((-11, -4), (-14, -5), (-16, -7), r=SMALL), hand((12, -4), (15, -5), (17, -7), r=SMALL)])


# flying: the hem twirled into a tail, a ribbon of air winding round it
def air(x, y, rx, ry, turn, lie=0, long=.68):
    """A ribbon of air round x, y; its bright head at turn (0 to 1), lie: the ring leans this much. Gives (behind, front):
    the far side goes behind the ghost, the near side before it, both inside the outline."""
    near, far, n = {}, {}, 120
    for k in range(n, -1, -1):
        a = 2 * math.pi * (turn - long * k / n)
        u, v = rx * math.cos(a), ry * math.sin(a)
        c = (int(math.floor(x + u * math.cos(lie) - v * math.sin(lie) + .5)), int(math.floor(y + u * math.sin(lie) + v * math.cos(lie) + .5)))
        side = near if v >= 0 else far
        side[c] = "V" if k < n * .45 else "v"
        if (c[0], c[1] + 1) not in near and (c[0], c[1] + 1) not in far:
            side.setdefault((c[0], c[1] + 1), "v")
    return [grid(far)] if far else [], [grid(near, "k")] if near else []


def fly(name, tail, turn, top="back", eyes="eye", mouth="smile", lift=0, hands=None, hx=5, hy=-20):
    body = stroke([(hx, hy), (hx - 1, hy + 4)] + tail, (8.8, 9.2, 7.2, 4.6, 2.8, 1.6, .8)[:2 + len(tail)])
    far, near = air(-9, -6, 8.4, 4.6, turn, lie=.85, long=1)
    ghost(name, (body, []), curl(hx, hy - 8, top), face(hx + 2, hy - 3, eyes, mouth),
          hands or [("mitt", hx - 7, hy + 4), hand((hx + 7, hy + 6), (hx + 10, hy + 5), (hx + 12, hy + 3), r=SMALL)],
          dy=lift, behind=far, front=near)


fly("fly1", [(0, -9), (-5, -6), (-9, -4), (-14, -5), (-17, -8)], .93, lift=-1)
fly("fly2", [(1, -9), (-4, -6), (-9, -4), (-13, -2), (-17, -3)], .18, lift=-2, top="up")
fly("fly3", [(1, -9), (-3, -5), (-8, -3), (-12, -4), (-16, -2)], .43, lift=-3)
fly("fly4", [(0, -9), (-5, -5), (-9, -3), (-14, -5), (-17, -5)], .68, lift=-2, top="low")
fly("glide", [(-2, -11), (-7, -8), (-12, -6), (-17, -7)], .93, eyes="glad", mouth="open", lift=-1)
a, b = air(0, -5, 15, 4, .3, long=1), air(0, -6, 15, 5, .8, long=1)
stand("twirl1", h=18, w=20, flare=-1, eyes="shut", top="fwd", mouth="tiny", sway=1, behind=a[0], front=a[1], hands=[])
stand("twirl2", h=25, w=17, flare=-4.5, lobes=1, depth=1.5, eyes="eye", top="high", mouth="open", behind=b[0], front=b[1],
      hands=[hand((-8, -12), (-11, -15), (-12, -18.5)), hand((9, -12), (11.6, -15), (12.6, -18.5))])

# held up by the mouse pointer: the cloth is pinched on top, the hem swings
for n, s in (("dangle1", -1), ("dangle2", 1)):
    ghost(n, cloth(24, 17, trail=-5 * s, phase=.5 + .25 * s, depth=4, dome=.75, power=1.7), curl(0, -24, "pinch"),
          face(0, -17, "eye", "ooh", side=False),
          [("mitt", -7 + s, -9), ("mitt", 3 + s, -9)], dy=-1)

# asleep: melted into a soft heap that rises and falls
for n, h, w, top in (("sleep1", 11, 25, "low"), ("sleep2", 14, 24, "back")):
    stand(n, h=h, w=w, flare=2, depth=2, lobes=4, phase=0, eyes="shut", mouth="tiny" if h == 11 else "ooh", top=top, fx=4, fy=-h + 2, hands=[])

# eating a sweet, and asking for one
def eat(name, bite, bx, by, **o):
    stand(name, hands=[(bite, bx, by, "k"), hand((-7, -6), (-5, -4), (bx - 1, by + 5), r=SMALL), hand((10, -6), (10, -4), (8.6, by + 5), r=SMALL)], **o)
eat("eat1", "sweet", -1, -9, h=22, fy=-18, mouth="oh")
eat("eat2", "bit", -1, -9, h=20, phase=.3, fy=-15, eyes="shut", mouth="tiny")
eat("eat3", "end", 2, -8, h=21, phase=.75, fy=-16, eyes="glad", mouth="smile")
stand("beg1", h=23, eyes="eyeUp", mouth="tiny", top="low", hands=[("paws", -3, -9)])
stand("beg2", h=21, phase=.4, eyes="eyeUp", mouth="ooh", top="back", hands=[("paws", -3, -7)])
p.food("Sweet", "sweet")

p.anim("sit", "sit")
p.anim("blink", "blink")
p.anim("idle2", "hide peek boo sit", 330)
p.anim("front", "front")
p.anim("happy", "glad1 glad2 glad3 glad2", 140)
p.anim("wash", "wash1 wash2 wash1 wash3", 210)
p.anim("walk", "walk1 walk2 walk3 walk4", 130)
p.anim("run", "run1 run2 run3", 90)
p.anim("crouch", "crouch")
p.anim("air", "air")
p.anim("fall", "fall")
p.anim("land", "land")
p.anim("takeoff", "twirl1 twirl2")
p.anim("fly", "fly1 fly2 fly3 fly4", 110)
p.anim("glide", "glide")
p.anim("dangle", "dangle1 dangle2")
p.anim("sleep", "sleep1 sleep2")
p.anim("eat", "eat1 eat2 eat3")
p.anim("beg", "beg1 beg2")

# ---------------------------------------------------------------- 5. the colours
p.colour("white", "White", {"K": "#56628f", "W": "#ffffff", "s": "#dde5f6", "d": "#b9c6e4", "k": "#93a2c9",
                            "e": "#2b2f55", "E": "#6f7fe0", "G": "#ffffff", "H": "#ffffff", "c": "#ffc2d2", "m": "#4a3560", "r": "#ff7d97",
                            "V": "#a9d4ff", "v": "#6fa8ee", "R": "#ff5f8a", "u": "#d13d6b", "Q": "#fff0d6", "q": "#f0c890"})
p.colour("mint", "Mint", {"K": "#2c7566", "W": "#c9f7e4", "s": "#a0e6cd", "d": "#78cdb1", "k": "#55ad93", "e": "#143f3d", "E": "#2fa08c",
                          "c": "#ffb9b4", "m": "#1f4a48", "V": "#c4e6ff", "v": "#4fa8f0"})
p.colour("lilac", "Lilac", {"K": "#5f4596", "W": "#e2d2ff", "s": "#c8b1f5", "d": "#aa90e2", "k": "#8c70c8", "e": "#2e1c55", "E": "#8d5be0",
                            "c": "#ffaed6", "m": "#41266e", "V": "#ffc9ea", "v": "#f27cc4"})
p.colour("blue", "Pale blue", {"K": "#33629c", "W": "#cde8ff", "s": "#a6d2f8", "d": "#80b6e8", "k": "#5f97d0", "e": "#15305c", "E": "#3f86e0",
                               "c": "#ffbccb", "m": "#23406e", "V": "#d3ccff", "v": "#8274ea"})
p.save()
