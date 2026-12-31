"""Set builders: town street, house interior, classroom and schoolyard."""
import math
import random
import bpy
from core import box, cone, empty, key, light, mesh, prism, sky, text, wall

HOUSE_COLORS = ["#e8b04a", "#7fb3a8", "#d97b5c", "#a9c06a", "#8fa7cf", "#e6d3a8", "#c98aa0", "#79a37a"]
ROOFS = ["#8a4335", "#4c5870", "#6b4a3a", "#3f5a55"]


def tree(x, y, s=1.0, parent=None, z=0):
    g = empty("tree", (x, y, z), parent)
    g.scale = (s,) * 3
    box("trunk", (.32, .32, 1.6), (0, 0, .8), "#7a5236", g, bevel=.03)
    for size, loc, c in (((1.9, 1.9, 1.3), (0, 0, 2.1), "#5c9a4a"), ((1.35, 1.35, 1.0), (.1, 0, 3.0), "#6fb058"), ((.8, .8, .6), (0, .1, 3.7), "#82c069")):
        box("leaves", size, loc, c, g, bevel=.12)
    return g


def window(parent, x, z, w=1.0, h=1.2, y=0.0, glass="#a9d5ee"):
    """Frame and glass around a point on a wall that faces -Y. glass=None leaves a hole."""
    if glass:
        box("glass", (w, .04, h), (x, y - .03, z), glass, parent)
    t = .08
    for sz, dx, dz in (((w + 2*t, .12, t), 0, h/2 + t/2), ((w + 2*t, .12, t), 0, -h/2 - t/2), ((t, .12, h), w/2 + t/2, 0), ((t, .12, h), -w/2 - t/2, 0)):
        box("frame", sz, (x + dx, y - .04, z + dz), "#fbf7ee", parent)
    if glass:
        box("bar", (w, .1, .05), (x, y - .04, z), "#fbf7ee", parent)
        box("bar", (.05, .1, h), (x, y - .04, z), "#fbf7ee", parent)
    box("sill", (w + .3, .24, .07), (x, y - .1, z - h/2 - t), "#fbf7ee", parent)


def house(x, y, heading, color, roof, parent=None, open_window=False, open_door=False):
    """Exterior. Front door faces the heading; the porch sticks out 1.6 m."""
    g = empty("house", (x, y, 0), parent, (0, 0, heading))
    w, d, h = 6.0, 5.0, 3.3
    door, win = (-.55, .55, .3, 2.45), (1.2, 2.5, 1.15, 2.55)
    holes = ([door] if open_door else []) + ([win] if open_window else [])
    wall("front", w, h, .2, color, holes, (0, .1, 0), g)
    if open_window or open_door:
        box("room", (w - .4, .1, h), (0, 2.0, h/2), "#f0cf94", g, glow=.35)
        box("roomfloor", (w - .4, 1.8, .1), (0, 1.1, .25), "#9a6b43", g)
        box("picture", (.7, .05, .5), (1.6, 1.93, 2.1), "#5c7fa8", g)
        light("POINT", (1.5, .3, 2.5), 40, "#ffe2b0", size=.3, parent=g)
    for s in (-1, 1):
        box("side", (.2, d, h), (s * (w/2 - .1), d/2, h/2), color, g)
    box("back", (w, .2, h), (0, d - .1, h/2), color, g)
    prism("gable", w, d, 1.95, (0, d/2, h), color, g)
    for s in (-1, 1):
        a = math.degrees(math.atan2(2.0, w/2))
        box("roof", (4.0, d + .8, .16), (s * 1.72, d/2, h + .93), roof, g, rot=(0, s * a, 0))
    box("chimney", (.5, .5, 1.3), (1.4, 3.4, h + 1.7), "#9c5444", g, bevel=.02)
    window(g, 0, h + .7, .7, .7)
    if not open_door:
        box("door", (1.1, .1, 2.15), (0, -.02, 1.38), "#6b3b2a", g, bevel=.02)
        box("knob", (.07, .1, .07), (.38, -.08, 1.35), "#ffcf3f", g, bevel=.01)
    else:
        box("door", (.08, 1.05, 2.15), (-.6, .7, 1.38), "#6b3b2a", g)
    for sz, loc in (((1.4, .14, .14), (0, -.03, 2.53)), ((.14, .14, 2.2), (-.62, -.03, 1.38)), ((.14, .14, 2.2), (.62, -.03, 1.38))):
        box("trim", sz, loc, "#fbf7ee", g)
    window(g, -1.85, 1.85, 1.3, 1.4)
    window(g, 1.85, 1.85, 1.3, 1.4, glass=None if open_window else "#a9d5ee")
    box("porch", (w, 1.6, .3), (0, -.8, .15), "#b98f63", g, bevel=.02)
    box("step", (1.6, .5, .15), (0, -1.85, .075), "#a57d54", g, bevel=.02)
    for s in (-1, 1):
        box("post", (.14, .14, 2.5), (s * 2.85, -1.5, 1.5), "#fbf7ee", g)
        box("hedge", (1.5, .5, .55), (s * 2.0, -2.0, .27), "#4f8a45", g, bevel=.08)
    box("awning", (w + .3, 1.8, .12), (0, -.8, 2.82), roof, g, rot=(7, 0, 0))
    return g


