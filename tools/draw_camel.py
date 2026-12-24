"""The baby camel: one fluffy hump, long lashes, long legs, a soft pale muzzle that is always chewing.
Flies standing on a small flying carpet, eats dates. The bunny's sibling: same canvas, same outline.
Heads, hump and bodies are text pictures; neck, legs, tail and carpet are drawn by the helpers, so they bend in every frame."""
import math
from petlib import Pet, line, rows

p = Pet("camel", "Baby camel", "Farm and desert", "carpet")

# ---------------------------------------------------------------- 1. the parts, as text
# A fur, s its shade, k soft inner line, T fluffy tufts, M pale muzzle, m its shade, D foot pads, e lashes, E eye, G light
SIDE = ["....AAAAAAA......",
        "..AAAAAAAAAA.....",
        ".AAAAAAAAAAAA....",
        "................",
        "................",
        "................",
        "................",
        "AAccAAMMMMMMMMnMM",
        ".AAAAAMkMMMMMMMMM",
        "..AAAAMMkkkkkkkM.",
        "...sAA.mMMMMMm..."]
FACE = ["...AAAAAAAA...",
        ".AAAAAAAAAAAA.",
        "AAAAAAAAAAAAAA",
        "................",
        "................",
        "................",
        "................",
        "AcMMMnMMnMMMcA",
        ".MMMMMMMMMMMM.",
        ".MMMkMMMMkMMM.",
        "..mMMkkkkMMm.."]
# rows 2 to 6 of the head: the eyes, each way of looking, with their lashes flicking up at the outer corners. i = light in the brown
EYES = {
    "head":  [".AeeeAAAAeeeA....", "AeeGEAAAAeGEe....", "eAeEEAAAAeEEAe...", "AAeEiAAAAeEiMMM..", "AAAEEAAMMEEMMMMM."],
    "half":  [".AAAAAAAAAAAA....", "AAAeeAAAAeeAA....", "eeeGEAAAAeGeee...", "AAeEiAAAAeEiMMM..", "AAAEEAAMMEEMMMMM."],
    "shut":  [".AAAAAAAAAAAA....", "AAAAAAAAAAAAA....", "AAAAAAAAAAAAA....", "AeAAAeAAeAAAeMM..", "AAeeeAAMMeeeMMMM."],
    "glad":  [".AAAAAAAAAAAA....", "AeAAAAAAAAAAe....", "AAeeeAAAAeeeA....", "AeAAAeAAeAAAeMM..", "AAAAAAAMMMMMMMMM."],
    "up":    [".AeGGAAAAeGGA....", "AeeGEAAAAeGEe....", "eAeEEAAAAeEEAe...", "AAeEiAAAAeEiMMM..", "AAAEEAAMMEEMMMMM."],
    "wide":  [".AeeeAAAAeeeA....", "AeeGGAAAAeGGe....", "eAeGEAAAAeGEAe...", "AAeEiAAAAeEiMMM..", "AAAEEAAMMEEMMMMM."],
}
EYES_F = {
    "front":     ["AAeeeAAAAeeeAA", "AeeGEAAAAeGEeA", "eAeEEAAAAeEEAe", "AAeEiAMMAeEiAA", "AAAEEMMMMEEAAA"],
    "frontWide": ["AAeeeAAAAeeeAA", "AeeGGAAAAeGGeA", "eAeGEAAAAeGEAe", "AAeEiAMMAeEiAA", "AAAEEMMMMEEAAA"],
    "frontGlad": ["AAAAAAAAAAAAAA", "AeAAAAAAAAAAeA", "AAeeeAAAAeeeAA", "AeAAAeMMeAAAeA", "AAAAAMMMMAAAAA"],
}
for n, r in EYES.items():
    p.part(n, SIDE[:2] + r + SIDE[7:])
for n, r in EYES_F.items():
    p.part(n, FACE[:2] + r + FACE[7:])

