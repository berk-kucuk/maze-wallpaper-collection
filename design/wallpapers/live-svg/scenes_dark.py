"""Dark, quiet directions: near-black, one light, material and depth."""
from lib import *

def hx(c): return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float) / 255
def tohex(a): return "#" + "".join(f"{int(round(max(0, min(1, v)) * 255)):02x}" for v in a)

def rounded(ring, r, k=8):
    """Ring with circular-ish corners, sampled densely."""
    out = []; m = len(ring)
    for i in range(m):
        a, b, c = map(np.array, (ring[i - 1], ring[i], ring[(i + 1) % m]))
        la, lc = np.linalg.norm(a - b), np.linalg.norm(c - b); q = min(r, la * .48, lc * .48)
        p0, p1 = b + (a - b) / la * q, b + (c - b) / lc * q
        for j in range(k + 1):
            t = j / k; out.append(tuple((1 - t) ** 2 * p0 + 2 * t * (1 - t) * b + t * t * p1))
    return out

def dense(ring, step):
    out = []
    for a, b in zip(ring, ring[1:] + ring[:1]):
        L = math.dist(a, b); k = max(1, int(L / step))
        out += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(k)]
    return out

def fine_grain(d, op=.05):
    f = d.filt('<feTurbulence type="fractalNoise" baseFrequency=".8" numOctaves="2" seed="7"/><feColorMatrix values="0 0 0 0 1 0 0 0 0 1 0 0 0 0 1 0 1.4 0 0 -.55"/>')
    d.add(f'<rect width="{W}" height="{H}" filter="{f}" opacity="{op}"/>')

# A ---------------------------------------------------------------- Monolit
def monolit():
    d = Doc("Maze Monolit", "İşaretin duvarlarına çok yakından bakış; tek ışık kenarları yalıyor")
    d.bg("#050608")
    lx, ly = 2950, 420
    d.bg(d.rad(lx, ly, 2700, (0, "#1d2a44"), (.35, "#0e1422"), (1, "#040507")))
    f = place(5000, 1500, 1330, math.radians(-24))
    R = [rounded([f(*q) for q in r], 62) for r in rings()]
    m = "".join(pts(r) for r in R)
    for dx, dy, b, o in ((-150, 210, 90, .75), (-60, 84, 34, .8), (-18, 26, 9, .8)):
        d.p(m, "#000", opacity=o, transform=f"translate({dx} {dy})", filter=d.blur(b))
    for i in range(14, 0, -1): d.p(m, mix("#07080b", "#030304", i / 14), transform=f"translate({n(-i * 1.6)} {n(i * 2.3)})")
    d.p(m, d.rad(lx, ly, 3000, (0, "#2b3447"), (.22, "#1a202d"), (.55, "#0e1118"), (1, "#08090c")))
    Lv = np.array([.62, -.78]); B = {}
    for r in R:
        q = dense(r, 46); k = len(q)
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1])); s = 1 if area > 0 else -1
        for a, b in zip(q, q[1:] + q[:1]):
            t = np.array([b[0] - a[0], b[1] - a[1]]); L = np.hypot(*t)
            if L < 1e-6: continue
            nn = np.array([t[1], -t[0]]) / L * s
            fall = math.exp(-(math.dist(a, (lx, ly)) / 1500) ** 1.5)
            v = max(0, float(nn @ Lv)) ** 1.4 * (.05 + .95 * fall)
            if v < .02: continue
            B.setdefault(round(v * 24), []).append(f"M{n(a[0])} {n(a[1])}L{n(b[0])} {n(b[1])}")
    wide = d.blur(16)
    d.g(clip_path=d.clip(m)); d.g(filter=wide)
    for v, s in B.items(): d.p("".join(s), stroke="#5f86d6", stroke_width=46, stroke_opacity=min(.55, v / 24 * .6))
    d.end(); d.end()
    for v, s in B.items(): d.p("".join(s), stroke=mix("#3f5f9f", "#eef3ff", v / 24), stroke_width=4.5, stroke_linecap="round", stroke_opacity=min(1, v / 24 * 1.3))
    d.vignette(.55); fine_grain(d); return d

