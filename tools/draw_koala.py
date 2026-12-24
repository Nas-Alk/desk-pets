"""The koala: big fluffy round ears, a big dark oval nose, small sleepy eyes. It nods off and wakes up,
and flies under a leaf parachute. Made like draw_bunny.py: parts, one builder, frames, moves, colours."""
import math
from petlib import Pet, combine, flip, line, oval, recolour, rounded, rows

p = Pet("koala", "Koala", "Forest", "leaf parachute")

# 1. The parts. A fur, s soft shadow, d and k inner lines, L white fluff, c pink (cheek, inner ear),
#    N nose, E eye, G the light in the eye, F f leaf, t twig. K, the outline, comes by itself.
PARTS = {
    "face": ["....AAAAAAAA....", "..AAAAAAAAAAAA..", ".AAAAAAAAAAAAAA.", "AAAAAAAAAAAAAAAA", "AAAAAAAAAAAAAAAA", "AAAAAAAANNAAAAAA",
             "AAAAAAANdNNAAAAA", "sAccAAANNNNAAAcc", "sAAAAAANNNNAAAAA", ".sAAAAAANNAAAAA.", "..sAAAALLLLAAA..", "....sssAAAAs...."],
    "frontFace": ["....AAAAAAAA....", "..AAAAAAAAAAAA..", ".AAAAAAAAAAAAAA.", "AAAAAAAAAAAAAAAA", "AAAAAAAAAAAAAAAA", "AAAAAAANNAAAAAAA",
                  "AAAAAANdNNAAAAAA", "AccAAANNNNAAAccA", "AAAAAANNNNAAAAAA", ".AAAAAANNAAAAAA.", "..sAAALLLLAAAs..", "....ssAAAAss...."],
    "ear": [".AA.AA..", "AAAAAAA.", "AALLLAAA", "ALLccLAA", "AALccLLA", "sALLLLAA", ".sAALAA.", "..sAA..."],
    "earFlat": ["..AAAA..", "AAAAAAAA", "ALLLLLAA", "sLccLLLA", ".sAAAAA."],
    "sleepy": ["sss", "EGE", "EEE", "EEE"],
    "wide": ["EEE", "EGE", "EEE", "EEE"],
    "half": ["ddd", "kkk", "EEE"],
    "shut": ["AAA", "EAE", "AEA"],
    "glad": ["AAA", "AEA", "EAE"],
    "tight": ["AAA", "EEA", "AAE"],
    "sitBody": ["....AAAAAAAA..", "..AAAAAAALLLL.", ".AAAAAAALLLLLL", "AAAAAAAALLLLLL", "AAAAAAAALLLLLL", "AAAAAAAAALLLLL",
                "AAAAAAAAALLLLL", "AAAAAAAAAALLLA", "sAAAAAAAAAAAAA", "sAAAAAAAAAAAAA", ".ssAAAAAAAAAA."],
    "haunch": oval(8, 6, "A", "s"),
    "frontBody": ["..AAAAAAAA..", ".AAALLLLAAA.", "AAALLLLLLAAA", "AAALLLLLLAAA", "AAALLLLLLAAA", "AAALLLLLLAAA", "sAAALLLLAAAs",
                  "sAAAAAAAAAAs", ".sAAAAAAAAs."],
    "tail": [".AA", "AAA", "sA."],
    "arm": ["AAA", "AAA", "AAA", "sAd"],
    "armUp": [".dAA", "AAAA", "AAA.", "sA.."],
    "armHigh": ["dA.", "AAA", "AAA", ".AA", ".sA"],
    "foot": [".AAA.", "AAAAd", "sAAAd"],
    "leg": ["AAA", "AAA", "AAA", "ddA"],
    "legShort": ["AAA", "ddA"],
    "legBack": ["...AAA", "AAAAA.", "dAAA.."],
    "legFwd": ["AAA...", ".AAAAA", "...AAd"],
    "legTuck": ["AAAA", ".sAd"],
    "legDown": ["AAA", "AAA", "AAA", "sAA", "ddd"],
    "long": rounded(17, 10, 4, "A", "s"),
    "low": rounded(18, 8, 3, "A", "s"),
    "hang": ["..AAAAAAAA..", ".AAAAAALLLA.", "AAAAAALLLLLA", "AAAAAALLLLLA", "AAAAAALLLLLA", "sAAAAAALLLLA", "sAAAAAAALLAA",
             ".sAAAAAAAAA."],
    "hangFront": ["..AAAAAAAA..", ".AAALLLLAAA.", "AAALLLLLLAAA", "AAALLLLLLAAA", "AAALLLLLLAAA", "AAALLLLLLAAA", "AAALLLLLLAAA",
                  "sAAALLLLAAAs", "sAAAAAAAAAAs", ".sAAAAAAAAs."],
    "grip": ["tttttttttt", ".AA....AA.", ".AA....AA.", ".sA....As.", ".sA....As.", ".sA....As."],
    "legHang": ["AAAA", "AAAA", "sAAA", "sAAAA", ".sAAd"],
    "sprig": ["..FF..FF..", ".FlF.FlF..", ".Ff..Ff...", "tttttttttt", "..fF..fF..", "..FlF.FlF.", "...FF..FF."],
    "mound": oval(19, 12, "A", "s"),
    "paw": ["AAA", "sAd"],
    "pawBeg": [".AA", "AAA", "AAA", "sAA"],
}
for name, r in PARTS.items():
    p.part(name, r)
