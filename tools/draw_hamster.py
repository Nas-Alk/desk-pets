"""The hamster: small and round, full cheeks, tiny ears, little pink feet. Flies sitting in a paper plane.
Letters: A fur, s fur shadow, k inner line, W white fur, w white shadow, E eye, e eye glow, G eye light, P pink,
c cheek blush, V paper and seed stripe, v paper shadow, Z seed shell, K outline (added by itself)."""
import petlib
from petlib import Pet, line, rows

p = Pet("hamster", "Hamster", "Home", "paper plane")


# ---------------------------------------------------------------- helpers of this file only
def poly(pts, letter, edge=None):
    """A filled shape through points in FRAME places; gives a ready layer like line()."""
    xs, ys = [a for a, _ in pts], [b for _, b in pts]
    on, n = set(), len(pts)
    for y in range(int(min(ys)), int(max(ys)) + 1):
        for x in range(int(min(xs)), int(max(xs)) + 1):
            ins = False
            for i in range(n):
                (ax, ay), (bx, by) = pts[i], pts[(i + 1) % n]
                if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
                    ins = not ins
            if ins:
                on.add((x, y))
    for i in range(n):
        l = line([pts[i], pts[(i + 1) % n]], letter)
        on |= {(l[1] + c, l[2] + r) for r, s in enumerate(l[0]) for c, v in enumerate(s) if v != "."}
    x0, y0 = min(x for x, _ in on), min(y for _, y in on)
    x1, y1 = max(x for x, _ in on), max(y for _, y in on)
    return (["".join(letter if (x, y) in on else "." for x in range(x0, x1 + 1)) for y in range(y0, y1 + 1)], x0, y0, edge)


def widen(face, n):
    """The face with its cheeks n pixels fuller on each side (rows 5 to 11)."""
    out = []
    for r, s in enumerate(face):
        e = 0 if r < 5 else n - 1 if r in (5, 11) else n
        a, b = len(s) - len(s.lstrip(".")), len(s.rstrip("."))
        fill = "W" if r > 6 else "A"
        left = ("s" if fill == "A" else "w") + fill * (e - 1) if e else ""
        if r > 6 and e:                         # the pouch is one white bulge, no old fur edge inside it
            s = s[:a] + s[a:a + 2].replace("s", "W").replace("A", "W").replace("w", "W") + s[a + 2:].replace("A", "W")
        out.append("." * (n + a - e) + left + s[a:b] + fill * e + "." * (n + len(s) - b - e))
    return out


def part(name, r, wide=None):
    r = rows(r)
    assert not wide or all(len(x) == wide for x in r), name
    return p.part(name, r)


# ---------------------------------------------------------------- 1. the parts
SIDE = part("side", ["......AAssAA......",
                     "....AAAAssAAAA....",
                     "...AAAAAssAAAAA...",
                     "..AAAAAAssAAAAAA..",
                     ".AAAAAAAAAAAAAAAA.",
                     "AAAAAAAAAAAAAAAAAA",
                     "AAAAAAAAAWWWAAAAAA",
                     "sAWWWWWWWWPWWWWWWW",
                     "sWWccWWWWWWWWWWccW",
                     "sWWWWWWWWWWWWWWWWW",
                     ".wWWWWWWWWWWWWWWW.",
                     "...wwWWWWWWWWww..."], 18)
FRONT = part("front", ["......AAssAA......",
                       "....AAAAssAAAA....",
                       "...AAAAAssAAAAA...",
                       "..AAAAAAssAAAAAA..",
                       ".AAAAAAAAAAAAAAAA.",
                       "AAAAAAAAAAAAAAAAAA",
                       "AAAAAAAWWWWAAAAAAA",
                       "AWWWWWWWPPWWWWWWWA",
                       "WWccWWWWWWWWWWccWW",
                       "WWWWWWWWWWWWWWWWWW",
                       ".wWWWWWWWWWWWWWWw.",
                       "...wwWWWWWWWWww..."], 18)
