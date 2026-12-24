"""The raccoon: dark eye mask, round ears, ringed fluffy tail, clever hands. Flies with an umbrella, eats a cookie.
Letters: A fur, s fur shadow, d soft inner line, M the dark (mask, rings, hands, feet, nose, cookie chips), W white,
T light fur (belly, light rings, shadow of the white), b/B/G eye, P inside of the ear, C umbrella (with W), O/o cookie.
"""
import math
import petlib
from petlib import Pet, ANIMS, line, combine, flip, recolour, load, write

p = Pet("raccoon", "Raccoon", "Forest", "umbrella")

# ------------------------------------------------------------------ 1. parts as text
PARTS = {
    # the head seen a little from the side (it looks right) and from the front
    "head": ["....AAAAAAAAA...",
             "..AAAAAAAAAAAAA.",
             ".AAAAAAAAAAAAAAA",
             ".AAWWWWAAAWWWWAA",
             "AAMMbbbMAMMbbbMA",
             "AMMMbGBMAMMbGBMM",
             "WMMMbBBMWMMbBBMM",
             "WWMMBBBWWWMBBBMW",
             "TWWWMMWWMMWWMMWW",
             ".TWWWWWWWWWWWWW.",
             "...TTWWWWWWWTT.."],
    "front": ["...AAAAAAAAAA...",
              ".AAAAAAAAAAAAAA.",
              "AAAAAAAAAAAAAAAA",
              "AAWWWWAAAAWWWWAA",
              "AMMbbbMAAMbbbMMA",
              "MMMbGBMAAMbGBMMM",
              "MMMbBBMWWMbBBMMM",
              "WMMBBBWWWWBBBMMW",
              "WWWMMWWMMWWMMWWW",
              ".TWWWWWWWWWWWWT.",
              "...TTWWWWWWTT..."],
    # it looks up at you: the face sits one row higher, more chin, a bigger light in the eye
    "headUp": ["....AAAAAAAAA...",
               "..AAAAAAAAAAAAA.",
               ".AAWWWWAAAWWWWAA",
               "AAMMbbbMAMMbbbMA",
               "AMMMbGGMAMMbGGMM",
               "WMMMbGBMWMMbGBMM",
               "WWMMBBBWMMMBBBMW",
               "TWWWMMWWWWWWMMWW",
               ".TWWWWWWWWWWWWW.",
               ".TWWWWWWWWWWWWT.",
               "...TTWWWWWWWTT.."],
    "sleepHead": ["...AAAAAAAAA...",
                  ".AAAAAAAAAAAAA.",
                  "AAAWWWAAAWWWAAA",
                  "AMMMMMMAMMMMMMA",
                  "MMWWWMMAMMWWWMM",
                  "WMMMMMMWMMMMMMW",
                  "TWWMMWWMMWWMMWT",
                  ".TTWWWWWWWWWTT."],
    "shut": ["MMM", "MMM", "WWW", "MMM"],
    "glad": ["MMM", "MWM", "WMW", "MMM"],
    "ear": [".WWW.", "WAPPW", "APPPA", "APPPA"],
    "earFlat": ["WWW..", "APPWW", "AAPPA"],
    # bodies
    "sitBody": ["...AAAAAAA...",
                "..AAAAAATTT..",
                ".AAAAAATTTTT.",
                ".AAAAAATTTTTT",
                "AAAAAAATTTTTT",
                "AAAdddAATTTTT",
                "AAdAAAdATTTTT",
                "sAdAAAAdATTT.",
                "sAAAAAAdAMMM.",
                ".ssAAAAMMMMMM"],
    "frontBody": ["..AAAAAAAA..",
                  ".AAAATTAAAA.",
                  ".AAATTTTAAA.",
                  "AAATTTTTTAAA",
                  "AAATTTTTTAAA",
                  "AAATTTTTTAAA",
                  "sAATTTTTTAAs",
                  "sAAATTTTAAAs",
                  ".AAAdTTdAAA.",
                  ".MMMMddMMMM."],
    "long": ["....AAAAAAAA...",
             "..AAAAAAAAAAAA.",
             ".AAAAAAAAAAAAAA",
             "AAAAAAAAAAAAAAA",
             "AAAAAAAAAAAAAAA",
             "AAAAAAAAAAAAAAA",
             "sAAATTTTTTTTAAA",
             ".sATTTTTTTTTTA.",
             "..ssTTTTTTTss.."],
    "tall": ["..AAAAAAA..",          # standing on its hind legs (beg, takeoff), belly to the right
             ".AAAAATTTT.",
             ".AAAATTTTTT",
             "AAAAATTTTTT",
             "AAAAATTTTTT",
             "AAAAATTTTTT",
             "AAAAATTTTTT",
             "AAAAAATTTTT",
             "AAdddAATTTT",
             "AdAAAdATTT.",
             "sdAAAAdAT..",
             "sAAAAAdMMM.",
             ".ssAAAMMMMM"],
    "hang": ["..AAAAAAAA..",          # held up: the long belly
             ".AAATTTTAAA.",
             ".AATTTTTTAA.",
             ".AATTTTTTAA.",
             ".AATTTTTTAA.",
             "AAATTTTTTAAA",
             "AAATTTTTTAAA",
             "AAATTTTTTAAA",
             "sAAATTTTAAAs",
             ".sAAAAAAAAs."],
    "curl": [".....AAAAAAAAA.....",
             "...AAAAAAAAAAAAA...",
             "..AAAAAAAAAAAAAAAA.",
             ".AAAAAAAAAAAAAAAAA.",
             "AAAAAAAAAAAAAAAAAAA",
             "AAAAAAAAAAAAAAAAAAA",
             "sAAAAAAAAAAAAAAAAAA",
             "sAAAAAAAAAAAAAAAAAs",
             ".ssssAAAAAAAAAsss.."],
    # legs, arms, hands
    "flyBody": ["..AAAAAAA..", ".AAAAATTTT.", "AAAAATTTTTT", "AAAAATTTTTT", "AAAAATTTTTT", "AAAAATTTTTT",
                "sAAAATTTTTA", "sAAAAATTTA.", ".ssAAAAAA.."],
    "leg": ["AAA.", "AAA.", "AAA.", "AAA.", "MMMM"],
    "stepFwd": [".AAA..", ".AAA..", "..AAA.", "..AAA.", "..MMMM"],
    "stepBack": ["..AAA", ".AAA.", ".AAA.", "AAA..", "MMM.."],
    "legUp": ["AAA.", "AAAA", ".AAA", ".MMM"],
    "legFwd": ["AAA...", "AAAA..", ".AAAA.", "..AAMM", "....MM"],
    "legBack": ["...AAA", "..AAAA", ".AAAA.", "MMAA..", "MM...."],
    "legTuck": ["AAAA", "AAAM", ".MMM"],
    "legDown": ["AAA", "AAA", "AAA", "MMM", "MMM"],
    "armRest": ["AAA.", "sAAM", ".dMM"],
    "armOut": ["AAA..", "sAAMM", "...MM"],
    "armUp": ["..MM", ".AMM", "AAA.", "AA.."],
    "armHigh": ["MM", "MM", "AA", "AA", "AA"],
    "armDown": ["AAA", "AAA", "AAA", "MMM"],
    "hands": ["MMM", "MMM"],
    "hand": ["MM", "MM"],
    "armWide": ["MM....", "MMA...", ".AAA..", "..AAA.", "...AAA"],     # thrown up and out, left side
    "armReach": ["....MM", "AAAAMM", "AAAA.."],
    "armGrip": ["....MM", "..AAMM", ".AAA..", "AAA..."],
    "pole": ["o"],
    # the umbrella
    "brollyShut": [".K.", ".C.", "CCW", "CCW", "CCW", "CCW", "CCW", "CCW", ".C.", ".o.", ".o.", ".o."],
    # the cookie: whole, bitten, small in the hands
    "cookie": ["...OOOO...",
               ".OOOOMOOO.",
               ".OMOOOOOO.",
               "OOOOOOOMOO",
               "OOOOMOOOOO",
               "OOOOOOOOOO",
               "oOMOOOOMOO",
               ".oOOOMOOO.",
               ".ooOOOOOo.",
               "...oooo..."],
    "bite0": [".OOOO.", "OOMOOO", "OOOOMO", "OMOOOO", "oOOMOO", ".oooo."],
    "bite1": ["...OO.", "..OOMO", "..OOOO", "OOOOOO", "oOMOOO", ".oooo."],
    "bite2": ["......", "......", "....O.", ".O.OOO", "oOOOMO", ".oooo."],
    "crumb": ["O"],
}
for name, r in PARTS.items():
    p.part(name, r)
