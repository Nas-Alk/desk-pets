"""The penguin: round, dark back, white belly, orange beak and feet, a scarf. Waddles, slides on its belly,
preens, flies with a little jet pack. Food: a small fish. Model: draw_bunny.py."""
import math
import petlib
from petlib import Pet, W, H, MID, BASE, rows, flip, put, line, load, write

p = Pet("penguin", "Penguin", "Water", "jet pack")

# ---------------------------------------------------------------- 1. the parts
# D back, d its shadow, h its shine, W belly and face, s belly shadow, O beak and feet, o their shadow, E eye,
# S scarf, z its stripes, c cheek, M metal (jet pack), F flame, T t y the fish.  K, the outline, comes by itself.
PARTS = {
    "head": ["....DDDDDDD....",
             "..DDhhDDDDDDD..",
             ".DhhDDDDDDDDDD.",
             ".DhDDWWWDDWWWD.",
             "DDDDWEEEWWEEEWD",
             "DDDDWEWEWWEWEWD",
             "DDDDWEEEWWEEEWD",
             "DDDDWEEEOOEEEWD",
             "dDDDWcWOOOOWcWD",
             "dDDDDWWWooWWWWD",
             ".dDDDDWWWWWWWD.",
             "..ddDDDWWWWDD.."],
    "fhead": ["....DDDDDDD....",
              "..DhhDDDDDDDD..",
              ".DhDDDDDDDDDDD.",
              ".DDWWWDDDWWWDD.",
              "DDWEEEWWWEEEWDD",
              "DDWEWEWWWEWEWDD",
              "DDWEEEWWWEEEWDD",
              "DDWEEEOOOEEEWDD",
              "dDWcWOOOOOWcWDD",
              "dDDWWWoooWWWDDD",
              ".dDDWWWWWWWDDD.",
              "..ddDDWWWDDDD.."],
    "shut": ["WWW", "WWW", "EWE", "WEW"],
    "glad": ["WWW", "WEW", "EWE", "WWW"],
    "up": ["EWE", "EEE", "EEE", "WWW"],                       # the light at the top: it looks up at you
    "open": ["OOOO", ".cc.", ".oo."],                       # the beak open
    "fd": [".DD", "DDD", "DhD", "DhD", "DDD", "DDD", "dDD", "dD."],                       # flipper down
    "fo": ["DD....", "DDDD..", "dDDDDD", ".dDDDD", "...dDD"],                          # out to the side
    "fu": ["DD..", "DDD.", "dDD.", "dDDD", ".DDD", ".dDD", "..DD"],                    # up
    "ff": ["....DD", ".DDDDD", "DDDDDd", ".Dddd."],                                    # forward, over the belly
    "fb": ["...DD", "..DDD", ".DDD.", "DDD..", "dD..."],                               # swept back
    "tail": ["..DD", "dDDD", ".ddD"],
    "tailUp": ["dD..", "dDDD", "..DD"],
    "foot": [".OOO.", "oOOOO"],
    "footUp": ["OOOO.", ".oOOO"],
    "footDown": ["OOO", "oOO", ".oO"],
    "footF": [".OO.", "OOOO"],
    "footBack": ["OO..", "OOOO", ".oOO"],
    "band": [".SSzSSzSSzSSzS.", "SzSSzSSzSSzSSzS"],
    "end": ["SSS", "SSS", "zzz", "SSS", "S.S"],
    "endUp": ["SSSS.", ".SSzS", "..zSS"],
    "flutA": ["SSz....", ".SSSzSS", "...SSSS"],
    "flutB": ["...SSSS", ".SSSzSS", "SSz...."],
    "flutC": ["SzSSSzS", ".SSzSSS"],
    "pack": [".OOOO.", "MMMMMM", "MssMMM", "MsMMMM", "MMMMMM", "dddddd", "MMMMMM", "MMMMMM", ".MMMM.", "..dd.."],
    "flameA": ["OFFO", "OFFO", "OFFO", ".OF.", ".OO.", "..O."],
    "flameB": ["OFFO", "OFFO", ".FO.", ".O.."],
    "flameC": ["OFFO", ".OO."],
    "fish": ["T....TTT..", "TT.TtTtTT.", ".TTTTTTTET", ".tTTTTTTTT", "TT.yyyyy..", "t........."],
    "fishHalf": ["TTyy", "TtTy", "TTTy", ".TT.", "TTTT", "T..t"],
    "fishTail": [".TT.", ".TT.", "TTTT", "T..t"],
    "rub": ["....DDD", "..DDDDD", ".DDDDD.", "DDDDD..", "DDDD...", "dDD...."],         # the flipper at its cheek
    "rubUp": ["....DD.", "...DDDD", "...DDDD", "..DDDD.", ".DDDD..", "DDDDD..", "DDDD...", "dDD...."],
}
for name, r in PARTS.items():
    p.part(name, r)


