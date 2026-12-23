"""Shared helpers for the Maze live-wallpaper SVG concepts (3840x2160)."""
import math, os, random, re
import numpy as np

W, H = 3840, 2160
HERE = os.path.dirname(os.path.abspath(__file__))
MARK_SVG = os.path.join(HERE, "../../maze-linux/maze-linux-mark.svg")


def _rects():
    d = re.search(r'<path[^>]* d="([^"]+)"', open(MARK_SVG).read()).group(1)
    out = []
    for x, y, w, h in re.findall(r"M([\d.]+) ([\d.]+)h([\d.]+)v([\d.]+)h-", d):
        out.append(((float(x) - 212) / 600, (float(y) - 212) / 600, float(w) / 600, float(h) / 600))
    return out

RECTS = _rects()                       # mark walls, unit square, y down


def _snap(vals, eps=2e-3):
    out = []
    for v in sorted(vals):
        if not out or v - out[-1] > eps: out.append(v)
    return out

XS = _snap([x for r in RECTS for x in (r[0], r[0] + r[2])])
YS = _snap([y for r in RECTS for y in (r[1], r[1] + r[3])])

def inside(u, v):
    return any(x <= u <= x + w and y <= v <= y + h for x, y, w, h in RECTS)

CELLS = {(i, j) for i in range(len(XS) - 1) for j in range(len(YS) - 1)
         if inside((XS[i] + XS[i + 1]) / 2, (YS[j] + YS[j + 1]) / 2)}

def _trace():
    """Outline of the union of the walls: closed rings, collinear points dropped."""
    nxt = {}
    for i, j in CELLS:
        for a, b, o in (((i, j), (i + 1, j), (i, j - 1)), ((i + 1, j), (i + 1, j + 1), (i + 1, j)),
                        ((i + 1, j + 1), (i, j + 1), (i, j + 1)), ((i, j + 1), (i, j), (i - 1, j))):
            if o not in CELLS: nxt.setdefault(a, []).append(b)
    out = []
    while nxt:
        st = next(iter(nxt)); ring = [st]; cur = st
        while True:
            b = nxt[cur].pop()
            if not nxt[cur]: del nxt[cur]
            if b == st: break
            ring.append(b); cur = b
        m = len(ring)
        out.append([(XS[q[0]], YS[q[1]]) for k, q in enumerate(ring)
                    if not (ring[k - 1][0] == q[0] == ring[(k + 1) % m][0] or ring[k - 1][1] == q[1] == ring[(k + 1) % m][1])])
    return out

RINGS = _trace()


def n(v):
    s = f"{v:.1f}"
    return s[:-2] if s.endswith(".0") else s

def pts(p, close=True):
    return "M" + "L".join(f"{n(x)} {n(y)}" for x, y in p) + ("Z" if close else "")

def smooth(p, close=False):
    """Catmull-Rom through the points, as cubic beziers."""
    p = [tuple(q) for q in p]; m = len(p)
    g = (lambda i: p[i % m]) if close else (lambda i: p[max(0, min(m - 1, i))])
    s = f"M{n(p[0][0])} {n(p[0][1])}"
    for i in range(m if close else m - 1):
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        s += "C" + " ".join(n(v) for v in (b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6,
                                          c[0] - (d[0] - b[0]) / 6, c[1] - (d[1] - b[1]) / 6, c[0], c[1]))
    return s + ("Z" if close else "")

def rings():
    return RINGS

def subdiv(ring, k):
    out = []
    for i, a in enumerate(ring):
        b = ring[(i + 1) % len(ring)]
        out += [(a[0] + (b[0] - a[0]) * j / k, a[1] + (b[1] - a[1]) * j / k) for j in range(k)]
    return out

def mark(f, k=1):
    """Path of the mark, every unit-square point mapped through f(u, v)."""
    return "".join(pts([f(*q) for q in subdiv(r, k)]) for r in rings())

def place(size, cx, cy, rot=0.0, skx=0.0, sy=1.0):
    c, s = math.cos(rot), math.sin(rot)
    def f(u, v):
        x, y = (u - .5) * size, (v - .5) * size * sy
        x += y * skx
        return cx + x * c - y * s, cy + x * s + y * c
    return f

def mix(a, b, t):
    A = [int(a[i:i + 2], 16) for i in (1, 3, 5)]; B = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    t = max(0, min(1, t))
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(A, B))

def fbm1(seed, x, scale, octv=5, gain=.5):
    r = np.random.default_rng(seed); x = np.asarray(x, float); y = np.zeros_like(x); a = 1
    for o in range(octv):
        g = r.uniform(-1, 1, 4096); t = x / scale * 2 ** o + 1000
        i = np.floor(t).astype(int); fr = t - i; fr = fr * fr * (3 - 2 * fr)
        y += a * (g[i % 4096] * (1 - fr) + g[(i + 1) % 4096] * fr); a *= gain
    return y


