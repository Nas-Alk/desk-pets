# Drawing a new pet

A pet is drawn by a small Python script, `tools/draw_<id>.py`, which writes `animals/<id>.json`. The format is
described in [docs/PET-FORMAT.md](docs/PET-FORMAT.md).

## What you need

- Python 3.
- Pillow 10.1 or newer, only for the pictures (`sheet.py` and `family.py`): `pip install pillow`.
  Drawing and checking need only Python itself.

Run the commands below in the folder of this repository.

## 1. Copy the bunny

Copy `tools/draw_bunny.py` to `tools/draw_<id>.py`. Remove the part "The little pictures the program draws itself" at
the end: it writes `_fx.json`, which all pets share. Then change the line that makes the pet:

```python
p = Pet("otter", "Otter", "Water", "umbrella")     # id, title, group, how it flies
```

The id is also the name of the file. The group is one of Home, Forest, Birds, Farm and desert, Water, Fantasy.

## 2. Draw parts and frames

A picture is text: one letter is one colour, `.` is clear. The canvas is 44 wide and 42 high, and the pet faces right.

```python
p.part("tail", [".WW.", "WWWW", "sWWW", ".ss."])
p.frame("sit", [("tail", -13, -4), ("body", -8, -8), ("head", -7, -15, "d")])
```

- A layer is `(part, dx, dy)`, from back to front. dx and dy are the top left corner of the part: dx counts from
  column 21 (the middle), dy from row 37 (the last row of the feet).
- A fourth value, such as `"d"`, draws a soft line in that letter where the part lies over another one. A fifth value,
  `True`, mirrors the part.
- The outline, letter `K`, is added by itself. A standing pet's outline ends on row 38, the ground.
- `tools/petlib.py` also has `oval`, `rounded`, `line`, `combine`, `flip`, `upside`, `recolour`, and `p.copy` for
  changing a few pixels of a finished frame.

## 3. Name the animations

```python
p.anim("walk", "walk1 walk2 walk3 walk4")          # a third value sets the milliseconds of each frame
```

These are required: sit, blink, idle2, front, happy, wash, walk, run, crouch, air, fall, land, takeoff, fly, glide,
dangle, sleep. A new pet should also have eat, beg and a food picture. The number of frames of each is in
[docs/PET-FORMAT.md](docs/PET-FORMAT.md).

```python
p.food("Small fish", "fish")                       # at most 12 x 12 with its outline
```

## 4. Colours

Give 2 to 5 colours. The first one names every letter, the others only what is different. End with `p.save()`.

```python
p.colour("brown", "Brown", {"W": "#b9824f", "s": "#a06d3f", "d": "#8a5a33", "K": "#4a2c17"})
p.colour("grey", "Grey", {"W": "#aab2c0", "s": "#959eae", "d": "#7d8799", "K": "#3d4557"})
p.save()
```

## 5. Write and check

```
python tools/draw_otter.py
python tools/check.py otter
```

`check.py` must say `otter: OK`, with no line that starts with `wrong:` or `WARNING:`. Lines that start with `look at:`
are advice.

## 6. Look at it

```
python tools/sheet.py otter
python tools/family.py
```

`sheet.py` makes `pictures/otter sheet.png`, every frame on dark and on light, and `pictures/otter moves.gif`.
`family.py` makes `pictures/All pets.png`, where you can compare it with the others. The folder `pictures` is not
part of the repository.

Check that the pet can be seen on both backgrounds and in every colour, and that nothing jumps between two frames.

## 7. Build

```
powershell -NoProfile -ExecutionPolicy Bypass -File src\build.ps1 -Test
```

The report must end with `ALL RIGHT`. Send the script and the JSON file together.

# Changing the program

The program is C# for the compiler that comes with .NET Framework 4, so C# 5 only, with no packages and no network
code. Run the build with `-Test` before you send a change.
