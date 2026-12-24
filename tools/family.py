"""family.py [out.png] : pictures\\All pets.png, every pet of animals\\ side by side at 3x on a ground line, with names."""
import os, sys
from PIL import Image, ImageDraw
from petlib import GROUND, H, PICTURES, W, font, load, pet_ids, picture

S, COLS = 3, 6
pets = []
for i in pet_ids():
    try:
        d = load(i)
        pets.append((d["title"], picture(d["frames"][d["anims"]["sit"]["frames"][0]], d["colours"][0]["palette"], S)))
    except Exception as e:                       # a file may be half finished
        print("left out %s: %s" % (i, e))
if not pets:
    sys.exit("no pets yet")
cols, cw, ch = min(COLS, len(pets)), W * S + 8, H * S + 26
rows = -(-len(pets) // cols)
im = Image.new("RGB", (cols * cw, rows * ch), (188, 206, 226))
dr, f = ImageDraw.Draw(im), font(16)
for r in range(rows):
    dr.rectangle([0, r * ch + (GROUND + 1) * S, cols * cw, (r + 1) * ch], fill=(126, 160, 112))
for n, (title, p) in enumerate(pets):
    x, y = n % cols * cw, n // cols * ch
    im.paste(p, (x + 4, y), p)
    dr.text((x + (cw - dr.textlength(title, font=f)) / 2, y + H * S + 1), title, fill=(20, 30, 20), font=f)
os.makedirs(PICTURES, exist_ok=True)
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(PICTURES, "All pets.png")
im.save(out)
print("made %s: %d pets" % (out, len(pets)))
