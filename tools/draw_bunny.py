"""The bunny: hops, flies with small wings, eats a carrot. The model for the other pets: copy this file."""
from petlib import Pet, flip, small, write

p = Pet("bunny", "Bunny", "Home", "wings")

# 1. The parts, as text. G is the light in the eye: always white, also on a black bunny.
PARTS = {
    "head": ["...WWWWWWWW...", ".WWWWWWWWWWWW.", ".WWWbbbWWWbbb.", "WWWWbGBWWWbGBW", "WWWWbBBWWWbBBW", "WWWWBBBWnWBBBW", "sWccWWWWWWWWcc", ".sWWWWWWWWWWW.", "...sWWWWWWWs.."],
    "front": ["...WWWWWWWW...", ".WWWWWWWWWWWW.", ".WbbbWWWWbbbW.", "WWbGBWWWWbGBWW", "WWbBBWWWWbBBWW", "WWBBBWnnWBBBWW", "WccWWWWWWWWccW", ".WWWWWWWWWWWW.", "...sWWWWWWs..."],
    "shut": ["WWW", "WWW", "eWe", "WeW"],
    "glad": ["WWW", "WeW", "eWe", "WWW"],
    "ear": [".WW.", "WWWW", "WPPW", "WPPW", "WPPW", "WPPW", "WPPW", "WPPW", "WWWW"],
    "earBent": ["......", "......", ".WWW..", "WWWWW.", "WPPWWW", ".WWPPW", "..WPPW", "..WPPW", "..WWWW"],
    "earBack": [".WWW.......", "WWWWWW.....", "WWPPWWW....", ".WWPPWWW...", "..WWPPWWW..", "...WWPPWWW.", "....WWWWWW."],
    "earLow": ["..WWWWWW", "WWWPPPWW", "WPPPPWWW", ".WWWWW.."],
    "sitBody": ["....WWWWWWWW.", "..WWWWWWWWWW.", ".WWWWWWWWWWW.", "WWWWWWWWWWWWW", "WWWkkkWWWWWWW", "WWWWWWkWWWWWW", "sWWWWWkWWkWWW", ".sWWWWWkWWkWW"],
    "frontBody": ["..WWWWWWWW..", ".WWWWWWWWWW.", ".WWWWWWWWWW.", "WWWWWWWWWWWW", "WWWWWWWWWWWW", "sWWWWWWWWWWs", "sWWkWWWWkWWs", ".WWWWkkWWWW."],
    "tail": [".WW.", "WWWW", "sWWW", ".ss."],
    "paw": ["WW", "WW", "ss"],
    "pawUp": [".WWW", "WWWs", "WWs."],
    "long": [".....WWWWWWW...", "..WWWWWWWWWWWW.", ".WWWWWWWWWWWWWW", "WWWWWWWWWWWWWWW", "WWWkkkWWWWWWWWW", "WWWWWWkWWWWWWWW", "sWWWWWkWWWWWWWs", ".sWWWWkWWWWWWs.", "..ssWWWWWWWss.."],
    "footFlat": ["WWWW", "sWWWW"],
    "footBack": ["..WWW", "WWWW.", "sW..."],
    "footUnder": ["WWWW", ".sWW"],
    "handFwd": ["WWW..", ".WWWW", "...ss"],
    "handDown": ["WW", "WW", "sW"],
    "handIn": ["WWW", "sW."],
    "wingUp": ["..VV...........", ".VVVV..........", "VVVVVV.........", "vVVVVVV........", ".vVVVVVV.......", "vVvVVVVVV......", "VVVvVVVVVV.....", ".vVVvVVVVVV....", "..vVVvVVVVVV...", ".VVVVVvVVVVV...", ".vvVVVVvVVVVV..", "...vvVVVvVVVV..", ".....vvVVVVVVV.", ".......vvVVVVV.", ".........vvVVVV", "...........vVVV"],
    "wingMid": ["....VVVVVV......", ".VVVVVVVVVVV....", "VVVVVVVVVVVVVV..", ".vvvVVVVVVVVVVV.", "..VVVvvVVVVVVVVV", "...vvVVVvvVVVVVV", ".....vvVVVvVVVV.", ".......vvvVVVV.."],
    "wingDown": ["......VVVV.", "....VVVVVVV", "...VVVVVVVV", "..VVVVvVVVV", "..VVVvVVVV.", ".VVVvVVVVv.", ".VVvVVVVv..", "VVvVVVvV...", "VvVVVvv....", ".vVVv......", "..vv......."],
    "wingBud": ["VVV..", "vVVVV", ".vvVV"],
    "curl": [".....WWWWWWWW......", "...WWWWWWWWWWWW....", "..WWWWWWWWWWWWWWW..", ".WWWWWWWWWWWWWWWWW.", "WWWWWWWWWWWWWWWWWW.", "WWWWWWWWWWWWWWWWWWW", "sWWWWWWWWWWWWWWWWWW", "sWWWWWWWWWWWWWWWWWs", ".ssssWWWWWWWWWsss.."],
    "sleepHead": ["...WWWWWWW..", ".WWWWWWWWWW.", "WWWWWWWWWWWW", "WWWWWWWWWWWW", "WWeWWeWWeWWe", "WWWeeWWnWeeW", ".ccWWWWWWWc.", "..sWWWWWWs.."],
    "hang": ["..WWWWWWWW..", ".WWWWWWWWWW.", ".WWWWWWWWWW.", ".WWWWWWWWWW.", ".WWWWWWWWWW.", "WWWWWWWWWWWW", "WWWWWWWWWWWW", "WWWWWWWWWWWW", "sWWWWWWWWWWs", ".sWWWWWWWWs."],
    "legDown": ["WWW", "WWW", "WWW", "sWW", ".ss"],
    "armDown": ["WWW", "WWW", "sWW", ".ss"],
    # the food: a carrot, tip to the right. O orange, o its darker rings, L and l the leaves.
    "carrot": ["L.L.......", ".LOOOOo...", "lLOoOOOoOo", ".lOOOOo...", "l.l......."],
    "pawHold": ["WWW", "sWW"],
}
for name, r in PARTS.items():
    p.part(name, r)