part("up", ["......AAssAA......",
            "....AAAAssAAAA....",
            "...AAAAAssAAAAA...",
            "..AAAAAAssAAAAAA..",
            ".AAAAAAAAAAAAAAAA.",
            "AAAAAAAAAWWWAAAAAA",
            "sAWWWWWWWWPWWWWWWW",
            "sWWccWWWWWWWWWWccW",
            "sWWWWWWWWkPkWWWWWW",
            "sWWWWWWWWWWWWWWWWW",
            ".wWWWWWWWWWWWWWWW.",
            "...wwWWWWWWWWww..."], 18)
for n in (1, 2):
    p.part("side%d" % n, widen(SIDE, n))
    p.part("front%d" % n, widen(FRONT, n))
part("eye", ["EEE", "EGE", "EEE", "EEe"])
part("eyeBig", ["EEE", "EGE", "EEE", "eEG"])
part("shut", ["E.E", ".E."])
part("glad", [".E.", "E.E"])
part("ear", [".AAA.", "APPPA", "APPPA", "AAPAA"])
part("earBack", ["AAA...", "APPAA.", "AAPPAA", "..AAAA"])
part("sitBody", ["...AAAAAAAAAAAA...",
                 "..AAAAAAAWWWWWWW..",
                 ".AAAAAAAWWWWWWWWW.",
                 "AAAAAAAWWWWWWWWWWW",
                 "AAAsssAWWWWWWWWWWW",
                 "AAAAAAsWWWWWWWWWWW",
                 "sAAAAAsWWWWWWWWWWW",
                 "sAAAAAAsWWWWWWWWWW",
                 ".sAAAAAAAWWWWWWWw.",
                 "..sssAAAAwwwwwww.."], 18)
SB = p.parts["sitBody"]
p.part("standBody", SB[:4] + [SB[3]] * 2 + SB[4:])
part("frontBody", ["...AAAAAAAAAA...",
                   "..AAWWWWWWWWAA..",
                   ".AAWWWWWWWWWWAA.",
                   "AAWWWWWWWWWWWWAA",
                   "AAWWWWWWWWWWWWAA",
                   "AAWWWWWWWWWWWWAA",
                   "AAWWWWWWWWWWWWAA",
                   "sAWWWWWWWWWWWWAs",
                   ".sAWWWWWWWWWWAs.",
                   "..sswwwwwwwwss.."], 16)
part("long", ["....AAAAAAAAAA...",
              "..AAAAAAAAAAAAAA.",
              ".AAAAAAAAAAAAAAAA",
              "AAAAAAAAAAAAAAAAA",
              "AAAAAAAAAAAAAAAAA",
              "AAAAAAAAAAAAAAAAA",
              "AAAAAAAAAAAAAAAAA",
              "AAAAAAAAAAAAAAAAA",
              "sAAAAAAAWWWWWWWWW",
              "sAAAAWWWWWWWWWWWW",
              ".sAAWWWWWWWWWWWW.",
              "..ssswwwWWWWww..."], 17)
part("hang", ["..AAWWWWWWAA..",
              ".AAWWWWWWWWAA.",
              ".AWWWWWWWWWWA.",
              ".AWWWWWWWWWWA.",
              ".AWWWWWWWWWWA.",
              "AAWWWWWWWWWWAA",
              "AAWWWWWWWWWWAA",
              "AAWWWWWWWWWWAA",
              "AAWWWWWWWWWWAA",
              "sAWWWWWWWWWWAs",
              ".sAWWWWWWWWAs.",
              "..ssAAAAAAss.."], 14)
part("curl", ["......AAAAAAAAAA......",
              "...AAAAAAAAAAAAAAAA...",
              ".AAAAAAAAAAAAAAAAAAAA.",
              ".AAAAAAAAAAAAAAAAAAAA.",
              "AAAAAAAAAAAAAAAAAAAAAA",
              "AAAAAAAAAAAAAAAAAAAAAA",
              "AAAAAAAAAAAAAAAAAAAAAA",
              "sAAAAAAAAAAAAAAAAAAAAA",
              "sAAAAAAAAAAAAAAAAAAAAs",
              ".ssAAAAAAAAAAAAAAAAss.",
              "...ssssssAAAAAAsss...."], 22)
