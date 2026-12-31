"""Block character builder: hair, outfits, swappable faces, poses, props.

A character stands on its origin and faces -Y at heading 0 (90 = +X).
`R` is the character's own right hand.
"""
import math
from core import box, cone, empty, key

SKIN = {"light": "#f2c6a0", "tan": "#d99e6e", "brown": "#9a6242", "dark": "#6b4230"}

# top, sleeve, trousers, shoes + optional details
OUTFITS = {
    "flannel": dict(top="#b8392f", sleeve="#b8392f", legs="#33476b", shoes="#4a3326", detail="buttons"),
    "cardigan": dict(top="#4f7f5f", sleeve="#4f7f5f", legs="#6b5a48", shoes="#3a2a20", detail="lapels", under="#f3ead7"),
    "suit": dict(top="#2a2f3f", sleeve="#2a2f3f", legs="#2a2f3f", shoes="#15161a", detail="tie", under="#ffffff", tie="#c43a3a"),
    "weatherman": dict(top="#2f6fc4", sleeve="#2f6fc4", legs="#23324f", shoes="#15161a", detail="tie", under="#ffffff", tie="#ffcf3f"),
    "wedding_dress": dict(top="#ffffff", sleeve="#f2c6a0", legs="#ffffff", shoes="#ffffff", detail="skirt", skirt="#ffffff", skirt_len=.68),
    "dress": dict(top="#e2a13b", sleeve="#e2a13b", legs="#5b3b2a", shoes="#7a2f2f", detail="skirt", skirt="#e2a13b", skirt_len=.42),
    "robe": dict(top="#3b2f4a", sleeve="#3b2f4a", legs="#3b2f4a", shoes="#15161a", detail="skirt", skirt="#3b2f4a", skirt_len=.66),
    "hoodie": dict(top="#7a5bb0", sleeve="#7a5bb0", legs="#40506e", shoes="#eeeeee", detail="pocket"),
    "striped": dict(top="#f4f1e6", sleeve="#f4f1e6", legs="#3e6fa8", shoes="#c43a3a", detail="stripes", tie="#d9503f"),
    "pyjamas": dict(top="#8fb7d9", sleeve="#8fb7d9", legs="#8fb7d9", shoes="#d98f8f", detail="buttons"),
}

# Hair = blocks as (size, centre) in head space; head is .5 x .46 x .46, front at y=-.23
HAIR = {
    "bald": [],
    "short": [((.54, .5, .13), (0, .01, .45)), ((.54, .13, .3), (0, .2, .32)), ((.54, .3, .1), (0, .08, .36))],
    "side_part": [((.54, .5, .12), (0, .01, .45)), ((.54, .13, .32), (0, .2, .31)), ((.32, .08, .13), (.11, -.24, .42)), ((.4, .4, .08), (.06, -.01, .53))],
    "spiky": [((.54, .48, .1), (0, .01, .44))] + [((.13, .13, .16), (x, y, .53)) for x in (-.18, 0, .18) for y in (-.14, .1)],
    "long": [((.56, .5, .13), (0, .01, .45)), ((.56, .14, .72), (0, .22, .12)), ((.07, .34, .6), (-.27, .06, .17)), ((.07, .34, .6), (.27, .06, .17)), ((.54, .06, .08), (0, -.24, .44))],
    "bun": [((.54, .5, .13), (0, .01, .45)), ((.54, .13, .3), (0, .2, .32)), ((.24, .24, .22), (0, .1, .6))],
    "ponytail": [((.54, .5, .13), (0, .01, .45)), ((.54, .13, .26), (0, .2, .34)), ((.15, .16, .42), (0, .34, .2))],
    "curly": [((.17, .17, .17), (x, y, .47)) for x in (-.2, -.07, .07, .2) for y in (-.18, -.02, .15)] + [((.12, .2, .24), (s * .27, .08, .32)) for s in (-1, 1)] + [((.5, .14, .3), (0, .22, .32))],
}