PARTS = {
    "ear": ["AA..", "APA.", "APPA", ".AAA"],
    "earLow": ["AAAA.", "APPPA", ".AAAA"],
    "tuft": ["..T.T..", ".TTTTT.", "TTTTTTT", ".T.TT.."],
    # lying down, legs folded under it
    "lie": [".....TTTT..........",
            "....TTTTTT.........",
            "....TTTTTTT........",
            "...TTTTTTTTT.......",
            "..TTTATTATTT.......",
            "..ATAAATAAATA......",
            "..AAAAAAAAAAA......",
            "..AAAAAAAAAAAA.....",
            ".AAAAAAAAAAAAAAAA..",
            "AAAAAAAAAAAAAAAAAA.",
            "AAAAAAAAAAAAAAAAAAA",
            "AAAAAkkkkAAAAAAAAAA",
            "AAAAkAAAAkAAAAkkAAA",
            "sAAAAAAAAAkAAkAAkAA",
            "sssAAAAAAAkAAAAAAAk",
            ".sssDDDDDDkssDDDDD."],
    # on its feet
    "stand": ["......TTTT.......",
              "....TTTTTTT......",
              "...TTTTTTTTT.....",
              "...TTATTATTTT....",
              "..ATAAATAAATA....",
              "..AAAAAAAAAAA....",
              ".AAAAAAAAAAAAAA..",
              "AAAAAAAAAAAAAAAA.",
              "AAAAAAAAAAAAAAAAA",
              "AAAAAAAAAAAAAAAAA",
              "sAAAAAAAAAAAAAAAA",
              "ssAAAAAAAAAAAAAA.",
              ".sssssMMMMMsss..."],
    # from the front: the hump beside the neck, the body with folded knees; hanging: the body and its hump
    "humpSide": ["....TTTT.....", "..TTTTTTTT...", ".TTTTTTTTTT..", ".TTTTTTTTTTT.", "TTTTTTTTTTTT.", "TTATTTATTTATT", "TAAATAAATAAAT", ".AAAAAAAAAAAA", ".AAAAAAAAAAAA", "AAAAAAAAAAAAA", "AAAAAAAAAAAAA", "AAAAAAAAAAAAA"],
    "seat": ["AAAAAAAAAAAAAAAAA...",
             "AAAAAAAAAAAAAAAAAAA.",
             "AAAAAAAAAAAAAAAAAAAA",
             "AAAAAAAAAAAAAAAAAAAA",
             "AAAAAAAAAAAAAAAAAAAA",
             "AAAAkkkkAAAAkkkkAAAA",
             "sAAkAAAAkAAkAAAAkAAs",
             "ssAkAAAAkAAkAAAAkAss",
             ".ssDDDDDDssDDDDDDss."],
    "chest": ["...AAAAAAA...",
              "..AAAAAAAAA..",
              ".AAAAAAAAAAA.",
              "AAAAMMMMMAAAA",
              "AAAMMMMMMMAAA",
              "AAAMMMMMMMAAA",
              "AAAMMMMMMMAAA",
              "sAAAMMMMMAAAs",
              ".ssAAAAAAAss."],
    "humpHang": ["..TTTT", ".TTTTT", "TTTTTT", "TTTTTT", "TTTTTA", ".TTTAA", "..TAAA"],
    "tongue": ["PP", "PP"],
    # the food: a bunch of dates on its golden stalk, U brown, u darker, g the shine
    "dates": ["..LL..LL..", ".L.lLLl.L.", "..YYYYYY..", ".Y..YY..Y.", "UUU.UU.UUU", "UgUKgUKUgU", "UgUKgUKUgU", "UUUKUUKUUU", "UUuKUuKUUu", ".u..uu..u."],
    "date": [".YY.", "UUUU", "gUUU", "gUUU", "UUUu", ".uu."],
    "dateBit": ["U.UU", "gUUU", "UUUu", ".uu."],
    "dateEnd": ["UgU", "Uuu"],
}
for n, r in PARTS.items():
    p.part(n, r)


# ---------------------------------------------------------------- 2. helpers of this file only
def grid(cells, edge=None):
    x0, y0 = min(x for x, _ in cells), min(y for _, y in cells)
    x1, y1 = max(x for x, _ in cells), max(y for _, y in cells)
    return (["".join(cells.get((x, y), ".") for x in range(x0, x1 + 1)) for y in range(y0, y1 + 1)], x0, y0, edge)