def church(x, y, parent=None):
    g = empty("church", (x, y, 0), parent)
    box("nave", (6, 8, 4), (0, 4, 2), "#f7f1e3", g)
    prism("naveroof", 6.6, 8.4, 2.6, (0, 4, 4), "#4c5870", g)
    box("tower", (2.2, 2.2, 7), (0, -.6, 3.5), "#fdf8ec", g)
    cone("spire", 1.8, 3.6, (0, -.6, 7), "#4c5870", g, (0, 0, 45), 4)
    box("cross", (.12, .12, 1.0), (0, -.6, 10.9), "#ffcf3f", g)
    box("cross", (.6, .12, .12), (0, -.6, 11.05), "#ffcf3f", g)
    box("door", (1.2, .1, 2.2), (0, -1.74, 1.1), "#6b3b2a", g, bevel=.02)
    box("bell", (.9, .1, 1.1), (0, -1.72, 5.6), "#33384a", g)
    for s in (-1, 1):
        window(g, s * 2.1, 2.2, .7, 1.7, glass="#f2b134")


def cloud(x, y, z, s=1.0):
    g = empty("cloud", (x, y, z))
    g.scale = (s,) * 3
    for size, loc in (((4, 1.6, 1.1), (0, 0, 0)), ((2.2, 1.6, 1.2), (-.4, 0, .8)), ((1.6, 1.4, .8), (1.3, 0, .6))):
        box("puff", size, loc, "#ffffff", g, bevel=.2, glow=.35)


def car(x, y, color, heading=0):
    g = empty("car", (x, y, 0), None, (0, 0, heading))
    box("body", (1.7, 3.8, .65), (0, 0, .65), color, g, bevel=.08)
    box("cabin", (1.45, 1.9, .6), (0, .2, 1.22), "#bfe0f0", g, bevel=.08)
    box("top", (1.4, 1.7, .08), (0, .2, 1.55), color, g, bevel=.03)
    for sx in (-1, 1):
        for sy in (-1.2, 1.2):
            box("wheel", (.25, .65, .65), (sx * .8, sy, .33), "#22242c", g, bevel=.12)
        box("lamp", (.3, .06, .16), (sx * .55, -1.91, .72), "#fff3c0", g, glow=1)


