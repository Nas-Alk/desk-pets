"""The duckling: fluffy, tiny wings, orange beak and feet, loose feathers on its head. Flies on its own tiny wings."""
import json, os
import petlib
from petlib import Pet, ANIMALS, combine, flip, recolour

p = Pet("duckling", "Duckling", "Farm and desert", "tiny wings")

# 1. The parts. Y fluff, h light fluff, s soft shadow, d/k inner lines, O/o beak and feet, E/e eye, G light in the eye,
#    c cheek and the inside of the beak, C/L the corn. K (outline) comes by itself.
P = {
    "head":   ["....YYYYYY....", "..YYYYYYhhYY..", ".YYYYYYYYYhhY.", "YYYYYYYYYYYYYY", "YYYYYYYYYYYYYY", "YYYYYYYYYYYYYY",
               "YYYYYYYYYYYYYY", "sYYccYYYYYYYYY", "sYYYYYYYYYYYYY", ".sYYYYYYYYYYY.", "...ssYYYYYY..."],
    "headF":  ["....YYYYYY....", "..YYYYYYhhYY..", ".YYYYYYYYYhhY.", "YYYYYYYYYYYYYY", "YYYYYYYYYYYYYY", "YYYYYYYYYYYYYY",
               "YYYYYYYYYYYYYY", "YccYYYYYYYYccY", "sYYYYYYYYYYYYs", ".sYYYYYYYYYYs.", "...ssYYYYss..."],
    "open":   ["EEE", "EGe", "Eee", "eee"],
    "up":     ["EGE", "EEE", "Eee", "eee"],
    "shut":   ["YYY", "EYE", "YEY", "YYY"],
    "glad":   ["YYY", "YEY", "EYE", "YYY"],
    "beak":   [".OOOOOO.", "OOOOOOOO", ".ooooo.."],
    "beakOpen": ["..OOOOO.", ".OOOOOOO", ".ccc....", ".oooOO.."],
    "beakF":  [".OOOO.", "OOOOOO", ".oooo."],
    "beakFOpen": [".OOOO.", "OOOOOO", ".cccc.", ".oooo."],
    "tuft":   [".Y....", "YY..Y.", ".YY.Y.", "..YYY."],
    "tuftB":  ["......", "Y..Y..", "YY.YY.", ".YYYY."],
    "tuftUp": ["Y..Y.Y", "Y..Y.Y", ".Y.YY.", "..YYY."],
    "tuftLow": ["......", "......", "YY.YY.", ".YYYY."],
    "body":   ["....YYYYYYYY...", "..YYYYYYYYYYY..", ".YYYYYYYYYYYYY.", "YYYYYYYYYYYYhhY", "YYYYYYYYYYYhhhY", "YYYYYYYYYYYhhhY",
               "sYYYYYYYYYYYhhY", "sYYYYYYYYYYYYYY", ".ssYYYYYYYYYYY.", "...sssYYYYYY..."],
    "bodyF":  ["...YYYYYYY...", ".YYYYYYYYYYY.", "YYYYYYYYYYYYY", "YYYYhhhhhYYYY", "YYYhhhhhhhYYY", "YYYhhhhhhhYYY",
               "sYYYhhhhhYYYs", "sYYYYYYYYYYYs", ".sYYYYYYYYYs.", "...ssYYYss..."],
    "hang":   ["...YYYYY...", "..YYYYYYY..", ".YYYYYYYYY.", ".YYhhhhhYY.", ".YYhhhhhYY.", "YYYhhhhhYYY", "YYYhhhhhYYY",
               "YYYYhhhYYYY", "sYYYYYYYYYs", "sYYYYYYYYYs", ".sYYYYYYYs.", "..ssYYYss.."],
    "curl":   ["....YYYYYYYYY....", "..YYYYYYYYYYYYY..", ".YYYYYYYYYYYYYYY.", "YYYYYYYYYYYYYYYYY", "YYYYYYYYYYYYYYYYY", "YYYYYYYYYYYYYYYYY",
               "sYYYYYYYYYYYYYYYY", ".sYYYYYYYYYYYYYY.", "...ssssYYYYYYY..."],
    "tail":   ["Y...", "YY..", "YYY.", "sYYY", ".sYY"],
    "tailUp": [".Y..", "YY..", "YY..", "YYY.", ".YYY"],
    "tailLow": ["YY..", "YYY.", "sYYY", ".sYY"],
    "wing":   ["..YYYYY", ".YYYYYY", "kYYYYYY", ".kkYYYk", "...kkk."],
    "wingUp": [".YY...", "YYYY..", "sYYYY.", ".sYYYY", "..sYYY", "...sY."],
    "wingMid": ["..YYYYY.", "YYYYYYYY", "sYYYYYYY", ".sssYYY."],
    "wingDown": ["...YY.", "..YYYY", ".YYYYY", "sYYYY.", "sYYY..", ".ss..."],
    "wingSide": [".YY", "YYY", "YYY", "sYY", "sY.", ".s."],
    "wingSideUp": ["Y..", "YY.", "YYY", "sYY", ".sY"],
    "wingWide": ["YY....", "YYYY..", "sYYYY.", ".sYYYY", "..ssYY"],
    "leg":    ["Oo...", "Oo...", "OOOO.", "oOOOO"],
    "legLift": ["Oo..", "OOO.", "oOOO"],
    "legBack": ["...Oo", "..OOo", ".OOO.", "OOo.."],
    "legTuck": ["..Oo", "OOOO", "oOO."],
    "legFwd": ["Oo....", ".Oo...", "..OOO.", "..oOOO"],
    "legTrail": ["..OOo", "OOOO.", "oOO.."],
    "footSit": [".OOO.", "oOOOO"],
    "footF":  [".OO.", "OOOO"],
    "legHang": ["Oo.", "Oo.", "OOO", "OOO", "oO."],
    "corn":   ["..CC...", ".COCC..", ".CCCOC.", ".COCCC.", ".CCOCC.", "LCCCOCL", "LLOCCLL", "LLLCLLL", ".LLLLL.", "..LLL.."],
    "cornBit": [".......", ".......", "...C.C.", ".CCCOC.", ".CCOCC.", "LCCCOCL", "LLOCCLL", "LLLCLLL", ".LLLLL.", "..LLL.."],
}
for name, r in P.items():
    P[name] = p.part(name, r)
