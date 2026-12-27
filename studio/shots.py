"""Shot list for "The Weather". One function per shot; add @shot to add another.

Each function builds its set, places its cast and returns the camera settings.
"""
import sets
from characters import Character

SHOTS = {}


def shot(line, seconds=4):
    def deco(fn):
        SHOTS[fn.__name__] = dict(build=fn, line=line, frames=int(seconds * 24))
        return fn
    return deco


# -- recurring cast -----------------------------------------------------------
def narrator():
    return Character("Narrator", "light", "side_part", "#5a3a22", "flannel")


def brother():
    return Character("Brother", "light", "short", "#5a3a22", "cardigan", ["beard"])


def child(n, hair, outfit, skin="light", color="#4a2f1f", extras=()):
    return Character(n, skin, hair, color, outfit, extras, scale=.68)


# -- shots --------------------------------------------------------------------
@shot("In this town, we don't discuss feelings. We discuss the weather.", 5)
def s01_street(n):
    sets.street("day", clouds=True)
    narrator().place(-.62, 0, 48).pose("shrug").idle(n).talk(8, 70, "talk", "happy")
    Character("Neighbour", "brown", "bun", "#8d8a88", "dress", ["glasses"]).place(.72, .1, -42).pose("umbrella").prop("umbrella").idle(n, .4).face("happy")
    return dict(start=(0, -6.4, 1.75), target=(0, 0, 1.75), push=.2)


@shot('"Bit cloudy" means bankruptcy.', 4)
def s02_classroom(n):
    sets.classroom()
    Character("Teacher", "tan", "curly", "#2b1d18", "cardigan", ["glasses"]).place(.95, 2.45, -8).pose("point", armR=(-8, 128, 0)).prop("stick").swing("armR", 4, 24, n, axis=1).talk(6, 80)
    for i, (x, y, h, o, c) in enumerate(((-.95, .3, "ponytail", "striped", "#c98a3a"), (.95, .3, "spiky", "hoodie", "#2b1d18"), (-.95, -1.3, "curly", "hoodie", "#3a241a"), (.95, -1.3, "long", "dress", "#8a4a26"))):
        child(f"Pupil{i}", h, o, color=c).place(x, y - .6, 180, -.03).pose("sit").idle(n, i * .23)
    return dict(start=(0, -5.4, 1.95), target=(0, 2.9, 1.85), push=.2, lens=38)


@shot('"Some wind" means she took the kids.', 4)
def s03_schoolyard(n):
    sets.schoolyard("day", n)
    Character("Dad", "light", "short", "#7a4a2a", "striped").place(-.55, 0, 18).pose("stand", head=(8, 0, 0)).idle(n).face("sad")
    Character("Mum", "light", "long", "#b0562f", "dress").place(.95, 3.4, 172).pose("walk").walk(n, .7)
    child("Kid1", "spiky", "hoodie", color="#7a4a2a", extras=["backpack"]).place(.2, 3.7, 175).pose("walk").walk(n, .7, 20, .3)
    child("Kid2", "ponytail", "striped", color="#b0562f", extras=["backpack"]).place(1.65, 3.8, 178).pose("walk").walk(n, .7, 20, .6)
    return dict(start=(.1, -5.0, 1.55), target=(.1, 2, 1.85), push=.16)


@shot('"Do you take this man?" "Sunny through Thursday."', 4)
def s04_wedding(n):
    sets.street("day", wedding=True)
    Character("Groom", "brown", "short", "#1d1613", "suit").place(-.68, 28.3, 52).pose("hold").idle(n).face("happy")
    Character("Bride", "tan", "long", "#3a241a", "wedding_dress", ["veil"]).place(.7, 28.3, -46).pose("hold").prop("bouquet").idle(n, .3).talk(20, 80, "talk", "happy")
    Character("Priest", "light", "bald", "#8d8a88", "robe", ["glasses", "moustache"]).place(0, 29.3, 0, .22).pose("hold").prop("book").idle(n, .6)
    return dict(start=(0, 23.2, 1.7), target=(0, 28.8, 1.75), push=.18)


@shot('The only therapist is the weatherman. "He gets me."', 4)
def s05_tv(n):
    tv = sets.living_room("night", tv=True)
    w = Character("Weatherman", "light", "side_part", "#3a2a1c", "weatherman", scale=.56)
    w.root.parent = tv
    w.place(.4, .05, -8, .76).pose("point", armR=(-8, 100, 0)).swing("armR", 7, 32, n, axis=1).talk(0, n - 4, "talk", "happy")
    sets.sofa(-.42, -.7, 118)
    Character("Viewer", "light", "short", "#6b5a48", "pyjamas", ["moustache"]).place(-.4, -.7, 118, -.17).pose("sit", head=(-3, 0, -30)).idle(n).face("crying")
    return dict(start=(.75, -5.0, 1.7), target=(-.02, .9, 1.2), push=.14)


@shot('Six years of silence. The phone rings. "Raining there?"', 5)
def s06_house_phone(n):
    sets.living_room("day")
    brother().place(.1, .5, 14).pose("phone").prop("phone").idle(n).face("sad").talk(48, 76, "sad_talk", "sad")
    return dict(start=(.15, -3.1, 1.5), target=(.15, .5, 1.4), push=.24)


@shot('July. Not one cloud. "Pouring."', 5)
def s07_porch(n):
    sets.street("day")
    narrator().place(-5.0, -1.9, 38).pose("phone").prop("phone").idle(n).face("sad").talk(52, 72, "sad_talk", "sad")
    return dict(start=(-3.4, -5.0, 1.0), target=(-4.9, -1.9, 1.65), push=.2, lens=30)


@shot("He lives across the street.", 5)
def s08_across(n):
    sets.street("day", open_window=True, sun=(50, 0, -55))
    narrator().place(3.0, -2.62, 100).pose("phone").prop("phone").idle(n)
    # right-hand house faces -X: its local (x=1.85) window sits at world y = -1.85
    brother().place(8.3, -1.85, -90, .3).pose("phone").prop("phone").idle(n, .5).face("sad").face("surprised", 60)
    return dict(start=(-2.0, -2.0, 1.85), target=(7.4, -1.7, 1.95), push=.22, lens=48)


@shot("And he hugged me. First time in my life.", 5)
def s09_hug(n):
    sets.street("golden", open_door=True, sun=(52, 0, -50))
    narrator().place(6.03, -.27, 90, .3).pose("hug").swing("body", 1.5, 60, n, axis=1).face("closed")
    brother().place(6.37, .27, -90, .3).pose("hug").swing("body", 1.5, 60, n, .5, axis=1).face("closed").face("crying", 48)
    return dict(start=(1.9, .5, 1.75), target=(6.2, 0, 1.6), push=.24)


@shot('"Should clear up by Thursday."', 5)
def s10_thursday(n):
    sets.street("day")
    narrator().place(-.5, 4, 6).pose("look_up").idle(n).face("neutral").face("happy", 72)
    brother().place(.5, 4, -6).pose("look_up").idle(n, .4).talk(18, 56, "talk", "neutral")
    return dict(start=(0, .0, 1.0), target=(0, 4, 1.75), push=.18, lens=30)
