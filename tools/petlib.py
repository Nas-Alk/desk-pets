"""Desk Pets drawing library.

A picture is text: one letter = one colour, "." = clear, "K" = the outline (added by itself).
Canvas 44 wide, 42 high. Places are (dx, dy) of a part's TOP LEFT corner: dx from column 21 (the middle),
dy from row 37 (the last row of the feet). So a part of h rows stands on the ground with dy = -(h - 1);
its outline then lands on row 38, the ground row. The pet faces RIGHT.
"""
import json, math, os

W, H, BASE, MID = 44, 42, 38, 21
GROUND = BASE                                   # the row of the lowest outline pixel of a standing frame
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ANIMALS, PICTURES = os.path.join(ROOT, "animals"), os.path.join(ROOT, "pictures")
GROUPS = ["Home", "Forest", "Birds", "Farm and desert", "Water", "Fantasy"]
# name: (least frames, most frames, usual ms per frame)
ANIMS = {"sit": (1, 1, 900), "blink": (1, 1, 170), "idle2": (2, 4, 260), "front": (1, 1, 130), "happy": (2, 4, 150),
         "wash": (2, 4, 190), "walk": (4, 4, 110), "run": (3, 4, 85), "crouch": (1, 1, 110), "air": (1, 1, 100),
         "fall": (1, 1, 100), "land": (1, 1, 90), "takeoff": (2, 2, 150), "fly": (3, 4, 80), "glide": (1, 1, 100),
         "dangle": (2, 2, 260), "sleep": (2, 2, 1500), "eat": (3, 3, 170), "beg": (2, 2, 340)}
OPTIONAL = ("eat", "beg")                       # a program that reads a file without them uses "happy" and no food picture
FOOD = 12                                       # the food picture is at most 12 wide and 12 high, its outline counted


# ---------------------------------------------------------------- parts: every helper gives back a list of rows
def rows(p):
    """A part from a list of strings or one text block; rows are made equally long."""
    if isinstance(p, str):
        p = [r.strip() for r in p.strip().splitlines()]
    n = max(len(r) for r in p)
    return [r.ljust(n, ".") for r in p]


def flip(p):
    """Left and right swapped."""
    return [r[::-1] for r in rows(p)]


def upside(p):
    """Top and bottom swapped."""
    return rows(p)[::-1]


def recolour(p, change):
    """recolour(part, {"A": "B"}): letters swapped."""
    return ["".join(change.get(c, c) for c in r) for r in rows(p)]


def oval(w, h, letter, shade=None):
    """A filled ellipse. shade: letter for its lower left rim, like the bunny's soft shadow."""
    return _shape(w, h, letter, shade, lambda x, y: ((x + .5 - w / 2) / (w / 2)) ** 2 + ((y + .5 - h / 2) / (h / 2)) ** 2 <= 1.02)


def rounded(w, h, r, letter, shade=None):
    """A filled box with corners of radius r."""
    def inside(x, y):
        cx, cy = min(max(x + .5, r), w - r), min(max(y + .5, r), h - r)
        return (x + .5 - cx) ** 2 + (y + .5 - cy) ** 2 <= r * r + .3
    return _shape(w, h, letter, shade, inside)


def _shape(w, h, letter, shade, inside):
    on = lambda x, y: 0 <= x < w and 0 <= y < h and inside(x, y)
    out = []
    for y in range(h):
        out.append("".join("." if not on(x, y) else shade if shade and y >= h / 2 and (not on(x, y + 1) or not on(x - 1, y)) else letter
                           for x in range(w)))
    return out


def combine(layers):
    """Several parts made into one part. layers: (part, x, y[, edge[, mirror]]) with x, y from 0 up."""
    ls = [_layer(l, {}) for l in layers]
    w = max(x + len(p[0]) for p, x, y, e in ls)
    h = max(y + len(p) for p, x, y, e in ls)
    g = [["."] * w for _ in range(h)]
    for p, x, y, e in ls:
        put(g, p, x, y, e)
    return ["".join(r) for r in g]