def street(time="day", clouds=False, open_window=False, open_door=False, wedding=False, sun=(48, 0, 35)):
    """Road along Y. Left houses front at x=-7.4, right at x=+7.4; church at the far end.

    open_window / open_door apply to the first right-hand house (y=0).
    """
    sky(time, sun)
    box("lawn", (120, 140, .2), (0, 40, -.16), "#86b85c")
    box("road", (6, 47, .1), (0, 9.5, -.04), "#5b606b")
    for s in (-1, 1):
        box("walk", (1.5, 47, .2), (s * 3.75, 9.5, 0), "#c9c3b6", bevel=.02)
    for y in range(-12, 32, 3):
        box("dash", (.14, 1.3, .02), (0, y, .02), "#f4e9b8")
    for i in range(4):
        y = i * 9
        house(-7.4, y, 90, HOUSE_COLORS[i], ROOFS[i % 4])
        house(7.4, y, -90, HOUSE_COLORS[i + 4], ROOFS[(i + 1) % 4],
              open_window=open_window and i == 0, open_door=open_door and i == 0)
        for s in (-1, 1):
            box("path", (1.2, 1.4, .06), (s * 5.0, y, -.03), "#c9c3b6")
            tree(s * 5.3, y + 4.5, .8 + .12 * ((i * 7 + s) % 3))
            box("lamppost", (.1, .1, 3.2), (s * 3.25, y + 2.6, 1.6), "#33384a")
            box("lamphead", (.3, .3, .34), (s * 3.25, y + 2.6, 3.3), "#fff0b8", bevel=.04, glow=2.5 if time == "night" else .4)
            box("mailpost", (.08, .08, 1), (s * 4.7, y - 1.4, .5), "#7a5236")
            box("mailbox", (.45, .26, .28), (s * 4.7, y - 1.4, 1.1), "#3e6fa8", bevel=.05)
    car(2.1, 11, "#d9503f")
    car(-2.1, 20, "#5c7fa8", 180)
    church(0, 40)
    for i, (x, y, r) in enumerate(((-30, 75, 26), (4, 90, 30), (34, 78, 24))):
        cone("hill", r, 9 + 3 * (i % 2), (x, y, -1), ("#6fa35a", "#5f9470", "#7bb065")[i], sides=14)
    if clouds:
        for c in ((-7, 45, 21, 1.3), (6, 50, 26, 1.5), (-2, 38, 17, .8)):
            cloud(*c)
    if wedding:
        for s in (-1, 1):
            box("archpost", (.18, .18, 2.7), (s * 1.35, 29.6, 1.35), "#ffffff")
        box("archtop", (2.9, .2, .2), (0, 29.6, 2.75), "#ffffff")
        rnd = random.Random(3)
        for i in range(34):
            t = i / 33
            x, z = (-1.35, .2 + t * 8) if t < .33 else (1.35, .2 + (t - .67) * 8) if t > .67 else (-1.35 + (t - .33) * 7.9, 2.8)
            box("bloom", (.2, .2, .2), (x + rnd.uniform(-.08, .08), 29.45, z), rnd.choice(["#ff8fa8", "#ffffff", "#ffd3dc", "#6fb058"]), bevel=.04, rot=(rnd.randrange(90),) * 3)
        box("aisle", (1.6, 7, .02), (0, 27.5, .035), "#f7e6e6")


def _room(w, d, h, wall_c, floor_c, holes, time):
    """Three walls, open towards the camera (-Y). Back wall inner face at y=d/2."""
    box("floor", (w, d + 4, .1), (0, -2, -.05), floor_c)
    for i in range(int((d + 4) / .4)):
        box("gap", (w, .02, .01), (0, d/2 - i * .4, .002), "#7d5434")
    wall("back", w, h, .2, wall_c, holes, (0, d/2 + .1, 0))
    for s in (-1, 1):
        box("side", (.2, d + 4, h), (s * (w/2 + .1), -2, h/2), wall_c)
        box("skirting", (.05, d + 4, .16), (s * (w/2 - .02), -2, .08), "#fbf7ee")
    box("skirting", (w, .05, .16), (0, d/2 - .02, .08), "#fbf7ee")
    box("ceiling", (w, d + 4, .1), (0, -2, h + .05), "#f7f1e3")
    box("lawn", (60, 60, .1), (0, d/2 + 31, -.3), "#86b85c")