part("sleepHead", ["...AAAAAAAA..",
                   ".AAAAAAAAAAA.",
                   "AAAAAAAAAAAAA",
                   "AAAAAAAAAAAAA",
                   "AAEAEAAAEAEAA",
                   "WWWEWWPWWEWWW",
                   "WccWWWWWWWccW",
                   ".WWWWWWWWWWW.",
                   "..wwWWWWWww.."], 13)
part("tail", ["AA", "sA"])
part("hand", ["PP"])
part("paw", ["PP", "PP"])
part("foot4", ["PPPP"])
part("foot3", ["PPP"])
part("legB", ["AA.", "AA.", "PPP"])
part("legF", ["WW.", "WW.", "PPP"])
part("legBack", ["..AA", "PPPA"])           # stretched out behind
part("legFwd", ["WW..", "WPPP"])            # stretched out in front
part("armL", ["PAA", "PAs"])
part("legDown", ["WW", "WW", "PP", "PP"])
part("seed", ["...Z...", "..ZVZ..", "..ZVZ..", ".ZZVZZ.", ".VZVZV.", "ZVZVZVZ", "ZVZVZVZ", "ZVZVZVZ", ".ZZVZZ.", "..ZZZ.."])
part("seedS", [".Z.", "ZVZ", "ZVZ", "ZVZ", ".Z."])
part("seedBit", ["Z.Z", "ZVZ", ".Z."])
part("seedHalf", ["ZVZ", "ZVZ", ".Z."])
part("sheet", ["VVVVVVVV", "VVVVVVVv", "VVVVVVvV", "VVVVVvVV", "VVVVvVVV", "VVVvVVVV", "VVVVVVVV"])


# ---------------------------------------------------------------- 2. head, sitting, on all fours, in the plane
def head(x, y, eyes="open", ear="up", puff=0, kind="side"):
    """x, y: top left corner of the face without puffed cheeks."""
    fr = kind == "front"
    ls = []
    if ear == "up":
        ls += [("ear", x + (0 if fr else 1), y - 2), ("ear", x + (13 if fr else 12), y - 2)]
    elif ear == "perk":
        ls += [("ear", x + (0 if fr else 1), y - 3), ("ear", x + (13 if fr else 12), y - 3)]
    elif ear == "back":
        ls += [("earBack", x - 1, y - 1, "k"), ("earBack", x + 9, y - 3)]
    ls.append((kind + (str(puff) if puff else ""), x - puff, y, "k"))
    for ex in ((4, 11) if fr else (6, 12)):
        if eyes == "open":
            ls.append(("eyeBig" if kind == "up" else "eye", x + ex, y + (3 if kind == "up" else 4)))
        else:
            ls.append((eyes, x + ex, y + 5))
    return ls


HANDS = {"rest": [(2, -5), (6, -5)], "cheek": [(2, -8), (7, -8)], "top": [(4, -12), (9, -12)], "washUp": [(2, -10), (7, -10)], "beg": [(2, -6), (7, -6)], "begUp": [(2, -7), (7, -7)],
         "mouth": [(-1, -7), (4, -7)],
         "high": [(-1, -7), (7, -7)], "none": []}


def sit(name, hy=0, hands="rest", body="sitBody", extra=(), behind=(), dy=0, **h):
    up = 2 if body == "standBody" else 0
    ls = list(behind) + [("tail", -10, -2), (body, -9, -9 - up), ("foot4", 0, 0, "k"), ("foot3", 5, 0, "k")]
    ls += head(-8, -18 - up + hy, **h)
    ls += [("paw" if y < -5 else "hand", x, y - up, "s" if y < -5 else "k") for x, y in HANDS[hands]]
    p.frame(name, ls + list(extra), dy=dy)


