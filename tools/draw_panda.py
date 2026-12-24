"""The panda: round and chubby, black ears, eye patches, arms and legs. Runs as a clumsy roll, flies under a big green leaf,
eats bamboo. Same canvas and outline as the bunny (draw_bunny.py). Own helpers here: soft edges that know black from
white (paint), a quarter turn of a finished frame (turn) and the leaf (leaf)."""
import inspect
from petlib import Pet, W, H, MID, BASE, GROUND, rows, flip, oval, rounded, line, recolour, put, outline, box, load, write

p = Pet("panda", "Panda", "Forest", "leaf")

# ---------------------------------------------------------------- 1. the parts
# W white fur, s its soft shadow, d a line on white. N black fur, n its shadow, m a line or shine on black.
# e a closed eye. G the light in the eye, B the eye, c blush and tongue. L leaf green, l dark green, h light green.
PARTS = {
    "head": [".....WWWWWWWW....",
             "...WWWWWWWWWWWW..",
             "..WWWWWWWWWWWWWW.",
             ".WWWWWWWWWWWWWWW.",
             ".WWWWWNNNWWWWNNWW",
             "WWWWWNNNNWWWNNNNW",
             "WWWWNNGBNWWWNGBNW",
             "WWWWNNBBNWWWNBBNW",
             "WWWWNNNNWWNNWNNNW",
             "sWWWWNNWWWmmWWNNW",
             ".sWccWWWWWWWWWWW.",
             "..ssWWWWWWWWWWs.."],
    "front": ["....WWWWWWWWW....",
              "..WWWWWWWWWWWWW..",
              ".WWWWWWWWWWWWWWW.",
              ".WWWWWWWWWWWWWWW.",
              "WWWWNNNWWWNNNWWWW",
              "WWWNNNNWWWNNNNWWW",
              "WWNNGBNWWWNGBNNWW",
              "WWNNBBNWWWNBBNNWW",
              "WWNNNNWNNNWNNNNWW",
              "sWWNNWWWmWWWNNWWs",
              ".sccWWWWWWWWWccs.",
              "..ssWWWWWWWWWss.."],
    "ear": [".NNN.", "NNNNN", "NNNNN", "nNNNN"],
    "sitBody": ["....NNNNNNN....",
                "..NNNNNNNNNNN..",
                ".NNNNNNNNNNNNN.",
                ".WNNNNNNNNNNNW.",
                "WWWWNNNNNNNWWWW",
                "WWWWWWWWWWWWWWW",
                "WWWWWWWWWWWWWWW",
                "WWWWWWWWWWWWWWW",
                "sWWWWWWWWWWWWWW",
                "sWWWWWWWWWWWWWW",
                ".sWWWWWWWWWWWW.",
                "..sssWWWWWWW..."],
    "frontBody": ["...NNNNNNNNN...",
                  ".NNNNNNNNNNNNN.",
                  "NNNNWWWWWWWNNNN",
                  "NNNWWWWWWWWWNNN",
                  "NNNWWWWWWWWWNNN",
                  "NNNWWWWWWWWWNNN",
                  "nNNWWWWWWWWWNNn",
                  ".nWWWWWWWWWWWn.",
                  ".NNNNWWWWWNNNN.",
                  "NNNNNNsWsNNNNNN",
                  "nNNNNn...nNNNNn"],
    "frontTorso": ["...NNNNNNNNN...",
                   ".NNNNNNNNNNNNN.",
                   ".NNNWWWWWWWNNN.",
                   "..WWWWWWWWWWW..",
                   "..WWWWWWWWWWW..",
                   "..WWWWWWWWWWW..",
                   "..sWWWWWWWWWs..",
                   "..sWWWWWWWWWs..",
                   "...sWWWWWWWs..."],
    "tail": ["WW.", "WWW", "sWW"],
    "armSit": [".NNN.", "NNNNN", "NNNNN", "nNNNN", ".nNNN", "..nn."],
    "legSit": ["..NNNN..", ".NNNNNNm", "NNNNNNNN", "nNNNNNNm", ".nnnnNN."],
    "armWave1": ["...NNN", "..NNNN", "..NNNN", ".NNNN.", ".NNN..", "NNN...", "nN...."],
    "armWave2": ["....NNN", "...NNNN", "..NNNN.", ".NNNN..", ".NNN...", "NNN....", "nN....."],
    "armFace": [".NNN", "NNNN", "NNNN", "nNN.", "nN.."],
    "armRaise": ["NNN..", "NNNN.", "nNNNN", ".nNNN", "..nNN", "...NN"],
    "armDown": ["NNN", "NNN", "NNN", "NNN", "nNN", ".nn"],
    "legDown": ["NNNN", "NNNN", "NNNN", "NNNN", "nNNN", ".nn."],
    "footFront": ["NNNNN", "NNNNN", "nNNNn"],
    "walkBody": ["....WWWWWWWNNNNN...",
                 "..WWWWWWWWWNNNNNNN.",
                 ".WWWWWWWWWWNNNNNNNN",
                 "WWWWWWWWWWWNNNNNNNN",
                 "WWWWWWWWWWWNNNNNNNN",
                 "WWWWWWWWWWWWNNNNNNN",
                 "WWWWWWWWWWWWNNNNNNN",
                 "sWWWWWWWWWWWWNNNNN.",
                 ".sWWWWWWWWWWWWNNN..",
                 "..sssWWWWWWWWW....."],
    "leg": ["NNNN", "NNNN", "NNNN", "NNNN", "nNNN"],
    "legShort": ["NNNN", "NNNN", "nNNN"],
    "legBack": [".NNNNN", "NNNNNN", "nNNNN.", ".nn..."],
    "legFwd": ["NNNN..", "NNNNNN", ".nNNNN"],
    "pawTuck": ["NNNN", "nNNN", ".nn."],
    "armUpBack": [".NN.", "NNNN", "NNNN", "NNNN", "NNNN", "NNNN", "NNNN", "nNNN"],
    "pawBeg": ["NNN.", "NNNN", "NNNN", ".nNN"],
    # the food: a piece of bamboo with leaves
    "bamboo": [".......hLL", ".....hLLLl", "....hLLLl.", "....LLll..", "hhhlhhhhlh", "LLLlLLLLlL", "LLLlLLLLlL"],
    "stalk": [".........hL.", "........hLl.", "........Ll..", "hhlhhhlhhLLL", "LLlLLLlLL.lL"],
    "pawHold": [".NNN", "NNNN", "nNNN", ".nN."],
    "hang": ["..NNNNNNNNN..",
             ".NNNNNNNNNNN.",
             ".NNWWWWWWWNN.",
             "..WWWWWWWWW..",
             "..WWWWWWWWW..",
             ".WWWWWWWWWWW.",
             ".WWWWWWWWWWW.",
             ".WWWWWWWWWWW.",
             ".WWWWWWWWWWW.",
             ".sWWWWWWWWWs.",
             "..sWWWWWWWs..",
             "...ssWWWss..."],
}
for name, r in PARTS.items():
    p.part(name, r)