p.part("legHangFar", recolour(p.parts["legHang"], {"A": "s", "s": "d", "d": "k"}))
p.part("legFar", recolour(p.parts["leg"], {"A": "s", "d": "k"}))
p.part("legShortFar", recolour(p.parts["legShort"], {"A": "s", "d": "k"}))
p.part("legBackFar", recolour(p.parts["legBack"], {"A": "s", "d": "k"}))
p.part("legFwdFar", recolour(p.parts["legFwd"], {"A": "s", "d": "k"}))
p.part("legDownFar", recolour(p.parts["legDown"], {"A": "s", "s": "d", "d": "k"}))


def leaf(w, h, t, tip=True):
    """A leaf bowed like a canopy: w wide, the bow h high, t thick in the middle. Light midrib, a point and a stalk."""
    g = [["."] * (w + 3) for _ in range(h + t + 2)]
    for x in range(w):
        u = (x + .5 - w / 2) / (w / 2)
        top = int(round(h * (1 - math.sqrt(1 - u * u))))
        th = max(1, int(round(t * (1 - u * u) ** .6)))
        for y in range(top, top + th):
            mid = y == top + th // 2 and th > 2
            vein = th > 3 and y not in (top, top + th - 1) and x % 6 == (1 if y < top + th // 2 else 3 + y - top - th // 2)
            g[y][x + 1] = "l" if mid else "f" if (vein or (y == top + th - 1 and th > 2)) else "F"
    last = max(y for y in range(len(g)) if g[y][w] != ".")
    first = max(y for y in range(len(g)) if g[y][1] != ".")
    if tip:
        g[last][w + 1] = "F"; g[last + 1][w + 1] = "f"
    g[first][0] = "t"
    out = ["".join(r) for r in g]
    while out and not out[-1].strip("."):
        out.pop()
    return out


p.part("leafWide", leaf(27, 4, 6))
p.part("leafPuff", leaf(23, 6, 6))
p.part("leafFlat", leaf(31, 3, 6))
p.part("leafBud", ["..FF..", ".FlFF.", ".FlFf.", ".FlFf.", "..lf..", "..t..."])
p.part("leafHalf", leaf(15, 3, 4))


# 2. One builder puts ears, body, head and eyes together.
EARS = {"up": ((-4, -3), (12, -3)), "perk": ((-4, -4), (12, -4)), "droop": ((-5, -1), (13, -1)), "back": ((-5, -2), (11, -2)),
        "flop": ((-4, -2), (12, -2))}
EYES = {"sleepy": (3, 12, 3), "wide": (3, 12, 3), "half": (3, 12, 4), "shut": (3, 12, 4), "glad": (3, 12, 4), "tight": (3, 12, 4)}
FRONT = {"sleepy": (2, 11, 3), "wide": (2, 11, 3), "half": (2, 11, 4), "shut": (2, 11, 4), "glad": (2, 11, 4), "tight": (2, 11, 4)}


def head(x, y, kind="side", ears="up", eyes="sleepy", ear="ear"):
    (ax, ay), (bx, by) = EARS[ears]
    a, b, ey = (EYES if kind == "side" else FRONT)[eyes]
    return ([(ear, x + ax, y + ay), (ear, x + bx, y + by, None, True)],
            [("face" if kind == "side" else "frontFace", x, y, "d"), (eyes, x + a, y + ey), (eyes, x + b, y + ey)])


def koala(name, body, at, behind=(), over=(), **kw):
    e, h = head(*at, **{k: v for k, v in kw.items() if k in ("kind", "ears", "eyes", "ear")})
    p.frame(name, list(behind) + e + list(body) + h + list(over), **{k: v for k, v in kw.items() if k in ("dx", "dy", "under")})


SIT = [("tail", -10, -3), ("sitBody", -8, -10, "k"), ("haunch", -7, -5, "k"), ("arm", -2, -8, "k"), ("foot", 1, -2, "k")]
SITNOARM = [("tail", -10, -3), ("sitBody", -8, -10, "k"), ("haunch", -7, -5, "k"), ("foot", 1, -2, "k")]


def sit(name, at=(-8, -20), body=SIT, **kw):
    koala(name, body, at, **kw)


def front(name, at=(-8, -20), up=0, arms="down", legs=0, **kw):
    b = [("frontBody", -6, -8 - up)]
    b += [("foot", -8 - legs, -2 - up, "k", True), ("foot", 3 + legs, -2 - up, "k")]
    if arms == "down":
        b += [("arm", -7, -7 - up, "k"), ("arm", 4, -7 - up, "k", True)]
    else:
        for m in (-1, 1):                       # from the shoulder outwards, 1 = higher
            a = line([(5 * m - (m < 0), -6 - up), (9 * m - (m < 0), -7 - up - 4 * arms)], "A", 3)
            b.append(a[:3] + ("k",))
    koala(name, b, (at[0], at[1] - up), kind="front", **kw)


def walk(name, a, lift, bob, ears="up"):
    """a: how far the legs are apart; lift 1: near back and far front leg are up, lift 2: the other two."""
    def leg(x, far, up):
        n = ("legShort" if up else "leg") + ("Far" if far else "")
        return (n, x, -3 - (1 if up else 0)) if far else (n, x, -3 - (1 if up else 0), "k")
    body = [("tail", -14, -10 - bob), leg(-8 - a, True, lift == 2), leg(0 + a, True, lift == 1), ("long", -12, -12 - bob, "k"),
            leg(-10 + a, False, lift == 1), leg(-1 - a, False, lift == 2)]
    koala(name, body, (-2, -20 - bob), ears=ears)


# 3. The frames.
sit("sit")
sit("blink", eyes="shut")
sit("drowsy", eyes="half", ears="flop")
sit("nod1", at=(-7, -18), eyes="shut", ears="droop")
sit("nod2", at=(-6, -17), eyes="shut", ears="droop")
sit("wake", at=(-8, -21), eyes="wide", ears="perk")
front("front")
sit("glad", eyes="glad", ears="perk")
front("cheer1", up=3, arms=0, eyes="glad", ears="perk")
front("cheer2", up=6, arms=1, legs=1, eyes="glad", ears="perk")
sit("wash1", eyes="shut", body=SITNOARM, over=[line([(0, -6), (3, -8), (5, -11)], "A", 3)[:3] + ("k",)])
sit("wash2", at=(-8, -19), eyes="shut", ears="flop", body=SITNOARM, over=[line([(0, -6), (5, -8), (6, -13)], "A", 3)[:3] + ("k",)])
walk("walk1", 2, 0, 0)
walk("walk2", 0, 1, 1, ears="flop")
walk("walk3", -2, 0, 0)
walk("walk4", 0, 2, 1, ears="flop")
koala("crouch", [("tail", -14, -7), ("legShortFar", -7, -1), ("legShortFar", 5, -1), ("low", -12, -8, "k"), ("legShort", -10, -1, "k"),
                 ("legShort", 1, -1, "k")], (-1, -16), ears="back")
koala("run1", [("tail", -14, -12), ("legBackFar", -15, -6), ("legFwdFar", 3, -5), ("long", -12, -14, "k"), ("legBack", -17, -5, "k"),
               ("legFwd", 1, -4, "k")], (-1, -22), ears="back", ear="earFlat")
koala("run2", [("tail", -14, -9), ("legTuck", -6, -2), ("legFar", 4, -3), ("long", -12, -12, "k"), ("legTuck", -9, -1, "k"),
               ("leg", 1, -3, "k")], (-1, -19), ears="back", ear="earFlat")
koala("run3", [("tail", -14, -11), ("legFar", -6, -3), ("legTuck", 3, -3), ("long", -12, -13, "k"), ("leg", -9, -3, "k"),
               ("legTuck", 0, -3, "k")], (-1, -21), ears="back", ear="earFlat")
koala("air", [("tail", -14, -10), ("legBackFar", -15, -4), ("long", -12, -13, "k"), ("legBack", -17, -3, "k"), ("legFwd", 2, -7, "k")],
      (-1, -23), ears="back", ear="earFlat", eyes="wide")
front("fall", up=2, arms=1, legs=1, eyes="wide", ears="perk")
koala("land", [("tail", -14, -7), ("legShortFar", -7, -1), ("legShortFar", 5, -1), ("low", -12, -8, "k"), ("legShort", -10, -1, "k"),
               ("legShort", 1, -1, "k")], (-1, -15), ears="droop", eyes="tight")


def fly(name, leafpart, lx, ly, sway, legs, eyes="sleepy"):
    """legs: how far the two legs swing forward (+) or back (-) under the leaf."""
    w = len(p.parts[leafpart][0])
    hx, hy = -8 + sway, -21
    b = [("legHangFar", 1 + sway + legs, -4), ("legHang", -6 + sway + legs, -4), ("hang", -6 + sway, -11, "k")]
    edge = [max(y for y, r in enumerate(p.parts[leafpart]) if r[x] != ".") for x in (4, w - 6)]
    koala(name, b, (hx, hy), behind=[(leafpart, lx, ly), ("grip", hx + 3, hy - 5)], eyes=eyes,
          under=[line([(lx + 4, ly + edge[0]), (hx + 3, hy - 5)], "t"), line([(lx + w - 6, ly + edge[1]), (hx + 12, hy - 5)], "t")])


sit("bud", at=(-8, -19), body=SITNOARM, eyes="wide", behind=[("leafBud", -3, -29), ("grip", -5, -24)])
fly("open", "leafHalf", -9, -35, 0, 0, eyes="glad")
fly("fly1", "leafWide", -15, -36, 0, 2)
fly("fly2", "leafPuff", -13, -36, 0, 0)
fly("fly3", "leafWide", -14, -36, 1, -2)
fly("glide", "leafFlat", -17, -36, 0, 2, eyes="glad")

for n, s in (("dangle1", -1), ("dangle2", 1)):
    koala(n, [("legDown", -5 + 2 * s, -5), ("legDown", 2 + 2 * s, -5, None, True), ("hangFront", -6 + s, -14, "k"),
              ("arm", -7 + s, -13, "k"), ("arm", 4 + s, -13, "k", True)], (-8, -25), kind="front", eyes="wide")

for n, up in (("sleep1", 0), ("sleep2", 1)):
    e, h = head(-3, -11, eyes="shut", ears="droop")
    p.frame(n, [("tail", -15, -4), ("mound", -14, -11 - up) if up else ("mound", -14, -11)] + ([("mound", -14, -11)] if up else [])
            + [(e[0][0], e[0][1], e[0][2] - up, "k"), e[1]] + h + [("paw", 9, -1, "k")])

# Eating: the twig goes into the mouth from the right and gets shorter. Begging: both paws up.
def eat(name, cut, at=(-8, -20), **kw):
    left = [q[cut:] for q in p.parts["sprig"]]
    sit(name, at=at, body=SITNOARM, over=[(left, at[0] + 10, at[1] + 7, "k"), line([(-1, -6), (3, -7)], "A", 3)[:3] + ("k",)], **kw)


eat("eat1", 0, eyes="wide")
eat("eat2", 2, at=(-8, -19), eyes="shut", ears="flop")
eat("eat3", 4, eyes="glad", ears="perk")
for n, up, look in (("beg1", 0, "up"), ("beg2", 1, "perk")):
    koala(n, [("frontBody", -6, -8 - up), ("frontBody", -6, -8), ("foot", -8, -2, "k", True), ("foot", 3, -2, "k"),
              ("pawBeg", -4, -7 - up, "k", True), ("pawBeg", 1, -7 - up, "k")], (-8, -20 - up), kind="front", eyes="wide", ears=look)
p.food("Eucalyptus", "sprig")

# 4. Which frames make which move.
p.anim("sit", "sit")
p.anim("blink", "blink")
p.anim("idle2", "drowsy nod1 nod2 wake", 420)
p.anim("front", "front")
p.anim("happy", "glad cheer1 cheer2 cheer1")
p.anim("wash", "wash1 wash2")
p.anim("walk", "walk1 walk2 walk3 walk4", 130)
p.anim("run", "run1 run2 run3")
p.anim("crouch", "crouch")
p.anim("air", "air")
p.anim("fall", "fall")
p.anim("land", "land")
p.anim("takeoff", "bud open")
p.anim("fly", "fly1 fly2 fly3 fly2", 130)
p.anim("glide", "glide")
p.anim("dangle", "dangle1 dangle2")
p.anim("sleep", "sleep1 sleep2")
p.anim("eat", "eat1 eat2 eat3", 260)
p.anim("beg", "beg1 beg2")

# 5. The colours.
p.colour("grey", "Grey", {"A": "#a7afbc", "s": "#8d96a6", "d": "#78829a", "k": "#626c84", "K": "#3b4358", "L": "#f4f6fa", "c": "#f2a8b8",
                          "N": "#2a2e3b", "E": "#232735", "G": "#ffffff", "F": "#7cc46a", "f": "#4a9a55", "l": "#c5ec9f", "t": "#8d6e4b"})
p.colour("brown", "Brown", {"A": "#a8825f", "s": "#8f6b4a", "d": "#7a5a3c", "k": "#654830", "K": "#3f2c1c", "L": "#f3e6d2", "c": "#eba59a",
                            "N": "#2e2018", "E": "#2a1b12"})
p.colour("silver", "Silver white", {"A": "#e6eaf1", "s": "#cbd2df", "d": "#b0b9cb", "k": "#929db4", "K": "#55607c", "L": "#ffffff",
                                    "c": "#f6b6c4", "N": "#3a4055", "E": "#2c3246"})
p.save()