def egg(w, h, front=False, n=2.5):
    """The round body: dark back on the left, white belly (in the middle when seen from the front)."""
    inside = lambda x, y: 0 <= x < w and 0 <= y < h and abs((x + .5 - w / 2) / (w / 2)) ** n + abs((y + .5 - h / 2) / (h / 2)) ** n <= 1.0
    cx, rx = (w / 2, w / 2 - 3.1) if front else (w / 2 + 1.5, w / 2 - 2.6)
    white = lambda x, y: inside(x, y) and ((x + .5 - cx) / rx) ** 2 + ((y + .5 - h / 2) / (h / 2 + 1.5)) ** 2 <= 1
    out = []
    for y in range(h):
        r = ""
        for x in range(w):
            if not inside(x, y):
                r += "."
            elif white(x, y):
                r += "s" if y >= h * .5 and (not inside(x, y + 1) or (not white(x - 1, y) and y >= h * .6)) else "W"
            else:
                r += "d" if y >= h * .45 and x < w / 2 and (not inside(x - 1, y) or not inside(x, y + 1)) else "D"
        out.append(r)
    return out


def lying(w, h, n=2.5):
    """The body flat on its belly, head end on the right."""
    inside = lambda x, y: 0 <= x < w and 0 <= y < h and abs((x + .5 - w / 2) / (w / 2)) ** n + abs((y + .5 - h / 2) / (h / 2)) ** n <= 1.0
    white = lambda x, y: inside(x, y) and x >= 3 and y + .5 > h * .56 - 2.2 * max(0.0, (x + .5 - w * .6) / (w * .4))
    out = []
    for y in range(h):
        r = ""
        for x in range(w):
            if not inside(x, y):
                r += "."
            elif white(x, y):
                r += "s" if not inside(x, y + 1) else "W"
            else:
                r += "d" if x < w / 3 and y >= h * .4 and (not inside(x - 1, y) or not inside(x, y + 1)) else "D"
        out.append(r)
    return out


# ---------------------------------------------------------------- 2. my own small helpers (frame places: dx, dy)
def G():
    return [["."] * W for _ in range(H)]


def P(g, part, dx, dy, edge=None, mirror=False):
    r = rows(p.parts[part] if isinstance(part, str) else part)
    put(g, flip(r) if mirror else r, MID + dx, BASE - 1 + dy, edge)


def shift_at(k, dy, pivot=0):
    return int(math.floor(k * (pivot - dy) / 10.0 + .5))


def lean(g, k, pivot=0):
    """The whole picture leans: rows above the pivot go k pixels to the right for every 10 rows."""
    if not k:
        return g
    out = G()
    for r in range(H):
        sh = shift_at(k, r - (BASE - 1), pivot)
        for c in range(W):
            if g[r][c] != "." and 0 <= c + sh < W:
                out[r][c + sh] = g[r][c]
    return out


def done(name, g, dy=0, **kw):
    p.frame(name, [(["".join(r) for r in g], -MID, -(BASE - 1))], dy=dy, **kw)