EDGE = {"W": "d", "s": "d", "N": "m", "n": "m", "L": "l", "h": "l"}


def eyes(part, kind):
    """The head with other eyes: shut (a soft line), glad (a little arch), up (looking up at you)."""
    g = [list(r) for r in p.parts[part]]
    spots = [(c, r) for r, row in enumerate(g) for c, v in enumerate(row) if v == "G"]      # the light of each eye
    for c, r in spots:
        for a, b in ((0, 0), (1, 0), (0, 1), (1, 1)):
            g[r + b][c + a] = "N"
        far = c > 8
        k = 1 if part == "front" and far else 0           # both eyes the same distance from the nose
        if kind == "shut":
            for a in ((0, 1) if part == "head" and far else (-1, 0, 1)):
                g[r + 1][c + a + k] = "e"
        elif kind == "glad":
            q = r - 1 if part == "head" else r            # one row up, away from the nose
            for a, b in ((-1, -1), (0, -1), (1, -1), (-2, 0), (2, 0), (-2, 1), (2, 1)):
                if g[q + b][c + a + k] == "W":
                    g[q + b][c + a + k] = "N"
            for a, b in ((-1, 0), (0, 0), (1, 0), (-1, 1), (1, 1)):
                g[q + b][c + a + k] = "e"
        elif kind == "up":
            g[r - 1][c] = "B"
            g[r - 1][c + 1] = "G"
            g[r][c] = g[r][c + 1] = "B"
    return ["".join(r) for r in g]