# B ----------------------------------------------------------------- Tül
def tul():
    d = Doc("Maze Tül", "Karanlıkta kıvrılan ince ışık perdesi, yüzlerce ipliğin geçişi")
    d.bg("#040509"); d.bg(d.rad(2500, 1150, 2100, (0, "#0c1a2c"), (.5, "#070c17"), (1, "#040509")))
    x = np.linspace(-120, W + 120, 70); u = x / W
    stops = [hx("#1b3f8f"), hx("#2f7fb8"), hx("#59c2c0"), hx("#6a6fd0"), hx("#5a3a94")]
    def veil(N, base, amp, ph, op, flip):
        for i in range(N):
            t = i / (N - 1)
            y = base + amp * np.sin(u * 3.5 + ph + t * 1.25) * (1 - .45 * t) + 300 * np.sin(u * 6.1 + ph * 1.7 - t * 2.1) * t + (t - .5) * 520 * np.sin(u * 2.5 + ph * .6 + 1.1)
            c = t * (len(stops) - 1); j = min(len(stops) - 2, int(c)); a, b = (tohex(stops[j] + (stops[j + 1] - stops[j]) * q) for q in (c - j, min(1, c - j + .35)))
            o = op * (.25 + .75 * math.sin(math.pi * t) ** 1.2) * (2.6 if i in (0, N - 1) else 1)
            g = d.lin(0, 0, W, 0, (0, a, 0), (.22, a, o * .35), (.58, b, o), (.8, b, o * .75), (1, a, .04))
            d.p(smooth(list(zip(x, y))), stroke=g, stroke_width=2.2)
    veil(150, 1230, 330, .5, .52, 0); veil(110, 1090, 260, 2.5, .3, 1)
    d.vignette(.5); fine_grain(d, .035); return d

# C -------------------------------------------------------------- Koridor
def koridor():
    d = Doc("Maze Koridor", "Karanlık bir labirent koridoru; ışık yan geçitlerden sızıyor")
    d.bg("#040405"); vx, vy, f = 2420, 1000, 1500
    P = lambda x, y, z: (vx + f * x / z, vy - f * y / z)
    X, T, B = 2.3, 1.75, -1.25; zs = [1.0] + [2.2 + 1.55 * i for i in range(15)]
    op = {(2, -1): 1.0, (4, 1): .8, (7, -1): .6, (10, 1): .5}         # (segment, side): light strength
    warm = lambda t: tohex(hx("#060607") * (1 - min(1, t)) + (hx("#7d4526") if t < .5 else hx("#7d4526") + (hx("#ffd2a0") - hx("#7d4526")) * min(1, (t - .5) * 2)) * min(1, t * 1.15))
    def lit(z, side):
        """light reaching depth z on a surface facing `side` (0 floor, 2 ceiling, -1/1 walls)"""
        v = .012 + .10 * math.exp(-((z - 24) / 9) ** 2)
        for (k, sd), p in op.items():
            zc = (zs[k] + zs[k + 1]) / 2; g = math.exp(-((z - zc) / (1.25 if side in (0, 2) else 1.5)) ** 2)
            v += p * g * {0: .34, 2: .13}.get(side, .46 if side == -sd else .03)
        return v
    def strip(q0, q1, side, z0, z1, n_=10):
        for i in range(n_):                                # constant-depth slices keep perspective shading exact
            a, b = 1 / (1 / z0 + (1 / z1 - 1 / z0) * i / n_), 1 / (1 / z0 + (1 / z1 - 1 / z0) * (i + 1) / n_)
            c = warm(lit((a + b) / 2, side))
            d.p(pts([P(*q0, a), P(*q1, a), P(*q1, b), P(*q0, b)]), c, stroke=c, stroke_width=1.2)
    e = P(-X, T, zs[-1]); g = P(X, B, zs[-1]); d.r(e[0], e[1], g[0] - e[0], g[1] - e[1], "#4a2a1a")
    for k in range(len(zs) - 2, -1, -1):
        z0, z1 = zs[k], zs[k + 1]; m = 26 if k < 5 else 10
        strip((-X, B), (X, B), 0, z0, z1, m); strip((-X, T), (X, T), 2, z0, z1, m)
        for sd in (-1, 1):
            if (k, sd) not in op: strip((sd * X, B), (sd * X, T), sd, z0, z1, m); continue
            p = op[k, sd]; Q = [P(sd * X, B, z0), P(sd * X, T, z0), P(sd * X, T, z1), P(sd * X, B, z1)]
            # side passage: its far wall catches the light directly
            x0, x1 = Q[0][0], Q[2][0]
            d.p(pts(Q), d.lin(x0, 0, x1, 0, (0, warm(.30 * p)), (.55, warm(.72 * p)), (1, warm(.98 * p))))
            fl = [P(sd * X, B, z0), P(sd * X, B, z1), P(sd * X * 1.6, B, z1)]
            d.p(pts([P(sd * X, B, z0), P(sd * X, B, z1), (P(sd * X, B, z0)[0], P(sd * X, B, z1)[1])]), warm(.42 * p))
            d.p(pts([P(sd * X, T, z0), P(sd * X, T, z1), (P(sd * X, T, z0)[0], P(sd * X, T, z1)[1])]), warm(.24 * p))
            for z in (z0, z1): d.p(pts([P(sd * X, B, z), P(sd * X, T, z)], False), stroke=warm(.9 * p), stroke_width=max(1, 7 / z), stroke_opacity=.55)
    for (k, sd), p in op.items():                          # air glow, stretched reflection on the polished floor
        z = (zs[k] + zs[k + 1]) / 2; c = P(sd * X, .2, z); r = f * 2.3 / z
        d.c(c[0], c[1], r, d.rad(c[0], c[1], r, (0, "#ff9a55", .20 * p), (.4, "#ff8540", .07 * p), (1, "#ff8540", 0)))
        A = [P(sd * X, B, zs[k]), P(sd * X, B, zs[k + 1])]; h = f * 2.0 / z
        d.p(pts([A[0], A[1], (A[1][0], A[1][1] + h), (A[0][0], A[0][1] + h)]), d.lin(0, A[1][1], 0, A[1][1] + h, (0, "#ffb070", .22 * p), (1, "#ff9a55", 0)), filter=d.blur(14))
    d.vignette(.5); fine_grain(d); return d