# the far wing and the far leg are a shade darker, so the near ones stand out
for name in ("wingUp", "wingMid", "wingDown"):
    P[name + "Far"] = p.part(name + "Far", recolour(P[name], {"Y": "s"}))
for name in ("leg", "legLift", "legBack", "legFwd", "legTrail", "legTuck"):
    P[name + "Far"] = p.part(name + "Far", recolour(P[name], {"O": "o"}))


# 2. The head is one part: feathers, face, eyes and beak together, so it can also look the other way.
def head(kind="side", eyes="open", beak="shut", tuft="tuft", back=False, eye_dy=0):
    f = kind == "front"
    ls = [(P[tuft], 4, 0)] if tuft else []
    ls.append((P["headF" if f else "head"], 0, 4))
    for x in ((2, 9) if f else (4, 10)):
        ls.append((P[eyes], x, 7 + eye_dy))
    b = {"shut": "beakF", "open": "beakFOpen"}[beak] if f else {"shut": "beak", "open": "beakOpen"}[beak]
    ls.append((P[b], 4 if f else 8, (10 if f else 11) + eye_dy, "d"))
    h = combine(ls)
    return flip(h) if back else h


def at(part, x, y, edge=None, mirror=False):
    return (part, x, y, edge, mirror)


def duck(name, body=(-9, -9), hd=(-5, -18), tail=("tail", -3, 0), wing=("wing", 2, 3), far=(), near=(), behind=(), over=(),
         b="body", back=False, dy=0, **face):
    """body, hd: top left corners; tail and wing are places counted from the body; far legs go behind, near ones in front."""
    bx, by = body
    ls = list(behind) + [(tail[0], bx + tail[1], by + tail[2])] + list(far) + [(b, bx, by, "k")]
    if wing:
        ls.append((wing[0], bx + wing[1], by + wing[2], None if wing[0] == "wing" else "k"))
    ls += list(near)
    ls.append((head(back=back, **face), hd[0] - (2 if back else 0), hd[1] - 4, "d"))
    p.frame(name, ls + list(over), dy=dy)