# 2. One function puts the head, ears and body together, so nothing jumps between two frames.
def ears(kind, x, y):
    e = lambda part, dx, dy, m=False: (part, x + dx, y + dy, "k", m)
    return {"up": [e("ear", 2, -7), e("ear", 7, -7)], "bent": [e("earBent", 0, -7), e("ear", 7, -7)],
            "wide": [e("earBent", 0, -7), e("earBent", 8, -7, True)], "back": [e("earBack", -1, -5), e("earBack", -6, -4)], "none": []}[kind]


def bunny(name, body, head, h="head", ear="up", eyes=None, nose=False, behind=(), over=()):
    x, y = head
    ls = list(behind) + (ears(ear, x, y) + list(body) if ear != "back" else list(body) + ears(ear, x, y)) + [(h, x, y, "d")]
    if eyes:
        ls += [(eyes, x + dx, y + 2) for dx in ((2, 9) if h == "front" else (4, 10))]
    if nose:
        ls += [(["W"], x + 8, y + 5), (["n"], x + 8, y + 4)]
    p.frame(name, ls + list(over))


SIT = [("tail", -11, -6), ("sitBody", -8, -7, "k")]


def sit(name, head=(-7, -15), **o):
    bunny(name, SIT, head, **o)


def fly(name, wing, far, near):
    bunny(name, [("tail", -14, -9), ("footBack", -13, -3, "k"), ("long", -11, -10, "k"), ("handIn", 4, -3, "k"), (wing, *near, "k")],
          (-2, -18), behind=[(wing, *far)])


