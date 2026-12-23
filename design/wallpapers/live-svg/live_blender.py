"""Live versions of the Maze set, built in Blender from the same geometry as the SVGs.

    blender -b -P live_blender.py -- <monolit|halka|kivrim|piksel|harita> <frames-dir> [--frames 0,120] [--part 0/1] [--spp N]

480 frames at 30 fps. Everything moves on closed paths, so frame 480 == frame 0.
"""
import argparse, math, os, subprocess, sys, time
import bpy, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib, scenes_set as SS, scenes_maze as SM, scenes_new as SN
from scenes_dark import rounded, hx

ap = argparse.ArgumentParser(); ap.add_argument("scene"); ap.add_argument("out"); ap.add_argument("--frames"); ap.add_argument("--part", default="0/1"); ap.add_argument("--spp", type=int, default=0)
A = ap.parse_args(sys.argv[sys.argv.index("--") + 1:]); N = 480; TAU = 2 * math.pi
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.fps = 30
lin = lambda c: tuple(np.where(hx(c) <= .04045, hx(c) / 12.92, ((hx(c) + .055) / 1.055) ** 2.4))
W2 = lambda x, y: ((x - 1920) / 1000, (1080 - y) / 1000)                       # SVG px -> scene units

def material(name, col, rough=.5, spec=.15, edge=None, metal=0, bump=.2):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; L = t.links.new; b = t.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Specular IOR Level"].default_value = spec; b.inputs["Metallic"].default_value = metal
    co = t.nodes.new("ShaderNodeTexCoord"); nz = t.nodes.new("ShaderNodeTexNoise"); bp = t.nodes.new("ShaderNodeBump"); nz.inputs["Scale"].default_value = 240; bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = .002
    L(co.outputs["Object"], nz.inputs["Vector"]); L(nz.outputs[0], bp.inputs["Height"]); L(bp.outputs["Normal"], b.inputs["Normal"])
    if edge:                                                                # polished chamfer: only where the surface turns away from the top
        g = t.nodes.new("ShaderNodeNewGeometry"); sx = t.nodes.new("ShaderNodeSeparateXYZ"); L(g.outputs["Normal"], sx.inputs[0])
        r = t.nodes.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = .98; r.inputs["From Max"].default_value = .85; L(sx.outputs["Z"], r.inputs["Value"]); k = r.outputs["Result"]
        for sock, lo, hi in (("Roughness", rough, .22), ("Metallic", metal, 1), ("Specular IOR Level", spec, .6)):
            q = t.nodes.new("ShaderNodeMapRange"); q.inputs["To Min"].default_value = lo; q.inputs["To Max"].default_value = hi; L(k, q.inputs["Value"]); L(q.outputs["Result"], b.inputs[sock])
        mx = t.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (*col, 1); mx.inputs[7].default_value = (*edge, 1); L(k, mx.inputs[0]); L(mx.outputs[2], b.inputs["Base Color"])
    return m

def solid(name, shapes, depth, bev, mat, z=0, origin=(1920, 1080)):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; cu.extrude = depth / 2 - bev; cu.bevel_depth = bev; cu.bevel_resolution = 5; cu.offset = -bev
    for ring in (r for s in shapes for r in s):
        sp = cu.splines.new("POLY"); sp.points.add(len(ring) - 1); sp.use_cyclic_u = True
        for p, (x, y) in zip(sp.points, ring): p.co = ((x - origin[0]) / 1000, (origin[1] - y) / 1000, 0, 1)
    o = bpy.data.objects.new(name, cu); o.location = (*W2(*origin), z + depth / 2); cu.materials.append(mat); S.collection.objects.link(o); return o

def camera(ortho=False):
    c = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); S.collection.objects.link(c); S.camera = c
    if ortho: c.data.type = "ORTHO"; c.data.ortho_scale = 3.84; c.location = (0, 0, 5)
    else: c.location = (0, -.55, 7.4); c.rotation_euler = (math.atan(.55 / 7.4), 0, 0); c.data.lens = 36 * math.hypot(.55, 7.4) / 3.84

def light(name, size, power, col):
    l = bpy.data.lights.new(name, "AREA"); l.shape = "DISK"; l.size = size; l.energy = power; l.color = col; o = bpy.data.objects.new(name, l); S.collection.objects.link(o); return o