def leg(hip, foot, bend=0, far=False, up=False, edge="k"):
    """A long leg: three wide down to the knee, two wide below it, a broad pad. bend moves the knee sideways,
    up: the foot is in the air, its toes point down."""
    (x0, y0), (x1, y1) = hip, foot
    kx, ky = (x0 + x1) / 2 + bend, y0 + (y1 - y0) * .5
    fur, cells = "s" if far else "A", {}
    for (ax, ay), (bx, by), w in (((x0, y0), (kx, ky), 3), ((kx, ky), (x1, y1), 2)):
        n = max(1, int(math.ceil(max(abs(bx - ax), abs(by - ay)))))
        for i in range(n + 1):
            cx, cy = math.floor(ax + (bx - ax) * i / n + .5), math.floor(ay + (by - ay) * i / n + .5)
            for a in range(w):
                cells[(cx + a, cy)] = fur
    for a in range(3):                                      # the knee
        cells[(math.floor(kx + .5) + a, math.floor(ky + .5))] = "k" if far else "s"
    for a in range(3 if up else 4):
        cells[(x1 + a - (0 if up else 1), y1)] = "k" if far else "D"
    if up:
        cells[(x1 + 1, y1 + 1)] = cells[(x1 + 2, y1 + 1)] = "k" if far else "D"
    return grid(cells, None if far else edge)


def shear(part, slope):
    """The body leaning: every column a little higher to the right."""
    r = p.parts[part]
    w, h = len(r[0]), len(r)
    off = [round(slope * (w / 2 - x)) for x in range(w)]
    lo, hi = min(off), max(off)
    g = [["."] * w for _ in range(h + hi - lo)]
    for x in range(w):
        for y in range(h):
            g[y + off[x] - lo][x] = r[y][x]
    return ["".join(q) for q in g], lo


def head(x, y, h="head", ear="up", jaw=0):
    """Layers of ears, head and tuft; x, y = top left corner. jaw: the lower lip slides sideways (chewing)."""
    front = h.startswith("front")
    a, b = ((-3, -1), (13, -1)) if front else ((-2, -1), (10, -2))
    ears = {"up": [("ear", x + a[0], y + a[1], "k"), ("ear", x + b[0], y + b[1], "k", True)],
            "low": [("earLow", x + a[0] - 1, y + a[1] + 2, "k", True), ("earLow", x + b[0], y + b[1] + 2, "k")],
            "flick": [("earLow", x + a[0] - 1, y + a[1] + 1, "k", True), ("ear", x + b[0], y + b[1], "k", True)],
            "back": [("earLow", x + a[0] - 2, y + 1, "k", True), ("earLow", x + 5, y - 2, "k", True)]}[ear]
    ls = ears + [(h, x, y, "k"), ("tuft", x + (4 if front else 4), y - 2)]
    if jaw:
        ls += [(["MMMMMMMMM"], x + 7, y + 9), (["kkkkkk"], x + 8 + jaw, y + 9), (["MMMMMM"], x + 8 + jaw, y + 10), (["mMMMm"], x + 8 + jaw, y + 11)]
    return ls


def neck(*pts, w=6, edge="k"):
    return line(pts, "A", w, edge, True)


def tail(x, y, s=0, t=0):
    """A thin tail with a tuft: s swings it out, t lifts it."""
    ex, ey = x - 2 - s, y + 6 - t
    return [line([(x, y), (x - 1 - s * .6, y + 2 - t * .4), (ex, ey)], "A", 2, None, True), (["TT.", "TTT", "TTT", ".T."], ex - 1, ey)]


# ---------------------------------------------------------------- 3. the frames
def sit(name, hd=(-2, -23), tl=(0, 0), extra=(), dy=0, **o):
    x, y = hd
    p.frame(name, tail(-12, -9, *tl) + [("lie", -13, -15, "k"), neck((1, -5), (4, -9), (x + 3, y + 8))] + head(x, y, **o) + list(extra), dy=dy)