for h in ("head", "front"):
    for k in ("shut", "glad", "up"):
        p.part(h + "_" + k, eyes(h, k))


def paint(g, part, x, y, edge=True):
    """Like petlib.put, but the soft line around a part is 'd' on white and 'm' on black."""
    at = lambda c, r: 0 <= r < len(part) and 0 <= c < len(part[r]) and part[r][c] != "."
    if edge:
        for r in range(-1, len(part) + 1):
            for c in range(-1, len(part[0]) + 1):
                if at(c, r) or not (at(c - 1, r) or at(c + 1, r) or at(c, r - 1) or at(c, r + 1)):
                    continue
                if 0 <= y + r < H and 0 <= x + c < W:
                    g[y + r][x + c] = EDGE.get(g[y + r][x + c], g[y + r][x + c])
    return put(g, part, x, y)


def frame(name, layers, over=(), under=(), dx=0, dy=0):
    """layers back to front: (part name or rows, dx, dy[, soft edge True/False[, mirror]]) or a petlib line(...)."""
    g = [["."] * W for _ in range(H)]
    lost = 0

    def one(l):
        part = l[0]
        part = rows(p.parts[part] if isinstance(part, str) and part in p.parts else part)
        if len(l) > 4 and l[4]:
            part = flip(part)
        return part, MID + int(l[1]) + dx, BASE - 1 + int(l[2]) + dy, (l[3] if len(l) > 3 else True)
    for l in layers:
        part, x, y, e = one(l)
        lost += paint(g, part, x, y, bool(e))
    outline(g)
    for l in under:
        part, x, y, e = one(l)
        t = [["."] * W for _ in range(H)]
        lost += put(t, part, x, y)
        for r in range(H):
            for c in range(W):
                if g[r][c] == ".":
                    g[r][c] = t[r][c]
    for l in over:
        part, x, y, e = one(l)
        lost += put(g, part, x, y)
    if lost:
        print("CUT OFF: %s, %d pixels outside" % (name, lost))
    p.raw(name, ["".join(r) for r in g])


