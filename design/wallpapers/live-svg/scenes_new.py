"""Nine dark wallpapers, each in its own visual language (no relief, no shared recipe)."""
from lib import *
from scenes_dark import fine_grain, hx, tohex, rounded

EXPORT = {}                                          # street network of the last harita(), for the live version

def noise2(seed, x, y, scale, octv=5, gain=.5):
    r = np.random.default_rng(seed); x, y = np.asarray(x, float), np.asarray(y, float); o = np.zeros(np.broadcast(x, y).shape); a = 1; tot = 0
    for k in range(octv):
        g = r.uniform(-1, 1, (256, 256)); u, v = x / scale * 2 ** k + 77, y / scale * 2 ** k + 77
        i, j = np.floor(u).astype(int), np.floor(v).astype(int); fu, fv = u - i, v - j; fu, fv = fu * fu * (3 - 2 * fu), fv * fv * (3 - 2 * fv)
        G = lambda p, q: g[(i + p) % 256, (j + q) % 256]
        o = o + a * ((G(0, 0) * (1 - fu) + G(1, 0) * fu) * (1 - fv) + (G(0, 1) * (1 - fu) + G(1, 1) * fu) * fv); tot += a; a *= gain
    return o / tot

# 13 one-bit ordered dither: a planet in two inks
def piksel():
    d = Doc("Maze Piksel", "İki mürekkeple, sıralı titreşimle (dither) basılmış gezegen"); d.bg("#0a0908"); C = 12
    X, Y = np.meshgrid(np.arange(W // C) * C + C / 2, np.arange(H // C) * C + C / 2); cx, cy, R = 2560, 1290, 930
    dx, dy = (X - cx) / R, (Y - cy) / R; q = dx * dx + dy * dy; z = np.sqrt(np.clip(1 - q, 0, 1)); L = np.array([-.62, -.60, .50]); L /= np.linalg.norm(L)
    band = dy * .94 + dx * .34; tex = .5 + .5 * np.sin(band * 15 + 2.2 * noise2(4, X, Y * 2.6, 900, 4)); lam = np.clip(dx * L[0] + dy * L[1] + z * L[2], 0, 1)
    v = np.where(q < 1, .05 + .80 * lam ** 1.25 * (.45 + .55 * tex), 0); halo = np.where(q >= 1, .07 * np.exp(-(np.sqrt(q) - 1) * 7) * np.clip(-(dx * .7 + dy * .7) + .25, 0, 1), 0)
    rx, ry = dx * math.cos(.34) + dy * math.sin(.34), -dx * math.sin(.34) + dy * math.cos(.34); rr = np.hypot(rx, ry / .21)          # rings
    ring = ((rr > 1.32) & (rr < 1.62)) | ((rr > 1.69) & (rr < 2.02)); front = (ry > 0) | (q > 1); sh = np.clip(1.05 - .33 * (rx + 1), .22, 1)
    v = np.where(ring & front, (.30 + .34 * np.sin(rr * 58) ** 2) * sh, np.maximum(v, halo))
    b = np.array([[0]])
    for _ in range(3): b = np.block([[4 * b, 4 * b + 2], [4 * b + 3, 4 * b + 1]])
    T = (np.tile(b, (H // C // 8 + 1, W // C // 8 + 1))[:H // C, :W // C] + .5) / 64
    st = np.random.default_rng(3).random(v.shape) > .9985
    for on, c in ((v > T * .62, "#7a3820"), ((v - .30) * 1.5 > T, "#d58a50"), (st & (v < .02), "#7a6a5a")):
        s = ""
        for j, row in enumerate(on):
            e = np.flatnonzero(np.diff(np.concatenate([[0], row.astype(int), [0]])))
            for a, z_ in zip(e[::2], e[1::2]): s += f"M{a * C} {j * C}h{(z_ - a) * C}v{C}h{(a - z_) * C}z"
        d.p(s, c, shape_rendering="crispEdges")
    return d

# 14 atmospheric landscape
def sis(core=None):
    d = Doc("Maze Sis", "Gece sisinin içinde kat kat dağlar"); rng = random.Random(2)
    d.bg(d.lin(0, 0, 0, 1500, (0, "#070b10"), (.5, "#111a22"), (1, "#33434d"))); d.c(1180, 520, 900, d.rad(1180, 520, 900, (0, "#c9dbe2", .30), (.12, "#9fb6c2", .16), (.45, "#6f8896", .05), (1, "#6f8896", 0))); d.c(1180, 520, 62, "#d5e1e4", opacity=.9, filter=d.blur(3))
    x = np.linspace(-40, W + 40, 900)
    for i in range(8):
        if core and i == 3: core(d)
        t = i / 7; base = 930 + 1080 * t ** 1.25; amp = 400 - 250 * t; r = 1 - np.abs(noise2(20 + i, x, i * 991., 820 - 200 * t, 7, .5)) ** .8 * 1.9; y = base - amp * r + 60
        if i == 2: y -= 300 * np.exp(-((x - 2650) / 520) ** 2)
        col, low = mix("#2d3c46", "#040608", t ** .75), mix("#40525d", "#070b0e", t ** .9); P = list(zip(x, y))
        if i >= 5:                                  # conifers along the crest
            s = ""; k = {5: 210, 6: 130, 7: 62}[i]; hh = {5: 62, 6: 125, 7: 300}[i]
            for _ in range(k):
                X = rng.uniform(-40, W + 40)
                if i == 7 and 900 < X < 2900: continue
                h = hh * rng.uniform(.5, 1.15); Y = float(np.interp(X, x, y)) + h * .06; m = 9 if i < 7 else 17; Lf, Rt = [], []
                for a in range(1, m + 1):
                    u = a / m; w = h * .20 * u ** .85
                    for S_, sg in ((Lf, -1), (Rt, 1)): S_ += [(X + sg * w * rng.uniform(.7, 1.15), Y - h + h * u * .97), (X + sg * w * .38, Y - h + h * u * .97 - h * .012)]
                s += pts([(X, Y - h)] + Rt + Lf[::-1])
            d.p(s, col)
        d.p(pts(P + [(W + 40, H + 50), (-40, H + 50)]), d.lin(0, base - amp, 0, base + 330, (0, col), (1, low)))
        if i < 7:
            for _ in range(3): d.e(rng.uniform(0, W), base + rng.uniform(120, 230), rng.uniform(900, 1700), rng.uniform(50, 120), "#7d95a1", opacity=.20 * (1 - t) + .035, filter=d.blur(70, 34))
    d.vignette(.5); fine_grain(d, .06); return d

# 15 botanical, depth of field
def yaprak(core=None):
    d = Doc("Maze Yaprak", "Gece ışığında koyu tropik yapraklar"); rng = random.Random(17); d.bg(d.rad(2100, 900, 2300, (0, "#0b1a17"), (1, "#020505")))
    def one(x, y, a, L, w, bend, lum, hue):
        k = 30; M = []; th = a
        for i in range(k + 1): M.append((x, y, th)); x += math.cos(th) * L / k; y += math.sin(th) * L / k; th += bend / k
        wd = lambda t: w * math.sin(math.pi * t ** .72) ** .85 * (1 - .25 * t)
        side = lambda s, f=1: [(M[i][0] - math.sin(M[i][2]) * wd(i / k) * s * f, M[i][1] + math.cos(M[i][2]) * wd(i / k) * s * f) for i in range(k + 1)]
        mid = [p[:2] for p in M]; hi, lo = mix("#04100d", hue, lum), mix("#020605", hue, lum * .34); (x0, y0), (x1, y1) = mid[0], mid[-1]
        d.p(pts(side(1) + side(-1)[::-1]), "#000", opacity=.6, transform=f"translate({n(w * .10)} {n(w * .22)})", filter=d.blur(30))
        up = 1 if math.cos(a) < 0 else -1
        for s in (1, -1):
            S_ = side(s); m = S_[k // 2]; c = mid[k // 2]; lit = s == up
            d.p(pts(S_ + mid[::-1]), d.lin(c[0], c[1], m[0], m[1], (0, lo if lit else mix(lo, "#000000", .3)), (.55, hi if lit else lo), (1, mix(hi, "#ffffff", .07) if lit else mix(lo, hi, .4))))
            v = ""
            for i in range(2, k - 1, 1):
                p = mid[i]; j = min(k, i + 4); q = side(s, .96)[j]; e = side(s, .45)[min(k, i + 1)]; v += f"M{n(p[0])} {n(p[1])}Q{n(e[0])} {n(e[1])} {n(q[0])} {n(q[1])}"
            d.p(v, stroke=mix(hi, "#d8fff0", .22) if lit else mix(lo, hi, .8), stroke_width=max(1.5, w * .008), stroke_opacity=.55)
        d.p(pts(mid, False), stroke=mix(hi, "#dffff2", .35), stroke_width=w * .035, stroke_opacity=.75, stroke_linecap="round")
        d.p(pts(side(up)[2:-1], False), stroke=mix(hue, "#eafff6", .5), stroke_width=2.5, stroke_opacity=min(.7, lum * .9))
    G = ["#1f5a49", "#26604a", "#1c5350", "#355f45"]
    for bl, op, k, sz, lm in ((34, .8, 13, 1250, .42), (9, 1, 12, 1300, .62)):
        d.g(filter=d.blur(bl), opacity=op)
        for i in range(k):
            t = (i + rng.random() * .6) / k * 2 * math.pi; one(1920 + 2450 * math.cos(t), 1080 + 1500 * math.sin(t), t + math.pi + rng.uniform(-.55, .55), sz * rng.uniform(.8, 1.15), 230 * rng.uniform(.8, 1.2), rng.uniform(-.6, .6), lm * rng.uniform(.6, 1), rng.choice(G))
        d.end()
    if core: core(d)
    for x, y, a, L, w, b, l in ((-250, 2330, -.62, 1750, 330, .35, .9), (420, 2480, -1.22, 1350, 270, .45, .75), (-260, 1240, -.12, 1080, 230, .5, .6), (4100, 2250, -2.62, 1650, 320, -.35, .8), (3560, 2450, -1.95, 1250, 250, -.4, .95), (4080, -120, 2.55, 1500, 300, .4, 1.0), (4120, 900, 3.02, 1000, 215, -.45, .7), (2950, -300, 2.0, 1000, 215, .5, .75), (-200, -160, .72, 1300, 270, -.4, .55), (1000, -330, 1.25, 900, 200, -.5, .5)): one(x, y, a, L, w, b, l, rng.choice(G))
    d.vignette(.5, "#000302"); fine_grain(d); return d

# 16 black hole
def tekillik(R=300, core=None):
    d = Doc("Maze Tekillik", "Işığı büken kara delik ve yığılma diski"); rng = random.Random(8); d.bg("#030304"); cx, cy = 2380, 1060
    for _ in range(520):
        x, y = rng.uniform(0, W), rng.uniform(0, H); d.c(x, y, rng.uniform(.8, 2.6), rng.choice(["#cfd8ff", "#fff", "#ffe2c4"]), opacity=rng.uniform(.12, .7))
    d.g(transform=f"rotate(-13 {cx} {cy})"); d.e(cx, cy, 1900, 620, d.rad(cx, cy, 1900, (0, "#ff8a3a", .30), (.4, "#a8431a", .12), (1, "#a8431a", 0), sy=.33))
    def col(t): return tohex(np.array([np.interp(t, [0, .18, .45, .75, 1], c) for c in zip(*[hx(q) for q in ("#fff4e0", "#ffcf94", "#f08a3c", "#8f3413", "#2c0e08")])]))
    def arcs(N, flat, a0, a1, r0, r1, op, wmax, yo=0, pw=1.7):
        for _ in range(N):
            t = rng.random() ** pw; r = r0 + (r1 - r0) * t; s = rng.uniform(a0, a1); e = min(a1, s + rng.uniform(.25, 1.5)); m = 14; dop = .42 + .58 * (.5 - .5 * math.cos((s + e) / 2)) 
            P = [(cx + r * math.cos(s + (e - s) * i / m), cy + yo + r * flat * math.sin(s + (e - s) * i / m)) for i in range(m + 1)]
            d.p(smooth(P), stroke=col(t), stroke_width=round(rng.uniform(1.2, wmax), 1), stroke_opacity=round(op * dop * rng.uniform(.25, 1) * (1 - .55 * t), 2), stroke_linecap="round")
    pi = math.pi
    d.g(filter=d.blur(14), opacity=.75); arcs(260, .16, pi, 2 * pi, R * 1.25, R * 5.6, .6, 12); d.end(); arcs(480, .16, pi, 2 * pi, R * 1.25, R * 5.6, .75, 4)        # far half
    d.g(filter=d.blur(16), opacity=.85); arcs(200, .97, pi, 2 * pi, R * 1.12, R * 1.95, .6, 13, 0, 1.5); arcs(80, .95, 0, pi, R * 1.08, R * 1.38, .4, 9, 0, 1.4); d.end()
    arcs(460, .97, pi, 2 * pi, R * 1.12, R * 1.95, .8, 3.6, 0, 1.5); arcs(190, .95, 0, pi, R * 1.08, R * 1.38, .55, 3, 0, 1.4)                                    # lensed image over and under
    d.c(cx, cy, R * 1.07, d.rad(cx, cy, R * 1.07, (0, "#000"), (.95, "#000"), (1, "#000", 0))); d.c(cx, cy, R * 1.035, stroke="#ffd9a6", stroke_width=16, opacity=.55, filter=d.blur(9)); d.c(cx, cy, R * 1.035, stroke="#fff1d9", stroke_width=4.5, opacity=.95)
    if core: core(d, cx, cy, R)
    d.g(filter=d.blur(14), opacity=.85); arcs(300, .16, 0, pi, R * 1.2, R * 5.6, .7, 13); d.end(); arcs(620, .16, 0, pi, R * 1.2, R * 5.6, .95, 4)                      # near half passes in front
    d.end(); d.vignette(.4); fine_grain(d, .04); return d

# 17 ink: particles advected through a curl field
def murekkep():
    d = Doc("Maze Mürekkep", "Suda dağılan mürekkep, binlerce akış çizgisi"); d.bg(d.rad(2100, 1100, 2400, (0, "#0e0a10"), (1, "#050406"))); r = np.random.default_rng(5); N = 3600
    a = r.uniform(0, 1, N); src = r.random(N) < .62; x = np.where(src, 1250 + 1500 * a + r.normal(0, 130, N), 2150 + 1000 * a + r.normal(0, 110, N)); y = np.where(src, 1550 - 900 * a + 210 * np.sin(a * 6) + r.normal(0, 150, N), 700 + 720 * a + 160 * np.sin(a * 5) + r.normal(0, 120, N))
    psi = lambda x, y: noise2(11, x, y, 1050, 3, .42) * 1050; X, Y = [x], [y]; e = 6.
    for _ in range(58):
        u = (psi(x, y + e) - psi(x, y - e)) / (2 * e); v = -(psi(x + e, y) - psi(x - e, y)) / (2 * e); l = np.hypot(u, v) + .25; x, y = x + u / l * 17, y + v / l * 17; X.append(x); Y.append(y)
    X, Y = np.array(X), np.array(Y); c = noise2(9, X[0], Y[0], 900, 2); G = {}
    for i in range(N):
        t = np.clip(.5 + c[i] * 1.1 + (.0 if src[i] else .28), 0, 1); q = min(9, int(t * 10)); o = int(r.integers(0, 3)); L = int(r.integers(22, 58)); G.setdefault((q, o), []).append(pts(list(zip(X[:L:2, i], Y[:L:2, i])), False))
    pal = [hx(q) for q in ("#3d1f6b", "#8a1f4f", "#c9363f", "#e8773e", "#f2c27a")]
    for (q, o), s in G.items():
        z = q / 9 * 3.999; j = int(z); k = tohex(pal[j] + (pal[j + 1] - pal[j]) * (z - j)); w = "".join(s)
        if o == 0: d.p(w, stroke=k, stroke_width=20, stroke_opacity=.10, filter=d.blur(18), stroke_linecap="round")
        for ss in s: d.p(ss, stroke=k, stroke_width=(1.3, 2.2, 3.4)[o], stroke_opacity=(.5, .34, .2)[o], stroke_linecap="round", stroke_linejoin="round")
    d.vignette(.35); fine_grain(d, .04); return d

# 18 flat graphic composition with print grain
def kompozisyon():
    d = Doc("Maze Kompozisyon", "Büyük, sade geometrik formlar; baskı dokulu koyu tonlar"); d.bg("#0e1016")
    def sh(p, x1, y1, x2, y2, a, b, tr=None):
        f = d.lin(x1, y1, x2, y2, (0, a), (1, b)); d.p(p, f)
        sp = d.filt('<feTurbulence type="fractalNoise" baseFrequency=".62" numOctaves="2" seed="11"/><feColorMatrix values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 5 0 -2.45"/>')
        m = d.mask(f'<rect width="{W}" height="{H}" fill="{d.lin(x1, y1, x2, y2, (0, "#000"), (.25, "#111"), (1, "#fff"))}"/>'); d.add(f'<g clip-path="{d.clip(p)}"><g mask="{m}"><rect width="{W}" height="{H}" filter="{sp}" opacity=".55"/></g></g>')
    ci = lambda x, y, r: f"M{x - r} {y}a{r} {r} 0 1 0 {2 * r} 0a{r} {r} 0 1 0 {-2 * r} 0Z"
    sh("M0 0H1280V2160H0Z", 0, 0, 1280, 2160, "#151a26", "#0b0d13"); sh("M2560 0H3840V2160H2560Z", 3840, 0, 2560, 2160, "#1b1720", "#0d0b10")
    sh("M1280 2160A1280 1280 0 0 1 2560 880V2160Z", 2560, 900, 1500, 2160, "#7d3324", "#24100f")
    sh(ci(2560, 880, 560), 2250, 380, 2900, 1400, "#c08a4a", "#3a2112"); sh("M2560 320A560 560 0 0 1 2560 1440Z", 2560, 400, 3100, 1300, "#2b3a55", "#10141f")
    sh("M2560 1440H3840V2160H2560Z", 3840, 1440, 2560, 2160, "#26324a", "#0e121b"); sh("M3840 1440A640 640 0 0 0 3200 2080V2160H3840Z", 3840, 1440, 3250, 2160, "#4a2530", "#170d13")
    sh("M0 720H640A640 640 0 0 1 1280 1360V1440H0Z", 1200, 760, 0, 1440, "#22384a", "#0c1219"); sh("M1280 0H1920A640 640 0 0 1 1280 640Z", 1300, 0, 1800, 560, "#38414f", "#12151c"); sh(ci(640, 1800, 180), 500, 1650, 780, 1980, "#b0552f", "#3a170d")
    fine_grain(d, .07); return d

# 19 long exposure star trails
def iz():
    d = Doc("Maze Yıldız İzi", "Uzun pozlamada gökyüzünün dönüşü"); rng = random.Random(6); px, py = 1330, 1180; d.bg(d.lin(0, 0, 0, 1900, (0, "#04060d"), (.55, "#0a1120"), (.85, "#1a2331"), (1, "#3a332f")))
    for _ in range(1150):
        r = 30 + 2900 * rng.random() ** .72; s = rng.uniform(0, 6.283); sp = rng.uniform(.62, .80); m = max(4, int(sp * r / 90)); c = rng.choice(["#a9c1f2", "#d9e4ff", "#ffffff", "#ffd8b0", "#8fa9e0", "#f2b98a"]); P = [(px + r * math.cos(s + sp * i / m), py + r * math.sin(s + sp * i / m)) for i in range(m + 1)]
        if all(p[1] > 1900 or p[0] < -50 or p[0] > W + 50 or p[1] < -50 for p in P): continue
        b = rng.random() ** 3; d.p(f"M{n(P[0][0])} {n(P[0][1])}A{n(r)} {n(r)} 0 0 1 {n(P[-1][0])} {n(P[-1][1])}", stroke=c, stroke_width=round(1.2 + 3.2 * b, 1), stroke_opacity=round(.14 + .62 * b, 2), stroke_linecap="round")
    d.c(px, py, 5, "#fff"); x = np.linspace(-20, W + 20, 700)
    for i, (y, a, c) in enumerate(((1790, 150, "#0d1219"), (1960, 120, "#06080c"))):
        r = y - a * noise2(40 + i, x, 3., 1300, 7, .46) * 1.6; d.p(pts(list(zip(x, r)) + [(W + 20, H + 20), (-20, H + 20)]), c)
    d.vignette(.45); fine_grain(d, .05); return d

# 20 glass
def cam():
    d = Doc("Maze Cam", "Renkli karanlığın önünde duran cam diskler"); d.bg("#07070c")
    def blobs(dx=0, dy=0, k=1, op=1, b=150):
        d.g(filter=d.blur(b), opacity=op)
        for x, y, rx, ry, c in ((2750, 720, 620, 420, "#3a35b8"), (2150, 1560, 560, 360, "#b8433f"), (3250, 1500, 420, 420, "#17536e"), (1500, 700, 420, 260, "#3a1c52")): d.e(1920 + (x - 1920) * k + dx, 1080 + (y - 1080) * k + dy, rx * k, ry * k, c)
        d.end()
    blobs(op=.42)
    def disc(x, y, R, dx, dy, op):
        ci = f"M{x - R} {y}a{R} {R} 0 1 0 {2 * R} 0a{R} {R} 0 1 0 {-2 * R} 0Z"; d.c(x + 30, y + 90, R, "#000", opacity=.55, filter=d.blur(80)); d.g(clip_path=d.clip(ci)); d.c(x, y, R, "#0a0a12"); blobs(dx, dy, 1.12, op, 95)
        d.c(x, y, R, d.lin(x - R, y - R, x + R, y + R, (0, "#fff", .13), (.4, "#fff", .02), (1, "#000", .30))); d.c(x, y, R, stroke=d.lin(x - R, y - R, x + R, y + R, (0, "#fff", .55), (.45, "#fff", .02), (1, "#ffb0a0", .30)), stroke_width=64, filter=d.blur(20)); d.end()
        d.c(x, y, R - 2, stroke=d.lin(x - R * .7, y - R * .8, x + R * .7, y + R * .8, (0, "#fff", .9), (.3, "#cfd0ff", .22), (.65, "#fff", .06), (1, "#ffc9b8", .65)), stroke_width=4)
    disc(2960, 760, 430, -260, 330, .7); disc(2270, 1190, 640, 330, -240, .85); disc(3130, 1610, 235, -500, -420, .8)
    d.vignette(.4); fine_grain(d, .05); return d

# 21 night map
def harita(core=None, zone=None):
    d = Doc("Maze Harita", "Gece uçaktan bakılan şehir; sokaklar labirent gibi"); rng = random.Random(27); d.bg("#050507"); cx, cy = 2350, 980; Ls = []
    def split(x, y, w, h, k):
        if k > 11 or min(w, h) < 62 or (k > 6 and rng.random() < .10): return
        t = rng.uniform(.36, .64)
        if w * rng.uniform(.8, 1.25) > h: Ls.append((x + w * t, y, x + w * t, y + h, k)); split(x, y, w * t, h, k + 1); split(x + w * t, y, w * (1 - t), h, k + 1)
        else: Ls.append((x, y + h * t, x + w, y + h * t, k)); split(x, y, w, h * t, k + 1); split(x, y + h * t, w, h * (1 - t), k + 1)
    split(-900, -900, W + 1800, H + 1800, 0); a = -.32; ca, sa = math.cos(a), math.sin(a); riv = lambda x: 1500 + 330 * np.sin(x / 720 + .6) - .16 * x + 60 * np.sin(x / 260)
    A = np.array([[(p[0] + (p[2] - p[0]) * t, p[1] + (p[3] - p[1]) * t) for t in np.linspace(0, 1, 7)] for p in Ls]); x, y = A[..., 0] - W / 2, A[..., 1] - H / 2; x, y = W / 2 + x * ca - y * sa, H / 2 + x * sa + y * ca
    wx, wy = x + 230 * noise2(1, x, y, 1100, 2), y + 230 * noise2(2, x, y, 1100, 2); G = {}
    dens = np.exp(-(np.hypot(wx - cx, (wy - cy) * 1.25) / 1350) ** 1.7) * .9 + .12 + .22 * noise2(6, wx, wy, 520, 3)
    if zone: dens = zone(wx, wy, dens)
    EXPORT.update(wx=wx, wy=wy, dens=dens, k=[l[4] for l in Ls])
    for i, l in enumerate(Ls):
        for j in range(6):
            p, q = (wx[i, j], wy[i, j]), (wx[i, j + 1], wy[i, j + 1]); v = float((dens[i, j] + dens[i, j + 1]) / 2) * (1.25 if l[4] < 6 else .8); k = l[4]; w = abs(p[1] - riv(p[0])) < 95 and abs(q[1] - riv(q[0])) < 150
            if v < .06 or (w and k > 4) or not (-60 < p[0] < W + 60 and -60 < p[1] < H + 60): continue
            G.setdefault((min(10, int(v * 10)), 0 if k < 4 else 1 if k < 7 else 2), []).append(pts([p, q], False))
    al = lambda t: "".join("".join(s) for (v, c), s in G.items() if c <= t and v > 4)
    d.p(al(2), stroke="#c96a24", stroke_width=26, stroke_opacity=.20, filter=d.blur(34)); d.p(al(1), stroke="#ff9d45", stroke_width=14, stroke_opacity=.35, filter=d.blur(9))
    for (v, c), s in sorted(G.items(), key=lambda g: -g[0][1]): d.p("".join(s), stroke=mix("#4a2413", "#ffdca6", v / 10 * (1.0, .85, .62)[c]), stroke_width=(6.5, 3.6, 1.9)[c], stroke_opacity=min(1, .30 + v / 11), stroke_linecap="round")
    r = random.Random(3); s = ""
    for i in range(len(Ls)):
        for j in range(7):
            if r.random() < .30 and dens[i, j] > .25 and abs(wy[i, j] - riv(wx[i, j])) > 110: s += f"M{n(wx[i, j])} {n(wy[i, j])}h.1"
    d.p(s, stroke="#fff0cf", stroke_width=6, stroke_opacity=.75, stroke_linecap="round")
    if core: core(d)
    d.vignette(.55); fine_grain(d, .04); return d

NEW = {"13-piksel": piksel, "14-sis": sis, "15-yaprak": yaprak, "16-tekillik": tekillik, "17-murekkep": murekkep, "18-kompozisyon": kompozisyon, "19-yildiz-izi": iz, "20-cam": cam, "21-harita": harita}