sit("sit")
sit("blink", h="shut")
sit("chew1", h="half", jaw=-2, ear="flick")
sit("chew2", h="half", jaw=2, tl=(1, 2))
sit("chew3", h="half", hd=(-2, -22))


def go(name, legs, body=(-13, -21), hd=(3, -32), tl=(0, 0), slope=0, dy=0, nk=None, carpet=(), extra=(), over=(), low=3, **o):
    """On its feet. legs: near hind, near fore, far hind, far fore, each (foot dx, foot dy, bend[, up])."""
    bx, by = body[0], body[1] - 1                            # the hump is one row more
    b, lo = shear("stand", slope)
    lift = lambda x: round(slope * (8 - x))
    hip = [(bx + 1, by + 10 + lift(1)), (bx + 12, by + 10 + lift(12)), (bx + 4, by + 10 + lift(4)), (bx + 13, by + 10 + lift(14))]
    L = [leg(hip[i], q[:2], q[2], far=i > 1, up=len(q) > 3 and q[3]) for i, q in enumerate(legs)]
    x, y = hd[0], hd[1] + low
    n = nk or [(bx + 14, by + 9 + lift(14)), (bx + 17, by + 6 + lift(17)), (x + 3, y + 8)]
    p.frame(name, list(carpet) + tail(bx, by + 7 + lift(0), *tl) + L[2:] + [(b, bx, by + lo)] + L[:2] + [neck(*n)] + head(x, y, **o) + list(extra),
            dy=dy, over=over)


go("walk1", [(-15, 0, 0), (4, 0, 0), (-8, 0, 1), (-2, 0, -1)], tl=(1, 0))
go("walk2", [(-12, -1, 2, 1), (1, 0, 0), (-9, 0, 0), (3, -2, 2, 1)], hd=(4, -33), tl=(0, 0), body=(-13, -22))
go("walk3", [(-9, 0, 1), (-3, 0, -1), (-12, 0, 0), (6, 0, 0)], tl=(1, 2))
go("walk4", [(-12, 0, 0), (0, -2, 2, 1), (-7, -1, 2, 1), (1, 0, 0)], hd=(4, -33), tl=(2, 1), body=(-13, -22))

go("run1", low=1, legs=[(-18, -3, 1, 1), (9, -3, 1), (-14, -2, 1, 1), (12, -4, 1)], hd=(4, -29), body=(-12, -21), tl=(2, 5), ear="back", slope=.06)
go("run2", low=2, legs=[(-6, 0, 2), (-3, -1, -2, 1), (-3, -1, 2), (0, -2, 2, 1)], hd=(3, -31), body=(-13, -22), tl=(2, 2), ear="back", slope=-.12)
go("run3", [(-16, 0, 1), (4, -4, 3, 1), (-12, 0, 1), (7, -5, 3, 1)], hd=(3, -32), body=(-13, -21), tl=(1, 1), ear="back", slope=.2)

go("crouch", low=1, legs=[(-14, 0, 3), (0, 0, 3), (-9, 0, 3), (4, 0, 3)], hd=(4, -24), body=(-13, -16), tl=(1, 4), h="half")
go("air", [(-16, -1, 1, 1), (4, -8, 3, 1), (-12, -1, 1, 1), (7, -9, 3, 1)], hd=(2, -34), body=(-13, -23), tl=(1, 0), ear="low", slope=.35)
go("fall", [(-17, -3, 0), (4, -2, 0), (-11, -1, 0), (8, -4, 0)], hd=(3, -32), body=(-13, -22), tl=(2, 9), h="wide", ear="low")
go("land", low=1, legs=[(-16, 0, 1), (3, 0, 2), (-10, 0, 2), (7, 0, 2)], hd=(4, -26), body=(-13, -18), tl=(2, 5), h="shut", ear="low")

