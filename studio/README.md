# Block animation studio

A Blender studio driven only by Python scripts in background mode. No .blend files, no GUI.

    blender -b --python studio/render.py -- stills            # one still per shot + contact sheet
    blender -b --python studio/render.py -- stills s05        # re-render one still
    blender -b --python studio/render.py -- sheet             # rebuild the contact sheet from existing stills
    blender -b --python studio/render.py -- frames            # all frames, 1080x1920 PNG, 24 fps
    blender -b --python studio/render.py -- frames s01 --scale 40 --samples 8   # fast draft

Output goes to `studio/out/` (git-ignored). Tested with Blender 4.0.2 on Ubuntu 24.04
(`apt install blender python3-numpy libegl1`).

| File | What it does |
|---|---|
| `characters.py` | `HAIR`, `OUTFITS`, `FACES`, `POSES` tables, extras, props, and the `Character` class |
| `sets.py` | `street()`, `living_room()`, `classroom()`, `schoolyard()` |
| `camera.py` | `push_in()`, used by every shot; a push under 5 % is an error |
| `shots.py` | The shot list: one function per shot |
| `core.py` | Boxes, materials, lights, sky, keyframes |
| `render.py` | Command line entry point |

## Adding a shot

    @shot("Line spoken in this shot", seconds=4)
    def s11_new(n):                      # n = number of frames
        sets.street("golden")            # day | golden | night
        c = Character("Ana", "brown", "curly", "#2b1d18", "hoodie", ["glasses"])
        c.place(0, 0, 20).pose("phone").prop("phone").idle(n)
        c.face("neutral").face("surprised", 48)      # swap faces at frame 48
        return dict(start=(0, -5, 1.6), target=(0, 0, 1.5), push=.2)