SITFEET = [("footSit", 4, -1, "k"), ("footSit", 1, -1, "k")]


def sit(name, **o):
    o.setdefault("near", SITFEET)
    duck(name, **o)


# 3. The frames.
sit("sit")
sit("blink", eyes="shut")
sit("wig1", body=(-10, -9), tail=("tailUp", -3, -1), tuft="tuftB")           # idle2: the tail wiggles, the bottom with it
sit("wig2", body=(-8, -9), tail=("tailLow", -3, 2))
sit("glad", eyes="glad", beak="open")
sit("hop1", eyes="glad", beak="open", wing=None, behind=[("wingUpFar", -13, -14)], over=[("wingUp", -11, -12, "k")], tuft="tuftUp",
    near=[("legLift", -4, -1, "k"), ("legLift", 0, -1, "k")], dy=-3)
sit("hop2", eyes="glad", beak="open", wing=("wingDown", -1, 4), tuft="tuftB", near=[("legLift", -5, -1, "k"), ("legLift", 1, -1, "k")], dy=-5)
# wash: it turns its head back and nibbles its feathers
sit("wash1", hd=(-4, -16), back=True, eyes="shut", tuft="tuftB", wing=("wingMid", -3, 2))
sit("wash2", hd=(-4, -17), back=True, eyes="shut", beak="open", wing=("wingMid", -4, 1), tail=("tailUp", -3, -1))

# front
FRONTFEET = [("footF", -6, -1, "k"), ("footF", 0, -1, "k")]


def front(name, hd=(-8, -18), body=(-7, -9), wings="wingSide", wy=2, feet=FRONTFEET, b="bodyF", sway=0, dy=0, over=(), **face):
    bx, by = body
    w = P[wings]
    ls = [(w, bx + 1 - len(w[0]), by + wy), (flip(w), bx + len(P[b][0]) - 1, by + wy)]
    ls += [(b, bx, by, "k")] + list(feet)
    ls.append((head("front", **face), hd[0], hd[1] - 4, "d"))
    p.frame(name, ls + list(over), dy=dy)


front("front")
front("fall", wings="wingWide", wy=-1, tuft="tuftUp", beak="open", hd=(-8, -19),
      feet=[("legHang", -5, -2, "k"), ("legHang", 1, -2, "k", True)], dy=-2)
front("beg1", eyes="up", beak="open", eye_dy=-1, wings="wingWide", wy=0, hd=(-8, -19), body=(-7, -10), tuft="tuftUp")
front("beg2", eyes="up", beak="shut", eye_dy=-1, wings="wingSide", wy=2, hd=(-8, -18))
for n, s in (("dangle1", -1), ("dangle2", 1)):
    front(n, hd=(-8, -23), body=(-6 + s, -15), b="hang", wings="wingSide", wy=3, tuft="tuftLow", beak="open" if s > 0 else "shut",
          feet=[("legHang", -4 + 2 * s, -4), ("legHang", 1 + 2 * s, -4, None, True)])