def eyes_on(g, kind, x, y, front=False):
    for ex in ((3, 9) if front else (5, 10)):
        P(g, kind, x + ex, y + 4)


FEET = (("foot", -6, -1), ("foot", 1, -1))


def peng(name, k=0, bw=17, bh=11, lift=0, hx=0, hy=0, eyes=None, beak=None, near="down", far="down", feet=FEET, end="end", endx=0,
         flut=None, tail="tail", pack=False, flame=None, dy=0, extra=(), early=()):
    """The penguin standing, seen a little from the side. k = how much it leans, lift = body above its feet,
    hx, hy = the head moved, near/far = the two flippers, extra = layers on top (after everything)."""
    g = G()
    bot = -2 - lift
    top = bot - bh + 1
    x0 = -(bw // 2)
    if pack:
        P(g, "pack", x0 - 5, top - 1)
        if flame:
            P(g, flame, x0 - 4, top + 9)
    if tail:
        P(g, tail, x0 - 3, bot - 2 - (1 if tail == "tailUp" else 0))
    fx = x0 + bw
    if far == "down":
        P(g, "fd", fx - 1, top + 2, None, True)
    elif far == "out":
        P(g, "fo", fx - 1, top, None, True)
    elif far == "up":
        P(g, "fu", fx - 1, top - 3, None, True)
    elif far == "back":
        P(g, "fb", fx - 3, top + 3, None, False)
    for l in early:
        P(g, *l)
    P(g, egg(bw, bh), x0, top)
    if near == "down":
        P(g, "fd", x0 - 2, top + 2, "d")
    elif near == "out":
        P(g, "fo", x0 - 5, top, "d")
    elif near == "up":
        P(g, "fu", x0 - 3, top - 3, "d")
    elif near == "fwd":
        P(g, "ff", x0 + 2, top + 3, "h")
    elif near == "back":
        P(g, "fb", x0 - 3, top + 3, "d")
    g = lean(g, k)
    sh = shift_at(k, top)
    x, y = -7 + hx + sh, top - 11 + hy
    if flut:
        P(g, flut, sh - 13, top - (3 if flut == "flutA" else 2 if pack else 1))
    P(g, "head", x, y)
    if eyes:
        eyes_on(g, eyes, x, y)
    if beak:
        P(g, beak, x + 7, y + 7)
    P(g, "band", sh - 7, top)
    if end:
        P(g, end, sh + 1 + endx, top + 2 )
    for f in feet:
        P(g, *f)
    for l in extra:
        P(g, l[0], l[1] + x, l[2] + y, *l[3:])
    done(name, g, dy)


def frontv(name, k=0, bw=17, bh=11, lift=0, eyes=None, arms="down", feet=(("footF", -6, -1), ("footF", 3, -1)), end="end", hy=0, dy=0):
    """Seen from the front. k swings the body under the head (for dangle)."""
    g = G()
    bot = -2 - lift
    top = bot - bh + 1
    x0 = -(bw // 2)
    P(g, egg(bw, bh, front=True), x0, top)
    fx = x0 + bw
    if arms == "down":
        P(g, "fd", x0 - 2, top + 2, "d")
        P(g, "fd", fx - 1, top + 2, "d", True)
    elif arms == "out":
        P(g, "fo", x0 - 5, top, "d")
        P(g, "fo", fx - 1, top, "d", True)
    elif arms == "up":
        P(g, "fu", x0 - 3, top - 3, "d")
        P(g, "fu", fx - 1, top - 3, "d", True)
    for f in feet:
        P(g, *f)
    g = lean(g, k, pivot=top - 11)
    P(g, "fhead", -7, top - 11 + hy)
    if eyes:
        eyes_on(g, eyes, -7, top - 11 + hy, True)
    P(g, "band", -7, top)
    if end:
        P(g, end, -5 + shift_at(k, top + 4, top - 11), top + 2 )
    done(name, g, dy)


def lie(name, bh=10, up=0, hy=0, eyes=None, flip_="back", feet=0, flut="flutC", fy=0):
    """Flat on its belly, head on the right: the belly slide and the sleep."""
    g = G()
    top = -(bh - 1) - up
    P(g, "footBack", -16, -6 - up + feet)
    P(g, "footBack", -15, -3 - up - feet)
    P(g, "tailUp", -15, top)
    P(g, lying(22, bh), -13, top)
    if flip_ == "back":
        P(g, [".DDDDDD", "dDDDDD.", ".ddd..."], -6, top + 4, "h")
    elif flip_ == "up":
        P(g, ["DD....", "dDDDD.", ".dDDDD", "...dDD"], -7, top + 1, "h")
    elif flip_ == "down":
        P(g, ["...DD", "..DDD", ".DDD.", "dDD..", "dD..."], -4, top + 4, "h")
    elif flip_ == "rest":
        P(g, ["..DDDD.", "dDDDDDD", ".ddddd."], -5, top + 5, "h")
    x, y = 3, -13 - up + hy
    if flut:
        P(g, flut, x - 7, top - (2 if flut == "flutA" else 1) + fy, "h")
    P(g, "head", x, y)
    if eyes:
        eyes_on(g, eyes, x, y)
    P(g, ["S..", "zS.", "SS.", "SzS", ".SS", ".Sz"], x, y + 6)       # the scarf round its neck, seen from the side
    done(name, g)


# ---------------------------------------------------------------- 3. the frames
peng("sit")
peng("blink", eyes="shut")
peng("shake", near="out", far="out", tail="tailUp", hy=-1)
peng("look", eyes="up", tail="tailUp")
frontv("front")

peng("glad", eyes="glad", near="up", far="up")
peng("hop", eyes="glad", near="out", far="out", dy=-4, end="endUp", feet=(("footDown", -5, -1), ("footDown", 2, -1)), tail="tailUp")
peng("cheer", eyes="glad", near="up", far="up", bw=19, bh=10, hy=1)

# preening: the head goes down to the lifted flipper, eyes shut
peng("wash1", eyes="shut", near=None, hy=1, extra=[("rub", 0, 8, "h")])
peng("wash2", eyes="shut", near=None, hy=2, extra=[("rubUp", 0, 5, "h")], tail="tailUp")
peng("wash3", eyes="glad", near=None, hy=1, extra=[("rubUp", -1, 6, "h")])

# waddle: it leans left, stands, leans right, stands; the lifted foot and the flippers follow
peng("walk1", k=-1, near="out", feet=(("foot", -6, -1), ("footUp", 2, -3)), endx=-1)
peng("walk2", k=0, hy=1, feet=(("foot", -6, -1), ("foot", 2, -1)), tail="tailUp")
peng("walk3", k=1, far="out", feet=(("footUp", -5, -3), ("foot", 1, -1)), endx=1)
peng("walk4", k=0, hy=1, feet=(("foot", -5, -1), ("foot", 1, -1)))

# belly slide
lie("run1", flip_="back", feet=0, flut="flutA")
lie("run2", flip_="up", feet=1, flut="flutC", up=1)
lie("run3", flip_="down", feet=0, flut="flutB")
lie("run4", flip_="back", feet=-1, flut="flutC", up=1)

peng("crouch", bw=19, bh=9, hy=1, near="back", far="down", feet=(("foot", -7, -1), ("foot", 2, -1)))
peng("air", bw=15, bh=13, k=1, near="back", far="back", feet=(("footDown", -6, -1), ("footDown", 0, -1)), lift=1, flut="flutB", end=None)
frontv("fall", arms="up", lift=1, feet=(("footDown", -7, -1), ("footDown", 4, -1)), end="endUp")
peng("land", bw=19, bh=9, hy=2, near="out", far="out", feet=(("foot", -8, -1), ("foot", 3, -1)), tail="tailUp")

# the jet pack
peng("pack", pack=True, near="fwd", tail=None)
peng("ignite", pack=True, flame="flameC", near="fwd", far="out", tail=None, lift=1, eyes="glad",
     feet=(("footDown", -5, -1), ("footDown", 2, -1)))
FLY = dict(pack=True, tail=None, k=1.5, near="fwd", far="out", end=None, dy=-3)
peng("fly1", flame="flameA", flut="flutA", feet=(("footDown", -7, -1), ("footDown", -2, -2)), **FLY)
peng("fly2", flame="flameB", flut="flutC", feet=(("footDown", -7, -2), ("footDown", -2, -1)), **FLY)
peng("fly3", flame="flameA", flut="flutB", feet=(("footDown", -7, -1), ("footDown", -2, -2)), **dict(FLY, dy=-4))
peng("glide", flame="flameC", flut="flutC", feet=(("footBack", -9, -2), ("footBack", -4, -2)), **dict(FLY, k=2))

# held up by the mouse pointer: the head stays, the body swings
for n, k in (("dangle1", -0.8), ("dangle2", 0.8)):
    frontv(n, k=k, bw=15, bh=12, lift=3, arms="out", feet=(("footDown", -5, -4), ("footDown", 2, -4)), dy=-1)

lie("sleep1", bh=9, eyes="shut", flip_="rest", flut=None, hy=2)
lie("sleep2", bh=10, eyes="shut", flip_="rest", flut=None, hy=1)

# a fish: crossways in the beak, then half gone, then only the tail hangs out
peng("eat1", end=None, near="fwd", extra=[("fish", 6, 9, "d"), (["OOOO"], 7, 8)])
peng("eat2", end=None, eyes="shut", hy=-1, near="fwd", extra=[("fishHalf", 7, 10, "d")])
peng("eat3", end=None, eyes="glad", hy=1, extra=[("fishTail", 7, 10, "d")], tail="tailUp")
peng("beg1", eyes="up", beak="open", near="up", far="up", hy=-1, tail="tailUp")
peng("beg2", eyes="up", near="out", far="out")
p.food("Fish", "fish")

# ---------------------------------------------------------------- 4. the moves
p.anim("sit", "sit")
p.anim("blink", "blink")
p.anim("idle2", "shake sit shake look", 240)
p.anim("front", "front")
p.anim("happy", "glad hop glad cheer")
p.anim("wash", "wash1 wash2 wash3 wash2", 210)
p.anim("walk", "walk1 walk2 walk3 walk4", 140)
p.anim("run", "run1 run2 run3 run4", 90)
p.anim("crouch", "crouch")
p.anim("air", "air")
p.anim("fall", "fall")
p.anim("land", "land")
p.anim("takeoff", "pack ignite")
p.anim("fly", "fly1 fly2 fly3 fly2")
p.anim("glide", "glide")
p.anim("dangle", "dangle1 dangle2")
p.anim("sleep", "sleep1 sleep2")
p.anim("eat", "eat1 eat2 eat3", 240)
p.anim("beg", "beg1 beg2", 300)

# ---------------------------------------------------------------- 5. the colours
p.colour("blue", "Blue scarf", {"K": "#5f72a6", "D": "#2c3757", "d": "#1c243c", "h": "#4b5b8a", "W": "#ffffff", "s": "#d3dcee",
                                "O": "#ff9a2e", "o": "#dd6c14", "E": "#131829", "S": "#3d8bff", "z": "#1c57c9", "c": "#ffb3c7",
                                "M": "#8fa6cc", "F": "#ffe66b",
                                "T": "#35c4b5", "t": "#168f8a", "y": "#d8fff2"})
p.colour("red", "Red scarf", {"S": "#f04a4a", "z": "#b3202f"})
p.colour("baby", "Baby", {"K": "#4a5470", "D": "#9aa3b6", "d": "#7c869b", "h": "#bcc4d3", "S": "#ffd23f", "z": "#e09c14", "M": "#7f97c0"})
p.save()