def living_room(time="day", tv=False):
    """House interior, 5 x 5 m. Window in the back wall (x 0.1..1.7) looks at the house opposite."""
    sky(time, (52, 0, 200))
    night = time == "night"
    hole = [] if tv else [(.1, 1.7, 1.0, 2.5)]
    _room(5, 5, 3.1, "#5f7f86" if night else "#e9c98f", "#a06f45", hole, time)
    if not tv:
        window(empty("w"), .9, 1.75, 1.6, 1.5, 2.5, None)
        for s in (-1, 1):
            box("curtain", (.36, .1, 1.95), (.9 + s * 1.02, 2.4, 1.7), "#c0563f", bevel=.04)
        box("rail", (2.7, .06, .06), (.9, 2.4, 2.7), "#6b3b2a")
        house(.6, 14, 0, "#e8b04a", "#8a4335")
        box("road", (60, 5, .05), (0, 8, -.2), "#5b606b")
        tree(-3.2, 12, 1.0)
        light("AREA", (0, -1.5, 2.9), 70, "#ffe2b8", size=3)
        light("AREA", (0, -4.4, 2.0), 95, "#fff0d8", (84, 0, 0), 2.5)
        light("AREA", (1.0, 2.2, 1.7), 16, "#dff1ff", (-90, 0, 0), 1.4)
    box("rug", (3.0, 2.4, .03), (0, .1, .015), "#7a3f4a", bevel=.01)
    box("rug2", (2.6, 2.0, .034), (0, .1, .018), "#d9a45c", bevel=.01)
    # bookshelf, back left
    if not tv:
        box("shelf", (1.0, .36, 2.1), (-1.85, 2.28, 1.05), "#6b4a34", bevel=.01)
        rnd = random.Random(5)
        for row in range(4):
            box("bay", (.88, .02, .4), (-1.85, 2.09, .32 + row * .48), "#4a3123")
            x = -2.24
            while x < -1.5:
                bw = rnd.uniform(.05, .11)
                bh = rnd.uniform(.24, .36)
                box("bk", (bw, .16, bh), (x + bw/2, 2.05, .13 + row * .48 + bh/2), rnd.choice(["#c0563f", "#3e6fa8", "#e8b04a", "#4f7f5f", "#f3ead7", "#7a5bb0"]))
                x += bw + .01
        for x, z, c in ((-.75, 1.9, "#7fb3a8"), (-.75, 2.45, "#e2a13b")):
            box("frame", (.5, .05, .42), (x, 2.47, z), "#6b3b2a")
            box("art", (.4, .06, .32), (x, 2.46, z), c)
    # floor lamp
    lx, ly = (-2.0, 1.9) if tv else (2.1, 1.7)
    box("lampbase", (.36, .36, .05), (lx, ly, .03), "#33384a", bevel=.01)
    box("lamppole", (.05, .05, 1.5), (lx, ly, .78), "#33384a")
    box("shade", (.42, .42, .36), (lx, ly, 1.65), "#ffdf9e", bevel=.04, glow=1.6 if night else .3)
    if night:
        light("POINT", (lx, ly - .1, 1.35), 14, "#ffb765", size=.2)
    if tv:
        g = empty("tv", (.55, 1.95, 0), None, (0, 0, -14))
        box("cabinet", (2.0, .6, .6), (0, 0, .3), "#6b4a34", g, bevel=.02)
        for sz, loc in (((1.9, .55, .12), (0, 0, 1.92)), ((1.9, .55, .12), (0, 0, .72)), ((.12, .55, 1.3), (-.9, 0, 1.32)), ((.12, .55, 1.3), (.9, 0, 1.32))):
            box("set", sz, loc, "#2b2d36", g, bevel=.03)
        box("screen", (1.7, .04, 1.1), (0, .24, 1.32), "#3f8fdc", g, glow=1.1)
        for sz, x, z, c in (((.5, .03, .3), -.5, 1.62, "#8fd07a"), ((.7, .03, .4), -.4, 1.3, "#7cc268"), ((.35, .03, .3), -.6, 1.02, "#8fd07a")):
            box("map", sz, (x, .21, z), c, g, glow=.9)
        box("sun", (.16, .03, .16), (-.62, .18, 1.62), "#ffcf3f", g, (0, 45, 0), glow=1.5)
        box("cl", (.26, .03, .1), (-.28, .18, 1.32), "#ffffff", g, glow=1)
        for i in range(3):
            box("drop", (.02, .03, .08), (-.36 + i * .08, .18, 1.2), "#2f6fc4", g, glow=1)
        for s in (-1, 1):
            box("antenna", (.02, .02, .7), (s * .2, 0, 2.27), "#c9ccd4", g, (0, s * 28, 0))
        light("POINT", (.1, -.45, 1.7), 9, "#e8f4ff", size=.1, parent=g)
        light("AREA", (.4, 1.2, 1.35), 45, "#78b8ff", (-80, 0, -20), 1.2)
        light("AREA", (.6, -3.6, 2.9), 60, "#8fa7ff", (50, 0, 0), 2.5)
        return g