def four(name, nb, nf, fb, ff, by=0, hx=0, hy=0, dy=0, legs=("legB", "legF"), extra=(), **h):
    """On all fours. nb, nf, fb, ff: (place, lift) of the near back, near front, far back and far front leg."""
    lb, lf = legs
    ls = [("tail", -13, -6 + by), (lb, fb[0], -2 - fb[1]), (lf, ff[0], -2 - ff[1]), ("long", -12, -13 + by),
          (lb, nb[0], -2 - nb[1], "k"), (lf, nf[0], -2 - nf[1], "k")]
    p.frame(name, ls + head(-4 + hx, -15 + by + hy, **h) + list(extra), dy=dy)


def plane(name, flap, bob=0, dy=0, hands=True, **h):
    """Sits in a paper plane. flap: where the tip of the near wing is (-6 high ... -1 low)."""
    far = poly([(19, -8), (-12, -9), (-19, -9 + (flap - 4))], "v")
    keel = poly([(16, -8), (-12, -8), (-10, -2)], "v")
    near = poly([(19, -8), (-14, -8), (-20, flap)], "V", "v")
    ls = [far, ("sitBody", -8, -17 + bob)] + head(-7, -26 + bob, **h) + [keel, near]
    if hands:
        ls += [("hand", 3, -9, "k"), ("hand", 7, -9, "k")]
    p.frame(name, ls, dy=dy)


# ---------------------------------------------------------------- 3. the frames
sit("sit")
sit("blink", eyes="shut")
sit("stuff1", hands="mouth", extra=[("seedBit", 1, -9, "w")])
sit("stuff2", puff=1, hands="cheek")
sit("stuff3", puff=2, hands="rest", eyes="glad")
p.frame("front", [("frontBody", -8, -9), ("foot3", -7, 0, "k"), ("foot3", 4, 0, "k")] + head(-9, -18, kind="front")
        + [("hand", -4, -5, "k"), ("hand", 2, -5, "k")])
sit("glad", eyes="glad", hands="high")
sit("hop1", eyes="glad", hands="high", ear="perk", dy=-3)
sit("hop2", eyes="glad", hands="high", ear="perk", puff=1, dy=-6)
sit("wash1", eyes="shut", hands="cheek")
sit("wash2", eyes="shut", hands="washUp", hy=1)

four("walk1", (-12, 0), (6, 0), (-6, 0), (0, 0))
four("walk2", (-9, 1), (3, 0), (-8, 0), (5, 2), by=-1)
four("walk3", (-6, 0), (0, 0), (-12, 0), (6, 0))
four("walk4", (-8, 0), (5, 2), (-11, 1), (3, 0), by=-1)
four("run1", (-16, 1), (8, 1), (-14, 2), (10, 2), by=-1, hx=1, ear="back", legs=("legBack", "legFwd"), dy=-1)
four("run2", (-11, 0), (5, 0), (-13, 1), (7, 1), hx=1, ear="back")
four("run3", (-5, 0), (0, 0), (-7, 1), (2, 1), by=-1, ear="back")
four("crouch", (-10, 0), (3, 0), (-8, 0), (5, 0), by=1, hy=1, ear="back")
four("air", (-15, 1), (8, 2), (-13, 2), (10, 3), by=-1, hx=1, hy=-1, ear="back", legs=("legBack", "legFwd"), dy=-1)
four("land", (-12, 0), (5, 0), (-10, 0), (7, 0), by=1, hy=1, eyes="shut")
p.frame("fall", [("armL", -10, -10), ("armL", 8, -10, None, True), ("frontBody", -8, -11), ("foot3", -9, -1, "k"), ("foot3", 6, -1, "k")]
        + head(-9, -20, kind="front", ear="perk"))

sit("paper", hands="none", extra=[("sheet", 1, -7, "v"), ("hand", 0, -6, "k"), ("hand", 8, -6, "k")])
plane("board", -3, dy=2)
plane("fly1", -6, bob=-1, ear="back")
plane("fly2", -3, ear="back")
plane("fly3", -1, bob=1, ear="back")
plane("glide", -3, eyes="glad", ear="back")

for n, s in (("dangle1", -1), ("dangle2", 1)):
    p.frame(n, [("legDown", -5 + 2 * s, -4), ("legDown", 3 + 2 * s, -4), ("hang", -7 + s, -14),
                ("armL", -9 + s, -11), ("armL", 6 + s, -11, None, True)] + head(-9, -24, kind="front"))