# walk: a waddle. The body rocks, the head sways, the tail wags, one webbed foot after the other.
duck("walk1", body=(-9, -12), hd=(-4, -21), far=[("legBackFar", -10, -3)], near=[("leg", 0, -3, "k")], tail=("tailLow", -3, 2))
duck("walk2", body=(-9, -13), hd=(-5, -22), far=[("legTuckFar", -8, -4)], near=[("leg", -3, -3, "k")], tail=("tail", -3, 0))
duck("walk3", body=(-9, -12), hd=(-6, -21), far=[("legFar", 1, -3)], near=[("legBack", -10, -3, "k")], tail=("tailUp", -3, -1), wing=("wing", 3, 1))
duck("walk4", body=(-9, -13), hd=(-5, -22), far=[("legFar", -1, -3)], near=[("legTuck", -7, -4, "k")], tail=("tail", -3, 0))
# run: head forward, tiny wings out, long steps
duck("run1", body=(-9, -12), hd=(-3, -20), far=[("legBackFar", -11, -3)], near=[("legFwd", 1, -3, "k")], wing=None,
     behind=[("wingUpFar", -12, -17)], over=[("wingUp", -10, -15, "k")], tuft="tuftB", tail=("tailUp", -3, -1))
duck("run2", body=(-9, -14), hd=(-3, -22), far=[("legLiftFar", -1, -5)], near=[("legLift", -5, -5, "k")], wing=("wingMid", -2, 2),
     tuft="tuftB", tail=("tail", -3, 0))
duck("run3", body=(-9, -12), hd=(-3, -20), far=[("legFwdFar", 1, -3)], near=[("legBack", -11, -3, "k")], wing=("wingDown", 1, 3),
     tuft="tuftB", tail=("tailLow", -3, 2))
# jump
sit("crouch", hd=(-5, -16), tuft="tuftLow", tail=("tailUp", -3, -1), wing=("wingMid", -1, 3))
duck("air", body=(-9, -13), hd=(-4, -23), wing=None, behind=[("wingUpFar", -12, -18)], over=[("wingUp", -10, -16, "k")], tuft="tuftB",
     near=[("legLift", -5, -4, "k"), ("legLift", -1, -4, "k")])
sit("land", hd=(-5, -16), tuft="tuftUp", wing=("wingMid", -3, 1), near=[("footSit", 4, -1, "k"), ("footSit", -8, -1, "k", True)])
# fly: the tiny wings beat very fast, the feet trail behind
def fly(name, wing, far, near, dy=0, tuft="tuftB", **face):
    duck(name, body=(-9, -12), hd=(-3, -21), wing=None, behind=[(wing + "Far", far[0], far[1])], over=[(wing, near[0], near[1], "k")],
         far=[("legTrailFar", -11, -4)], near=[("legTrail", -8, -3, "k")], tuft=tuft, dy=dy, **face)


sit("bud", wing=("wingMid", -3, 1), tuft="tuftB")
duck("open", body=(-9, -11), hd=(-5, -20), wing=None, behind=[("wingUpFar", -12, -16)], over=[("wingUp", -10, -14, "k")], tuft="tuftUp",
     near=[("leg", -5, -3, "k"), ("leg", -1, -3, "k")])
fly("fly1", "wingUp", (-11, -18), (-10, -15))
fly("fly2", "wingMid", (-13, -13), (-12, -10), dy=-1)
fly("fly3", "wingDown", (-3, -7), (-6, -8))
fly("glide", "wingMid", (-14, -13), (-13, -10), eyes="glad")
# sleep: flat on its tummy, the beak resting on the floor
for n, up in (("sleep1", 0), ("sleep2", 1)):
    ls = [("tail", -14, -8 - up)]
    ls += [("curl", -12, -9, "k"), ("curl", -12, -8)] if up else [("curl", -12, -8, "k")]
    ls += [("wing", -11, -6 - up), (head(eyes="shut", tuft="tuftLow"), -3, -14, "d")]
    p.frame(n, ls)