def world(col, fill, rim):
    """faint fill for all, plus a strip low on the horizon that only reflections see: flat tops stay dark, chamfers catch it"""
    w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; t = w.node_tree; L = t.links.new; nd = t.nodes.new
    co = nd("ShaderNodeTexCoord"); dot = nd("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"; L(co.outputs["Generated"], dot.inputs[0])
    mr = nd("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHERSTEP"; mr.inputs["From Min"].default_value = .35; L(dot.outputs["Value"], mr.inputs["Value"])
    lp = nd("ShaderNodeLightPath"); mu = nd("ShaderNodeMath"); mu.operation = "MULTIPLY"; L(mr.outputs["Result"], mu.inputs[0]); L(lp.outputs["Is Glossy Ray"], mu.inputs[1])
    ad = nd("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; L(mu.outputs[0], ad.inputs[0]); ad.inputs[1].default_value = rim; ad.inputs[2].default_value = fill
    b = t.nodes["Background"]; b.inputs[0].default_value = (*col, 1); L(ad.outputs[0], b.inputs[1])
    def aim(deg, el=16): h, e = math.radians(deg), math.radians(el); dot.inputs[1].default_value = (math.cos(h) * math.cos(e), math.sin(h) * math.cos(e), math.sin(e))
    return aim

def floor(col): bpy.ops.mesh.primitive_plane_add(size=16); bpy.context.object.data.materials.append(material("floor", col, .6, .12))

def record(fn):
    """run an SVG scene and collect the shapes it hands to relief()"""
    got = []; keep = SS.relief; SS.relief = lambda d, k, shapes, **kw: got.append(shapes)
    try: fn()
    finally: SS.relief = keep
    return got

def aim_at(o, x, y, z, tx, ty):
    from mathutils import Vector
    o.location = (x, y, z); o.rotation_euler = (Vector((tx, ty, 0)) - o.location).to_track_quat("-Z", "Y").to_euler()

# ------------------------------------------------------------------ scenes: each returns frame(a) with a in 0..2pi
def monolit():
    f = lib.place(5000, 1500, 1330, math.radians(-24)); g = material("graphite", (.034, .039, .052), .5, .14, (.55, .68, 1)); floor((.017, .023, .038))
    solid("walls", [[rounded([f(*q) for q in r], 62, 12)] for r in lib.rings()], .15, .013, g)
    solid("mark", SM.shapes(lib.place(560, 1500, 1330, math.radians(-24)), 7), .045, .006, material("inlay", (.13, .17, .26), .38, .3, (.7, .82, 1), .55))
    key = light("key", .8, 12, (.42, .60, 1)); aim = world((.40, .58, 1), .008, 2.6); camera()
    def frame(a): aim_at(key, .75 + .95 * math.cos(a), .42 + .45 * math.sin(a), 1.2, .45 + .7 * math.cos(a), .12 + .3 * math.sin(a)); aim(40 + 48 * math.sin(a))
    return frame

def halka():
    got = record(SM.m_halka); cx, cy = 2950, 1720; g = material("copper-dark", (.036, .025, .021), .5, .14, (1, .62, .42)); floor((.014, .009, .007)); G = {}
    for s in got[0]:
        q = np.array(s[0]); r = np.hypot(q[:, 0] - cx, q[:, 1] - cy)
        if r.max() < 260: continue                                          # old hub, the plate replaces it
        wall = len(q) == 4; i = int(round(((r.min() - 120 + (0 if wall else 120)) - 210) / 330)); G.setdefault((i, wall), []).append(s)
    obs = [(solid(f"ring{i}{w}", ss, .15 if not w else .142, .013, g, 0, (cx, cy)), i) for (i, w), ss in G.items()]
    solid("plate", got[1], .10, .012, g); solid("mark", got[2], .05, .006, material("copper", (.62, .30, .17), .45, .4, (1, .74, .56), .25), .10)
    key = light("key", .9, 13, (1, .66, .46)); hub = light("hub", .5, 1.6, (1, .60, .36)); aim = world((1, .66, .46), .007, 2.0); camera(); hx_, hy = W2(cx, cy)
    def frame(a):
        for o, i in obs: o.rotation_euler[2] = (-1) ** i * .15 / (.21 + .33 * i) * math.sin(a + i * .9)
        aim_at(key, -.55 + .75 * math.cos(a), .55 + .35 * math.sin(a), 1.35, -.35 + .6 * math.cos(a), .25 + .2 * math.sin(a)); aim(128 + 34 * math.sin(a))
        aim_at(hub, hx_ - .5 + .35 * math.cos(a), hy + .62, .85, hx_, hy); hub.data.energy = 1.8 + .5 * math.sin(a)
    return frame

def kivrim():
    got = record(SM.m_kivrim); g = material("indigo", (.030, .034, .072), .5, .15, (.62, .70, 1)); floor((.013, .015, .038)); solid("walls", got[0], .15, .013, g)
    solid("mark", got[1], .05, .005, material("inlay", (.30, .36, .85), .36, .4, (.8, .86, 1), .5)); q = np.array(got[1][0][0]); mx, my = W2(*(q.min(0) + q.max(0)) / 2)
    key = light("key", .8, 9.5, (.46, .54, 1)); hub = light("hub", .45, 1, (.50, .58, 1)); aim = world((.48, .56, 1), .008, 2.1); camera()
    # the light winds through the channels towards the mark and back round
    P = np.array([(-1.05, .55), (-.55, .10), (-.05, .35), (.35, .62), (mx - .15, my - .18), (1.35, .05), (.75, -.45), (.1, -.50), (-.65, -.35), (-1.2, .05)]); K = len(P)
    def at(u):
        u = u % 1 * K; i = int(u); t = u - i; p = [P[(i + j) % K] for j in (-1, 0, 1, 2)]
        return .5 * (2 * p[1] + (p[2] - p[0]) * t + (2 * p[0] - 5 * p[1] + 4 * p[2] - p[3]) * t * t + (3 * p[1] - p[0] - 3 * p[2] + p[3]) * t ** 3)
    def frame(a):
        x, y = at(a / TAU); aim_at(key, x, y, 1.15, x * .92, y * .92 - .05); aim(120 - 40 * math.sin(a)); near = math.exp(-(math.hypot(x - mx, y - my) / .55) ** 2)
        aim_at(hub, mx - .22, my + .20, .75, mx, my); hub.data.energy = 1.0 + 1.5 * near
    return frame

def emissive(name, soft):
    """additive, per-corner colour; soft = round gaussian sprite"""
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); nd = t.nodes.new; L = t.links.new; o = nd("ShaderNodeOutputMaterial"); e = nd("ShaderNodeEmission"); c = nd("ShaderNodeAttribute"); c.attribute_name = "col"; L(c.outputs["Color"], e.inputs[0])
    if not soft: L(e.outputs[0], o.inputs[0]); return m
    uv = nd("ShaderNodeUVMap"); v = nd("ShaderNodeVectorMath"); v.operation = "DISTANCE"; v.inputs[1].default_value = (.5, .5, 0); L(uv.outputs[0], v.inputs[0])
    r = nd("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHERSTEP"; r.inputs["From Min"].default_value = .5; r.inputs["From Max"].default_value = 0; L(v.outputs["Value"], r.inputs["Value"])
    p = nd("ShaderNodeMath"); p.operation = "POWER"; p.inputs[1].default_value = 2.2; L(r.outputs["Result"], p.inputs[0]); L(p.outputs[0], e.inputs[1]); tr = nd("ShaderNodeBsdfTransparent"); ad = nd("ShaderNodeAddShader"); L(tr.outputs[0], ad.inputs[0]); L(e.outputs[0], ad.inputs[1]); L(ad.outputs[0], o.inputs[0]); return m

class Quads:
    """a fixed pool of quads whose place, size and colour are rewritten every frame"""
    def __init__(s, n, soft, z=0):
        s.n = n; s.z = z; me = bpy.data.meshes.new("quads"); me.from_pydata([(0, 0, 0)] * 4 * n, [], [tuple(range(4 * i, 4 * i + 4)) for i in range(n)]); s.me = me; me.color_attributes.new("col", "FLOAT_COLOR", "CORNER")
        uv = me.uv_layers.new(name="UVMap"); uv.data.foreach_set("uv", np.tile([0, 0, 1, 0, 1, 1, 0, 1], n).astype(np.float32)); me.materials.append(emissive("e", soft)); o = bpy.data.objects.new("quads", me); S.collection.objects.link(o)
    def set(s, x, y, w, h, col, ang=None):
        k = min(len(x), s.n); v = np.zeros((s.n, 4, 3), np.float32); v[..., 2] = s.z; c = np.ones((s.n, 4, 4), np.float32); ang = np.zeros(k) if ang is None else ang[:k]; ca, sa = np.cos(ang), np.sin(ang)
        for j, (p, q) in enumerate(((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))):
            X, Y = p * w[:k], q * h[:k]; v[:k, j, 0] = (x[:k] + X * ca - Y * sa - 1920) / 1000; v[:k, j, 1] = (1080 - y[:k] - X * sa - Y * ca) / 1000
        c[:k, :, :3] = col[:k, None, :]; s.me.vertices.foreach_set("co", v.ravel()); s.me.color_attributes["col"].data.foreach_set("color", c.ravel()); s.me.update()

def black():
    w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[1].default_value = 0; return w

def piksel():
    C = 16; X, Y = SM.grid_(C); sz, cx, cy = 1600, 1712, 1080; r = np.random.default_rng(12); T = SM.bayer(*X.shape); camera(True); w = black(); b = w.node_tree.nodes["Background"].inputs; b[0].default_value = (*lin("#050807"), 1); b[1].default_value = 1
    U = lambda x, y: ((x - cx) / sz + .5, (y - cy) / sz + .5); t = np.clip((X - 1500) / 1500, 0, 1.4); jr = r.random(X.shape) ** 3 * t ** 1.6 * 1250; ur = r.normal(0, 1, X.shape) * t ** 1.5 * 60; keep = r.random(X.shape)
    dark, light_ = np.array(lin("#1f5a43")), np.array(lin("#8fdcb0")); Q = Quads(X.size, False); base = SM.inside_mark(*U(X, Y))
    # stream: pixels that leave the mark, cross to the right and fade; each makes whole trips per loop
    M = np.argwhere(base & (X > 1500)); n_ = 1100; p0 = M[r.choice(len(M), n_, p=(lambda q: q / q.sum())(np.clip((X[M[:, 0], M[:, 1]] - 1450) / 1000, .02, 1)))]; ph = r.random(n_); D = r.uniform(300, 1650, n_); trips = r.integers(1, 3, n_); dr = r.normal(0, 130, n_); wob = r.uniform(0, TAU, n_)
    def frame(a):
        env = .62 - .38 * math.cos(a)                                       # 0.24 nearly whole .. 1 dissolved
        sx, sy = (np.round((X - jr * env) / C - .5) + .5) * C, (np.round((Y + ur * env) / C - .5) + .5) * C; m = SM.inside_mark(*U(sx, sy)) & (keep > np.clip(t * (.35 + .65 * env) - .25, 0, .82))
        gx, gy = 1250 + 330 * math.cos(a + .6), 620 + 260 * math.sin(a + .6); lit = np.clip(1.04 - np.hypot((X - gx) / 1500, (Y - gy) / 1250) ** 1.3 * .66, .20, 1); bg = (.10 + .02 * math.sin(a)) * np.exp(-(np.hypot(X - cx, Y - cy) / 1000) ** 2)
        hal = SM.inside_mark(*U(X - 48, Y + 48)) & ~m & (t < .35); v = np.where(m, lit, np.where(hal, 0, bg))
        u = (ph + a / TAU * trips) % 1; px = X[0][p0[:, 1]] + D * u ** 1.35; py = Y[:, 0][p0[:, 0]] + dr * u ** 1.4 + 26 * u * np.sin(TAU * u * 1.5 + wob); i, j = (py // C).astype(int), (px // C).astype(int); ok = (i >= 0) & (i < v.shape[0]) & (j >= 0) & (j < v.shape[1])
        np.maximum.at(v, (i[ok], j[ok]), (.95 * (1 - u[ok]) ** 1.3) * np.clip(u[ok] * 12, 0, 1)); st = np.zeros(v.shape, bool); st[i[ok], j[ok]] = (u[ok] < .85) & (u[ok] > .03)
        on = (v > T * .62) | (st & (v > .06)); hi = ((v - .30) * 1.5 > T) | (st & (v > .5)); k = on | hi; Q.set(X[k], Y[k], np.full(k.sum(), C + .0), np.full(k.sum(), C + .0), np.where(hi[k][:, None], light_, dark))
    return frame

def harita():
    os.makedirs(A.out, exist_ok=True); d = SM.w_harita(); d.body = [b.replace('stroke="#fff0cf" stroke-width="7"', 'stroke="#ffcf8f" stroke-width="5" opacity=".38"') for b in d.body]; svg = os.path.join(A.out, f"base{os.getpid()}.svg"); png = svg[:-3] + "png"
    d.save(svg); subprocess.run(["rsvg-convert", "--unlimited", "-w", "3840", svg, "-o", png], check=True); img = bpy.data.images.load(os.path.abspath(png)); img.pack(); os.remove(svg); os.remove(png); camera(True); black()
    bpy.ops.mesh.primitive_plane_add(size=1); o = bpy.context.object; o.scale = (3.84, 2.16, 1); m = bpy.data.materials.new("map"); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); tx = t.nodes.new("ShaderNodeTexImage"); tx.image = img; e = t.nodes.new("ShaderNodeEmission"); ou = t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(tx.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], ou.inputs[0]); o.data.materials.append(m)
    r = np.random.default_rng(7); f = lib.place(1420, 2250, 1060, -.32); L = []                      # lanes: polyline, size, brightness, warm?
    for x, y, w, h in lib.RECTS:
        for lane, back in ((.30, 0), (.70, 1)):
            g = (lambda p: f(x + p * w, y + lane * h)) if w > h else (lambda p: f(x + lane * w, y + p * h)); q = np.array([g(p) for p in np.linspace(.02, .98, 3)]); L.append((q[::-1] if back else q, 60, 1.0, back))
    E = SN.EXPORT
    for wx, wy, dn, k in zip(E["wx"], E["wy"], E["dens"], E["k"]):
        if k > 7 or k < 1: continue
        ok = (dn > .045) & (wx > -60) & (wx < 3900) & (wy > -60) & (wy < 2220); run = []
        for i in range(8):
            if i < 7 and ok[i]: run.append((wx[i], wy[i])); continue
            if len(run) > 1: q = np.array(run); L += [(q, 300 if k < 5 else 620, .40 if k < 5 else .24, 0), (q[::-1], 300 if k < 5 else 620, .34 if k < 5 else .20, 1)]
            run = []
    cars = []
    for q, gap, br, back in L:
        s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))]); ln = s[-1]
        for _ in range(max(1, int(ln / gap + r.random())) if ln > 60 else 0): cars.append((q, s, ln, r.random(), max(1, round(r.uniform(38, 62) * N / 30 / ln)), br * r.uniform(.65, 1), back))
    n_ = len(cars); print("arac", n_, flush=True); core, halo = Quads(n_, True, .02), Quads(n_, True, .01); warm, red = np.array(lin("#fff0d0")), np.array(lin("#ff6a3c"))
    hs0 = np.array([96. if c[5] > .55 else 56. for c in cars])
    def frame(a):
        x, y, an, al = (np.zeros(n_) for _ in range(4)); col = np.zeros((n_, 3))
        for i, (q, s, ln, p, k, br, back) in enumerate(cars):
            u = (p + a / TAU * k) % 1; z = u * ln; j = min(len(s) - 2, int(np.searchsorted(s, z, "right") - 1)); g = (z - s[j]) / (s[j + 1] - s[j]); v = q[j + 1] - q[j]; x[i], y[i] = q[j] + v * g; an[i] = math.atan2(-v[1], v[0]); al[i] = br * min(1, z / 30, (ln - z) / 30); col[i] = red if back else warm
        c = col * al[:, None]; big = np.where(al > 0, 1, 0); hs = hs0 * big; core.set(x, y, 30. * big, 17. * big, c * 3.2, an); halo.set(x, y, hs, hs, c * .16, an)
    return frame