def sofa(x, y, heading, color="#8a4b5a"):
    g = empty("sofa", (x, y, 0), None, (0, 0, heading))
    box("seat", (1.7, .8, .42), (0, 0, .24), color, g, bevel=.06)
    box("backrest", (1.7, .24, .95), (0, .46, .5), color, g, bevel=.07)
    for s in (-1, 1):
        box("arm", (.24, .9, .66), (s * .92, .03, .34), color, g, bevel=.07)
    return g


def classroom():
    """School interior. Board on the back wall, desk grid in front, windows on the left."""
    sky("day", (55, 0, 120))
    _room(6, 6, 3.9, "#dfe3c8", "#b98a58", [], "day")
    box("boardframe", (3.6, .08, 1.7), (0, 2.96, 2.4), "#8a5a34", bevel=.01)
    box("board", (3.4, .1, 1.5), (0, 2.95, 2.4), "#2f5a4a")
    box("chalktray", (3.4, .14, .05), (0, 2.88, 1.58), "#8a5a34")
    b = empty("chalk", (0, 2.885, 2.4))
    text("FEELINGS", .27, (0, 0, .52), "#f7f7ee", b, glow=.4)
    ch = "#f7f7ee"
    box("sun", (.24, .02, .24), (-1.1, 0, .1), "#ffd95a", b, (0, 45, 0), glow=.4)
    for i in range(8):
        a = i * math.tau / 8
        box("ray", (.03, .02, .11), (-1.1 + .27 * math.sin(a), 0, .1 + .27 * math.cos(a)), "#ffd95a", b, (0, math.degrees(a), 0), glow=.4)
    for x in (0, 1.1):
        for sz, dx, dz in (((.5, .02, .14), 0, .08), ((.26, .02, .14), -.04, .18)):
            box("cl", sz, (x + dx, 0, dz), ch, b, glow=.4)
    for i in range(4):
        box("rain", (.025, .02, .12), (.94 + i * .11, 0, -.1), "#8fd0ff", b, (0, 14, 0), glow=.4)
    for x, t in ((-1.1, "GOOD"), (0, "FINE"), (1.1, "BAD")):
        text(t, .17, (x, 0, -.42), ch, b, glow=.4)
    # clock, side windows, teacher's desk
    box("clock", (.42, .06, .42), (0, 2.96, 3.54), "#33384a", bevel=.05)
    box("dial", (.34, .08, .34), (0, 2.96, 3.54), "#ffffff", bevel=.03)
    box("hand", (.02, .1, .13), (0, 2.95, 3.59), "#22242c")
    box("hand", (.1, .1, .02), (.04, 2.95, 3.54), "#22242c")
    for y in (-1.6, .6):
        g = empty("sidewin", (-2.99, y, 0), None, (0, 0, 90))
        window(g, 0, 1.95, 1.3, 1.5, glass="#cdeaf8")
    for i, c in enumerate(("#d9503f", "#e8b04a", "#3e6fa8")):
        box("poster", (.03, .6, .8), (2.98, 1.9 - i * .95, 2.0), c)
        box("postersheet", (.035, .45, .4), (2.975, 1.9 - i * .95, 2.05), "#fbf7ee")
    light("AREA", (0, -.5, 3.8), 210, "#fff3dc", size=4)
    light("AREA", (-2.7, -.5, 1.8), 40, "#dff1ff", (0, -80, 0), 2)
    for x in (-.95, .95):
        for y in (.3, -1.3):
            desk(x, y)