# 3. The frames.
sit("sit")
sit("breath", head=(-7, -14))
sit("blink", eyes="shut")
sit("nose", nose=True)
sit("twitch", ear="bent")
sit("glad", eyes="glad")
bunny("front", [("frontBody", -6, -7)], (-7, -15), h="front")
sit("wash1", eyes="shut", over=[("pawUp", 2, -8, "k")])
sit("wash2", eyes="shut", head=(-7, -14), over=[("pawUp", 3, -12, "k")])
bunny("crouch", [("tail", -14, -6), ("long", -11, -8, "k"), ("footFlat", -10, -1, "k"), ("handDown", 3, -2, "k")], (-3, -13), ear="back")
bunny("push", [("tail", -14, -8), ("footBack", -14, -2, "k"), ("long", -11, -10, "k"), ("handIn", 4, -4, "k")], (-2, -18), ear="back")
bunny("air", [("tail", -14, -8), ("long", -11, -10, "k"), ("footUnder", -9, -1, "k"), ("handFwd", 3, -2, "k")], (-2, -17), ear="back")
bunny("land", [("tail", -13, -10), ("long", -11, -10, "k"), ("footUnder", -9, -1, "k"), ("handDown", 3, -2, "k")], (-2, -15))
bunny("run1", [("tail", -14, -8), ("footBack", -15, -3, "k"), ("long", -11, -10, "k"), ("handFwd", 4, -3, "k")], (-2, -17), ear="back")
bunny("run2", [("tail", -14, -7), ("long", -11, -9, "k"), ("footUnder", -10, -1, "k"), ("handDown", 3, -2, "k")], (-2, -16), ear="back")
bunny("run3", [("tail", -13, -9), ("long", -11, -11, "k"), ("footUnder", -5, -2, "k"), ("handIn", 0, -2, "k")], (-2, -18), ear="back")
bunny("fall", [("tail", -11, -7), ("frontBody", -6, -8), ("footUnder", -7, -1, "k"), ("footUnder", 1, -1, "k")], (-7, -16), h="front")
sit("bud", behind=[("wingBud", -12, -12)])
sit("open", behind=[("wingUp", -18, -23)])
fly("fly1", "wingUp", (-12, -25), (-18, -24))
fly("fly2", "wingMid", (-14, -20), (-18, -16))
fly("fly3", "wingDown", (-7, -10), (-13, -10))
fly("glide", "wingMid", (-14, -21), (-18, -17))
bunny("spin1", [("tail", -14, -8), ("footBack", -15, -5, "k"), ("long", -11, -10, "k"), ("handFwd", 4, -5, "k")], (-2, -17), ear="wide", eyes="glad")
bunny("spin2", [("frontBody", -6, -8), ("footUnder", -9, -2, "k"), ("footUnder", 4, -2, "k", True)], (-7, -16), h="front", ear="wide", eyes="glad")
for n, curl in (("sleep1", [("curl", -11, -8)]), ("sleep2", [("curl", -11, -9), ("curl", -11, -8)])):
    bunny(n, curl + [("tail", -13, -4, "k"), ("earLow", -4, -9, "k")], (-1, -7), h="sleepHead", ear="none")
# Held up by the mouse pointer, the long body and the legs swing from side to side.
for n, s in (("dangle1", -1), ("dangle2", 1)):
    bunny(n, [("legDown", -5 + 2 * s, -4), ("legDown", 2 + 2 * s, -4), ("hang", -6 + s, -13, "k"),
              ("armDown", -7 + s, -11, "k"), ("armDown", 4 + s, -11, "k", True)], (-7, -21), h="front", ear="wide")

# Eating and asking for food. The carrot's tip is at the mouth, the head nods while it chews.
p.part("carrotIn", flip(PARTS["carrot"]))
def eat(name, cx, head=(-7, -15), **o):
    sit(name, head=head, over=[("carrotIn", cx, head[1] + 5, "k"), ("pawHold", cx + 2, head[1] + 9, "k")], **o)
