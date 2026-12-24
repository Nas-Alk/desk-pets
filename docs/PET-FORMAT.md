# Pet file, format 1

One pet is one UTF-8 JSON file, `animals/<id>.json`. Files whose name starts with `_` are not pets.

Three things read or write it: `tools/petlib.py` writes it, `tools/check.py` checks it strictly, and the program
(`src/Art.cs`) checks only what it needs to run. A pet for this repository must pass `check.py`.

## Fields

| Field | Value |
|---|---|
| `format` | `1` |
| `id` | the file name without `.json` |
| `title` | the name people see; the program allows 40 letters at most, for the id too |
| `group` | `Home`, `Forest`, `Birds`, `Farm and desert`, `Water` or `Fantasy` |
| `w`, `h` | `44`, `42` |
| `faces` | `right` |
| `flyStyle` | how it flies, in a few words; not empty |
| `colours` | 2 to 5 colours |
| `frames` | the pictures, by name |
| `anims` | the animations, by name |
| `food` | optional: `{"title": "Carrot", "frame": "food"}` |

`flyStyle` has two effects. The value `floats` lets the pet hover up to 4 rows above the ground where it would
otherwise have to stand on it (only in `check.py`). The program flies slower when the text contains balloon, parachute,
umbrella, leaf, bubble, float, cloud or kite, and faster with jet, rocket or broom.

## Frames

A frame is a list of 42 strings of 44 letters. One letter is one colour and `.` is clear. `K` is the outline. The
program allows at most 400 frames, and letters up to character code 255.

- Row 38, counted from 0, is the ground: the lowest outline row of a standing pet.
- Column 21 is the middle.
- No frame may be empty. A pixel other than `K` on the edge of the canvas counts as cut off.

## Colours

```json
{"id": "white", "title": "White", "palette": {"W": "#ffffff", "K": "#4d5f8c"}}
```

Every palette must have every letter used in any frame. Values are `#rrggbb` or `#rrggbbaa`. No two colours may have the
same id.

## Animations

```json
"walk": {"frames": ["walk1", "walk2", "walk3", "walk4"], "ms": 110}
```

`ms` is how long each frame stays, at least 20. `petlib.py` fills in the usual time when none is given. A frame may be
used more than once.

| Name | Frames | Usual ms | What it is |
|---|---|---|---|
| `sit` | 1 | 900 | sitting still, the main picture |
| `blink` | 1 | 170 | `sit` with closed eyes |
| `idle2` | 2 to 4 | 260 | a small movement while sitting |
| `front` | 1 | 130 | looks at you |
| `happy` | 2 to 4 | 150 | glad |
| `wash` | 2 to 4 | 190 | cleans itself |
| `walk` | 4 | 110 | |
| `run` | 3 to 4 | 85 | |
| `crouch` | 1 | 110 | before a jump |
| `air` | 1 | 100 | jumping up |
| `fall` | 1 | 100 | falling |
| `land` | 1 | 90 | just landed |
| `takeoff` | 2 | 150 | gets ready to fly |
| `fly` | 3 to 4 | 80 | |
| `glide` | 1 | 100 | |
| `dangle` | 2 | 260 | held up by the mouse |
| `sleep` | 2 | 1500 | |
| `eat` | 3 | 170 | optional, the food at its mouth |
| `beg` | 2 | 340 | optional, asks for food |

No other names are allowed. When `eat` or `beg` is missing the program uses `happy`. `check.py` warns and ends with
exit code 1 when `eat`, `beg` or `food` is missing, unless `--no-food` is given.

## What check.py measures

- On the ground, lowest pixel on row 38: every frame of sit, blink, idle2, front, wash, crouch, land and sleep.
- At least one frame on the ground and none below it. The others may be this many rows above it at most: walk 2, eat 3,
  run 4, beg 6, happy 8.
- Enough movement:

| Animation | Different frames, at least | Pixels that differ from one frame to the next, at least |
|---|---|---|
| walk | 3 | 10 |
| run | 3 | 14 |
| fly | 3 | 8 |
| sleep | 2 | 4 |
| dangle | 2 | 8 |

- blink is not the same picture as sit. idle2, happy, wash, takeoff, eat and beg have at least 2 different frames.
- The sitting pet is 18 to 34 pixels wide and high. 20 to 32 is best.

Only advice (`look at:`): the sitting pet, and the top of the dangling one, should be within 5 columns of column 21.
No `eat` frame should be the same picture as `sit`, and at least one should show the colours of the food.

## Food

The field `food` needs a title, and its frame must be called `food`. The picture is at most 12 x 12 with its outline, its
lowest pixel is on row 38, and its middle is within 3 columns of column 21. Less than 4 pixels wide or high gives a
`look at:` line.
