"""The studio camera. Every shot gets a slow push-in; there is no static option."""
import bpy
from mathutils import Vector
from core import key

MIN_PUSH, MAX_PUSH = .05, .4


def push_in(start, target, frames, push=.16, lens=35, focus=None, fstop=None):
    """Dolly from `start` straight towards `target`, covering `push` of the distance."""
    if not MIN_PUSH <= push <= MAX_PUSH:
        raise ValueError(f"push must be {MIN_PUSH}..{MAX_PUSH}, got {push}")
    a, t = Vector(start), Vector(target)
    cam = bpy.data.cameras.new("Cam")
    cam.lens, cam.clip_start, cam.clip_end = lens, .05, 300
    ob = bpy.data.objects.new("Cam", cam)
    bpy.context.scene.collection.objects.link(ob)
    ob.rotation_euler = (t - a).to_track_quat("-Z", "Y").to_euler()
    key(ob, "location", 1, a, "LINEAR")
    key(ob, "location", frames, a.lerp(t, push), "LINEAR")
    if fstop:
        f = bpy.data.objects.new("Focus", None)
        bpy.context.scene.collection.objects.link(f)
        f.location = focus or target
        cam.dof.use_dof, cam.dof.focus_object, cam.dof.aperture_fstop = True, f, fstop
    bpy.context.scene.camera = ob
    return ob