eat("eat1", 3)
eat("eat2", 2, head=(-7, -14), eyes="shut")
eat("eat3", 2, eyes="glad")
sit("beg1", head=(-7, -16), over=[("pawUp", 1, -9, "k"), ("pawUp", 5, -9, "k")])
sit("beg2", head=(-7, -15), ear="bent", over=[("pawUp", 1, -8, "k"), ("pawUp", 5, -8, "k")])
p.food("Carrot", "carrot")

# 4. Which frames make which move.
p.anim("sit", "sit")
p.anim("blink", "blink")
p.anim("idle2", "nose breath twitch breath", 330)
p.anim("front", "front")
p.anim("happy", "glad spin1 spin2 glad")
p.anim("wash", "wash1 wash2")
p.anim("walk", "crouch push air land")
p.anim("run", "run1 run2 run3")
p.anim("crouch", "crouch")
p.anim("air", "push")
p.anim("fall", "fall")
p.anim("land", "land")
p.anim("takeoff", "bud open")
p.anim("fly", "fly1 fly2 fly3 fly2")
p.anim("glide", "glide")
p.anim("dangle", "dangle1 dangle2")
p.anim("sleep", "sleep1 sleep2")
p.anim("eat", "eat1 eat2 eat3")
p.anim("beg", "beg1 beg2")

# 5. The colours: the first gives every letter, the next ones what is different.
WHITE = {"W": "#ffffff", "s": "#dfe7f5", "d": "#b7c5e0", "k": "#8d9fc4", "K": "#4d5f8c", "B": "#3a8dff", "b": "#1a50c4", "G": "#ffffff",
         "P": "#ffb3c7", "n": "#f2718f", "e": "#44568c", "c": "#ffd0dc", "V": "#d3e8ff", "v": "#93bdf5",
         "O": "#ff8a2a", "o": "#d9621a", "L": "#58b84a", "l": "#2f8a3a"}
p.colour("white", "White", WHITE)
p.colour("black", "Black", {"W": "#2a2c36", "s": "#20222b", "d": "#4d5264", "k": "#626981", "K": "#8f98b3", "B": "#ff3030", "b": "#c00d1e",
                            "P": "#8a4a5c", "n": "#ff7d95", "e": "#ff8a8a", "c": "#5a3542", "V": "#c23a48", "v": "#8a1f30"})
p.colour("brown", "Brown", {"W": "#b9824f", "s": "#a06d3f", "d": "#8a5a33", "k": "#734826", "K": "#4a2c17", "B": "#4a2a14", "b": "#26140a",
                            "P": "#f0b79c", "n": "#7a2f2a", "e": "#3a2010", "c": "#d8946f", "V": "#ffeccc", "v": "#e2bd88"})
p.colour("grey", "Grey", {"W": "#aab2c0", "s": "#959eae", "d": "#7d8799", "k": "#687286", "K": "#3d4557", "B": "#33496e", "b": "#18233a",
                          "P": "#f0b4c2", "n": "#c9566f", "e": "#2c3446", "c": "#cfa9b6", "V": "#e9eff8", "v": "#b4c3da"})
p.save()

# 6. The little pictures the program draws itself.
HEART = [".HH.HH.", "HhHHHHH", "HHHHHHH", ".HHHHH.", "..HHH..", "...H..."]
write("_fx", {"format": 1, "id": "_fx", "frames": {
    "heart1": small(HEART),
    "heart2": small([".H.H.", "HhHHH", ".HHH.", "..H.."]),
    "z1": ["ZZZZ", "..Z.", ".Z..", "ZZZZ"],
    "z2": ["ZZZZZ", "...Z.", "..Z..", ".Z...", "ZZZZZ"],
    "note": small(["..NNNNNN", "..NNNNNN", "..N....N", "..N....N", "NNN..NNN", "NNN..NNN"]),
    "star": small(["...S...", "...S...", "SSStSSS", ".SSSSS.", "..SSS..", ".SS.SS.", ".S...S."])},
    "palette": {"K": "#4d5f8c", "H": "#ff5c7f", "h": "#ffc2d0", "Z": "#5b93ee", "N": "#8a63e8", "S": "#ffd34d", "t": "#fff3c4"}})
