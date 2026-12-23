"""The Maze set: twelve dark wallpapers whose subject is the mark itself."""
from lib import *
from scenes_dark import monolit, rounded, fine_grain, hx, tohex
import scenes_set as S, scenes_new as N
from scenes_new import noise2

def shapes(f, r):
    """the mark as [[outer, hole, ...], [solid], ...] for relief()"""
    R = [rounded([f(*q) for q in g], r) for g in rings()]; big = max(R, key=lambda q: abs(S.area(q))); s = S.area(big) > 0
    return [[big] + [q for q in R if (S.area(q) > 0) != s]] + [[q] for q in R if (S.area(q) > 0) == s and q is not big]
def mpath(f, r=8): return "".join(pts(rounded([f(*q) for q in g], r)) for g in rings())

# ---- reliefs the user picked, now with the whole mark at their heart
def m_monolit():
    d = monolit(); tail = d.body[-2:]; del d.body[-2:]                         # keep vignette + grain on top
    k = S.Look(2350, 650, "#1d2a44", ("#2b3447", "#10141d"), ("#5f86d6", "#eef3ff"), fall=1500); S.relief(d, k, shapes(place(560, 1500, 1330, math.radians(-24)), 7), h=.30, lift=.9, gain=1.5, step=20, width=3, glow=.6)
    d.body += tail; d.t = "Maze Monolit"; return d
def m_halka():
    def core(d, k, cx, cy):
        q = [(cx + 345 * math.cos(t * math.pi / 48), cy + 345 * math.sin(t * math.pi / 48)) for t in range(96)]; S.relief(d, k, [[q]], h=.7, lift=.6, gain=1.5)
        d.c(cx, cy, 700, d.rad(cx, cy, 700, (0, "#ff9a5c", .16), (1, "#ff9a5c", 0))); k2 = S.Look(cx - 700, cy - 900, "#33201a", ("#c98560", "#6b3a26"), ("#ffb48a", "#fff3ea"), fall=1900); S.relief(d, k2, shapes(place(400, cx, cy), 5), h=.22, gain=1.3, step=16, width=3, glow=.6)
    return S.halka(core)
def m_kivrim():
    def core(d, k, cs):
        x, y = min(cs, key=lambda c: math.dist(c, (2700, 700))); d.c(x, y, 620, d.rad(x, y, 620, (0, "#6f80ff", .30), (1, "#6f80ff", 0)))
        k2 = S.Look(x - 600, y - 700, "#171c3d", ("#a9b4ff", "#4653b8"), ("#a9b4ff", "#ffffff"), fall=1700); S.relief(d, k2, shapes(place(250, x, y), 4), h=.18, gain=1.2, step=12, width=2.6, glow=.5)
    return S.kivrim(core)

