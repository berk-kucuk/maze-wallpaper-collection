"""Maze Monolit, live: the walls of the mark as matte relief, one cool light drifting over them.

    blender -b -P monolit_blender.py -- <frames-dir> [--frames 0,150] [--scale 100] [--spp 192] [--save file.blend]

480 frames at 30 fps; the light follows a closed path, so frame 480 == frame 0.
"""
import argparse, math, os, sys
import bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib
from scenes_dark import rounded

ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("--frames"); ap.add_argument("--scale", type=int, default=100)
ap.add_argument("--spp", type=int, default=192); ap.add_argument("--save"); ap.add_argument("--part", default="0/1")
A = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
N = 480

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; S.frame_start, S.frame_end = 0, N - 1; S.render.fps = 30

def material(name, col, rough, spec, bump, edge=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Specular IOR Level"].default_value = spec
    co = t.nodes.new("ShaderNodeTexCoord"); nz = t.nodes.new("ShaderNodeTexNoise"); bp = t.nodes.new("ShaderNodeBump")
    nz.inputs["Scale"].default_value = 260; nz.inputs["Detail"].default_value = 3
    bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = .002
    t.links.new(co.outputs["Object"], nz.inputs["Vector"]); t.links.new(nz.outputs["Fac"], bp.inputs["Height"]); t.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    if edge:                                       # polished chamfer: only where the surface turns away from the top
        g = t.nodes.new("ShaderNodeNewGeometry"); sx = t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(g.outputs["Normal"], sx.inputs[0])
        def ramp(lo, hi, sock):
            r = t.nodes.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = .98; r.inputs["From Max"].default_value = .86
            r.inputs["To Min"].default_value = lo; r.inputs["To Max"].default_value = hi
            t.links.new(sx.outputs["Z"], r.inputs["Value"]); t.links.new(r.outputs["Result"], b.inputs[sock])
        ramp(rough, .2, "Roughness"); ramp(0, 1, "Coat Weight"); ramp(0, .75, "Metallic")
        b.inputs["Coat Roughness"].default_value = .12
    return m

# 1 unit = 1000 px of the SVG, origin at the middle of the frame
f = lib.place(5000, 1500, 1330, math.radians(-24))
cu = bpy.data.curves.new("walls", "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"
DEPTH, BEV = .15, .015
cu.extrude = DEPTH / 2 - BEV; cu.bevel_depth = BEV; cu.bevel_resolution = 6; cu.offset = -BEV
for r in lib.rings():
    P = rounded([f(*q) for q in r], 62, 12); sp = cu.splines.new("POLY"); sp.points.add(len(P) - 1); sp.use_cyclic_u = True
    for p, (x, y) in zip(sp.points, P): p.co = ((x - 1920) / 1000, (1080 - y) / 1000, 0, 1)
ob = bpy.data.objects.new("walls", cu); ob.location.z = DEPTH / 2; S.collection.objects.link(ob)
cu.materials.append(material("graphite", (.030, .034, .044), .46, .5, .25, True))
bpy.ops.mesh.primitive_plane_add(size=14); bpy.context.object.data.materials.append(material("floor", (.016, .021, .034), .55, .4, .25))

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); S.collection.objects.link(cam); S.camera = cam
cam.location = (0, -.75, 7.4); cam.rotation_euler = (math.atan(.75 / 7.4), 0, 0); cam.data.sensor_width = 36; cam.data.lens = 36 * math.hypot(.75, 7.4) / 3.84

def area(name, size, power, col):
    l = bpy.data.lights.new(name, "AREA"); l.shape = "DISK"; l.size = size; l.energy = power; l.color = col
    o = bpy.data.objects.new(name, l); S.collection.objects.link(o); return o
key = area("key", .7, 9.5, (.40, .58, 1)); tgt = bpy.data.objects.new("tgt", None); S.collection.objects.link(tgt)
c = key.constraints.new("TRACK_TO"); c.target = tgt; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
# World: a faint fill for everyone, and a soft strip low on the horizon that only reflections see.
# Flat faces reflect the dark zenith, chamfers reflect the horizon, so just the edges light up.
w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; t = w.node_tree; L = t.links.new
nd = lambda k, **v: (lambda q: ([setattr(q, a, b) for a, b in v.items()], q)[1])(t.nodes.new(k))
co = nd("ShaderNodeTexCoord"); dot = nd("ShaderNodeVectorMath", operation="DOT_PRODUCT"); L(co.outputs["Generated"], dot.inputs[0])
mr = nd("ShaderNodeMapRange", interpolation_type="SMOOTHERSTEP"); mr.inputs["From Min"].default_value = .25; mr.inputs["From Max"].default_value = 1.0; L(dot.outputs["Value"], mr.inputs["Value"])
lp = nd("ShaderNodeLightPath"); mu = nd("ShaderNodeMath", operation="MULTIPLY"); L(mr.outputs["Result"], mu.inputs[0]); L(lp.outputs["Is Glossy Ray"], mu.inputs[1])
ad = nd("ShaderNodeMath", operation="MULTIPLY_ADD"); L(mu.outputs[0], ad.inputs[0]); ad.inputs[1].default_value = 5; ad.inputs[2].default_value = .013
bgn = t.nodes["Background"]; bgn.inputs[0].default_value = (.36, .54, 1, 1); L(ad.outputs[0], bgn.inputs[1])
for i in range(0, N + 1, 8):
    a = 2 * math.pi * i / N
    key.location = (.80 + .95 * math.cos(a), .42 + .50 * math.sin(a), 1.15); key.keyframe_insert("location", frame=i)
    tgt.location = (.55 + .6 * math.cos(a), .15 + .3 * math.sin(a), 0); tgt.keyframe_insert("location", frame=i)
    h = math.radians(38) + math.radians(50) * math.sin(a); e = .30
    dot.inputs[1].default_value = (math.cos(h) * math.cos(e), math.sin(h) * math.cos(e), math.sin(e)); dot.inputs[1].keyframe_insert("default_value", frame=i)

R = S.render; R.engine = "CYCLES"; R.resolution_x, R.resolution_y, R.resolution_percentage = 1920, 1080, A.scale
pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices()
for d in pr.devices: d.use = d.type == "OPTIX"
C = S.cycles; C.device = "GPU"; C.samples = A.spp; C.use_adaptive_sampling = False; C.use_denoising = True; C.denoiser = "OPENIMAGEDENOISE"; C.denoising_use_gpu = True
C.max_bounces = 4; C.seed = 3; C.use_animated_seed = False; R.use_persistent_data = True
S.view_settings.view_transform = "Standard"; S.view_settings.look = "None"
R.image_settings.file_format = "PNG"; R.image_settings.color_depth = "16"; R.image_settings.color_mode = "RGB"; R.image_settings.compression = 15
if A.save: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(A.save))
os.makedirs(A.out, exist_ok=True)
import time
for i in ([int(q) for q in A.frames.split(",")] if A.frames else range(int(A.part.split("/")[0]), N, int(A.part.split("/")[1]))):
    p = os.path.join(A.out, f"{i:04d}.png")
    if not A.frames and os.path.exists(p) and os.path.getsize(p): continue
    S.frame_set(i); R.filepath = p; t = time.time(); bpy.ops.render.render(write_still=True); print(f"KARE {i} {time.time() - t:.2f}s", flush=True)