def turn(name, source, quarters, lift=0, dx=0):
    """A finished frame turned clockwise by quarters, put back on the ground (lift rows above it)."""
    fr = p.frames[source]
    x0, y0, x1, y1 = box(fr)
    n = max(x1 - x0 + 1, y1 - y0 + 1)
    sq = [["."] * n for _ in range(n)]
    ox, oy = (n - (x1 - x0 + 1)) // 2, (n - (y1 - y0 + 1)) // 2
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            sq[oy + y - y0][ox + x - x0] = fr[y][x]
    for _ in range(quarters % 4):
        sq = [[sq[n - 1 - c][r] for c in range(n)] for r in range(n)]
    b = box(["".join(r) for r in sq])
    g = [["."] * W for _ in range(H)]
    cx = (x0 + x1) // 2
    lost = put(g, ["".join(r[b[0]:b[2] + 1]) for r in sq[b[1]:b[3] + 1]], cx - (b[2] - b[0]) // 2 + dx, GROUND - lift - (b[3] - b[1]))
    if lost:
        print("CUT OFF: %s, %d pixels outside" % (name, lost))
    p.raw(name, ["".join(r) for r in g])


def leaf(w=30, t=4.2, bend=0.0):
    """The big leaf, seen from the side as a glider. bend below 0: tips up, above 0: tips down. Gives (rows, row of its middle)."""
    cx, cells = (w - 1) / 2.0, {}
    mid = lambda x: bend * ((x - cx) / cx) ** 2
    for x in range(w):
        u = abs(x - cx) / cx
        half = t * (1 - u ** 2.2) ** 0.75
        col = [y for y in range(-14, 15) if abs(y - mid(x)) <= half - 0.25]
        for y in col:
            cells[(x, y)] = "h" if y == col[0] and 2 < x < w - 3 else "L"
        if col and x > 0:
            cells[(x, int(round(mid(x))))] = "l"
    for x in range(4, w - 4, 5):                                   # the side veins
        y, s = int(round(mid(x))), (1 if x < cx else -1)
        for k in (1, 2):
            for q in (y - k, y + k):
                if cells.get((x - s * k, q)) == "L":
                    cells[(x - s * k, q)] = "l"
    y0, y1 = min(y for _, y in cells), max(y for _, y in cells)
    return ["".join(cells.get((x, y), ".") for x in range(w)) for y in range(y0, y1 + 1)], int(round(mid(cx))) - y0


# ---------------------------------------------------------------- 2. the poses
def face(x, y, h="head", look=None, ears=(0, 0)):
    """Ears behind, head in front. x, y = the head's top left corner."""
    a, b = ears
    far = 12 if h.startswith("head") else 12
    return [("ear", x + a, y - 2 + b), ("ear", x + far - a, y - 2 + b, True, True), (h + ("_" + look if look else ""), x, y)]


def sit(name, head=(-9, -22), look=None, arm=("armSit", 2, -8), tail=(-10, -4), behind=(), over=(), ears=(0, 0), top=()):
    ls = list(behind) + [("tail", *tail), ("sitBody", -8, -11), ("legSit", 0, -4)]
    arm_over = arm and arm[0] != "armSit"
    if arm and not arm_over:
        ls.append(arm)
    ls += face(*head, look=look, ears=ears)
    if arm_over:
        ls.append(arm)
    frame(name, ls + list(over), over=top)


def front(name, y=0, look=None, arms="down", feet=0, head_dy=0, ears=(0, 0)):
    if arms == "down":
        ls = [("frontBody", -7, -10 + y)]
    else:
        up = -13 if arms == "up" else -15
        ls = [("armRaise", -12, up + y), ("armRaise", 8, up + y, True, True), ("frontTorso", -7, -10 + y),
              ("footFront", -7 - feet, -2 + y), ("footFront", 3 + feet, -2 + y, True, True)]
    frame(name, ls + face(-8, -22 + y + head_dy, "front", look, ears))


def walk(name, hn=0, hf=0, fn=0, ff=0, up=(), bob=0, head=(-3, -20), tail=-10, look=None, lift=0, short=False):
    """On all fours. hn hf fn ff: how far the near and far hind and front legs are forward; up: which legs are lifted."""
    leg, top = ("legShort", -2) if short else ("leg", -4)
    y = lambda k: top - (1 if k in up else 0) - lift
    dark = recolour(p.parts[leg], {"N": "n"})
    ls = [(dark, -8 + hf, y("hf"), False), (dark, 3 + ff, y("ff"), False), ("tail", -15, tail - bob - lift),
          ("walkBody", -12, -12 - bob - lift + (2 if short else 0)), (leg, -11 + hn, y("hn")), (leg, 0 + fn, y("fn"))]
    frame(name, ls + face(head[0], head[1] - bob - lift, look=look))


def fly(name, bend, legs=0, bob=0, look=None):
    lf, cy = leaf(30, 4.2, bend)
    dark = recolour(p.parts["legBack"], {"N": "n"})
    ls = [line([(-6, -18 + bob), (-3, -27)], "l"), (lf, -17, -29 - cy, False), ("armUpBack", -8, -20 + bob), (dark, -15, -5 + bob - legs, False), ("tail", -15, -11 + bob),
          ("walkBody", -12, -13 + bob), ("legBack", -18, -7 + bob + legs), ("pawTuck", 1, -5 + bob)]
    frame(name, ls + face(-3, -21 + bob, look=look))


# ---------------------------------------------------------------- 3. the frames
sit("sit")
sit("blink", look="shut")
sit("wave1", arm=("armWave1", 4, -15), head=(-9, -22), tail=(-10, -5))
sit("wave2", arm=("armWave2", 5, -16), head=(-10, -22), look="glad", tail=(-11, -5))
sit("wash1", look="shut", arm=("armFace", 4, -13))
sit("wash2", look="shut", arm=("armFace", 4, -15), head=(-9, -21))
front("front")
front("glad", look="glad")
front("hop1", y=-2, look="glad", arms="up", feet=1)
front("hop2", y=-5, look="glad", arms="high", feet=2, ears=(-1, 0))
front("fall", y=-1, arms="high", feet=2, head_dy=-1)

walk("walk1", hn=-2, hf=2, fn=2, ff=-2)
walk("walk2", up=("hf", "fn"), bob=1, hf=0, fn=0, tail=-11)
walk("walk3", hn=2, hf=-2, fn=-2, ff=2)
walk("walk4", up=("hn", "ff"), bob=1, tail=-11)
walk("crouch", hn=-2, fn=2, hf=1, ff=-1, short=True, head=(-2, -17), tail=-8)
walk("land", hn=-3, fn=3, hf=2, ff=-2, short=True, head=(-3, -18), tail=-9, look="shut")
frame("air", [(recolour(p.parts["legBack"], {"N": "n"}), -14, -7, False), ("tail", -15, -15), ("walkBody", -12, -17),
              ("legBack", -17, -9), ("legFwd", 2, -9)] + face(-2, -27))

# the clumsy roll: one ball, turned a quarter each frame
frame("ball", [("tail", -11, -15), (oval(19, 19, "W", "s"), -10, -18), (oval(12, 12, "N", "n"), -3, -18),
               (oval(9, 7, "N", "n"), -9, -6), (["m", "m"], -1, -4, False), ("armSit", 0, -6)] + face(-4, -12, look="glad"))
turn("roll1", "ball", 0)
turn("roll2", "ball", 1, lift=1)
turn("roll3", "ball", 2)
turn("roll4", "ball", 3, lift=2)

# the leaf
small_leaf, sy = leaf(13, 2.6, 0.5)
sit("takeoff1", arm=("armWave1", 4, -15), behind=[(small_leaf, 2, -27 - sy, False)], top=[line([(8, -15), (8, -26)], "l")])
big, by = leaf(30, 4.2, 1.5)
sit("takeoff2", arm=("armWave2", 5, -16), head=(-9, -21), look="glad", behind=[(big, -12, -29 - by, False)],
    top=[line([(10, -16), (10, -27)], "l")])
fly("fly1", -2.5, legs=-1, bob=0)
fly("fly2", 0.0, legs=0, bob=1)
fly("fly3", 2.5, legs=1, bob=2)
fly("glide", -1.0, legs=-2, bob=0, look="glad")

# held up by the mouse pointer: the body and the legs swing
for n, s in (("dangle1", -1), ("dangle2", 1)):
    frame(n, [("legDown", -6 + 2 * s, -9), ("legDown", 2 + 2 * s, -9, True, True), ("hang", -6 + s, -19),
              ("armDown", -8 + s, -17), ("armDown", 5 + s, -17, True, True)] + face(-8, -30, "front", "up" if s < 0 else None))

# eating bamboo: it goes into the mouth bit by bit; asking for food: both paws under the chin
def eat(name, bitten, head=(-9, -22), look=None):
    y = head[1] + 7                                                # the stick ends at the mouth, below the eyes
    sit(name, arm=None, head=head, look=look, over=[([r[bitten:] for r in p.parts["stalk"]], 2, y), ("armFace", 4, y + 5)])


eat("eat1", 0)
eat("eat2", 1, head=(-9, -21), look="shut")
eat("eat3", 3, look="glad")
for n, y in (("beg1", 0), ("beg2", -1)):
    frame(n, [("frontTorso", -7, -10), ("footFront", -8, -2), ("footFront", 4, -2, True, True)] + face(-8, -22 + y, "front", "up")
          + [("pawBeg", -5, -10 + y), ("pawBeg", 2, -10 + y, True, True)])
p.food("Bamboo", "bamboo")

# asleep on its belly
for n, k in (("sleep1", 0), ("sleep2", 1)):
    frame(n, [("tail", -16, -7 - k), (rounded(22, 11 + k, 5, "W", "s"), -14, -10 - k), (oval(8, 5, "N", "n"), -14, -4),
              (oval(11, 11 + k, "N", "n"), -4, -10 - k), (["NNNN", "nNNN"], 13, -1)] + face(0, -11, look="shut"))

# ---------------------------------------------------------------- 4. which frames make which move
p.anim("sit", "sit")
p.anim("blink", "blink")
p.anim("idle2", "wave1 wave2 wave1 wave2", 240)
p.anim("front", "front")
p.anim("happy", "glad hop1 hop2 hop1")
p.anim("wash", "wash1 wash2")
p.anim("walk", "walk1 walk2 walk3 walk4", 130)
p.anim("run", "roll1 roll2 roll3 roll4", 95)
p.anim("crouch", "crouch")
p.anim("air", "air")
p.anim("fall", "fall")
p.anim("land", "land")
p.anim("takeoff", "takeoff1 takeoff2")
p.anim("fly", "fly1 fly2 fly3 fly2", 110)
p.anim("glide", "glide")
p.anim("dangle", "dangle1 dangle2")
p.anim("sleep", "sleep1 sleep2")
p.anim("eat", "eat1 eat2 eat3")
p.anim("beg", "beg1 beg2")

# ---------------------------------------------------------------- 5. the colours
p.colour("blackwhite", "Black and white", {
    "K": "#56628c", "W": "#ffffff", "s": "#dde4f0", "d": "#b6c1d8", "N": "#2d303e", "n": "#1e202b", "m": "#565c74", "e": "#b9c6e6",
    "G": "#ffffff", "B": "#9c6b40", "c": "#ffbfcd", "L": "#6cc24a", "l": "#3c8a3a", "h": "#a9e56e"})
p.colour("browncream", "Brown and cream", {
    "K": "#4f3520", "W": "#f8edd6", "s": "#e9d6b4", "d": "#cfb58c", "N": "#8d5b35", "n": "#704526", "m": "#b58253", "e": "#f0d3a4",
    "B": "#2c1a0d", "c": "#f5b5a2"})
p.colour("grey", "Grey", {
    "K": "#46536b", "W": "#f3f6fa", "s": "#d5dce6", "d": "#acb7c7", "N": "#7a879b", "n": "#637085", "m": "#a3afc0", "e": "#e3eaf4",
    "B": "#22304a", "c": "#ffc3cf"})
p.colour("pink", "Pink", {
    "K": "#8a4568", "W": "#fff4f7", "s": "#fbdce6", "d": "#eeb6ca", "N": "#d9739c", "n": "#bd5b85", "m": "#f3a5c2", "e": "#ffe0ec",
    "B": "#5a2040", "c": "#ffb0c4"})
p.save()