def line(points, letter, thick=1, edge=None, curve=False):
    """A tail, string or leg through points [(dx, dy), ...] in FRAME places. Gives a ready layer: use it as it is
    in a frame's list. thick 1, 2, 3...; curve=True makes it bend softly through the points."""
    pts = [(float(a), float(b)) for a, b in points]
    if curve and len(pts) > 2:
        at, out = (lambda i: pts[min(max(i, 0), len(pts) - 1)]), []
        for i in range(len(pts) - 1):
            a, b, c, d = at(i - 1), at(i), at(i + 1), at(i + 2)
            for k in range(13):
                t = k / 12
                out.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t
                                       + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
        pts = out
    on = set()
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] or pts):
        n = max(1, int(math.ceil(max(abs(x1 - x0), abs(y1 - y0)))))
        for k in range(n + 1):
            cx, cy = x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n
            for a in range(thick):
                for b in range(thick):
                    if thick > 2 and a in (0, thick - 1) and b in (0, thick - 1):
                        continue                # round ends
                    on.add((int(math.floor(cx + .5)) + a - (thick - 1) // 2, int(math.floor(cy + .5)) + b - (thick - 1) // 2))
    x0, y0 = min(x for x, _ in on), min(y for _, y in on)
    x1, y1 = max(x for x, _ in on), max(y for _, y in on)
    return (["".join(letter if (x, y) in on else "." for x in range(x0, x1 + 1)) for y in range(y0, y1 + 1)], x0, y0, edge)


# ---------------------------------------------------------------- putting parts on a picture
def put(g, p, x, y, edge=None):
    """Puts a part on a grid at x, y. edge: what the part touches turns into this letter, a soft line around it.
    Gives back how many pixels fell outside."""
    lost, hh, ww = 0, len(g), len(g[0])
    at = lambda c, r: 0 <= r < len(p) and 0 <= c < len(p[r]) and p[r][c] != "."
    if edge:
        for r in range(-1, len(p) + 1):
            for c in range(-1, len(p[0]) + 2):
                if at(c, r) or not (at(c - 1, r) or at(c + 1, r) or at(c, r - 1) or at(c, r + 1)):
                    continue
                if 0 <= y + r < hh and 0 <= x + c < ww and g[y + r][x + c] != ".":
                    g[y + r][x + c] = edge
    for r, s in enumerate(p):
        for c, v in enumerate(s):
            if v == ".":
                continue
            if 0 <= y + r < hh and 0 <= x + c < ww:
                g[y + r][x + c] = v
            else:
                lost += 1
    return lost


def outline(g, letter="K"):
    """Every clear pixel next to a filled one becomes the outline."""
    hh, ww = len(g), len(g[0])
    full = lambda r, c: 0 <= r < hh and 0 <= c < ww and g[r][c] not in (".", letter)
    add = [(r, c) for r in range(hh) for c in range(ww) if g[r][c] == "."
           and (full(r - 1, c) or full(r + 1, c) or full(r, c - 1) or full(r, c + 1))]
    for r, c in add:
        g[r][c] = letter


def small(p):
    """A small picture (heart, star) with a clear rim of one pixel and its outline."""
    p = rows(p)
    g = [["."] * (len(p[0]) + 2)] + [["."] + list(r) + ["."] for r in p] + [["."] * (len(p[0]) + 2)]
    outline(g)
    return ["".join(r) for r in g]


def _layer(l, parts):
    p, x, y = l[0], l[1], l[2]
    p = rows(parts[p] if isinstance(p, str) and p in parts else p)
    return (flip(p) if len(l) > 4 and l[4] else p), int(x), int(y), (l[3] if len(l) > 3 else None)


class Pet:
    def __init__(self, id, title, group, fly_style, faces="right"):
        self.id, self.title, self.group, self.fly_style, self.faces = id, title, group, fly_style, faces
        self.parts, self.frames, self.colours, self.anims, self.warn = {}, {}, [], {}, []
        self.food_title = None

    def part(self, name, p):
        """Keeps a part under a name, for use in frames."""
        self.parts[name] = rows(p)
        return self.parts[name]

    def frame(self, name, layers, dx=0, dy=0, over=(), under=(), outlined=True):
        """layers: back to front, each (part name or rows, dx, dy[, edge letter[, mirror True]]) or a line(...).
        over: layers put on after the outline (whiskers, a thin string in front); under: the same but only where
        nothing is drawn yet (a string behind the pet). dx, dy move the whole frame."""
        g = [["."] * W for _ in range(H)]
        lost = 0
        for l in layers:
            p, x, y, e = _layer(l, self.parts)
            lost += put(g, p, MID + x + dx, BASE - 1 + y + dy, e)
        if outlined:
            outline(g)
        for l in under:
            p, x, y, e = _layer(l, self.parts)
            t = [["."] * W for _ in range(H)]
            lost += put(t, p, MID + x + dx, BASE - 1 + y + dy)
            for r in range(H):
                for c in range(W):
                    if g[r][c] == ".":
                        g[r][c] = t[r][c]
        for l in over:
            p, x, y, e = _layer(l, self.parts)
            lost += put(g, p, MID + x + dx, BASE - 1 + y + dy, e)
        self._keep(name, g, lost)

    def copy(self, name, source, pixels=(), dx=0, dy=0):
        """A finished frame moved by dx, dy, then single pixels changed: (dx, dy, letter), "." clears one."""
        src, lost = self.frames[source], 0
        g = [["."] * W for _ in range(H)]
        lost += put(g, src, dx, dy)
        for x, y, v in pixels:
            g[BASE - 1 + y][MID + x] = v
        self._keep(name, g, lost)

    def food(self, title, layers, dx=0, dy=0, **more):
        """The pet's food: frame "food" (only the food, on the ground in the middle) and the field "food" of the file.
        layers: ONE part (its name, rows or a text block), put in the middle on the ground by itself,
        or a list of layers as in frame(). At most 12 wide and 12 high with its outline."""
        one = isinstance(layers, str) or (isinstance(layers, (list, tuple)) and layers and all(isinstance(r, str) for r in layers)
                                          and not (len(layers) == 4 and isinstance(layers[1], int)))
        if one:
            p = rows(self.parts[layers] if isinstance(layers, str) and layers in self.parts else layers)
            layers = [(p, -(len(p[0]) // 2), -(len(p) - 1))]
        self.frame("food", layers, dx, dy, **more)
        self.food_title = title
        b = box(self.frames["food"])
        if b and (b[2] - b[0] + 1 > FOOD or b[3] - b[1] + 1 > FOOD):
            self.warn.append("food: %d wide and %d high with its outline, the most is %d" % (b[2] - b[0] + 1, b[3] - b[1] + 1, FOOD))

    def raw(self, name, r):
        """A finished frame as 42 rows of 44."""
        self._keep(name, [list(s) for s in r], 0)

    def _keep(self, name, g, lost):
        if lost:
            self.warn.append("%s: %d pixels fell outside the canvas" % (name, lost))
        self.frames[name] = ["".join(r) for r in g]

    def colour(self, id, title, palette):
        """The first colour gives every letter; the next ones only what is different."""
        base = dict(self.colours[0]["palette"]) if self.colours else {}
        base.update(palette)
        self.colours.append({"id": id, "title": title, "palette": base})

    def anim(self, name, frames, ms=None):
        """frames: one name, "walk1 walk2" or a list. ms: how long each frame stays (left out: the usual time)."""
        self.anims[name] = {"frames": frames.split() if isinstance(frames, str) else list(frames), "ms": ms or ANIMS[name][2]}

    def save(self):
        used = [f for a in ANIMS if a in self.anims for f in self.anims[a]["frames"]]
        missing = sorted({f for f in used if f not in self.frames})
        if missing:
            raise SystemExit("%s: these frames are named in an animation but not drawn: %s" % (self.id, ", ".join(missing)))
        food = getattr(self, "food_title", None)
        if food and "food" not in self.frames:
            raise SystemExit("%s: food() was called but frame food is gone" % self.id)
        order = list(dict.fromkeys(used + (["food"] if food else [])))
        for f in self.frames:
            if f not in order:
                print("note: frame %s is in no animation, left out of the file" % f)
        letters = sorted(set("".join("".join(self.frames[f]) for f in order)) - {"."})
        cols = []
        for c in self.colours:
            no = [l for l in letters if l not in c["palette"]]
            if no:
                raise SystemExit("%s: colour %s has no %s" % (self.id, c["id"], " ".join(no)))
            cols.append(dict(c, palette={l: c["palette"][l] for l in letters}))
        data = {"format": 1, "id": self.id, "title": self.title, "group": self.group, "w": W, "h": H, "faces": self.faces,
                "flyStyle": self.fly_style, "colours": cols, "frames": {f: self.frames[f] for f in order},
                "anims": {a: self.anims[a] for a in ANIMS if a in self.anims}}
        if food:
            data["food"] = {"title": food, "frame": "food"}
        write(self.id, data)
        for w in self.warn:
            print("TOO BIG:" if w.startswith("food:") else "CUT OFF:", w)
        no = [a for a in OPTIONAL if a not in self.anims] + ([] if food else ["food"])
        if no:
            print("note: no %s yet (p.anim(\"eat\", ...), p.anim(\"beg\", ...), p.food(title, part))" % " / ".join(no))
        print("saved animals\\%s.json: %d frames, %d colours" % (self.id, len(order), len(cols)))


def write(id, data):
    os.makedirs(ANIMALS, exist_ok=True)
    path = os.path.join(ANIMALS, id + ".json")
    with open(path + ".tmp", "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(path + ".tmp", path)             # never half a file, others may be reading


# ---------------------------------------------------------------- reading and pictures, for check, sheet and family
def load(id):
    with open(os.path.join(ANIMALS, id + ".json"), encoding="utf-8") as f:
        return json.load(f)


def pet_ids():
    ids = [f[:-5] for f in os.listdir(ANIMALS) if f.endswith(".json") and not f.startswith("_")]
    return sorted(ids, key=lambda i: (i != "bunny", i))


def box(fr):
    """(first column, first row, last column, last row) of what is drawn."""
    px = [(x, y) for y, r in enumerate(fr) for x, v in enumerate(r) if v != "."]
    if not px:
        return None
    return min(x for x, _ in px), min(y for _, y in px), max(x for x, _ in px), max(y for _, y in px)


def differ(a, b):
    return sum(p != q for r, s in zip(a, b) for p, q in zip(r, s))


def picture(fr, palette, scale):
    """A frame as a see-through Pillow picture."""
    from PIL import Image
    im = Image.new("RGBA", (len(fr[0]), len(fr)), (0, 0, 0, 0))
    for y, r in enumerate(fr):
        for x, v in enumerate(r):
            if v != ".":
                h = palette[v].lstrip("#")
                im.putpixel((x, y), tuple(int(h[i:i + 2], 16) for i in range(0, len(h), 2)) + ((255,) if len(h) == 6 else ()))
    return im.resize((im.width * scale, im.height * scale), 0)


def font(size):
    from PIL import ImageFont
    return ImageFont.load_default(size)