for n, up in (("sleep1", 0), ("sleep2", 1)):
    p.frame(n, [("tail", -16, -3), ("curl", -14, -10 - up)] + ([("curl", -14, -10)] if up else [])
            + [("ear", -2, -11, "k"), ("ear", 6, -11, "k"), ("sleepHead", -2, -8, "k"), ("foot3", -9, 0, "k")], dx=2)

sit("eat1", hands="mouth", extra=[("seedS", 1, -10, "w")])
sit("eat2", hands="mouth", puff=1, eyes="shut", hy=1, extra=[("seedHalf", 1, -8, "w")])
sit("eat3", hands="mouth", eyes="glad", puff=2, extra=[("seedBit", 1, -9, "w")])
sit("beg1", body="standBody", kind="up", hands="beg")
sit("beg2", body="standBody", kind="up", hands="begUp", ear="perk", hy=-1)

# ---------------------------------------------------------------- 4. which frames make which move
p.anim("sit", "sit")
p.anim("blink", "blink")
p.anim("idle2", "stuff1 stuff2 stuff3 stuff2", 300)
p.anim("front", "front")
p.anim("happy", "glad hop1 hop2 hop1")
p.anim("wash", "wash1 wash2")
p.anim("walk", "walk1 walk2 walk3 walk4", 100)
p.anim("run", "run1 run2 run3", 60)
p.anim("crouch", "crouch")
p.anim("air", "air")
p.anim("fall", "fall")
p.anim("land", "land")
p.anim("takeoff", "paper board")
p.anim("fly", "fly1 fly2 fly3 fly2")
p.anim("glide", "glide")
p.anim("dangle", "dangle1 dangle2")
p.anim("sleep", "sleep1 sleep2")
EXTRA = {"eat": ("eat1 eat2 eat3", 200), "beg": ("beg1 beg2", 320)}
for a, (f, ms) in EXTRA.items():
    if a in petlib.ANIMS:
        p.anim(a, f, ms)

# ---------------------------------------------------------------- 5. the colours
p.colour("golden", "Golden and white", {"K": "#6e4526", "A": "#f4b550", "s": "#e09a3c", "k": "#c98236", "W": "#fff8ec", "w": "#f0dfc6",
                                        "E": "#2b1b14", "e": "#6a4634", "G": "#ffffff", "P": "#ffa7b6", "c": "#ffd0d4",
                                        "V": "#ffffff", "v": "#bccbe6", "Z": "#4b4038"})
p.colour("grey", "Grey", {"K": "#434a5c", "A": "#a9b0bd", "s": "#9098a7", "k": "#778091", "W": "#f6f8fc", "w": "#d9deea", "e": "#4a4f66"})
p.colour("white", "White", {"K": "#5a6488", "A": "#ffffff", "s": "#e2e7f3", "k": "#bcc5dc", "W": "#ffffff", "w": "#e2e7f3",
                            "E": "#3a1c2a", "e": "#8a3550", "c": "#ffd3dc"})
p.colour("cinnamon", "Cinnamon", {"K": "#5c311b", "A": "#cf7a45", "s": "#b76536", "k": "#99512a", "W": "#fff0de", "w": "#eed3b6",
                                  "e": "#6a3a26"})

# ---------------------------------------------------------------- 6. the food: a sunflower seed
FOOD = [("seed", -3, -9)]
if hasattr(p, "food"):
    p.food("Sunflower seed", FOOD)
else:
    p.frame("food", FOOD)
p.save()
if not hasattr(Pet, "food"):                       # petlib without food yet: the file gets it here
    d = petlib.load("hamster")
    d["frames"]["food"] = p.frames["food"]
    for a, (f, ms) in EXTRA.items():
        d["frames"].update({n: p.frames[n] for n in f.split()})
        d["anims"][a] = {"frames": f.split(), "ms": ms}
    d["food"] = {"title": "Sunflower seed", "frame": "food"}
    petlib.write("hamster", d)
    print("added by this file: eat, beg and food")