# eat: a corn cob in front of it. It bends down, bites, then chews with a kernel in its beak.
sit("eat1", hd=(-5, -18), beak="open", over=[("corn", 10, -9, "K")])
sit("eat2", hd=(-3, -15), eyes="shut", behind=[("cornBit", 10, -9)], tuft="tuftB", tail=("tailUp", -3, -1))
sit("eat3", hd=(-5, -18), eyes="glad", beak="open", over=[("cornBit", 10, -9, "K"), (["CC", "CC"], 7, -9, "o")])

# 4. Which frames make which move.
MOVES = {"sit": "sit", "blink": "blink", "idle2": ("sit wig1 wig2 wig1", 170), "front": "front", "happy": ("glad hop1 hop2 hop1", 130),
         "wash": ("wash1 wash2", 210), "walk": ("walk1 walk2 walk3 walk4", 130), "run": ("run1 run2 run3", 85), "crouch": "crouch",
         "air": "air", "fall": "fall", "land": "land", "takeoff": "bud open", "fly": ("fly1 fly2 fly3 fly2", 45), "glide": "glide",
         "dangle": "dangle1 dangle2", "sleep": "sleep1 sleep2"}
EXTRA = {"eat": ("eat1 eat2 eat3", 220), "beg": ("beg1 beg2", 320)}
for a, f in MOVES.items():
    p.anim(a, *((f,) if isinstance(f, str) else f))

# 5. The colours. The beak, the feet and the corn stay as they are.
p.colour("yellow", "Yellow", {"K": "#8a5a1e", "Y": "#ffdc5a", "h": "#fff1a6", "s": "#f7c03a", "d": "#e8a82a", "k": "#cf8f1f",
                              "O": "#ff9a2e", "o": "#e2701c", "E": "#2b1d16", "e": "#6a4630", "G": "#ffffff", "c": "#ff9f8a",
                              "C": "#ffe36b", "L": "#6fbf4a"})
p.colour("brown", "Brown", {"K": "#54331b", "Y": "#a9743f", "h": "#f0d08a", "s": "#93622f", "d": "#7e5127", "k": "#69411d",
                            "E": "#1e120c", "e": "#4a2d1a", "c": "#e89a7a"})
p.colour("white", "White", {"K": "#55638a", "Y": "#ffffff", "h": "#fff0cf", "s": "#e1e7f3", "d": "#bfc9de", "k": "#97a5c4",
                            "E": "#232a3d", "e": "#4a5a86", "c": "#ffc2cf"})
p.colour("blue", "Soft blue", {"K": "#3c5c98", "Y": "#aad4ff", "h": "#dcefff", "s": "#8dbdf2", "d": "#74a5e0", "k": "#5c8cca",
                               "E": "#1c2a4a", "e": "#3f5f9c", "c": "#ffb6cf"})

# 6. Eat, beg and the food. If petlib does not know them yet they are put into the file here, after saving.
new = "eat" in petlib.ANIMS and hasattr(Pet, "food")
if new:
    for a, f in EXTRA.items():
        p.anim(a, *f)
    p.food("Corn cob", [("corn", -3, -9)])
    p.save()
else:
    keep = {n: p.frames[n] for a in EXTRA.values() for n in a[0].split()}
    p.frame("food", [("corn", -3, -9)])
    keep["food"] = p.frames["food"]
    p.save()
    path = os.path.join(ANIMALS, p.id + ".json")
    d = json.load(open(path, encoding="utf-8"))
    d["frames"].update(keep)
    for a, f in EXTRA.items():
        d["anims"][a] = {"frames": f[0].split(), "ms": f[1]}
    d["food"] = {"title": "Corn cob", "frame": "food"}
    letters = sorted(set("".join("".join(r) for r in d["frames"].values())) - {"."})
    for c, full in zip(d["colours"], p.colours):
        c["palette"] = {l: full["palette"][l] for l in letters}
    petlib.write(p.id, d)
    print("eat, beg and food added by draw_duckling itself")