# D --------------------------------------------------------------- Buzlu cam
def nervur():
    d = Doc("Maze Nervür", "Nervürlü koyu camın arkasında süzülen ışık ve işaretin silüeti")
    N, sub, rows = 40, 12, 46; sw = W / N
    gx, gy = np.meshgrid(np.linspace(-.3, 1.3, 640), np.linspace(0, 1, 270))
    X, Y = gx * 16 / 9, gy
    def blob(cx, cy, r, c, p=2.0): return np.exp(-(np.hypot(X - cx, Y - cy) / r) ** p)[..., None] * hx(c)
    F = np.zeros((*X.shape, 3)) + hx("#050609")
    F += blob(1.22, .62, .40, "#7a2c4e") * .62 + blob(1.02, .34, .30, "#33307e") * .75 + blob(1.47, .80, .20, "#d9764a") * .55 + blob(.45, 1.05, .45, "#101f45") * .7
    # mark: a soft dark silhouette in front of the light
    ms = .74; M = np.zeros(X.shape); U, V = (X - 1.2) / ms + .5, (Y - .5) / ms + .5
    for x, y, w, h in RECTS: M = np.maximum(M, ((U >= x) & (U <= x + w) & (V >= y) & (V <= y + h)).astype(float))
    k = np.exp(-np.linspace(-2, 2, 7) ** 2); k /= k.sum()
    M = np.apply_along_axis(lambda a: np.convolve(a, k, "same"), 0, M); M = np.apply_along_axis(lambda a: np.convolve(a, k, "same"), 1, M)
    F *= (1 - .72 * M)[..., None]
    def samp(u, v):
        i = int(np.clip((u + .3) / 1.6 * 639, 0, 639)); j = int(np.clip(v * 269, 0, 269)); return F[j, i]
    for a in range(N):
        for b in range(sub):
            t = (b + .5) / sub * 2 - 1                       # -1..1 across one rib
            u = (a + .5 + t * .5 - 1.5 * math.sin(t * 1.35)) / N  # cylindrical lens flips the image
            sh = .62 + .38 * math.cos(t * 1.45)
            st = tuple((round(r / rows, 4), tohex(samp(u, r / rows) * sh)) for r in range(rows + 1))
            d.r(a * sw + b * sw / sub, 0, sw / sub + .7, H, d.lin(0, 0, 0, H, *st))
        g = samp((a + .5) / N, .5).mean()
        d.r(a * sw + sw * .1, 0, 2.5, H, d.lin(0, 0, 0, H, (0, "#fff", 0), (.5, "#ffd9cf", round(float(min(.3, .03 + g * .9)), 3)), (1, "#fff", 0)))
        d.r(a * sw - 2, 0, 5, H, "#000", opacity=.5)
    d.vignette(.45); fine_grain(d, .045); return d

DARK = {"A-monolit": monolit, "B-tul": tul, "C-koridor": koridor, "D-nervur": nervur}
