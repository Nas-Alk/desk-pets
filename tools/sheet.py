"""sheet.py <id> ... : pictures\\<id> sheet.png (every frame, dark and light, then the colours) and pictures\\<id> moves.gif."""
import os, sys
from PIL import Image, ImageDraw
from petlib import ANIMS, H, PICTURES, W, font, load, picture

DARK, LIGHT = (24, 28, 38), (226, 231, 238)


def sheet(d, scale=5, cols=7):
    F, A, pal = d["frames"], d["anims"], d["colours"][0]["palette"]
    use = {f: [a for a in ANIMS if f in A.get(a, {}).get("frames", [])] for f in F}
    cw, ch, f = W * scale, H * scale + 34, font(14)
    rows = -(-len(F) // cols)
    wide = max(cols * cw, len(d["colours"]) * cw)
    im = Image.new("RGB", (wide, (2 * rows + 2) * ch), DARK)
    dr = ImageDraw.Draw(im)

    def cell(x, y, fr, palette, text, note, dark):
        dr.rectangle([x, y, x + cw - 1, y + ch - 1], fill=DARK if dark else LIGHT, outline=(110, 116, 128))
        p = picture(fr, palette, scale)
        im.paste(p, (x, y + 34), p)
        ink = (235, 238, 245) if dark else (30, 34, 44)
        dr.text((x + 6, y + 2), text, fill=ink, font=f)
        dr.text((x + 6, y + 17), note, fill=(150, 158, 175) if dark else (95, 102, 118), font=font(12))
    for half, dark in enumerate((True, False)):
        for i, (n, fr) in enumerate(F.items()):
            cell(i % cols * cw, (half * rows + i // cols) * ch, fr, pal, n, ", ".join(use[n]), dark)
        for i, c in enumerate(d["colours"]):
            cell(i * cw, (2 * rows + half) * ch, F[A["sit"]["frames"][0]], c["palette"], c["title"], c["id"], dark)
    im.save(os.path.join(PICTURES, d["id"] + " sheet.png"))


def moves(d, scale=4, long=2400):
    F, A, pal = d["frames"], d["anims"], d["colours"][0]["palette"]
    names = ["walk", "run", "fly"]
    ms = {n: max(20, int(round(A[n]["ms"] / 10.0)) * 10) for n in names}
    cw, f = W * scale + 8, font(14)
    times = sorted({t for n in names for t in range(0, long, ms[n])}) + [long]
    pics = {k: picture(F[k], pal, scale) for n in names for k in A[n]["frames"]}
    out = []
    for t in times[:-1]:
        im = Image.new("RGB", (cw * 3, H * scale + 20), (120, 140, 168))
        dr = ImageDraw.Draw(im)
        for i, n in enumerate(names):
            p = pics[A[n]["frames"][t // ms[n] % len(A[n]["frames"])]]
            im.paste(p, (i * cw + 4, 20), p)
            dr.text((i * cw + 8, 2), n, fill=(255, 255, 255), font=f)
        out.append(im.quantize(64, dither=0))
    out[0].save(os.path.join(PICTURES, d["id"] + " moves.gif"), save_all=True, append_images=out[1:], loop=0,
                duration=[b - a for a, b in zip(times, times[1:])], disposal=1)


if __name__ == "__main__":
    os.makedirs(PICTURES, exist_ok=True)
    for id in sys.argv[1:]:
        d = load(id)
        sheet(d)
        moves(d)
        print("made pictures\\%s sheet.png and pictures\\%s moves.gif" % (id, id))
