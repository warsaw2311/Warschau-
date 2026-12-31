"""Shared building blocks: materials, boxes, text, lights, sky, keyframes."""
import math
import bpy

FPS = 24
_mats = {}


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear()


def hex_rgba(h):
    """'#rrggbb' (sRGB) -> linear RGBA, which is what shader nodes expect."""
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1,)


def mat(color, rough=.75, glow=0.0):
    key = (color, rough, glow)
    if key not in _mats:
        m = bpy.data.materials.new(f"{color}_{glow}")
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = hex_rgba(color)
        b.inputs["Roughness"].default_value = rough
        if glow:
            b.inputs["Emission Color"].default_value = hex_rgba(color)
            b.inputs["Emission Strength"].default_value = glow
        m.diffuse_color = hex_rgba(color)
        _mats[key] = m
    return _mats[key]


def _link(ob, parent, loc, rot):
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = parent
    ob.location = loc
    ob.rotation_euler = [math.radians(a) for a in rot]
    return ob


def empty(name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    return _link(bpy.data.objects.new(name, None), parent, loc, rot)


def mesh(name, verts, faces, color, loc=(0, 0, 0), parent=None, rot=(0, 0, 0), glow=0, bevel=0):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.materials.append(mat(color, glow=glow))
    ob = _link(bpy.data.objects.new(name, me), parent, loc, rot)
    if bevel:
        b = ob.modifiers.new("bevel", "BEVEL")
        b.width, b.segments = bevel, 2
    return ob


def box(name, size, loc, color, parent=None, rot=(0, 0, 0), bevel=0, glow=0):
    """A block centred on `loc`."""
    x, y, z = (s / 2 for s in size)
    v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return mesh(name, v, f, color, loc, parent, rot, glow, bevel)


def prism(name, w, d, h, loc, color, parent=None, rot=(0, 0, 0)):
    """Gable roof: ridge runs along Y, base sits on `loc`."""
    v = [(-w/2, -d/2, 0), (w/2, -d/2, 0), (0, -d/2, h), (-w/2, d/2, 0), (w/2, d/2, 0), (0, d/2, h)]
    f = [(0, 1, 2), (4, 3, 5), (0, 3, 4, 1), (1, 4, 5, 2), (3, 0, 2, 5)]
    return mesh(name, v, f, color, loc, parent, rot)


def cone(name, r, h, loc, color, parent=None, rot=(0, 0, 0), sides=8):
    v = [(r * math.cos(i * math.tau / sides), r * math.sin(i * math.tau / sides), 0) for i in range(sides)] + [(0, 0, h)]
    f = [(i, (i + 1) % sides, sides) for i in range(sides)] + [tuple(reversed(range(sides)))]
    return mesh(name, v, f, color, loc, parent, rot)


def wall(name, w, h, t, color, openings=(), loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    """Wall along X with real holes. openings = (x0, x1, z0, z1), not overlapping in X."""
    g = empty(name, loc, parent, rot)
    x = -w / 2

    def piece(x0, x1, z0, z1):
        if x1 - x0 > 1e-4 and z1 - z0 > 1e-4:
            box(name, (x1 - x0, t, z1 - z0), ((x0 + x1) / 2, 0, (z0 + z1) / 2), color, g)
    for x0, x1, z0, z1 in sorted(openings):
        piece(x, x0, 0, h)
        piece(x0, x1, 0, z0)
        piece(x0, x1, z1, h)
        x = x1
    piece(x, w / 2, 0, h)
    return g


def text(body, size, loc, color, parent=None, rot=(90, 0, 0), glow=0):
    """Upright text, readable from -Y."""
    cu = bpy.data.curves.new(body, "FONT")
    cu.body, cu.size, cu.extrude = body, size, .01
    cu.align_x = cu.align_y = "CENTER"
    cu.materials.append(mat(color, glow=glow))
    return _link(bpy.data.objects.new(body, cu), parent, loc, rot)


def light(kind, loc, energy, color="#ffffff", rot=(0, 0, 0), size=1.0, parent=None):
    li = bpy.data.lights.new(kind, kind)
    li.energy, li.color = energy, hex_rgba(color)[:3]
    if kind == "AREA":
        li.size = size
    elif kind == "SUN":
        li.angle = .03
        if hasattr(li, "shadow_cascade_max_distance"):
            li.shadow_cascade_max_distance = 60
    else:
        li.shadow_soft_size = size
    return _link(bpy.data.objects.new(kind, li), parent, loc, rot)


SKIES = {  # horizon, zenith, sky strength, sun energy, sun colour
    "day": ("#d9f0fb", "#3f9be8", .75, 3.2, "#fff1d6"),
    "golden": ("#ffe0b0", "#5aa3dd", .7, 3.4, "#ffd49a"),
    "night": ("#2b3a67", "#0b1230", 1.0, .15, "#9db8ff"),
}


def sky(kind="day", sun_rot=(48, 0, 35)):
    hor, zen, strength, sun_e, sun_c = SKIES[kind]
    w = bpy.data.worlds.new("Sky")
    bpy.context.scene.world = w
    w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    co, sep, ramp = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeSeparateXYZ"), n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = hex_rgba(hor)
    ramp.color_ramp.elements[1].color = hex_rgba(zen)
    ramp.color_ramp.elements[1].position = .55
    l.new(co.outputs["Generated"], sep.inputs[0])
    l.new(sep.outputs["Z"], ramp.inputs[0])
    l.new(ramp.outputs[0], n["Background"].inputs[0])
    n["Background"].inputs[1].default_value = strength
    light("SUN", (0, 0, 20), sun_e, sun_c, sun_rot)


def key(ob, path, frame, value, interp="BEZIER"):
    """Set + keyframe. Interpolation goes through preferences because the
    action/f-curve API differs between Blender versions."""
    bpy.context.preferences.edit.keyframe_new_interpolation_type = interp
    setattr(ob, path, value)
    ob.keyframe_insert(path, frame=frame)