def desk(x, y):
    """Seat centre at (x, y - .62); pupils face +Y."""
    box("desktop", (1.0, .55, .06), (x, y, .66), "#d8a868", bevel=.015)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box("deskleg", (.05, .05, .64), (x + sx * .44, y + sy * .22, .32), "#5b606b")
    box("paper", (.3, .22, .01), (x - .1, y, .695), "#ffffff", rot=(0, 0, 8))
    box("chair", (.46, .44, .06), (x, y - .62, .36), "#c0563f", bevel=.015)
    box("chairback", (.46, .06, .34), (x, y - .87, .6), "#c0563f", bevel=.015)
    for sx in (-1, 1):
        box("chairleg", (.05, .4, .34), (x + sx * .19, y - .62, .17), "#5b606b")


def schoolyard(time="day", frames=96):
    """School exterior: facade at y=10, path to the camera, leaves blowing past."""
    sky(time, (48, 0, -35))
    box("lawn", (90, 90, .2), (0, 25, -.16), "#86b85c")
    box("path", (3.4, 26, .06), (0, -3, -.04), "#cfc8b8")
    g = empty("school", (0, 10, 0))
    box("wing", (17, 6, 5.6), (0, 3, 2.8), "#c56a4d", g)
    box("cornice", (17.4, 6.4, .3), (0, 3, 5.7), "#f3ead7", g)
    box("entry", (4.0, 1.2, 7), (0, 0, 3.5), "#d27a5c", g)
    prism("pediment", 4.6, 1.8, 1.5, (0, 0, 7), "#4c5870", g)
    box("sign", (3.4, .12, .7), (0, -.66, 3.5), "#f3ead7", g, bevel=.02)
    text("SCHOOL", .55, (0, -.74, 3.5), "#33476b", g)
    box("clock", (1.2, .1, 1.2), (0, -.64, 5.5), "#ffffff", g, bevel=.1)
    box("hand", (.07, .1, .42), (0, -.68, 5.68), "#22242c", g)
    box("hand", (.32, .1, .07), (.14, -.68, 5.5), "#22242c", g)
    for s in (-1, 1):
        box("door", (.95, .1, 2.3), (s * .5, -.62, 1.4), "#33476b", g, bevel=.02)
        box("doorglass", (.5, .12, .7), (s * .5, -.64, 1.9), "#a9d5ee", g)
        for x in (3.3, 5.3, 7.3):
            for z in (1.6, 4.2):
                window(g, s * x, z, 1.1, 1.4)
        box("hedge", (5.5, .7, .8), (s * 5.2, -.8, .4), "#4f8a45", g, bevel=.1)
        tree(s * 4.6, 5.5, 1.1)
    for i in range(3):
        box("stairs", (3.2, .5, .1 + .1 * i), (0, 8.1 + .4 * i, .05 + .05 * i), "#b8b1a2")
    box("flagpole", (.09, .09, 7), (-2.7, 7.4, 3.5), "#c9ccd4")
    f = empty("flag", (-2.7, 7.4, 6.3))
    box("flagtop", (1.4, .04, .45), (.72, 0, .23), "#f2b134", f)
    box("flaglow", (1.4, .04, .45), (.72, 0, -.22), "#3e6fa8", f)
    for fr in range(0, frames + 6, 6):
        key(f, "rotation_euler", fr, (0, 0, math.radians(14 * math.sin(fr / 4))))
    rnd = random.Random(8)
    for i in range(26):
        x, y, z = rnd.uniform(-5, 3), rnd.uniform(-2.5, 7), rnd.uniform(.3, 4)
        leaf = box("leaf", (.13, .02, .1), (x, y, z), rnd.choice(["#e2a13b", "#c0563f", "#6fb058"]))
        spin = [rnd.uniform(0, 6) for _ in range(3)]
        key(leaf, "location", 0, (x, y, z), "LINEAR")
        key(leaf, "location", frames, (x + rnd.uniform(3, 5), y, max(.1, z - rnd.uniform(-.4, .8))), "LINEAR")
        key(leaf, "rotation_euler", 0, spin, "LINEAR")
        key(leaf, "rotation_euler", frames, [a + rnd.uniform(4, 12) for a in spin], "LINEAR")