# ---- pixel family
def bayer(h, w):
    b = np.array([[0]])
    for _ in range(3): b = np.block([[4 * b, 4 * b + 2], [4 * b + 3, 4 * b + 1]])
    return (np.tile(b, (h // 8 + 1, w // 8 + 1))[:h, :w] + .5) / 64
def grid_(C): return np.meshgrid(np.arange(W // C) * C + C / 2, np.arange(H // C) * C + C / 2)
def cells(d, on, C, c):
    s = ""
    for j, row in enumerate(on):
        e = np.flatnonzero(np.diff(np.concatenate([[0], row.astype(int), [0]])))
        for a, z in zip(e[::2], e[1::2]): s += f"M{a * C} {j * C}h{(z - a) * C}v{C}h{(a - z) * C}z"
    d.p(s, c, shape_rendering="crispEdges")
def inside_mark(u, v):
    m = np.zeros(u.shape, bool)
    for x, y, w, h in RECTS: m |= (u >= x) & (u <= x + w) & (v >= y) & (v <= y + h)
    return m
def ink(d, v, C, dark, light):
    T = bayer(*v.shape); cells(d, v > T * .62, C, dark); cells(d, (v - .30) * 1.5 > T, C, light)

def p_gezegen():
    d = Doc("Maze Piksel Gezegen", "Yüzeyine labirent kazınmış piksel gezegen"); d.bg("#0a0908"); C = 12; X, Y = grid_(C); cx, cy, R = 2420, 1130, 860
    dx, dy = (X - cx) / R, (Y - cy) / R; q = dx * dx + dy * dy; z = np.sqrt(np.clip(1 - q, 0, 1)); L = np.array([-.42, -.42, .80]); L /= np.linalg.norm(L); lam = np.clip(dx * L[0] + dy * L[1] + z * L[2], 0, 1)
    a = -.22; ex, ey = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a); lon = np.arctan2(ex, z) + .10; lat = np.arcsin(np.clip(ey, -1, 1)) + .04; u, v_ = lon / 1.62 + .5, lat / 1.62 + .5
    m = inside_mark(u, v_) & (q < 1); near = (np.abs(u - .5) < .56) & (np.abs(v_ - .5) < .56); tex = .5 + .5 * np.sin(ey * 26 + 2 * noise2(4, X, Y * 2.6, 900, 3))
    v = np.where(q < 1, np.where(m, .24, .05) + lam ** 1.2 * np.where(m, .86, np.where(near, .16, .22 + .22 * tex)), .05 * np.exp(-(np.sqrt(q) - 1) * 8))
    rx, ry = dx * math.cos(.30) + dy * math.sin(.30), -dx * math.sin(.30) + dy * math.cos(.30); rr = np.hypot(rx, ry / .16); ring = ((rr > 1.36) & (rr < 1.60)) | ((rr > 1.66) & (rr < 1.92)); front = (q > 1) & ((ry > 0) | (q > 1))
    v = np.where(ring & front, (.28 + .30 * np.sin(rr * 60) ** 2) * np.clip(1.0 - .30 * (rx + 1), .25, 1), v); ink(d, v, C, "#7a3820", "#dc9156")
    cells(d, (np.random.default_rng(3).random(v.shape) > .9985) & (v < .02), C, "#7a6a5a"); return d

def p_labirent():
    d = Doc("Maze Piksel Labirent", "Piksellere çözülen işaret, fosfor yeşili"); d.bg("#050807"); C = 15; X, Y = grid_(C); sz = 1590; cx, cy = 1710, 1080; r = np.random.default_rng(12)
    U = lambda X, Y: ((X - cx) / sz + .5, (Y - cy) / sz + .5); t = np.clip((X - 1500) / 1500, 0, 1.4); jump = r.random(X.shape) ** 3 * t ** 1.6 * 1250; up = r.normal(0, 1, X.shape) * t ** 1.5 * 60
    sx = (np.round((X - jump) / C - .5) + .5) * C; sy = (np.round((Y + up) / C - .5) + .5) * C; m = inside_mark(*U(sx, sy)) & (r.random(X.shape) > np.clip(t - .25, 0, .82))
    lit = np.clip(1.02 - np.hypot((X - 1130) / 1500, (Y - 520) / 1250) ** 1.3 * .62, .20, 1); bg = .10 * np.exp(-(np.hypot(X - cx, Y - cy) / 1000) ** 2); h = inside_mark(*U(X - 45, Y + 45)) & ~m & (t < .35)
    ink(d, np.where(m, lit, np.where(h, 0, bg)), C, "#1f5a43", "#8fdcb0"); return d

def p_gece():
    d = Doc("Maze Piksel Gece", "Piksel dağların üstünde Maze ayı ve göldeki yansıması"); d.bg("#07070f"); C = 12; X, Y = grid_(C); x = X[0]; hz = 1500; mx, my, R = 2420, 690, 470
    def sky(X, Y):
        q = np.hypot(X - mx, Y - my); v = .03 + .20 * np.clip(Y / hz, 0, 1) ** 2.2 + .34 * np.exp(-np.clip(q - R, 0, None) / 260); m = inside_mark((X - mx) / 560 + .5, (Y - my) / 560 + .5)
        v = np.where(q < R, np.where(m, .03, .98 - .28 * np.clip(((X - mx) + (Y - my)) / R / 1.4, 0, 1)), v)
        for i, (b, a, s, k) in enumerate(((1270, 330, 900, .30), (1390, 250, 620, .16), (1475, 130, 420, .04))):
            r = b - a * (1 - np.abs(noise2(50 + i, X[:1], 3., s, 6, .5)) ** .8 * 1.9) * .9; r = np.minimum(r, hz - 10); rim = np.clip(1 - np.abs(Y - r) / 30, 0, 1); v = np.where(Y > r, k * (1 - .5 * (Y - r) / 500) + rim * .22 * np.exp(-((X - mx) / 1200) ** 2) * (i < 2), v)
        return v
    v = sky(X, Y); dep = np.clip((Y - hz) / (H - hz), 0, 1); rf = sky(X + np.round(np.sin(Y / 17 + 3 * noise2(5, X * .3, Y * 3, 260, 2)) * (8 + 60 * dep) / C) * C, 2 * hz - Y * 1.0 - (Y - hz) * .55)
    v = np.where(Y > hz, rf * (.80 - .42 * dep) * (.72 + .28 * np.sign(np.sin(Y / 11))), v); v = np.where(np.abs(Y - hz) < 7, .02, v); ink(d, v, C, "#3a3a78", "#c3bdf0")
    cells(d, (np.random.default_rng(5).random(v.shape) > .9975) & (Y < 1000) & (v < .13) & (np.hypot(X - mx, Y - my) > R + 60), C, "#a9a6d8"); return d

# ---- one mark, six other worlds
def w_sis():
    def core(d):
        x, y, s = 2380, 700, 900; f = place(s, x, y); d.c(x, y, 1500, d.rad(x, y, 1500, (0, "#d5e6ee", .52), (.28, "#9db7c4", .30), (.6, "#6f8896", .09), (1, "#6f8896", 0))); m = mpath(f, 6)
        for i in range(16, 0, -2): d.p(m, "#0a1015", transform=f"translate({i * 1.7:.1f} {-i * .5:.1f})")
        d.p(m, d.lin(0, y - s / 2, 0, y + s / 2, (0, "#0d141a"), (.6, "#1a262e"), (1, "#3b4c56"))); d.p(m, stroke=d.lin(0, y - s / 2, 0, y + s / 2, (0, "#a9c4d1", .55), (1, "#a9c4d1", .05)), stroke_width=2.5)
        for X, Y, a, b, o in ((2100, 1090, 1300, 95, .42), (2900, 960, 800, 60, .26), (1800, 800, 700, 38, .14)): d.e(X, Y, a, b, "#9db4c0", opacity=o, filter=d.blur(70, 34))
    d = N.sis(core); d.body = [b for b in d.body if 'cx="1180"' not in b]; return d
def w_yaprak():
    def core(d):
        f = place(760, 1960, 1050); m = mpath(f, 9); d.p(m, "#e8c987", opacity=.26, filter=d.blur(120)); d.p(m, "#f3d79a", opacity=.16, filter=d.blur(30)); d.p(m, "#000", opacity=.8, transform="translate(14 26)", filter=d.blur(14))
        d.p(m, "#4a3a1c", transform="translate(4 7)"); d.p(m, d.lin(1580, 670, 2340, 1430, (0, "#dcc592"), (.4, "#a98a50"), (.7, "#6b5229"), (1, "#957743"))); d.p(m, stroke="#fff6dc", stroke_width=2, stroke_opacity=.5)
    return N.yaprak(core)
def w_tekillik():
    def core(d, cx, cy, R):
        f = place(R * .98, cx, cy - R * .34); m = mpath(f, 5); g = d.lin(0, cy - R, 0, cy + R * .2, (0, "#ffe6c2"), (1, "#e07a30")); d.p(m, "#ff8a3a", opacity=.55, filter=d.blur(34)); d.p(m, g)
    return N.tekillik(460, core)
def w_murekkep():
    d = Doc("Maze Mürekkep", "Suda çözülen Maze işareti, binlerce akış çizgisi"); d.bg(d.rad(1700, 1100, 2500, (0, "#100b12"), (1, "#050406"))); r = np.random.default_rng(5); n_ = 7000; sz, cx, cy = 1350, 1500, 1080; f = place(sz, cx, cy)
    A = np.array([w * h for _, _, w, h in RECTS]); k = r.choice(len(RECTS), n_, p=A / A.sum()); Q = np.array(RECTS)[k]; u, v = Q[:, 0] + r.random(n_) * Q[:, 2], Q[:, 1] + r.random(n_) * Q[:, 3]; x, y = f(u, v); X, Y = [x], [y]; e = 6.
    psi = lambda x, y: noise2(14, x, y, 900, 3, .42) * 900
    for _ in range(80):
        a = (psi(x, y + e) - psi(x, y - e)) / (2 * e) + .62; b = -(psi(x + e, y) - psi(x - e, y)) / (2 * e) - .10; l = np.hypot(a, b) + .3; x, y = x + a / l * 15, y + b / l * 15; X.append(x); Y.append(y)
    X, Y = np.array(X), np.array(Y); Ls = (3 + 76 * r.random(n_) ** 1.5 * np.clip((u - .30) / .70, 0, 1) ** 1.5).astype(int); G = {}; pal = [hx(q) for q in ("#5a2a86", "#a32a5c", "#d6453f", "#ee8a47", "#f6cf8c")]
    for i in range(n_):
        t = np.clip(.10 + .85 * u[i] + r.normal(0, .07), 0, 1); G.setdefault((min(9, int(t * 10)), int(r.integers(0, 3))), []).append(pts(list(zip(X[:Ls[i] + 1:2, i], Y[:Ls[i] + 1:2, i])), False))
    m = mpath(f, 6); col = lambda t: tohex(np.array([np.interp(t, np.linspace(0, 1, 5), c) for c in zip(*pal)])); L_ = cx - sz / 2
    d.p(m, d.lin(L_, 0, L_ + sz, 0, (0, col(.1), .95), (.35, col(.4), .85), (.7, col(.7), .35), (1, col(.95), .10))); d.p(m, d.lin(L_, 0, L_ + sz, 0, (0, col(.1), .5), (1, col(.9), .3)), filter=d.blur(60))
    for (q, o), s in G.items(): d.p("".join(s), stroke=col(q / 9), stroke_width=(1.4, 2.2, 3.2)[o], stroke_opacity=(.6, .42, .28)[o], stroke_linecap="round", stroke_linejoin="round")
    d.vignette(.35); fine_grain(d, .04); return d
def w_cam():
    d = Doc("Maze Cam", "Camdan kesilmiş Maze işareti, arkasında süzülen ışık"); d.bg("#07070c"); f = place(1360, 2300, 1080, math.radians(-10)); m = mpath(f, 26)
    def blobs(dx, dy, k, op, b):
        d.g(filter=d.blur(b), opacity=op)
        for x, y, rx, ry, c in ((2750, 640, 640, 430, "#3f3ac8"), (2000, 1560, 620, 380, "#c8483f"), (3050, 1500, 460, 420, "#1b6a86"), (1650, 640, 460, 300, "#5a2a80")): d.e(2300 + (x - 2300) * k + dx, 1080 + (y - 1080) * k + dy, rx * k, ry * k, c)
        d.end()
    blobs(0, 0, 1, .40, 160); d.p(m, "#000", opacity=.65, transform="translate(34 70)", filter=d.blur(48)); d.g(clip_path=d.clip(m)); d.bg("#12121c"); blobs(-120, 160, .92, 1, 80)
    d.p(m, stroke="#fff", stroke_width=26, stroke_opacity=.30, filter=d.blur(11)); d.p(m, stroke="#000", stroke_width=30, stroke_opacity=.45, transform="translate(-10 -14)", filter=d.blur(12)); d.end()
    d.p(m, stroke=d.lin(1700, 400, 2900, 1760, (0, "#fff", .95), (.3, "#d6d8ff", .35), (.6, "#fff", .15), (1, "#ffd0c2", .85)), stroke_width=3.6); d.vignette(.4); fine_grain(d, .05); return d
def w_harita():
    cx, cy, sz, a = 2250, 1060, 1420, -.32; f = place(sz, cx, cy, a); ca, sa = math.cos(a), math.sin(a)
    def zone(x, y, v):
        X, Y = x - cx, y - cy; u, w = (X * ca + Y * sa) / sz + .5, (-X * sa + Y * ca) / sz + .5; ins = (np.abs(u - .5) < .53) & (np.abs(w - .5) < .53); return np.where(ins, -9, v * .72)
    def core(d):
        m = mpath(f, 10); rng = random.Random(4); d.p(m, "#e07a2a", opacity=.45, filter=d.blur(60)); d.p(m, "#ff9d45", opacity=.30, filter=d.blur(14)); d.p(m, "#1c0f07"); s = t = dots = ""
        for x, y, w, h in RECTS:                                 # streets inside the walls
            L, T = max(w, h), min(w, h); k = max(2, round(L / .021)); g = (lambda p, q: f(x + p * w, y + q * h)) if w > h else (lambda p, q: f(x + q * w, y + p * h))
            for i in range(1, k): s += pts([g(i / k, .12), g(i / k, .88)], False)
            t += pts([g(.01, .5), g(.99, .5)], False)
            for i in range(k):
                for q in (.28, .72):
                    if rng.random() < .8: p = g((i + rng.uniform(.25, .75)) / k, q); dots += f"M{n(p[0])} {n(p[1])}h.1"
        d.p(s, stroke="#b86a30", stroke_width=2.4, stroke_opacity=.8); d.p(t, stroke="#ffcf8f", stroke_width=5); d.p(dots, stroke="#fff0cf", stroke_width=7, stroke_linecap="round"); d.p(m, stroke="#ffb765", stroke_width=5, stroke_linejoin="round")
        c = ""                                                   # dim side streets in the corridors
        for i in range(1, 34):
            for j in range(1, 34):
                u, v = i / 34, j / 34
                for p, q in ((1 / 34, 0), (0, 1 / 34)):
                    if rng.random() < .55 and not any(inside(u + p * e, v + q * e) for e in (0, .25, .5, .75, 1)) and u + p < 1 and v + q < 1: c += pts([f(u, v), f(u + p, v + q)], False)
        d.p(c, stroke="#7a4522", stroke_width=1.8, stroke_opacity=.45)
    return N.harita(core, zone)

MAZE = {"01-monolit": m_monolit, "02-halka": m_halka, "03-kivrim": m_kivrim, "04-piksel-gezegen": p_gezegen, "05-piksel-labirent": p_labirent, "06-piksel-gece": p_gece,
        "07-sis": w_sis, "08-yaprak": w_yaprak, "09-tekillik": w_tekillik, "10-murekkep": w_murekkep, "11-cam": w_cam, "12-harita": w_harita}