# eye (w,h) | brow (height offset, inner-end tilt in degrees) | mouth | tears
FACES = {
    "neutral": dict(eye=(.07, .1), brow=(0, 0), mouth="flat"),
    "happy": dict(eye=(.07, .11), brow=(.03, 0), mouth="smile"),
    "talk": dict(eye=(.07, .1), brow=(.02, 0), mouth="open"),
    "sad": dict(eye=(.07, .08), brow=(.01, 18), mouth="frown"),
    "sad_talk": dict(eye=(.07, .08), brow=(.01, 18), mouth="small_open"),
    "crying": dict(eye=(.08, .03), brow=(.01, 20), mouth="frown", tears=True),
    "surprised": dict(eye=(.08, .14), brow=(.06, 0), mouth="round"),
    "angry": dict(eye=(.07, .08), brow=(-.03, -18), mouth="frown"),
    "closed": dict(eye=(.09, .022), brow=(0, 0), mouth="flat"),
}
MOUTHS = {  # colour, blocks as (w, h, x, z)
    "flat": [("#5a2a26", .15, .025, 0, 0)],
    "smile": [("#5a2a26", .15, .03, 0, -.02), ("#5a2a26", .035, .045, -.085, .005), ("#5a2a26", .035, .045, .085, .005)],
    "frown": [("#5a2a26", .13, .03, 0, .005), ("#5a2a26", .035, .04, -.075, -.02), ("#5a2a26", .035, .04, .075, -.02)],
    "open": [("#5a2a26", .16, .085, 0, -.01), ("#ffffff", .13, .025, 0, .02)],
    "small_open": [("#5a2a26", .1, .06, 0, -.005)],
    "round": [("#5a2a26", .085, .1, 0, -.015)],
}

# joint -> (x, y, z) degrees. Negative x swings a limb forward / tips the head up.
POSES = {
    "stand": dict(armR=(0, 5, 0), armL=(0, -5, 0), foreR=(-8, 0, 0), foreL=(-8, 0, 0)),
    "phone": dict(armR=(-82, 8, 0), foreR=(-128, 0, 0), armL=(0, -5, 0), foreL=(-12, 0, 0), head=(4, 0, 0)),
    "point": dict(armR=(-10, 115, 0), foreR=(-5, 0, 0), armL=(0, -5, 0), foreL=(-40, 0, 0)),
    "shrug": dict(armR=(-25, 22, 0), foreR=(-75, 0, 0), armL=(-25, -22, 0), foreL=(-75, 0, 0)),
    "hold": dict(armR=(-35, 0, 20), foreR=(-60, 0, 0), armL=(-35, 0, -20), foreL=(-60, 0, 0)),
    "umbrella": dict(armR=(-40, 0, 0), foreR=(-95, 0, 0), armL=(0, -5, 0), foreL=(-8, 0, 0)),
    # partner stands .54 to the left and .34 in front, so heads pass side by side
    "hug": dict(armR=(-72, 0, 42), foreR=(-14, 0, 0), armL=(-66, 0, 8), foreL=(-10, 0, 0), head=(6, 0, 0)),
    "hands_in": dict(armR=(-70, 0, 0), foreR=(-15, 0, 0), armL=(-70, 0, 0), foreL=(-15, 0, 0)),
    "sit": dict(legR=(-88, 0, 0), legL=(-88, 0, 0), shinR=(86, 0, 0), shinL=(86, 0, 0), armR=(-30, 4, 0), armL=(-30, -4, 0), foreR=(-45, 0, 0), foreL=(-45, 0, 0)),
    "walk": dict(armR=(0, 5, 0), armL=(0, -5, 0), foreR=(-20, 0, 0), foreL=(-20, 0, 0)),
    "look_up": dict(armR=(0, 5, 0), armL=(0, -5, 0), foreR=(-8, 0, 0), foreL=(-8, 0, 0), head=(-17, 0, 0)),
}