go("glad1", low=2, legs=[(-14, 0, 2), (0, 0, 2), (-9, 0, 2), (4, 0, 2)], hd=(3, -29), body=(-13, -18), h="glad", tl=(1, 3))
go("glad2", [(-14, 0, 2, 1), (3, -3, 3, 1), (-9, -1, 2, 1), (6, -4, 3, 1)], hd=(3, -32), body=(-13, -21), h="glad", ear="low", tl=(2, 8), slope=.1, dy=-2)

# seen from the front, lying like "sit": the hump looks out beside the neck, the front knees are folded
p.frame("front", [("humpSide", -13, -19), ("seat", -12, -8), neck((1, -9), (1, -13), w=6), (["AAAA"], 0, -5), (["A..A"], 0, -6)] + head(-6, -23, h="front"))

# washing: it turns its long neck round and licks its own hump
def lick(name, x, y, h, tg):
    p.frame(name, tail(-12, -9) + [("lie", -13, -15, "k"), neck((1, -5), (5, -9), (x + 12, y + 8)), ("tongue", x - tg, y + 8, "k"),
            ("ear", x + 14, y - 1, "k", True), ("ear", x + 3, y - 2, "k"), (p.parts[h], x, y, "k", True), ("tuft", x + 6, y - 2)])


lick("wash1", -5, -22, "shut", 1)
lick("wash2", -4, -25, "shut", 0)


# the flying carpet: a soft wave runs through it, gold fringes at both ends
def carpet(phase, y=-2, amp=1.2, x0=-15, x1=15):
    at = lambda x: y + round(amp * math.sin(x * .33 + phase))
    cells = {}
    for x in range(x0, x1 + 1):
        end = x < x0 + 2 or x > x1 - 2
        for r in range(4):
            if end:
                if (x - x0) % 2 == 0 or r == 2:
                    cells[(x, at(x) + r)] = "Y"
            else:
                cells[(x, at(x) + r)] = "Y" if (r == 1 and (x - x0) % 5 in (2, 3, 4)) or (r == 2 and (x - x0) % 5 == 3) else "r" if r == 3 else "R"
    return grid(cells), at


def ride(name, phase, hd=(3, -33), tl=(1, 2), body=(-13, -22), feet=(-12, 0, -8, 4), **o):
    c, at = carpet(phase)
    f = [(x, at(x) - 1, b) for x, b in zip(feet, (1, 1, 1, 1))]
    go(name, f, body=body, hd=hd, tl=tl, carpet=[c], dy=-1, **o)


c1, _ = carpet(0, y=-2, amp=0)
go("up1", [(-13, -3, 2), (0, -3, 2), (-8, -3, 2), (4, -3, 2)], body=(-13, -20), hd=(3, -30), carpet=[c1], h="half", dy=-1)
ride("up2", 2.2, ear="low", h="wide", tl=(1, 4))
ride("fly1", 0)
ride("fly2", 1.6, hd=(3, -32), tl=(2, 4), body=(-13, -21), ear="low")
ride("fly3", 3.2, tl=(2, 5))
ride("fly4", 4.8, hd=(3, -32), tl=(2, 3), body=(-13, -21), ear="low")
ride("glide", .8, h="glad", tl=(2, 4), ear="back")

# held up by the mouse pointer: the long legs swing
for n, s in (("dangle1", -1), ("dangle2", 1)):
    p.frame(n, [leg((x + s, -9), (x + 3 * s, -1), 0, far=True, up=True) for x in (-4, 1)]
            + [("humpHang", -11 + s, -15), ("chest", -7 + s, -15, "k")] + [leg((x + s, -9), (x + 4 * s, -2), 0, up=True) for x in (-7, 3)]
            + [neck((s, -13), (0, -18), w=5, edge="s")] + head(-7, -30, h="frontWide", ear="low" if s > 0 else "up"))

# asleep: the long neck lies flat, the chin on the ground, the hump goes up and down
for n, up in (("sleep1", 0), ("sleep2", 2)):
    r = p.parts["lie"]
    p.frame(n, tail(-14, -9) + [(r[:9] + r[8:9] * up + r[9:], -16, -15 - up), neck((-1, -4), (4, -5))] + head(3, -10, h="shut", ear="low"))