frame = {"monolit": monolit, "halka": halka, "kivrim": kivrim, "piksel": piksel, "harita": harita}[A.scene](); flat = A.scene in ("piksel", "harita")
R = S.render; R.engine = "CYCLES"; R.resolution_x, R.resolution_y = 1920, 1080; pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices()
for d in pr.devices: d.use = d.type == "OPTIX"
C = S.cycles; C.device = "GPU"; C.samples = A.spp or (16 if flat else 64); C.use_adaptive_sampling = False; C.use_denoising = not flat; C.denoiser = "OPTIX"; C.max_bounces = 0 if flat else 3; C.transparent_max_bounces = 24; C.seed = 3; C.use_animated_seed = False; R.use_persistent_data = not flat
if A.scene == "piksel": C.pixel_filter_type = "BOX"; C.samples = 1
S.view_settings.view_transform = "Standard"; S.render.dither_intensity = 0; R.image_settings.file_format = "PNG"; R.image_settings.color_depth = "16"; R.image_settings.color_mode = "RGB"; R.image_settings.compression = 5; os.makedirs(A.out, exist_ok=True); a_, b_ = map(int, A.part.split("/"))
for i in ([int(q) for q in A.frames.split(",")] if A.frames else range(a_, N, b_)):
    p = os.path.join(A.out, f"{i:04d}.png")
    if not A.frames and os.path.exists(p): continue
    t = time.time(); frame(TAU * i / N); R.filepath = p[:-4] + ".tmp.png"; bpy.ops.render.render(write_still=True); os.replace(p[:-4] + ".tmp.png", p); print(f"KARE {i} {time.time() - t:.2f}s", flush=True)
