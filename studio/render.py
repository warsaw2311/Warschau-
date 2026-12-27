"""Studio entry point. Runs in background Blender:

  blender -b --python studio/render.py -- stills             # one still per shot + contact sheet
  blender -b --python studio/render.py -- frames             # every frame of every shot
  blender -b --python studio/render.py -- frames s01 s08     # only some shots (name prefix)
Options: --scale 50 (percent, for drafts)  --samples 16  --frame N (stills)  --step N (frames)
         --resume (frames: skip the ones already rendered)
"""
import argparse
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
import numpy as np  # noqa: E402
import camera  # noqa: E402
import core  # noqa: E402
from shots import SHOTS  # noqa: E402

W, H = 1080, 1920


def setup(scale, samples):
    s = bpy.context.scene
    engines = s.render.bl_rna.properties["engine"].enum_items.keys()
    # 4.2-4.5 call Eevee BLENDER_EEVEE_NEXT; the enum can be incomplete, so just try
    for e in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            s.render.engine = e
            break
        except TypeError:
            continue
    else:
        raise RuntimeError(f"no Eevee engine in {list(engines)}")
    r, ee = s.render, s.eevee
    r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps = W, H, scale, core.FPS
    r.image_settings.file_format, r.image_settings.color_mode = "PNG", "RGB"
    s.view_settings.view_transform = "Standard"
    ee.taa_render_samples = samples
    for k, v in dict(use_gtao=True, gtao_distance=.6, gtao_factor=1.3, use_soft_shadows=True,
                     shadow_cascade_size="2048", shadow_cube_size="1024",
                     use_bloom=True, bloom_intensity=.02).items():
        if hasattr(ee, k):  # legacy-Eevee settings, gone in newer versions
            setattr(ee, k, v)


def build(name, a):
    core.reset()
    setup(a.scale, a.samples)
    sh = SHOTS[name]
    s = bpy.context.scene
    s.frame_start, s.frame_end = 1, sh["frames"]
    cam = sh["build"](sh["frames"])
    camera.push_in(frames=sh["frames"], **cam)
    return sh


def contact_sheet(paths, dest, cols=5, tw=432, gap=16):
    th = tw * H // W
    rows = -(-len(paths) // cols)
    out = np.ones((rows * (th + gap) + gap, cols * (tw + gap) + gap, 4), np.float32)
    out[..., :3] = .08
    for i, p in enumerate(paths):
        im = bpy.data.images.load(p)
        im.scale(tw, th)
        px = np.empty(tw * th * 4, np.float32)
        im.pixels.foreach_get(px)
        x = gap + (i % cols) * (tw + gap)
        y = gap + (rows - 1 - i // cols) * (th + gap)
        out[y:y + th, x:x + tw] = px.reshape(th, tw, 4)
    img = bpy.data.images.new("sheet", out.shape[1], out.shape[0])
    img.pixels.foreach_set(out.ravel())
    img.filepath_raw, img.file_format = dest, "PNG"
    img.save()


def main():
    p = argparse.ArgumentParser(prog="render.py")
    p.add_argument("mode", choices=["stills", "frames", "sheet"])
    p.add_argument("shots", nargs="*")
    p.add_argument("--scale", type=int, default=100)
    p.add_argument("--samples", type=int, default=16)
    p.add_argument("--frame", type=int)
    p.add_argument("--step", type=int, default=1)
    p.add_argument("--resume", action="store_true", help="keep frames that already exist")
    p.add_argument("--out", default=os.path.join(HERE, "out"))
    a = p.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["--help"])
    names = [n for n in SHOTS if not a.shots or any(n.startswith(x) for x in a.shots)]
    if not names:
        p.error(f"no shot matches {a.shots}; have {list(SHOTS)}")
    out = os.path.abspath(a.out)
    still = {n: os.path.join(out, "stills", n + ".png") for n in SHOTS}
    if a.mode != "sheet":
        for n in names:
            t = time.time()
            sh = build(n, a)
            s = bpy.context.scene
            if a.mode == "stills":
                s.frame_set(a.frame or sh["frames"] // 2)
                s.render.filepath = still[n]
                bpy.ops.render.render(write_still=True)
            else:
                s.frame_step = a.step
                # placeholders let several processes share one shot
                s.render.use_overwrite, s.render.use_placeholder = not a.resume, a.resume
                s.render.filepath = os.path.join(out, "frames", n, "")
                bpy.ops.render.render(animation=True)
            print(f"SHOT {n} done in {time.time() - t:.1f}s", flush=True)
    if a.mode == "sheet" or (a.mode == "stills" and not a.shots):
        contact_sheet([f for f in still.values() if os.path.exists(f)], os.path.join(out, "contact_sheet.png"))
        print("SHEET", os.path.join(out, "contact_sheet.png"))


try:
    main()
except Exception:  # Blender exits 0 on script errors otherwise
    import traceback
    traceback.print_exc()
    sys.stdout.flush()
    os._exit(1)