# eating a date, and asking for one
sit("eat1", h="head", extra=[("date", 12, -15, "K")])
sit("eat2", h="glad", hd=(-2, -22), jaw=-1, extra=[("dateBit", 12, -13, "K")])
sit("eat3", h="half", jaw=1, extra=[("dateEnd", 12, -14, "K")], tl=(1, 3))


def beg(name, y, arm, pad, tl=(0, 0), **o):
    """The neck stretched, looking up, one foreleg out: the pad hangs down, then it waves."""
    x = -2
    p.frame(name, tail(-12, -9, *tl) + [("lie", -13, -15, "k"), neck((1, -5), (4, -9), (x + 4, y + 8)), line(arm[:2], "A", 3, "k"), line(arm[1:], "A", 2),
            (["DDD", "DDD"], *pad)] + head(x, y, h="up", **o) + [("tongue", x + 11, y + 10, "k")])


beg("beg1", -26, [(5, -5), (10, -7), (13, -4)], (12, -3))
beg("beg2", -25, [(5, -5), (10, -7), (13, -11)], (13, -13), ear="low", tl=(1, 3))
p.food("Dates", "dates")

# ---------------------------------------------------------------- 4. which frames make which move
p.anim("sit", "sit")
p.anim("blink", "blink")
p.anim("idle2", "chew1 chew3 chew2 chew3", 240)
p.anim("front", "front")
p.anim("happy", "glad1 glad2", 170)
p.anim("wash", "wash1 wash2", 260)
p.anim("walk", "walk1 walk2 walk3 walk4", 130)
p.anim("run", "run1 run2 run3", 95)
p.anim("crouch", "crouch")
p.anim("air", "air")
p.anim("fall", "fall")
p.anim("land", "land")
p.anim("takeoff", "up1 up2")
p.anim("fly", "fly1 fly2 fly3 fly4", 120)
p.anim("glide", "glide")
p.anim("dangle", "dangle1 dangle2")
p.anim("sleep", "sleep1 sleep2")
p.anim("eat", "eat1 eat2 eat3", 200)
p.anim("beg", "beg1 beg2")

# ---------------------------------------------------------------- 5. the colours
p.colour("sand", "Sand", {"K": "#7a4a24", "A": "#eec488", "s": "#d9a566", "k": "#b97f45", "T": "#bd7c3e", "M": "#fdeccf", "m": "#e6c79a",
                          "E": "#6e3a18", "i": "#a8672e", "e": "#2e1a12", "G": "#ffffff", "n": "#8a5230", "c": "#f6a893", "P": "#f7a9a0", "D": "#9c6434", "L": "#5dbb4c", "l": "#2f8a3a",
                          "R": "#d8344f", "r": "#a11f3c", "Y": "#ffcf4a", "U": "#a3431c", "u": "#742a10", "g": "#ffb878"})
p.colour("white", "White", {"K": "#7d6f78", "A": "#fdf9f2", "s": "#e6dcd2", "k": "#c2b3ac", "T": "#e3cfae", "M": "#ffffff", "m": "#e6dcd2",
                            "E": "#6e3a18", "i": "#a8672e", "e": "#3a2a2c", "n": "#a07a72", "c": "#ffc4c4", "P": "#ffb3bd", "D": "#b8a08e"})
p.colour("brown", "Brown", {"K": "#5c321a", "A": "#b27040", "s": "#8f552c", "k": "#6e3f1f", "T": "#78431f", "M": "#ecc79a", "m": "#cfa273",
                            "E": "#47230c", "i": "#7d4519", "e": "#1d0f08", "n": "#6e3b1e", "c": "#dd8468", "P": "#ee9f8c", "D": "#55301a"})
p.colour("dark", "Dark", {"K": "#a58d86", "A": "#705a54", "s": "#5c4945", "k": "#94796f", "T": "#3d2f30", "M": "#c4a795", "m": "#a08372",
                          "E": "#d07f2c", "i": "#ffb44d", "e": "#140d0e", "n": "#4a3230", "c": "#a8655c", "P": "#cf8a84", "D": "#3d2f30"})
p.save()
