"""check.py [--no-food] <id> ... : is the pet file right? Exit code 0 = yes, 1 = no. Without a name: every pet.
eat, beg and food are checked when they are there. When one is not there yet: "WARNING: no eat / beg / food yet"
and exit code 1, unless --no-food is given."""
import re, sys
from petlib import ANIMS, GROUND, GROUPS, H, MID, W, box, differ, load, pet_ids

OPTIONAL = ("eat", "beg")                        # checked when there, a WARNING when not
FOOD = 12                                        # the food picture: at most 12 x 12, on the ground, around column 21

STAND = ["sit", "blink", "idle2", "front", "wash", "crouch", "land", "sleep"]   # every frame on the ground
STEP = {"walk": 2, "run": 4, "happy": 8}         # at least one frame on the ground, the others this much above at most
MOVES = {"walk": (3, 10), "run": (3, 14), "fly": (3, 8), "sleep": (2, 4), "dangle": (2, 8)}   # different frames, pixels between two


def check(id):
    bad, warn = [], []
    try:
        d = load(id)
    except Exception as e:
        return ["the file cannot be read: %s" % e], warn
    for k in ("format", "id", "title", "group", "w", "h", "faces", "flyStyle", "colours", "frames", "anims"):
        if k not in d:
            return ["'%s' is missing in the file" % k], warn
    if (d["format"], d["id"], d["w"], d["h"], d["faces"]) != (1, id, W, H, "right"):
        bad.append("format, id, w, h or faces is not 1, %s, %d, %d, right" % (id, W, H))
    if d["group"] not in GROUPS:
        bad.append("group '%s' is not one of %s" % (d["group"], ", ".join(GROUPS)))
    if not d["flyStyle"]:
        bad.append("flyStyle is empty")
    F, A = d["frames"], d["anims"]

    whole = set()
    for n, fr in F.items():
        if len(fr) != H or any(len(r) != W for r in fr):
            bad.append("%s: not %d rows of %d (rows %d, widths %s)" % (n, H, W, len(fr), sorted({len(r) for r in fr})))
        elif not box(fr):
            bad.append("%s: empty" % n)
        else:
            whole.add(n)
            edge = [(x, y) for y, r in enumerate(fr) for x, v in enumerate(r) if v not in ".K" and (x in (0, W - 1) or y in (0, H - 1))]
            if edge:
                bad.append("%s: cut off at the canvas edge (%d pixels, first at column %d row %d)" % (n, len(edge), *edge[0]))
    used = {c for fr in F.values() for r in fr for c in r} - {"."}

    if not 2 <= len(d["colours"]) <= 5:
        bad.append("%d colours, wanted 2 to 5" % len(d["colours"]))
    if len({c["id"] for c in d["colours"]}) != len(d["colours"]):
        bad.append("two colours have the same id")
    for c in d["colours"]:
        no = sorted(used - set(c["palette"]))
        if no:
            bad.append("colour %s has no letter %s" % (c["id"], " ".join(no)))
        for l, v in c["palette"].items():
            if len(l) != 1 or not re.fullmatch(r"#[0-9a-fA-F]{6}([0-9a-fA-F]{2})?", str(v)):
                bad.append("colour %s: %s = %s is not #rrggbb or #rrggbbaa" % (c["id"], l, v))

    ok = {}
    for a, (lo, hi, _) in ANIMS.items():
        if a not in A:
            if a not in OPTIONAL:
                bad.append("animation %s is missing" % a)
            continue
        fs, ms = A[a].get("frames", []), A[a].get("ms")
        if not lo <= len(fs) <= hi:
            bad.append("%s has %d frames, wanted %s" % (a, len(fs), lo if lo == hi else "%d to %d" % (lo, hi)))
        if not isinstance(ms, (int, float)) or ms < 20:
            bad.append("%s: ms is %s" % (a, ms))
        gone = [f for f in fs if f not in F]
        if gone:
            bad.append("%s names frames that are not there: %s" % (a, ", ".join(gone)))
        if fs and all(f in whole for f in fs):
            ok[a] = fs
    for a in A:
        if a not in ANIMS:
            bad.append("animation %s is not known" % a)

    hover = 4 if d["flyStyle"] == "floats" else 0
    up = lambda f: GROUND - box(F[f])[3]         # rows above the ground, below it = less than 0
    for a in STAND:
        for f in dict.fromkeys(ok.get(a, [])):
            if not 0 <= up(f) <= hover:
                bad.append("%s (%s): lowest pixel on row %d, the ground is row %d" % (f, a, GROUND - up(f), GROUND))
    for a, most in list(STEP.items()) + [("eat", 3), ("beg", 6)]:
        if a in ok:
            ups = [up(f) for f in ok[a]]
            if min(ups) > hover:
                bad.append("%s: no frame touches the ground (row %d)" % (a, GROUND))
            if min(ups) < 0 or max(ups) > most + hover:
                bad.append("%s: rows above the ground are %s, wanted 0 to %d" % (a, ups, most + hover))

    for a, (kinds, px) in MOVES.items():
        if a not in ok:
            continue
        fs = ok[a]
        n = len({"\n".join(F[f]) for f in fs})
        if n < kinds:
            bad.append("%s: only %d different frames, wanted %d" % (a, n, kinds))
        for i, f in enumerate(fs):
            g = fs[(i + 1) % len(fs)]
            if differ(F[f], F[g]) < px:
                bad.append("%s: %s and %s are nearly the same (%d pixels differ, wanted %d)" % (a, f, g, differ(F[f], F[g]), px))
    if "sit" in ok and "blink" in ok and not differ(F[ok["sit"][0]], F[ok["blink"][0]]):
        bad.append("blink is the same picture as sit")
    for a in ("idle2", "happy", "wash", "takeoff", "eat", "beg"):
        if a in ok and len({"\n".join(F[f]) for f in ok[a]}) < 2:
            bad.append("%s does not move" % a)
    if "eat" in ok and "sit" in ok and any(not differ(F[f], F[ok["sit"][0]]) for f in ok["eat"]):
        warn.append("eat: one frame is the same picture as sit, the food should be at its mouth in all three")

    food = d.get("food")
    if food is not None:
        fn = food.get("frame") if isinstance(food, dict) else None
        if not isinstance(food, dict) or not str(food.get("title") or "").strip():
            bad.append("food has no title")
        if fn != "food" or fn not in F:
            bad.append('food: "frame" must be "food" and that frame must be there')
        elif fn in whole:
            x0, y0, x1, y1 = box(F[fn])
            if x1 - x0 + 1 > FOOD or y1 - y0 + 1 > FOOD:
                bad.append("food is %d wide and %d high with its outline, the most is %d x %d" % (x1 - x0 + 1, y1 - y0 + 1, FOOD, FOOD))
            if y1 != GROUND:
                bad.append("food: lowest pixel on row %d, the ground is row %d" % (y1, GROUND))
            if abs((x0 + x1) / 2 - MID) > 3:
                bad.append("food: its middle is column %.1f, wanted near %d" % ((x0 + x1) / 2, MID))
            if x1 - x0 + 1 < 4 or y1 - y0 + 1 < 4:
                warn.append("food is only %d wide and %d high, hard to see" % (x1 - x0 + 1, y1 - y0 + 1))
            ink = {c for r in F[fn] for c in r} - set(".K")
            if "eat" in ok and not any(ink & set(r) for f in ok["eat"] for r in F[f]):
                warn.append("eat: no pixel in the food's colours (%s), the food should be at its mouth" % " ".join(sorted(ink)))
    elif "food" in F:
        warn.append('frame "food" is there but the field "food" is not: use p.food(title, part)')

    if "sit" in ok:
        x0, y0, x1, y1 = box(F[ok["sit"][0]])
        w, h = x1 - x0 + 1, y1 - y0 + 1
        if not (18 <= w <= 34 and 18 <= h <= 34):
            bad.append("the sitting pet is %d wide and %d high, wanted about 20 to 32" % (w, h))
        elif not (20 <= w <= 32 and 20 <= h <= 32):
            warn.append("the sitting pet is %d wide and %d high, best is 20 to 32" % (w, h))
        if abs((x0 + x1) / 2 - MID) > 5:
            warn.append("the sitting pet's middle is column %.1f, best is near %d" % ((x0 + x1) / 2, MID))
    for f in ok.get("dangle", []):
        x0, y0, x1, y1 = box(F[f])
        top = [x for r in F[f][y0:y0 + 3] for x, v in enumerate(r) if v != "."]
        if abs((min(top) + max(top)) / 2 - MID) > 5:
            warn.append("%s: its top is at column %.1f, the mouse pointer holds it near %d" % (f, (min(top) + max(top)) / 2, MID))
    return bad, warn


def hungry(id):
    """What is not there yet of eat, beg and food, as a list. An unreadable file gives an empty list (check says it)."""
    try:
        d = load(id)
        return [a for a in OPTIONAL if a not in d.get("anims", {})] + ([] if d.get("food") else ["food"])
    except Exception:
        return []


if __name__ == "__main__":
    fail = 0
    args = [a for a in sys.argv[1:] if a != "--no-food"]
    no_food = len(args) != len(sys.argv) - 1
    for id in args or pet_ids():
        bad, warn = check(id)
        print("%s: %s" % (id, "WRONG, %d things" % len(bad) if bad else "OK"))
        for b in bad:
            print("  wrong: " + b)
        for w in warn:
            print("  look at: " + w)
        gone = [] if no_food else hungry(id)
        if gone:
            print("  WARNING: no eat / beg / food yet (not there: %s). Exit code 1 until they are; --no-food skips this." % ", ".join(gone))
        fail |= bool(bad) or bool(gone)
    sys.exit(fail)