class Doc:
    def __init__(s, title, desc):
        s.t, s.d, s.defs, s.body, s.k, s.cache = title, desc, [], [], 0, {}
    def id(s):
        s.k += 1; return f"i{s.k}"
    def _def(s, key, make):
        if key not in s.cache:
            i = s.id(); s.defs.append(make(i)); s.cache[key] = f"url(#{i})"
        return s.cache[key]
    @staticmethod
    def _stops(st):
        o = ""
        for q in st:
            o += f'<stop offset="{q[0]:g}" stop-color="{q[1]}"' + (f' stop-opacity="{q[2]:g}"' if len(q) > 2 else "") + "/>"
        return o
    def lin(s, x1, y1, x2, y2, *st):
        a = f'x1="{n(x1)}" y1="{n(y1)}" x2="{n(x2)}" y2="{n(y2)}"'
        return s._def(("l", a, st), lambda i: f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" {a}>{s._stops(st)}</linearGradient>')
    def rad(s, cx, cy, r, *st, fx=None, fy=None, sy=1):
        a = f'cx="{n(cx)}" cy="{n(cy)}" r="{n(r)}"'
        if fx is not None: a += f' fx="{n(fx)}" fy="{n(fy)}"'
        if sy != 1: a += f' gradientTransform="translate(0 {n(cy * (1 - sy))}) scale(1 {sy:g})"'
        return s._def(("r", a, st), lambda i: f'<radialGradient id="{i}" gradientUnits="userSpaceOnUse" {a}>{s._stops(st)}</radialGradient>')
    def box(s, kind, *st, a=""):
        """bounding-box gradient, shareable between many shapes"""
        t = "linearGradient" if kind == "l" else "radialGradient"
        return s._def(("b", kind, a, st), lambda i: f'<{t} id="{i}" {a}>{s._stops(st)}</{t}>')
    def blur(s, sd, sdy=None):
        v = f"{sd:g}" if sdy is None else f"{sd:g} {sdy:g}"
        return s._def(("f", v), lambda i: f'<filter id="{i}" filterUnits="userSpaceOnUse" x="-600" y="-600" width="{W + 1200}" height="{H + 1200}" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="{v}"/></filter>')
    def filt(s, inner):
        return s._def(("F", inner), lambda i: f'<filter id="{i}" filterUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}" color-interpolation-filters="sRGB">{inner}</filter>')
    def clip(s, d, rule="nonzero"):
        return s._def(("c", d), lambda i: f'<clipPath id="{i}"><path clip-rule="{rule}" d="{d}"/></clipPath>')
    def mask(s, inner):
        return s._def(("m", inner), lambda i: f'<mask id="{i}" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}">{inner}</mask>')
    @staticmethod
    def at(kw):
        return "".join(f' {k.strip("_").replace("_", "-")}="{n(v) if isinstance(v, float) and abs(v) > 2 else (f"{v:g}" if isinstance(v, float) else v)}"' for k, v in kw.items())
    def add(s, x): s.body.append(x)
    def p(s, d, fill="none", **kw): s.add(f'<path d="{d}" fill="{fill}"{s.at(kw)}/>')
    def r(s, x, y, w, h, fill, **kw): s.add(f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" fill="{fill}"{s.at(kw)}/>')
    def c(s, x, y, r, fill="none", **kw): s.add(f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" fill="{fill}"{s.at(kw)}/>')
    def e(s, x, y, rx, ry, fill="none", **kw): s.add(f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="{n(rx)}" ry="{n(ry)}" fill="{fill}"{s.at(kw)}/>')
    def g(s, **kw): s.add(f"<g{s.at(kw)}>")
    def end(s): s.add("</g>")
    def bg(s, fill, **kw): s.r(0, 0, W, H, fill, **kw)
    def grain(s, op=.05, freq=.9):
        f = s.filt(f'<feTurbulence type="fractalNoise" baseFrequency="{freq}" numOctaves="2" seed="4"/><feColorMatrix values="0 0 0 0 .5 0 0 0 0 .5 0 0 0 0 .5 1.6 0 0 0 -.5"/>')
        s.add(f'<rect width="{W}" height="{H}" filter="{f}" opacity="{op}" style="mix-blend-mode:overlay"/>')
    def vignette(s, op=.5, col="#000"):
        s.bg(s.rad(W / 2, H / 2, 2300, (.45, col, 0), (1, col, op)))
    def save(s, path):
        o = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
             f"<title>{s.t}</title><desc>{s.d}</desc><defs>{''.join(s.defs)}</defs>" + "\n".join(s.body) + "</svg>")
        open(path, "w").write(o); print(f"{os.path.basename(path)} {len(o) / 1e6:.2f} MB")


class Cam:
    """Pinhole camera over the ground plane: x right, y away, z up."""
    def __init__(s, height, pitch, f, cx=W / 2, cy=H / 2):
        s.h, s.s, s.c, s.f, s.cx, s.cy = height, math.sin(pitch), math.cos(pitch), f, cx, cy
    def __call__(s, x, y, z=0):
        dz = z - s.h
        d = y * s.c - dz * s.s; u = y * s.s + dz * s.c
        return s.cx + s.f * x / d, s.cy - s.f * u / d
    def horizon(s): return s.cy - s.f * s.s / s.c

def walls(cam, size, ox, oy, rot, z):
    """Extruded mark: (side quads far->near with facing light term, top path, footprint fn)."""
    c, s = math.cos(rot), math.sin(rot)
    def g(u, v):
        x, y = (u - .5) * size, (.5 - v) * size
        return ox + x * c - y * s, oy + x * s + y * c
    sides = []
    for r in rings():
        q = [g(*p) for p in subdiv(r, 4)]
        for a, b in zip(q, q[1:] + q[:1]):
            sides.append((a, b))
    out = []
    for a, b in sides:
        nx, ny = b[1] - a[1], a[0] - b[0]; L = math.hypot(nx, ny)
        if L < 1e-9: continue
        nx, ny = nx / L, ny / L
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        # outward normal: test which side is outside the mark
        px, py = mx + nx * size * .004 - ox, my + ny * size * .004 - oy
        u, v = (px * c + py * s) / size + .5, .5 - (-px * s + py * c) / size
        if inside(u, v): nx, ny = -nx, -ny
        if nx * (0 - mx) + ny * (0 - my) <= 0: continue
        out.append((math.hypot(mx, my), [cam(*a, z), cam(*b, z), cam(*b, 0), cam(*a, 0)], (nx, ny), (mx, my)))
    out.sort(key=lambda t: -t[0])
    return out, mark(lambda u, v: cam(*g(u, v), z), 4), g
