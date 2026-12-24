"""The parrot: a hooked beak, a red-tipped crest it raises when it is excited, a long tail in three colours. Flies on its own
wings, eats a cracker out of its foot. The bunny's sibling: same canvas, same outline. The tail is drawn along a line
by tail(), so it can bend in every frame; everything else is a text picture."""
import math
from petlib import Pet, combine, flip, recolour

p = Pet("parrot", "Parrot", "Birds", "wings")

# 1. The parts. A feathers, h light belly, s soft shadow, d/k inner lines, W white face, w its shade, O/o/q the beak
#    (light, hook, lower half), E/e eye, G the light in it, R crest, Y/y and T/t the wing and tail bands, F/f feet, C/c cracker.
P = {
    "head":   ["....AAAAAA....", "..AAAAAAhhAA..", ".AAWWAAAAWWhA.", "AAWWWWAAWWWWA.", "AWWWWWWAWWWWWA", "AWWWWWWWWWWWWA", "AWWWWWWWWWWWWA",
               "AAWWWWWWWWWWWA", "AAAWWWWWWWWWA.", "sAAAAAAAAAAAA.", ".sAAAAAAAAAA..", "..ssAAAAAA...."],
    "headF":  ["....AAAAAA....", "..AAAAAAhhAA..", ".AAWWAAAAWWAA.", "AAWWWWAAWWWWAA", "AWWWWWAAWWWWWA", "AWWWWWWWWWWWWA", "AWWWWWWWWWWWWA",
               "AWWWWWWWWWWWWA", "AAWWWWWWWWWWAA", "sAAAWWWWWWAAAs", ".sAAAAAAAAAAs.", "..ssAAAAAAss.."],
    "headU":  ["....AAAAAA....", "..AWWWAAWWWA..", ".AWWWWAAWWWWA.", "AAWWWWAAWWWWAA", "AWWWWWAAWWWWWA", "AWWWWWWWWWWWWA", "AWWWWWWWWWWWWA",
               "AWWWWWWWWWWWWA", "AAWWWWWWWWWWAA", "sAAAWWWWWWAAAs", ".sAAAAAAAAAAs.", "..ssAAAAAAss.."],
    "open":   ["EEE", "EGE", "EEe", "Eee"],
    "up":     ["EEE", "EGE", "EEe", "eee"],
    "shut":   ["WWW", "WWW", "EWE", "WEW"],
    "glad":   ["WWW", "WEW", "EWE", "WWW"],
    "beak":   ["..iiOO.", ".iOOOOO", "OOOOOOO", "OOOOOOo", ".qqqOOo", "..qq.oo", ".....o."],
    "beakOpen": ["..iiOO.", ".iOOOOO", "OOOOOOO", "OOOOOOo", ".rrrOOo", ".rrr.oo", "qqqq.o.", ".qqq..."],
    "beakF":  [".iiOO.", "iOOOOO", "OOOOOO", "OOOOOO", "oOOOOo", ".oOOo.", "..oo.."],
    "beakFOpen": [".iiOO.", "iOOOOO", "OOOOOO", "oOOOOo", "roOOor", "rroorr", ".qqqq."],
    # the crest: short green plumes swept back with red tips; low on the head, all red it is a rooster's comb
    "crest":     ["...........", "...........", "...........", ".RR........", "..RRA......", "RR.AAA.....", ".RRAAAAAA.."],
    "crestUp":   ["...........", "..RR.......", "..RRR.RR...", "RR.RA.RRR..", "RRRAA.AAA..", ".RAAAAAAA..", "...AAAAAA.."],
    "crestHalf": ["...........", "...........", "..RR.......", "...RR.RR...", "RR.AA.RA...", ".RRAAAAA...", "...AAAAAA.."],
    "crestBack": ["...........", "...........", "...........", "...........", "RR.........", ".RRRAA.....", "RRRAAAAAA.."],
    "body":   ["....AAAAAA...", "..AAAAAAAAA..", ".AAAAAAAAhhA.", "AAAAAAAAhhhhA", "AAAAAAAhhhhhA", "AAAAAAAhhhhhh", "AAAAAAAhhhhhh",
               "sAAAAAAhhhhhh", "sAAAAAAhhhhhA", ".sAAAAAAhhhA.", "..ssAAAAAAA..", "....ssss....."],
    "puff":   [".....AAAAAA....", "...AAAAAAAAAA..", "..AAAAAAAAAhhA.", ".AAAAAAAAAhhhhA", "AAAAAAAAAhhhhhA", "AAAAAAAAAhhhhhh", "AAAAAAAAAhhhhhh",
               "sAAAAAAAAhhhhhA", ".ssAAAAAAAhhhA.", "...sssAAAAAAA.."],
    "bodyF":  ["...AAAAAAA...", ".AAAAAAAAAAA.", "AAAAhhhhhAAAA", "AAAhhhhhhhAAA", "AAAhhhhhhhAAA", "AAAhhhhhhhAAA", "AAAhhhhhhhAAA",
               "sAAhhhhhhhAAs", "sAAAhhhhhAAAs", ".sAAAhhhAAAs.", "...sAAAAAs..."],
    "hang":   ["...AAAAA...", "..AAAAAAA..", ".AAhhhhhAA.", ".AhhhhhhhA.", ".AhhhhhhhA.", "AAhhhhhhhAA", "AAhhhhhhhAA", "AAhhhhhhhAA",
               "sAAhhhhhAAs", ".sAAhhhAAs.", "..sAAAAAs..", "....sss...."],
    "long":   ["....AAAAAAAA...", "..AAAAAAAAAAAA.", ".AAAAAAAAAAAAAA", "AAAAAAAAAAAAAhh", "AAAAAAAAAAAhhhh", ".AAAAAAhhhhhhhh", "..sAAhhhhhhhhh.",
               "....ssshhhhs..."],
    "wing":   ["....AAAA.", "..AAAAAAA", ".AAAAAAAA", ".AAAAAAAk", "YYYAAAAk.", "YYYYYYAk.", "TTYYYYk..", "TTTTTk...", "TTTTk....", ".TT......"],
    "wingUp": ["..TT.........", ".TTTT........", "TTTTTT.......", "tTTTTTY......", ".tTTTYYA.....", "TTtTTYYAA....", "TTTtTYYYAA...", ".tTTtTYYAAA..",
               "..tTTTYYYAAA.", ".TTtTTTYYAAAA", ".tTTTtTYYYAAA", "..ttTTTTYYAAA", "....ttTTYYYAA", "......ttTYYA.", ".........YA.."],
    "wingMid": ["....TTTTTYYAA...", ".TTTTTTTTTYYAAA.", "TTTTTTTTTTYYAAAA", ".tttTTTTTTTYYAAA", "..TTTttTTTTYYYAA", "...ttTTTtTTTYYA.", ".....ttTTTTTYY..",
                ".......tttTT...."],
    "wingGlide": ["TTT.............", "TTTTTT..........", ".TTTTTTTYY......", "..tTTTTTTYYAA...", "TTTttTTTTTYYAAA.", ".TTTTTtTTTTYYAAA", "...tTTTTTTTYYAAA",
                  ".....TTTTTTYYAA.", ".......tTTYY...."],
    "wingDown": ["......AAAA.", "....AAAAAAA", "...AAAAAAAA", "...YYAAAAAA", "..YYYYYAAA.", "..TTYYYYY..", ".TTTTTYYY..", ".TTtTTTT...", "TTTtTTTt...",
                 "TTtTTTt....", "tTtTtt.....", ".t.tt......"],
    "wingHalf": ["....AAAAA.", "..AAAAAAAA", ".YYAAAAAAA", "YYYYYAAAA.", "TTTYYYYA..", "TTTTTTYY..", ".tTTTTT...", "..ttT....."],
    "wingSide": ["..AA", ".AAA", "AAAA", "AAAA", "YYYA", "TTYY", "TTT.", "TT..", "T..."],
    "wingSpread": ["TT........", "TTTT......", "tTTTYY....", "TtTTTYYAA.", "TTtTTYYAAA", ".tTTTTYYAA", "..ttTTTYYA", "....ttTTY."],
    "wingBeg": ["....AA", "..AAAA", "YYYAAA", "TTYYYA", "TTTYY.", ".TTT.."],
    "leg":    [".FF..", ".FF..", "FFFFF"],
    "legLift": [".FF..", ".FFF.", "FF.F."],
    "legBack": ["...FF", "..FF.", "FFF.."],
    "legFwd": ["FF....", ".FF...", ".FFFFF"],
    "legTuck": ["..FF", "FFFF", "F.F."],
    "legTrail": ["..FF", "FFFF", "FF.."],
    "foot":   [".FFF.", "fFFFF"],
    "footF":  [".FF.", "FFFF"],
    "legHang": [".ff.", ".ff.", "FFFF", "F.FF"],
    "claw":   ["FFF.", ".fFF", "..ff"],
    "cracker": [".CC.CC.CC.", "CCCCCCCCCC", "CCcCCCCcCC", ".CCCCCCCC.", "CCCCccCCCC", "CCCCccCCCC", ".CCCCCCCC.", "CCcCCCCcCC", "cCCCCCCCCc", ".cc.cc.cc."],
    "snack":  [".CC.CC.", "CCCCCCC", "CCcCcCC", ".CCCCC.", "CCcCcCC", "cCCCCCc", ".cc.cc."],
    "snackBit": [".....C.", "..C.CCC", "CCcCcCC", ".CCCCC.", "CCcCcCC", "cCCCCCc", ".cc.cc."],
    "snackEnd": ["....CC.", ".CCCCC.", "CCcCcCC", "cCCCCCc", ".cc.cc."],
}
for name, r in P.items():
    P[name] = p.part(name, r)