p.part("legFar", recolour(PARTS["leg"], {"A": "s"}))
p.part("legUpFar", recolour(PARTS["legUp"], {"A": "s"}))
p.part("legFwdFar", recolour(PARTS["legFwd"], {"A": "s"}))
p.part("legBackFar", recolour(PARTS["legBack"], {"A": "s"}))
p.part("legTuckFar", recolour(PARTS["legTuck"], {"A": "s"}))
p.part("stepFwdFar", recolour(PARTS["stepFwd"], {"A": "s"}))
p.part("stepBackFar", recolour(PARTS["stepBack"], {"A": "s"}))
p.part("armFar", recolour(PARTS["armOut"], {"A": "s"}))


# ------------------------------------------------------------------ 2. helpers of my own
def _curve(points, steps=16):
    pts = [(float(a), float(b)) for a, b in points]
    if len(pts) < 3:
        (x0, y0), (x1, y1) = pts[0], pts[-1]
        return [(x0 + (x1 - x0) * k / 40, y0 + (y1 - y0) * k / 40) for k in range(41)]
    at, out = (lambda i: pts[min(max(i, 0), len(pts) - 1)]), []
    for i in range(len(pts) - 1):
        a, b, c, d = at(i - 1), at(i), at(i + 1), at(i + 2)
        for k in range(steps + 1):
            t = k / steps
            out.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t
                                   + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return out