class Character:
    def __init__(self, name, skin="light", hair="short", hair_color="#4a2f1f", outfit="flannel",
                 extras=(), scale=1.0):
        self.name, self.hair_color = name, hair_color
        o, sk = OUTFITS[outfit], SKIN[skin]
        self.root = r = empty(name)
        r.scale = (scale,) * 3
        self.j, self.base, self.faces, self.current = {}, {}, {}, None
        b = .022
        self.j["body"] = body = empty("body", (0, 0, .7), r)
        box("torso", (.5, .28, .58), (0, 0, .29), o["top"], body, bevel=b)
        self.j["head"] = head = empty("head", (0, 0, .59), body)
        box("skull", (.5, .46, .46), (0, 0, .24), sk, head, bevel=.035)
        for s in (-1, 1):
            box("ear", (.05, .1, .12), (s * .265, .02, .22), sk, head, bevel=.015)
        for side, s in (("R", -1), ("L", 1)):
            self.j["arm" + side] = a = empty("arm", (s * .33, 0, .5), body)
            box("upper", (.155, .18, .34), (0, 0, -.11), o["sleeve"], a, bevel=b)
            self.j["fore" + side] = f = empty("fore", (0, 0, -.25), a)
            box("lower", (.145, .17, .24), (0, 0, -.1), o["sleeve"], f, bevel=b)
            box("hand", (.13, .15, .12), (0, 0, -.26), sk, f, bevel=b)
            self.j["leg" + side] = l = empty("leg", (s * .125, 0, 0), body)
            box("thigh", (.225, .25, .38), (0, 0, -.17), o["legs"], l, bevel=b)
            self.j["shin" + side] = sh = empty("shin", (0, 0, -.35), l)
            box("calf", (.215, .235, .28), (0, 0, -.13), o["legs"], sh, bevel=b)
            box("shoe", (.23, .33, .1), (0, -.04, -.3), o["shoes"], sh, bevel=b)
        self._outfit(o, body)
        for size, loc in HAIR[hair]:
            box("hair", size, loc, hair_color, head, bevel=.02)
        for e in extras:
            self._extra(e, head, body)
        self.pose("stand")
        self.face("neutral")

    def _outfit(self, o, body):
        d, y = o["detail"], -.146
        if d == "buttons":
            for z in (.14, .28, .42):
                box("button", (.035, .02, .035), (0, y, z), "#f3ead7", body)
        if d in ("tie", "lapels"):
            box("shirt", (.17, .015, .4), (0, y, .38), o["under"], body)
            for s in (-1, 1):
                box("lapel", (.05, .03, .36), (s * .095, y, .4), o["top"], body, rot=(0, s * 9, 0))
        if d == "tie":
            box("knot", (.07, .035, .055), (0, y - .01, .54), o["tie"], body)
            box("tie", (.06, .03, .3), (0, y - .01, .37), o["tie"], body)
        if d == "skirt":
            n = o["skirt_len"]
            for i in range(4):
                w = .52 + i * .05
                box("skirt", (w, w * .68, n / 4 + .01), (0, 0, .05 - n * (i + .5) / 4), o["skirt"], body, bevel=.015)
        if d == "pocket":
            box("pocket", (.28, .03, .15), (0, y, .13), "#694c9b", body, bevel=.01)
            box("hood", (.4, .14, .12), (0, .17, .54), o["top"], body, bevel=.02)
        if d == "stripes":
            for z in (.1, .24, .38, .52):
                box("stripe", (.508, .288, .06), (0, 0, z), o["tie"], body)

    def _extra(self, e, head, body):
        if e == "glasses":
            for s in (-1, 1):
                for sz, dx, dz in (((.15, .02, .02), 0, .075), ((.15, .02, .02), 0, -.075), ((.02, .02, .17), .07, 0), ((.02, .02, .17), -.07, 0)):
                    box("rim", sz, (s * .115 + dx, -.27, .26 + dz), "#22242c", head)
            box("bridge", (.08, .02, .02), (0, -.27, .27), "#22242c", head)
        elif e == "moustache":
            box("moustache", (.22, .05, .05), (0, -.245, .15), self.hair_color, head, bevel=.012)
        elif e == "beard":
            box("beard", (.44, .1, .1), (0, -.2, .03), self.hair_color, head, bevel=.02)
            for s in (-1, 1):
                box("beard", (.07, .12, .24), (s * .225, -.18, .12), self.hair_color, head, bevel=.02)
        elif e == "veil":
            box("veil", (.6, .05, .95), (0, .3, .08), "#f4f7ff", head, bevel=.02)
            box("tiara", (.4, .08, .06), (0, -.1, .53), "#ffe08a", head, bevel=.01)
        elif e == "backpack":
            box("pack", (.42, .22, .46), (0, .25, .32), "#d9503f", body, bevel=.04)
            box("packpocket", (.28, .08, .2), (0, .38, .22), "#b03e30", body, bevel=.02)
        elif e == "cap":
            box("cap", (.55, .52, .14), (0, .01, .47), "#d9503f", head, bevel=.03)
            box("peak", (.42, .22, .04), (0, -.33, .43), "#b03e30", head, bevel=.01)
        else:
            raise KeyError(f"unknown extra {e!r}")

    # -- swappable faces ---------------------------------------------------
    def _build_face(self, name):
        f, head, y, parts = FACES[name], self.j["head"], -.237, []
        ew, eh = f["eye"]
        dz, tilt = f["brow"]
        for s in (-1, 1):
            x = s * .115
            parts.append(box("eye", (ew, .02, eh), (x, y, .26), "#1d1a22", head, bevel=.006))
            if eh > .05:
                parts.append(box("glint", (.022, .01, .026), (x + .013, y - .012, .26 + eh * .22), "#ffffff", head, glow=.6))
            parts.append(box("brow", (.12, .025, .028), (x, y, .355 + dz), self.hair_color, head, rot=(0, s * tilt, 0)))
            if f.get("tears"):
                parts.append(box("tear", (.035, .015, .13), (x, y, .165), "#6cc4ff", head, bevel=.006, glow=.3))
        for col, w, h, x, z in MOUTHS[f["mouth"]]:
            parts.append(box("mouth", (w, .02 if col != "#ffffff" else .03, h), (x, y, .1 + z), col, head))
        for p in parts:
            p.hide_render = True
            key(p, "hide_render", 0, True, "CONSTANT")
        self.faces[name] = parts

    def face(self, name, frame=0):
        """Swap to a face from `frame` on. Call in frame order."""
        if name not in self.faces:
            self._build_face(name)
        if self.current and self.current != name:
            for p in self.faces[self.current]:
                key(p, "hide_render", frame, True, "CONSTANT")
        for p in self.faces[name]:
            key(p, "hide_render", frame, False, "CONSTANT")
        self.current = name
        return self

    def talk(self, start, end, a="talk", b="neutral", step=4):
        for i, f in enumerate(range(start, end, step)):
            self.face(a if i % 2 == 0 else b, f)
        return self.face(b, end)

    # -- placement, posing, movement ---------------------------------------
    def place(self, x, y, heading=0, z=0):
        self.root.location = (x, y, z)
        self.root.rotation_euler = (0, 0, math.radians(heading))
        return self

    def pose(self, name, **joints):
        self.base = {k: (0, 0, 0) for k in self.j}
        self.base.update(POSES[name])
        self.base.update(joints)
        for k, r in self.base.items():
            self.j[k].rotation_euler = [math.radians(a) for a in r]
        return self

    def swing(self, joint, amp, period, frames, phase=0.0, axis=0):
        """Loop a joint around its posed angle."""
        rest = [math.radians(a) for a in self.base[joint]]
        step = max(2, period // 4)
        for f in range(0, frames + step, step):
            r = list(rest)
            r[axis] += math.radians(amp) * math.sin(math.tau * (f / period + phase))
            key(self.j[joint], "rotation_euler", f, r)
        return self

    def idle(self, frames, phase=0.0):
        self.swing("body", 1.2, 48, frames, phase)
        return self.swing("head", 2.5, 64, frames, phase, axis=2)

    def walk(self, frames, speed=.9, period=24, phase=0.0):
        """Walk forward along the current heading, in metres per second."""
        for joint, amp, ph in (("legR", 26, 0), ("legL", 26, .5), ("armR", 22, .5), ("armL", 22, 0)):
            self.swing(joint, amp, period, frames, ph + phase)
        a, p = self.root.rotation_euler[2], self.root.location.copy()
        d = speed * frames / 24
        key(self.root, "location", 0, p, "LINEAR")
        key(self.root, "location", frames, (p.x + math.sin(a) * d, p.y - math.cos(a) * d, p.z), "LINEAR")
        return self

    def prop(self, kind, hand="R"):
        h = empty("prop", (0, 0, -.27), self.j["fore" + hand])
        if kind == "phone":
            box("phone", (.05, .1, .34), (.02 if hand == "R" else -.02, .04, -.03), "#24262e", h, bevel=.015)
        elif kind == "book":
            box("book", (.34, .05, .26), (.18, -.1, 0), "#7a2f2f", h, bevel=.01)
        elif kind == "stick":
            box("stick", (.025, .025, .7), (0, 0, -.33), "#8a5a34", h)
        elif kind == "bouquet":
            for i, c in enumerate(("#ff8fa8", "#ffffff", "#ffcf3f", "#ff8fa8")):
                box("flower", (.12, .12, .12), (.12 + (i % 2) * .11, -.06, -.02 + (i // 2) * .11), c, h, bevel=.03)
        elif kind == "umbrella":
            # built upright: undo the arm rotation so the pole points up
            h.rotation_euler = (math.radians(135), 0, 0)
            box("pole", (.03, .03, 1.15), (0, 0, .42), "#5a4632", h)
            cone("canopy", .75, .32, (0, 0, .88), "#f2b134", h)
        else:
            raise KeyError(f"unknown prop {kind!r}")
        return self