for name in ("wingUp", "wingMid", "wingGlide", "wingDown", "wingHalf", "leg", "legLift", "legBack", "legFwd", "legTuck", "legTrail"):
    P[name + "Far"] = p.part(name + "Far", recolour(P[name], {"A": "s", "T": "t", "Y": "y", "F": "f"}))


# 2. Helpers: the tail along a line, and the head as one part so it can also look the other way.
def tail(pts, radii=(2.5, 2.5, 2.4, 2.0, 1.2), floor=0, edge="k"):
    """The long tail from the body to its tip: feathers, then blue, red along its under side, a yellow tip."""
    pts = [(float(a), float(b)) for a, b in pts]
    get, c = (lambda i: pts[min(max(i, 0), len(pts) - 1)]), []
    for i in range(len(pts) - 1):
        a, b, e, d = get(i - 1), get(i), get(i + 1), get(i + 2)
        for k in range(14):
            t = k / 14
            c.append(tuple(.5 * (2 * b[j] + (e[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * e[j] - d[j]) * t * t
                                 + (3 * b[j] - a[j] - 3 * e[j] + d[j]) * t ** 3) for j in (0, 1)))
    c.append(pts[-1])
    m, cell = len(c) - 1, {}
    for i, (x, y) in enumerate(c):
        t = i / m
        f = t * (len(radii) - 1)
        j = min(int(f), len(radii) - 2)
        r = radii[j] + (radii[j + 1] - radii[j]) * (f - j)
        (x1, y1), (x2, y2) = c[max(i - 1, 0)], c[min(i + 1, m)]
        n = math.hypot(x2 - x1, y2 - y1) or 1
        for py in range(int(y - r - 2), int(y + r + 3)):
            for px in range(int(x - r - 2), int(x + r + 3)):
                d = ((px - x) ** 2 + (py - y) ** 2) / (r * r + .25)
                if d <= 1 and py <= floor and ((px, py) not in cell or d < cell[(px, py)][0]):
                    cell[(px, py)] = (d, t, ((x2 - x1) * (py - y) - (y2 - y1) * (px - x)) / n)
    out = {}
    for q, (d, t, side) in cell.items():
        out[q] = "A" if t < .22 else "Y" if t > .82 else "R" if side < -.6 else "T"
    xs, ys = [x for x, _ in out], [y for _, y in out]
    return (["".join(out.get((x, y), ".") for x in range(min(xs), max(xs) + 1)) for y in range(min(ys), max(ys) + 1)], min(xs), min(ys), edge)


def head(kind="side", eyes="open", beak="shut", crest="crest", back=False, tilt=0):
    """6 rows of crest room above the head. tilt: the eyes and the beak that many rows higher."""
    f = kind == "front"
    ls = [(P[crest], 2 if f else 1, 0), (P["headU" if f and eyes == "up" else "headF" if f else "head"], 0, 6)]
    ls += [(P[eyes], x, 9 - tilt) for x in ((3, 8) if f else (3, 9))]
    b = {"shut": "beakF", "open": "beakFOpen"}[beak] if f else {"shut": "beak", "open": "beakOpen"}[beak]
    ls.append((P[b], 4 if f else 9, (14 if f else 13) - tilt, "d"))
    h = combine(ls)
    return flip(h) if back else h


T_SIT = [(-5, -4), (-10, -3), (-14, -2), (-18, -1)]
T_UP = [(-5, -4), (-10, -4), (-14, -5), (-18, -8)]
T_LOW = [(-5, -4), (-9, -2), (-14, -1), (-18, -1)]


def bird(name, body=(-8, -12), hd=(-6, -23), tl=T_SIT, wing=("wing", -3, 2), far=(), near=(), behind=(), over=(), b="body", back=False,
         dx=2, dy=0, **face):
    """body, hd: top left corners in frame places; wing is counted from the body. Far legs go behind, near ones in front."""
    bx, by = body
    ls = list(behind) + [tail(tl)] + list(far) + [(b, bx, by, "k")] + list(near)
    if wing:
        ls.append((wing[0], bx + wing[1], by + wing[2], "k"))
    ls.append((head(back=back, **face), hd[0] - (2 if back else 0), hd[1] - 6, "d"))
    p.frame(name, ls + list(over), dx=dx, dy=dy)


FEET = [("foot", 2, -1, "k"), ("foot", -2, -1, "k")]


def sit(name, **o):
    o.setdefault("near", FEET)
    bird(name, **o)


# 3. The frames.
sit("sit")
sit("blink", eyes="shut")
# idle2: it dances. The crest goes up, the head bobs forward and down, then back and up.
sit("dance1", hd=(-4, -21), crest="crestUp", tl=T_UP)
sit("dance2", hd=(-8, -24), crest="crestHalf", tl=T_LOW)
sit("dance3", hd=(-4, -21), crest="crestUp", eyes="glad", beak="open", tl=T_UP)
# happy: a hop with the wings open
sit("glad", eyes="glad", beak="open", crest="crestUp")
sit("hop1", eyes="glad", beak="open", crest="crestUp", wing=("wingUp", -9, -9), behind=[("wingUpFar", -14, -23)], tl=T_LOW,
    near=[("legLift", 1, -1, "k"), ("legLift", -4, -1, "k")], dy=-4)
sit("hop2", eyes="glad", beak="open", crest="crestHalf", wing=("wingHalf", -5, 2), tl=T_UP,
    near=[("legLift", 1, -1, "k"), ("legLift", -4, -1, "k")], dy=-3)
# wash: it looks over its back and combs its wing with the beak
sit("wash1", hd=(-6, -21), back=True, eyes="shut", crest="crestHalf")
sit("wash2", hd=(-7, -19), back=True, eyes="shut", beak="open", crest="crestBack", wing=("wingHalf", -4, 2), tl=T_UP)

FRONTFEET = [("footF", -6, -1, "k"), ("footF", 1, -1, "k")]


def front(name, hd=(-8, -22), body=(-7, -11), wings="wingSide", wx=1, wy=1, feet=FRONTFEET, b="bodyF", tl=None, dx=0, dy=0, over=(), **face):
    bx, by = body
    w = P[wings]
    ls = [tail(tl, floor=2)] if tl else []
    ls += [(b, bx, by, "k")] + list(feet)
    ls += [(w, bx + wx - len(w[0]) + 1, by + wy, "k"), (flip(w), bx + len(P[b][0]) - wx - 1, by + wy, "k")]
    ls.append((head("front", **face), hd[0], hd[1] - 6, "d"))
    p.frame(name, ls + list(over), dx=dx, dy=dy)


front("front", tl=[(-3, -4), (-8, -3), (-13, -1)])
front("fall", wings="wingSpread", wx=1, wy=-2, crest="crestUp", beak="open", hd=(-8, -29), body=(-7, -18),
      feet=[("legHang", -6, -8, "k"), ("legHang", 2, -8, "k", True)], tl=[(0, -9), (-1, -4), (-3, 0)])
front("beg1", eyes="up", beak="open", tilt=1, crest="crestUp", wings="wingBeg", hd=(-8, -23), tl=[(-3, -4), (-8, -3), (-13, -1)])
front("beg2", eyes="up", beak="shut", tilt=1, crest="crestHalf", hd=(-7, -21), tl=[(-3, -4), (-8, -2), (-12, -2)])
for n, s in (("dangle1", -1), ("dangle2", 1)):
    front(n, hd=(-8, -29), body=(-6 + s, -19), b="hang", crest="crestUp" if s > 0 else "crest", beak="open" if s > 0 else "shut",
          wings="wingSpread" if s > 0 else "wingSide", wx=1, wy=-1 if s > 0 else 2,
          feet=[("legHang", -4 + 2 * s, -8, "k"), ("legHang", 1 + 2 * s, -8, "k", True)], tl=[(s, -9), (3 * s, -4), (6 * s, 0)])

# walk: a parrot waddle. One foot after the other, the head pushes forward and waits, the long tail sways.
W1, W2 = [(-6, -7), (-11, -5), (-15, -4), (-19, -2)], [(-6, -7), (-11, -7), (-15, -7), (-19, -7)]
W3 = [(-6, -7), (-11, -6), (-15, -6), (-19, -5)]
bird("walk1", body=(-8, -14), hd=(-4, -24), tl=W1, far=[("legBackFar", -9, -2)], near=[("legFwd", 0, -2, "k")])
bird("walk2", body=(-8, -15), hd=(-6, -26), tl=W3, far=[("legTuckFar", -6, -3)], near=[("leg", -2, -2, "k")])
bird("walk3", body=(-8, -14), hd=(-4, -24), tl=W2, far=[("legFwdFar", 1, -2)], near=[("legBack", -9, -2, "k")])
bird("walk4", body=(-8, -15), hd=(-6, -26), tl=W3, far=[("legFar", -1, -2)], near=[("legTuck", -6, -4, "k")])
# run: leaning forward, wings half open
R1, R2 = [(-7, -8), (-12, -9), (-16, -9), (-19, -11)], [(-7, -9), (-12, -8), (-16, -7), (-19, -5)]
bird("run1", b="long", body=(-9, -11), hd=(-2, -22), tl=R1, wing=("wingHalf", -2, 1), crest="crestBack", far=[("legBackFar", -12, -2)],
     near=[("legFwd", 1, -2, "k")], dx=1)
bird("run2", b="long", body=(-9, -13), hd=(-2, -24), tl=R2, wing=("wingMid", -9, -1), crest="crestBack", far=[("legTuckFar", -2, -5)],
     near=[("legTuck", -6, -5, "k")], dx=1)
bird("run3", b="long", body=(-9, -11), hd=(-2, -22), tl=R2, wing=("wingHalf", -4, -1), crest="crestBack", far=[("legFwdFar", 2, -2)],
     near=[("legBack", -12, -2, "k")], dx=1)
# jump
sit("crouch", b="puff", body=(-9, -10), hd=(-4, -18), crest="crestBack", tl=T_UP, wing=("wingHalf", -3, 1))
bird("air", body=(-8, -15), hd=(-4, -27), crest="crestBack", tl=[(-5, -7), (-9, -4), (-12, -2), (-16, 0)], wing=("wingDown", -3, 2),
     near=[("legTuck", 1, -5, "k"), ("legTuck", -4, -5, "k")])
sit("land", b="puff", body=(-9, -10), hd=(-5, -19), crest="crestUp", tl=T_UP, wing=("wingMid", -9, -1))


# fly: the body lies flat, the tail streams behind, the feet are tucked in
def fly(name, wing, far, near, tl, dy=0, crest="crestBack", **face):
    bird(name, b="long", body=(-8, -14), hd=(-1, -23), wing=None, behind=[(wing + "Far", far[0], far[1])], over=[(wing, near[0], near[1], "k")],
         tl=tl, near=[("legTrail", -8, -7, "k"), ("legTrail", -4, -7, "k")], crest=crest, dx=1, dy=dy, **face)


F1, F2, F3 = [(-6, -11), (-11, -10), (-16, -8), (-19, -5)], [(-6, -11), (-11, -10), (-16, -8), (-19, -6)], [(-6, -11), (-11, -11), (-16, -12), (-19, -14)]
sit("bud", wing=("wingHalf", -5, 1), crest="crestHalf", tl=T_UP)
sit("open", wing=("wingUp", -9, -9), behind=[("wingUpFar", -13, -24)], crest="crestUp", hd=(-5, -24), tl=T_LOW)
fly("fly1", "wingUp", (-9, -28), (-14, -26), F1)
fly("fly2", "wingMid", (-10, -22), (-17, -18), F2, dy=-1)
fly("fly3", "wingDown", (-1, -9), (-9, -11), F3, dy=-2)
fly("glide", "wingGlide", (-11, -24), (-17, -19), F2, eyes="glad")
# sleep: a warm ball of feathers, the head sunk in
for n, up in (("sleep1", 0), ("sleep2", 2)):
    P["puff" + n] = p.part("puff" + n, P["puff"][:6] + [P["puff"][5]] * up + P["puff"][6:])     # taller when it breathes in
    sit(n, b="puff" + n, body=(-9, -9 - up), hd=(-4, -15 - up), eyes="shut", crest="crestBack", tl=T_LOW, wing=("wingHalf", -2, 2),
        near=[("foot", 2, -1, "k")])
# eat: it holds the cracker in its foot, like real parrots do
def eat(name, bite, y, hd=(-6, -23), **o):
    top = y + 7 - len(P[bite])
    sit(name, hd=hd, near=[("foot", -2, -1, "k")], over=[(bite, 8, top, "K"), ("claw", 5, y + 5, "k")], **o)
eat("eat1", "snack", -13, beak="open")
eat("eat2", "snackBit", -12, hd=(-5, -21), eyes="shut", crest="crestHalf")
eat("eat3", "snackEnd", -13, hd=(-5, -21), eyes="glad", crest="crestUp", tl=T_UP)
p.food("Cracker", "cracker")

# 4. Which frames make which move.
for a, f, ms in (("sit", "sit", None), ("blink", "blink", None), ("idle2", "dance1 dance2 dance3 dance2", 210), ("front", "front", None),
                 ("happy", "glad hop1 hop2 hop1", 130), ("wash", "wash1 wash2", 230), ("walk", "walk1 walk2 walk3 walk4", 130),
                 ("run", "run1 run2 run3", 90), ("crouch", "crouch", None), ("air", "air", None), ("fall", "fall", None), ("land", "land", None),
                 ("takeoff", "bud open", None), ("fly", "fly1 fly2 fly3 fly2", 85), ("glide", "glide", None),
                 ("dangle", "dangle1 dangle2", None), ("sleep", "sleep1 sleep2", None), ("eat", "eat1 eat2 eat3", 230), ("beg", "beg1 beg2", None)):
    p.anim(a, f, ms)

# 5. The colours. The eyes, the face, the beak and the cracker stay as they are.
p.colour("green", "Green", {"K": "#226b40", "A": "#4cc552", "h": "#c5ee7a", "s": "#35a548", "d": "#2f9243", "k": "#27803c", "W": "#fdfbf0",
                            "O": "#ffb53a", "i": "#ffd98a", "o": "#d9772a", "q": "#7a4630", "r": "#f2718f", "E": "#1f1a22", "e": "#5a4a52", "G": "#ffffff",
                            "R": "#ff5548", "Y": "#ffd843", "y": "#d9a92c", "T": "#3a86f0", "t": "#2560c4", "F": "#f0a07a", "f": "#b9623f",
                            "C": "#f4cd7e", "c": "#c98f42"})
p.colour("red", "Red", {"K": "#8c2430", "A": "#f04a44", "h": "#ff9a78", "s": "#d03540", "d": "#b92d38", "k": "#a02532", "R": "#ffb52e"})
p.colour("blue", "Blue", {"K": "#274d99", "A": "#3f9bf5", "h": "#ffd95a", "s": "#2c7fd8", "d": "#256fc2", "k": "#205fa9", "R": "#ffc93a",
                          "T": "#3f55cf", "t": "#2f3f9f", "Y": "#7fe0e8", "y": "#55b4c4"})
p.colour("yellow", "Yellow", {"K": "#8a5a1e", "A": "#ffdc4a", "h": "#fff3ac", "s": "#f5bd34", "d": "#e0a42a", "k": "#c98a20", "R": "#ff7d3a",
                              "T": "#3fb56a", "t": "#2b8f52", "Y": "#ffa53a", "y": "#d9822a", "O": "#8d93a8", "i": "#b9bfd0", "o": "#666c84", "q": "#4a4f64"})
p.save()