def tail(points, fat=2.7, thin=1.7, dark=2.0, light=2.6, edge=None):
    """The ringed fluffy tail through points (root first, tip last), in frame places. The tip is always dark."""
    pts = _curve(points)
    cum = [0.0]
    for a, b in zip(pts, pts[1:]):
        cum.append(cum[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    total, best = cum[-1], {}
    for (x, y), c in zip(pts, cum):
        t = c / total
        r = thin + (fat - thin) * min(1.0, t / .3)
        if t > .8:
            r = fat - (fat - 1.5) * (t - .8) / .2
        back = total - c                                   # distance from the tip
        letter = "M" if back < dark + .6 or (back - dark - .6) % (dark + light) >= light else "T"
        for px in range(int(math.floor(x - r)), int(math.ceil(x + r)) + 1):
            for py in range(int(math.floor(y - r)), int(math.ceil(y + r)) + 1):
                dd = math.hypot(px - x, py - y)
                if dd <= r and dd < best.get((px, py), (9, ""))[0]:
                    best[(px, py)] = (dd, letter)
    x0, y0 = min(x for x, _ in best), min(y for _, y in best)
    x1, y1 = max(x for x, _ in best), max(y for _, y in best)
    return (["".join(best[(x, y)][1] if (x, y) in best else "." for x in range(x0, x1 + 1)) for y in range(y0, y1 + 1)], x0, y0, edge)


def canopy(w=21, h=7, tilt=0):
    """The open umbrella from the side: a dome of five panels, red and white, with a scalloped rim."""
    out = []
    for y in range(h):
        hw = (w / 2) * math.sqrt(max(0.0, 1 - ((h - 1 - y) / (h - .2)) ** 2))
        row = ""
        for x in range(w):
            u = (x + .5 - w / 2) / max(hw, .01)
            if abs(u) > 1:
                row += "."
                continue
            f = (u + 1) / 2 * 5
            if y == h - 1 and .3 < f % 1 < .7:
                row += "."                                  # the scallops
            else:
                row += "CW"[int(min(f, 4.999)) % 2]
        out.append(row)
    top = "." * (w // 2) + "K" + "." * (w // 2)
    return [top] + out


p.part("brolly", canopy())
p.part("brollyHalf", canopy(13, 6))


def head(x, y, kind="head", eyes=None, ears="up"):
    """x, y: top left corner of the head. Gives the ears (behind) and the head."""
    front = kind == "front"
    ls = []
    if ears == "up":
        ls += [("ear", x + (0 if front else 1), y - 3, "d"), ("ear", x + 11, y - 3, "d", True)]
    elif ears == "twitch":
        ls += [("earFlat", x - 1, y - 2, "d"), ("ear", x + 11, y - 3, "d", True)]
    elif ears == "flat":
        ls += [("earFlat", x, y - 2, "d"), ("earFlat", x + 8, y - 3, "d")]
    ls.append((kind, x, y, "d"))
    if eyes:
        ey = y + (3 if kind == "headUp" else 4)
        ls += [(eyes, x + dx, ey) for dx in ((3, 10) if front else (4, 11))]
    return ls


SIT_TAIL = [(-4, -2), (-10, -2), (-13, -7), (-11, -13)]


def sit(name, hy=-19, tl=SIT_TAIL, arm=("armRest", 5, -6), over=(), body=("sitBody", -4, -9, "d"), hx=-5, **o):
    ls = [tail(tl), body] + head(hx, hy, **o)
    if arm:
        ls.append((arm[0], arm[1], arm[2], "d"))
    p.frame(name, ls + list(over))


# ------------------------------------------------------------------ 3. the frames
# sitting
sit("sit")
sit("blink", eyes="shut")
sit("swish1", tl=[(-4, -2), (-10, -2), (-14, -6), (-15, -12)])
sit("swish2", tl=[(-4, -2), (-10, -2), (-12, -8), (-8, -13)], ears="twitch")
sit("breath", hy=-18)
sit("glad", eyes="glad", hy=-18)
# wash: the clever little hands rub together in front of the chest
def wash(name, a, b, **o):
    sit(name, arm=None, over=[("armOut", 5, -7, "d"), ("hand", 8, a, "d"), ("hand", 10, b)], **o)


wash("wash1", -10, -8, eyes="shut")
wash("wash2", -8, -10, eyes="shut")
wash("wash3", -9, -9)
# from the front
p.frame("front", [tail([(-3, -2), (-9, -3), (-12, -8), (-10, -13)]), ("frontBody", -6, -9)] + head(-8, -19, "front")
        + [(["MM"], -4, -5), (["MM"], 2, -5)])


# on four legs: legs = (near back, near front, far back, far front), each (part, dx, dy)
def quad(name, legs, by=-13, hd=(1, -20), tl=None, up=0, ears="up", eyes=None, bx=-8):
    nb, nf, fb, ff = legs
    tl = tl or [(bx + 1, by + 4), (bx - 4, by + 3), (bx - 8, by + 5), (bx - 10, by + 2)]
    p.frame(name, [(fb[0] + "Far", fb[1], fb[2]), (ff[0] + "Far", ff[1], ff[2]), tail(tl), ("long", bx, by, "d"),
                   (nb[0], nb[1], nb[2]), (nf[0], nf[1], nf[2])] + head(hd[0], hd[1], ears=ears, eyes=eyes), dy=-up)


W1 = [(-8, -9), (-13, -9), (-16, -7), (-18, -9)]
W2 = [(-8, -9), (-13, -8), (-16, -9), (-18, -11)]
quad("walk1", (("stepBack", -9, -4), ("stepFwd", 3, -4), ("stepFwd", -7, -4), ("stepBack", 0, -4)), tl=W1)
quad("walk2", (("legUp", -6, -5), ("leg", 3, -4), ("leg", -7, -4), ("legUp", 3, -5)), by=-14, hd=(1, -21), tl=W2)
quad("walk3", (("stepFwd", -8, -4), ("stepBack", 1, -4), ("stepBack", -8, -4), ("stepFwd", 2, -4)), tl=W1)
quad("walk4", (("leg", -7, -4), ("legUp", 3, -5), ("legUp", -5, -5), ("leg", 3, -4)), by=-14, hd=(1, -21), tl=W2)
# run: stretched out in the air, front down, gathered, push off
quad("run1", (("legBack", -12, -5), ("legFwd", 4, -6), ("legBack", -10, -6), ("legFwd", 6, -7)), by=-13, hd=(2, -21),
     tl=[(-8, -10), (-13, -11), (-17, -10)], up=2, ears="flat")
quad("run2", (("legBack", -11, -6), ("leg", 5, -4), ("legBack", -9, -7), ("leg", 3, -4)), by=-13, hd=(2, -19),
     tl=[(-8, -10), (-13, -12), (-16, -14)], ears="flat")
quad("run3", (("legTuck", -4, -4), ("legTuck", 2, -4), ("legTuck", -6, -4), ("legTuck", 4, -4)), by=-14, hd=(1, -20),
     tl=[(-8, -11), (-12, -14), (-13, -18)], up=1, ears="flat")
quad("run4", (("stepBack", -9, -4), ("legFwd", 4, -7), ("stepBack", -6, -4), ("legFwd", 6, -8)), by=-14, hd=(2, -22),
     tl=[(-8, -10), (-13, -10), (-17, -12)], ears="flat")
# jump
quad("crouch", (("legTuck", -8, -2), ("legTuck", 4, -2), ("legTuck", -6, -2), ("legTuck", 6, -2)), by=-10, hd=(2, -16),
     tl=[(-8, -6), (-13, -5), (-17, -6)], ears="flat")
quad("air", (("legBack", -12, -5), ("legFwd", 4, -7), ("legBack", -10, -6), ("legFwd", 6, -8)), by=-14, hd=(2, -23),
     tl=[(-8, -10), (-13, -8), (-16, -5)], ears="flat")
p.frame("fall", [tail([(-3, -4), (-10, -5), (-15, -10), (-15, -17)]), ("legDown", -6, -4), ("legDown", 3, -4), ("frontBody", -6, -11)]
        + head(-8, -21, "front", ears="up") + [("armWide", -11, -13), ("armWide", 5, -13, None, True)])
quad("land", (("legTuck", -9, -2), ("leg", 5, -4), ("legTuck", -7, -2), ("leg", 3, -4)), by=-11, hd=(2, -17),
     tl=[(-8, -8), (-12, -12), (-12, -17)])

# happy: a little hop with the arms up
sit("cheer1", eyes="glad", hy=-20, arm=None, body=("tall", -4, -12, "d"), over=[("armUp", 6, -12, "d")],
    tl=[(-4, -2), (-10, -3), (-13, -8), (-10, -13)])
p.frame("cheer2", [tail([(-3, -4), (-9, -4), (-14, -6), (-16, -11)]), ("legDown", -5, -5), ("legDown", 3, -5), ("frontBody", -6, -12)]
        + head(-8, -22, "front", eyes="glad") + [("armWide", -11, -14), ("armWide", 5, -14, None, True)], dy=-3)


# standing up on the hind legs: beg and takeoff
def stand(name, hy=-22, kind="head", arm=(), tl=None, behind=(), over=(), **o):
    tl = tl or [(-3, -2), (-9, -2), (-13, -5), (-14, -10)]
    p.frame(name, list(behind) + [tail(tl), ("tall", -4, -12, "d")] + head(-5, hy, kind, **o) + list(arm) + list(over))


stand("beg1", kind="headUp", arm=[("armOut", 5, -10, "d"), ("hands", 9, -11, "d")])
stand("beg2", kind="headUp", hy=-23, arm=[("armUp", 6, -13, "d"), ("hands", 9, -14, "d")],
      tl=[(-3, -2), (-9, -2), (-12, -6), (-10, -11)])

# umbrella: out it comes, up it goes
stand("brolly1", arm=[("armReach", 7, -12, "d")], over=[("brollyShut", 11, -22), ("hand", 11, -12)])
stand("brolly2", hy=-21, eyes="glad", behind=[("brollyHalf", 6, -33), (["o"] * 16, 12, -26)], arm=[("armReach", 7, -12, "d")])


def fly(name, sway=0, bob=0, glide=False):
    """Hanging under the open umbrella by one hand beside the face; the legs and the tail swing."""
    tl = [(-6, -8 + bob), (-11 - sway, -6 + bob), (-14 - 2 * sway, -2 + bob)] if not glide else \
         [(-6, -9 + bob), (-12, -9 + bob), (-17, -12 + bob)]
    legs = [("legDown", -7 - sway, -6 + bob), ("legDown", -1 - sway, -6 + bob)] if not glide else \
           [("legBack", -12, -7 + bob), ("legBack", -7, -7 + bob)]
    p.frame(name, [("brolly", -3, -36 + bob), (["o"] * 16, 7, -28 + bob), tail(tl)] + legs
            + [("flyBody", -8, -14 + bob, "d")] + head(-10, -24 + bob, eyes="glad" if glide else None)
            + [("armGrip", 2, -15 + bob, "d"), ("armRest", 0, -9 + bob, "d")])


fly("fly1", sway=-1, bob=0)
fly("fly2", sway=0, bob=1)
fly("fly3", sway=1, bob=0)
fly("fly4", sway=0, bob=-1)
fly("glide", glide=True)

# held up by the mouse pointer: the belly, the legs and the ringed tail swing
for n, s in (("dangle1", -1), ("dangle2", 1)):
    p.frame(n, [tail([(-3 * s, -7), (-9 * s, -6), (-13 * s, -2)]), ("legDown", -5 + 2 * s, -5), ("legDown", 2 + 2 * s, -5),
                ("hang", -6 + s, -14, "d"), ("armDown", -8 + s, -12, "d"), ("armDown", 5 + s, -12, "d")]
            + head(-8, -23, "front"), dy=0)

# asleep: curled up, the tail laid round to the nose
for n, up in (("sleep1", 0), ("sleep2", 1)):
    p.frame(n, [("curl", -11, -10 - up), ("curl", -11, -8), tail([(-9, -6), (-13, -4), (-10, -2.4), (-3, -2.4)], fat=2.4), ("earFlat", -3, -10, "d"), ("ear", 8, -10, "d", True),
                ("sleepHead", -3, -8, "d")])


# eating: the cookie in both hands at the mouth
def eat(name, bite, hy=-19, eyes=None, cy=-10, crumbs=()):
    sit(name, hy=hy, eyes=eyes, arm=None, over=[("armOut", 4, cy + 3, "d"), (bite, 7, cy), ("hand", 7, cy + 4, "d")] + list(crumbs))


eat("eat1", "bite0")
eat("eat2", "bite1", hy=-18, eyes="shut", crumbs=[("crumb", 14, -3)])
eat("eat3", "bite2", eyes="glad", cy=-11, crumbs=[("crumb", 15, 0)])

# ------------------------------------------------------------------ 4. the moves
p.anim("sit", "sit")
p.anim("blink", "blink")
p.anim("idle2", "swish1 sit swish2 breath", 300)
p.anim("front", "front")
p.anim("happy", "glad cheer1 cheer2 cheer1")
p.anim("wash", "wash1 wash2 wash1 wash3", 170)
p.anim("walk", "walk1 walk2 walk3 walk4")
p.anim("run", "run1 run2 run3 run4")
p.anim("crouch", "crouch")
p.anim("air", "air")
p.anim("fall", "fall")
p.anim("land", "land")
p.anim("takeoff", "brolly1 brolly2")
p.anim("fly", "fly1 fly2 fly3 fly4", 130)
p.anim("glide", "glide")
p.anim("dangle", "dangle1 dangle2")
p.anim("sleep", "sleep1 sleep2")
EXTRA = {"eat": ("eat1 eat2 eat3", 220), "beg": ("beg1 beg2", 380)}
for a, (f, ms) in EXTRA.items():
    if a in ANIMS:
        p.anim(a, f, ms)
FOOD = [("cookie", -5, -9)]
if hasattr(p, "food"):
    p.food("Cookie", FOOD)
else:
    p.frame("food", FOOD)

# ------------------------------------------------------------------ 5. the colours
p.colour("grey", "Grey", {"K": "#566180", "A": "#9aa4b4", "s": "#7f899b", "d": "#667083", "M": "#333a4b", "W": "#f6f8fb", "T": "#c6cdd9",
                          "b": "#3a2410", "B": "#ffb43c", "G": "#ffffff", "P": "#f2a3b3", "C": "#ff5c6c", "O": "#e0a55e", "o": "#b97f3f"})
p.colour("redpanda", "Red panda", {"K": "#84391d", "A": "#d2622a", "s": "#b34c1d", "d": "#96401a", "M": "#5a2416", "W": "#fff3dc", "T": "#f3b074",
                                   "b": "#2a1408", "B": "#a8672c", "P": "#fff3dc", "C": "#3fb8a8"})
p.colour("dark", "Dark", {"K": "#8891a8", "A": "#454a5a", "s": "#383c4a", "d": "#2c303b", "M": "#191b22", "W": "#e3e7ef", "T": "#7b8496",
                          "b": "#1d4a1a", "B": "#9be05a", "P": "#a86a7c", "C": "#ffcf4a"})

# ------------------------------------------------------------------ 6. save; older petlib: eat, beg and food added here
keep = dict(p.frames)
p.save()
d = load("raccoon")
changed = False
for a, (f, ms) in EXTRA.items():
    if a not in d["anims"]:
        d["anims"][a] = {"frames": f.split(), "ms": ms}
        for n in f.split():
            d["frames"][n] = keep[n]
        changed = True
if "food" not in d:
    d["frames"]["food"] = keep["food"]
    d["food"] = {"title": "Cookie", "frame": "food"}
    changed = True
if changed:
    used = sorted(set("".join("".join(r) for r in d["frames"].values())) - {"."})
    for c, full in zip(d["colours"], p.colours):
        c["palette"] = {l: full["palette"][l] for l in used}
    write("raccoon", d)
    print("eat, beg and food added by draw_raccoon.py: %d frames" % len(d["frames"]))
