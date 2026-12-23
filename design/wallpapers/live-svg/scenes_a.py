from lib import *

# ------------------------------------------------------------- 01 Kapadokya
def balloon(d, cx, cy, R, cols, marked=False, haze=0.0, hz="#f2b79a", burn=True):
    def prof(y):                                    # half width at y (in R, -1 top .. 1.32 mouth)
        if y <= .3: return math.sqrt(max(0, 1 - y * y))
        t = (y - .3) / 1.02; r0 = math.sqrt(1 - .09)
        h = 2 * t**3 - 3 * t**2 + 1; k = t**3 - 2 * t**2 + t; m = -2 * t**3 + 3 * t**2; q = t**3 - t**2
        return r0 * h + k * 1.02 * -.32 + m * .17 + q * 1.02 * -.75
    ys = [-math.cos(i / 22 * math.pi / 2) for i in range(23)] + [i / 24 * 1.32 for i in range(1, 25)]
    side = lambda s: [(cx + s * prof(y) * R, cy + y * R) for y in ys]
    body = pts(side(-1) + side(1)[::-1])
    k = 12
    by = cy + 1.82 * R; bw = .15 * R
    for s in (-1, -.35, .35, 1):
        d.p(f"M{n(cx + s * .165 * R)} {n(cy + 1.3 * R)}L{n(cx + s * bw)} {n(by)}", stroke=mix("#4a2a2c", hz, haze), stroke_width=max(1.2, R * .012))
    if burn: d.e(cx, cy + 1.42 * R, .07 * R, .16 * R, d.box("r", (0, "#fff6cf"), (.5, "#ffc257", .9), (1, "#ff8a2b", 0)))
    d.p(f"M{n(cx - bw)} {n(by)}h{n(2 * bw)}l{n(-.03 * R)} {n(.2 * R)}q{n(-bw + .03 * R)} {n(.05 * R)} {n(-2 * bw + .06 * R)} 0Z", mix("#6b3a26", hz, haze))
    d.r(cx - bw * 1.08, by - .02 * R, bw * 2.16, .05 * R, mix("#8f5232", hz, haze), rx=R * .02)
    d.p(body, mix(cols[0], hz, haze))
    for i in range(k):
        a, b = -math.pi / 2 + math.pi * i / k, -math.pi / 2 + math.pi * (i + 1) / k
        L = [(cx + prof(y) * R * math.sin(a), cy + y * R) for y in ys]
        Q = [(cx + prof(y) * R * math.sin(b), cy + y * R) for y in ys]
        d.p(pts(L + Q[::-1]), mix(cols[i % len(cols)], hz, haze))
        d.p(pts(L, False), stroke="#3a1420", stroke_opacity=.16, stroke_width=max(.8, R * .006))
    if marked:                                     # cloth band + mark wrapped on the envelope
        f = lambda u, v: (cx + prof((v - .5) * 1.06 - .02) * R * math.sin((u - .5) * 1.34), cy + ((v - .5) * 1.06 - .02) * R)
        pan = lambda u, v: f(.5 + (u - .5) * 1.28, .5 + (v - .5) * 1.28)
        d.p(pts([pan(*q) for q in subdiv([(0, 0), (1, 0), (1, 1), (0, 1)], 16)]), "#fff3df")
        d.p(mark(f, 6), "#b3322f")
    d.p(body, d.rad(cx + .45 * R, cy - .1 * R, 1.75 * R, (0, "#fff0c4", .5), (.35, "#ffd08a", .12), (.62, "#5b1f4d", .12), (1, "#2a1140", .62)))
    d.p(pts(side(1)[4:38], False), stroke="#fff2c8", stroke_opacity=.75 * (1 - haze), stroke_width=max(1, R * .014))

def chimney(d, x, base, h, w, c, lit, rng, cap):
    """Fairy chimney: a tapering tuff cone under a dark basalt cap."""
    top = base - h; sg = []
    for i in range(9):
        t = i / 8; r = w * (.17 + .83 * t ** 1.55) * (1 + rng.uniform(-.05, .05)); sg.append((t, r))
    L = [(x - r, top + t * h) for t, r in sg]; Q = [(x + r, top + t * h) for t, r in sg]
    d.p(smooth(L) + "L" + smooth(Q[::-1])[1:] + "Z", c)
    m = [(x + r * .18 + math.sin(t * 9 + x) * r * .1, top + t * h) for t, r in sg]
    d.p(smooth(m) + "L" + smooth(Q[::-1])[1:] + "Z", lit, opacity=.8)
    for j in range(4):
        y = top + h * (.3 + .17 * j); r = w * (.17 + .83 * ((y - top) / h) ** 1.55)
        d.p(f"M{n(x - r * .86)} {n(y)}Q{n(x)} {n(y + r * .18)} {n(x + r * .92)} {n(y - r * .05)}", stroke=cap, stroke_opacity=.16, stroke_width=w * .035)
    cw = w * rng.uniform(.34, .42); ch = cw * rng.uniform(.95, 1.35)
    d.p(f"M{n(x - cw)} {n(top + ch * .16)}Q{n(x - cw * .75)} {n(top - ch * .5)} {n(x + cw * .08)} {n(top - ch)}Q{n(x + cw * .8)} {n(top - ch * .4)} {n(x + cw)} {n(top + ch * .1)}Q{n(x)} {n(top + ch * .42)} {n(x - cw)} {n(top + ch * .16)}Z", cap)
    d.p(f"M{n(x + cw * .08)} {n(top - ch)}Q{n(x + cw * .8)} {n(top - ch * .4)} {n(x + cw)} {n(top + ch * .1)}Q{n(x + cw * .7)} {n(top + ch * .24)} {n(x + cw * .35)} {n(top + ch * .27)}Q{n(x + cw * .5)} {n(top - ch * .3)} {n(x + cw * .08)} {n(top - ch)}Z", lit, opacity=.55)

def kapadokya():
    d = Doc("Maze Kapadokya", "Gün doğumunda peri bacaları üzerinde balonlar"); rng = random.Random(8)
    d.bg(d.lin(0, 0, 0, 1650, (0, "#38315f"), (.28, "#7c4f86"), (.52, "#d3798a"), (.74, "#f8ab83"), (.9, "#ffd59a"), (1, "#ffe9bd")))
    sx, sy = 2790, 1290
    d.c(sx, sy, 1900, d.rad(sx, sy, 1900, (0, "#fff3c9", .95), (.12, "#ffe19c", .7), (.4, "#ffb877", .28), (1, "#ff9a70", 0)))
    d.c(sx, sy, 118, "#fffbe8")
    for i in range(9):                              # thin lit cirrus
        y = 210 + i * 92 + rng.uniform(-30, 30); x = rng.uniform(100, 2900); w = rng.uniform(700, 1500)
        xs = np.linspace(x, x + w, 12); u = np.sin(np.linspace(0, math.pi, 12))
        t = y + fbm1(i, xs, 500, 3) * 26
        d.p(smooth(list(zip(xs, t - u * rng.uniform(8, 22))) + list(zip(xs[::-1], t[::-1] + u * 9)), True), "#ffe3cf", opacity=rng.uniform(.12, .3), filter=d.blur(9))
    xs = np.linspace(-60, W + 60, 90)
    for i, (y, a, sc, c1, c2) in enumerate([(1330, 60, 900, "#e59c8c", "#f7bf9a"), (1420, 80, 640, "#cf7f7f", "#f0a988")]):
        f = y + fbm1(30 + i, xs, sc, 5, .45) * a
        if i == 0: f = np.maximum(f, y - 42)        # flat-topped mesa
        d.p(pts(list(zip(xs, f)) + [(W + 60, H), (-60, H)]), d.lin(0, y - 100, 0, y + 330, (0, c1), (1, c2)))
    for x, y, r, c, hz in [(3380, 420, 74, ("#d9574a", "#f6d9a8"), .38), (1960, 560, 62, ("#3f7f8c", "#f0e2c0"), .45), (2330, 300, 92, ("#e5a23c", "#fbe9c4"), .3),
                           (3100, 830, 46, ("#7c4f86", "#f0c9b0"), .55), (430, 820, 54, ("#d9574a", "#efb24a"), .5), (1760, 930, 34, ("#3f7f8c", "#f0e2c0"), .62),
                           (2560, 720, 40, ("#c7473f", "#f6d9a8"), .6), (3600, 960, 30, ("#e5a23c", "#fbe9c4"), .66), (2140, 1010, 24, ("#d9574a", "#fbe9c4"), .7)]:
        balloon(d, x, y, r, c, haze=hz, burn=r > 45)
    layers = [(1560, 26, 190, 60, "#b9666f", "#eb9d80", "#93505f"), (1720, 20, 300, 95, "#95495c", "#df8168", "#6c3149"),
              (1935, 13, 470, 150, "#6b2f4b", "#c45f56", "#47203a"), (2250, 8, 640, 215, "#3e1b38", "#8f3f4b", "#26112a")]
    for i, (y, k, h, w, c, lit, cap) in enumerate(layers):
        f = y + fbm1(60 + i, xs, 700, 5, .5) * 48
        for j in range(k):
            x = (j + rng.uniform(.1, .9)) * W / k
            if i == 3 and 900 < x < 2900: continue   # open valley in the middle
            hh = h * rng.uniform(.5, 1)
            chimney(d, x, float(np.interp(x, xs, f)) + 60, hh, w * (.55 + .45 * hh / h), d.lin(0, y - h, 0, y + 80, (0, c), (1, mix(c, cap, .5))), lit, rng, cap)
        d.p(pts(list(zip(xs, f)) + [(W + 60, H + 200), (-60, H + 200)]), d.lin(0, y - 60, 0, y + 300, (0, mix(c, lit, .35)), (1, cap)))
        if i < 3: d.r(-100, y - 110, W + 200, 260, "#ffc59a", opacity=.32 - i * .07, filter=d.blur(120, 46))
    balloon(d, 1130, 745, 415, ("#c33a35", "#f3b34d"), True)
    for i in range(11):
        x, y, s = 1960 + i * 46 + rng.uniform(-20, 20), 1130 - abs(i - 4) * 24 + rng.uniform(-12, 12), rng.uniform(9, 15)
        d.p(f"M{n(x - s)} {n(y - s * .4)}Q{n(x - s * .4)} {n(y - s * .6)} {n(x)} {n(y)}Q{n(x + s * .4)} {n(y - s * .6)} {n(x + s)} {n(y - s * .4)}", stroke="#5c2d49", stroke_width=3)
    d.grain(.10); return d

# ------------------------------------------------------------------- 02 Koi
def koi(d, x, y, ang, L, bend, pal, rng):
    k = 26; th = ang; P = []
    px, py = x, y
    for i in range(k + 1):
        t = i / k; P.append((px, py, th)); th += bend * math.sin(t * math.pi * 1.55 + .4) / k * 2.6
        px -= math.cos(th) * L / k; py -= math.sin(th) * L / k
    wd = lambda t: L * .125 * (math.sin(math.pi * min(1, (t * .93 + .07)) ** .62) ** .8) * (1 - .25 * t) + L * .008
    def off(t, s, back=0):
        i = min(k, max(0, t * k)); j = int(min(k - 1, i)); f = i - j
        a, b = P[j], P[j + 1]; X, Y, T = (a[q] + (b[q] - a[q]) * f for q in range(3))
        return X - math.sin(T) * s - math.cos(T) * back, Y + math.cos(T) * s - math.sin(T) * back
    body = smooth([off(i / k, wd(i / k)) for i in range(k + 1)] + [off(i / k, -wd(i / k)) for i in range(k, -1, -1)], True)
    fins = []
    for s in (-1, 1):
        a, b = off(.2, s * wd(.2) * .85), off(.33, s * wd(.33) * .85)
        t1, t2, t3 = off(.27, s * L * .23, L * .02), off(.36, s * L * .235, L * .06), off(.42, s * L * .16, L * .04)
        fins.append(smooth([a, t1, t2, t3, b], True))
        fins.append(smooth([off(.62, s * wd(.62) * .8), off(.68, s * L * .115, L * .03), off(.74, s * L * .07, L * .04), off(.7, s * wd(.7) * .7)], True))
    e = lambda s, b: off(1, s * L, b * L)
    fins.append(smooth([off(.95, wd(.95)), e(.06, .1), e(.13, .24), e(.04, .2), e(0, .13), e(-.03, .2), e(-.1, .27), e(-.055, .1), off(.95, -wd(.95))], True))
    d.g(transform=f"translate({n(L * .11)} {n(L * .16)})", opacity=.42, filter=d.blur(15))
    d.p(body + "".join(fins), "#012a33"); d.end()
    base, sp, sp2 = pal
    for f in fins:
        d.p(f, mix(base, sp, .25), opacity=.62); d.p(f, stroke="#fff", stroke_opacity=.35, stroke_width=2)
    d.p(body, base)
    cl = d.clip(body)
    d.g(clip_path=cl)
    for c, cnt, sz in ((sp, 5, .13), (sp2, 4, .06)):
        for _ in range(cnt if c else 0):
            t = rng.uniform(.03, .9); q = off(t, rng.uniform(-.06, .06) * L); m = 9
            d.p(smooth([(q[0] + math.cos(a / m * 6.283) * sz * L * rng.uniform(.55, 1.15), q[1] + math.sin(a / m * 6.283) * sz * L * rng.uniform(.55, 1.15)) for a in range(m)], True), c)
    # scales
    for i in range(6, 23):
        for j in range(-3, 4):
            q = off(i / k, j * wd(i / k) / 3.4 + (i % 2) * wd(i / k) / 7)
            d.c(q[0], q[1], L * .017, stroke="#5a2a10", stroke_opacity=.10, stroke_width=2)
    d.p(smooth([off(i / k, wd(i / k) * .95) for i in range(k + 1)]), stroke="#06323c", stroke_opacity=.34, stroke_width=L * .05, filter=d.blur(8))
    d.p(smooth([off(i / k, -wd(i / k) * .35) for i in range(2, k - 2)]), stroke="#fff", stroke_opacity=.5, stroke_width=L * .022, filter=d.blur(6))
    d.end()
    d.p(smooth([off(t / 20, math.sin(t) * 1.5) for t in range(7, 15)]), stroke=mix(base, sp, .5), stroke_width=L * .018, stroke_linecap="round", opacity=.8)
    for s in (-1, 1):
        q = off(.075, s * wd(.075) * .82); d.c(q[0], q[1], L * .013, "#10191c")
        a, b = off(.012, s * wd(.0) * .7), off(-0.0, s * L * .05, -L * .035); d.p(f"M{n(a[0])} {n(a[1])}Q{n(b[0])} {n(b[1])} {n(b[0] + 4)} {n(b[1] + 4)}", stroke=base, stroke_width=3)

def pad(d, x, y, r, a, c, flower=False):
    q = [(x + math.cos(a + .16 + t / 40 * (6.283 - .32)) * r * (1 + .018 * math.sin(t * 1.7)), y + math.sin(a + .16 + t / 40 * (6.283 - .32)) * r * (1 + .018 * math.cos(t * 2.1))) for t in range(41)]
    s = smooth(q) + f"L{n(x)} {n(y)}Z"
    d.p(s, "#012730", opacity=.5, transform=f"translate({n(r * .16)} {n(r * .22)})", filter=d.blur(14))
    d.p(s, d.rad(x - r * .3, y - r * .4, r * 1.5, (0, mix(c, "#d8ec8a", .5)), (.55, c), (1, mix(c, "#043b34", .6))))
    for i in range(13):
        t = a + .35 + i / 12 * (6.283 - .7); d.p(f"M{n(x)} {n(y)}L{n(x + math.cos(t) * r * .9)} {n(y + math.sin(t) * r * .9)}", stroke="#e6f4a4", stroke_opacity=.24, stroke_width=r * .014)
    d.p(smooth(q), stroke="#eaf7b0", stroke_opacity=.55, stroke_width=r * .018)
    if flower:
        for ring, (m, R, col) in enumerate([(12, .74, "#f59ab9"), (10, .56, "#fbc1d3"), (8, .38, "#ffe3ea")]):
            for i in range(m):
                t = i / m * 6.283 + ring * .3; ux, uy = math.cos(t), math.sin(t); l, w = r * R, r * R * .27
                P = lambda f, s: (x + ux * l * f - uy * w * s, y + uy * l * f + ux * w * s)
                p0, p1, p2, p3 = P(.05, 0), P(.55, 1.15), P(1, 0), P(.55, -1.15)
                d.p(f"M{n(p0[0])} {n(p0[1])}Q{n(p1[0])} {n(p1[1])} {n(p2[0])} {n(p2[1])}Q{n(p3[0])} {n(p3[1])} {n(p0[0])} {n(p0[1])}Z", d.rad(x, y, r * R, (0, "#fff3d8"), (.45, col), (1, mix(col, "#d95587", .45))), stroke="#c94a7c", stroke_opacity=.25, stroke_width=2)
        d.c(x, y, r * .11, "#f7c948"); 
        for i in range(12): d.c(x + math.cos(i * .5236) * r * .12, y + math.sin(i * .5236) * r * .12, r * .022, "#e29a1f")

def caustic(d, op, seed, cell=170, blur=3):
    rng = random.Random(seed); V = {}
    def v(i, j):
        if (i, j) not in V: V[i, j] = (i * cell * .5 + rng.uniform(-.28, .28) * cell, j * cell * .866 + (cell * .28 if (i + j) % 2 else 0) + rng.uniform(-.26, .26) * cell)
        return V[i, j]
    s = ""
    for j in range(-1, int(H / cell / .866) + 2):
        for i in range(-1, int(W / cell * 2) + 2):
            for (a, b) in [((i, j), (i + 1, j))] + ([((i, j), (i, j + 1))] if (i + j) % 2 else []):
                p, q = v(*a), v(*b); mx, my = (p[0] + q[0]) / 2 + rng.uniform(-.1, .1) * cell, (p[1] + q[1]) / 2 + rng.uniform(-.1, .1) * cell
                s += f"M{n(p[0])} {n(p[1])}Q{n(mx)} {n(my)} {n(q[0])} {n(q[1])}"
    d.p(s, stroke="#c9fff2", stroke_width=16, stroke_linecap="round", opacity=op * .5, filter=d.blur(12)); d.p(s, stroke="#eafff9", stroke_width=4.5, stroke_linecap="round", opacity=op, filter=d.blur(blur))

def koi_pond():
    d = Doc("Maze Koi", "Taş labirent havuzunda yüzen koi balıkları"); rng = random.Random(21)
    d.bg(d.rad(2350, 850, 2900, (0, "#2fa79d"), (.4, "#127f85"), (.75, "#075a69"), (1, "#033c4e")))
    for _ in range(420):                             # pebbles on the bed
        x, y, r = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(12, 52)
        d.e(x, y, r, r * rng.uniform(.6, .9), rng.choice(["#0b6a70", "#1f8f8b", "#0a5d68", "#38a79a", "#0e7377"]), opacity=rng.uniform(.25, .6), transform=f"rotate({rng.randint(0, 180)} {n(x)} {n(y)})")
    caustic(d, .30, 3)
    f = place(1640, 2300, 1080, math.radians(-9))
    m = mark(f)
    d.p(m, "#01262f", opacity=.62, transform="translate(46 64)", filter=d.blur(24))
    d.p(m, "#5d8580", transform="translate(12 20)"); d.p(m, "#2d5a5b", transform="translate(6 12)", opacity=.7)
    d.p(m, d.lin(1500, 300, 3100, 1900, (0, "#fbf6e6"), (.5, "#e3dfcd"), (1, "#bfc7b8")))
    d.g(clip_path=d.clip(m))
    for _ in range(900):
        u, v = rng.random(), rng.random(); x, y = f(u, v); r = rng.uniform(3, 12)
        d.e(x, y, r * 1.5, r, rng.choice(["#a8ac98", "#ffffff", "#8f9a88"]), opacity=.28)
    for _ in range(46):                              # moss
        x, y = f(rng.random(), rng.random()); d.c(x, y, rng.uniform(30, 90), "#7fa653", opacity=.3, filter=d.blur(15))
    d.end()
    d.p(m, stroke="#fffdf2", stroke_opacity=.6, stroke_width=4)
    for u0, v0, u1, v1, w in [(x, y, x + a, y + b, 0) for x, y, a, b in RECTS]:   # slab joints
        a, b = u1 - u0, v1 - v0; L = max(a, b); k = max(1, round(L / .085))
        for i in range(1, k):
            t = i / k; p, q = (f(u0 + a * t, v0), f(u0 + a * t, v1)) if a > b else (f(u0, v0 + b * t), f(u1, v0 + b * t))
            d.p(pts([p, q], False), stroke="#6f7c6e", stroke_opacity=.5, stroke_width=4)
    kh, sw, og, wy = ("#fdf6ea", "#ef5a24", None), ("#fdf6ea", "#e8461f", "#23262b"), ("#f7a72b", "#ffcf6b", None), ("#fff6e4", "#f28a1c", None)
    F = lambda u, v: f(u, v)
    for (x, y), a, L, b, p in [((640, 700), -.5, 520, 1.0, sw), ((1020, 1480), .7, 430, -1.1, kh), ((330, 1500), -1.2, 340, .8, og),
                               (F(.5, .5), -.75, 250, 1.0, kh), (F(.25, .17), -.16 + .0, 255, .15, og), (F(.17, .62), 1.41 + .0, 215, .1, wy), (F(.88, .33), -1.73, 260, -.12, kh),
                               ((1290, 330), 2.6, 330, .9, wy), ((3520, 1690), -2.2, 460, -.9, sw), ((3590, 520), 1.9, 360, 1, og)]:
        koi(d, x, y, a, L, b, p, rng)
    for x, y, r, a, c, fl in [(150, 220, 250, .6, "#3f9447", 0), (520, 130, 165, 2.4, "#57a548", 0), (60, 640, 130, 4, "#2f8650", 0), (200, 1980, 290, 5.4, "#3a8f49", 1), (610, 2060, 180, 3.6, "#5daa4a", 0),
                              (3690, 90, 240, 3, "#3f9447", 1), (3360, 60, 130, 1.4, "#5daa4a", 0), (3770, 2010, 230, 4.2, "#348a4d", 0), (3420, 2110, 140, 5.6, "#57a548", 0), (1240, 2090, 110, 4.9, "#3a8f49", 0)]:
        pad(d, x, y, r, a, c, fl)
    for x, y in ((820, 420), (1330, 1120), (3380, 1180)):
        for i in range(4): d.e(x, y, 50 + i * 52, (50 + i * 52) * .97, stroke="#e8fffa", stroke_opacity=.42 - i * .095, stroke_width=5 - i)
    d.p("M-100 900L1500 -100H2100L-100 1500Z", "#eafffb", opacity=.10, filter=d.blur(70)); d.p("M1900 2260L3940 700V1000L2300 2260Z", "#eafffb", opacity=.07, filter=d.blur(70))
    d.vignette(.4, "#011e2a"); return d

# ----------------------------------------------------------------- 03 Şehir
def city():
    d = Doc("Maze Şehir", "Duvarları binalardan oluşan gece şehri, izometrik"); rng = random.Random(5)
    S = 2050; cx, cy = 1990, 270
    iso = lambda x, y, z=0: (cx + (x - y) * S * .74, cy + (x + y) * S * .405 - z)
    d.bg(d.rad(1990, 1080, 2500, (0, "#1c2352"), (.5, "#10143a"), (1, "#070820")))
    quad = lambda x0, y0, x1, y1, z=0: pts([iso(x0, y0, z), iso(x1, y0, z), iso(x1, y1, z), iso(x0, y1, z)])
    d.p(quad(-.035, -.035, 1.035, 1.035), "#1b1f4a")
    blds = []                                        # x0,y0,x1,y1,h,core
    for i in range(len(XS) - 1):
        for j in range(len(YS) - 1): pass
    # wall runs -> parcels, corners taken once
    used = []
    def sub(r, c):
        x0, y0, x1, y1 = r; a0, b0, a1, b1 = c; e = 2e-3
        if a1 <= x0 + e or a0 >= x1 - e or b1 <= y0 + e or b0 >= y1 - e: return [r]
        o = []
        if x1 - x0 > y1 - y0:
            if a0 > x0 + e: o.append((x0, y0, a0, y1))
            if a1 < x1 - e: o.append((a1, y0, x1, y1))
        else:
            if b0 > y0 + e: o.append((x0, y0, x1, b0))
            if b1 < y1 - e: o.append((x0, b1, x1, y1))
        return o
    for x, y, w, h in RECTS:
        rs = [(x, y, x + w, y + h)]
        for c in used: rs = [q for r in rs for q in sub(r, c)]
        used += rs
    for x0, y0, x1, y1 in used:
        a, b = x1 - x0, y1 - y0; k = max(1, round(max(a, b) / .062))
        for i in range(k):
            t, u = i / k, (i + 1) / k; g = .0022
            r = (x0 + a * t + g, y0, x0 + a * u - g, y1) if a > b else (x0, y0 + b * t + g, x1, y0 + b * u - g)
            blds.append((*r, rng.choice([72, 84, 96, 96, 110, 124]), 1))
    step = .118
    for i in range(-14, 24):
        for j in range(-14, 24):
            x, y = i * step - .012, j * step - .012
            if -.13 < x < 1.03 and -.13 < y < 1.03: continue
            px, py = iso(x, y)
            if not (-250 < px < W + 250 and -150 < py < H + 520): continue
            far = max(0, max(-x, x - 1, -y, y - 1))
            for a in (0, 1):
                for b in (0, 1):
                    if rng.random() < .12: continue
                    s = step * .39; ox, oy = x + a * step * .43, y + b * step * .43
                    hh = rng.choice([40, 60, 80, 110, 150]) * (1 + .5 * (rng.random() < .1)) * (.9 + min(far, .8))
                    if y > .95 or x > .95: hh = min(hh, 95)
                    blds.append((ox, oy, ox + s, oy + s, hh, 0))
    # traffic light ribbons on the streets around and inside the mark
    def street(P, c, w, o):
        q = [iso(*p) for p in P]; d.p(pts(q, False), stroke=c, stroke_width=w * 4, stroke_opacity=o * .3, stroke_linejoin="round", filter=d.blur(15)); d.p(pts(q, False), stroke=c, stroke_width=w, stroke_opacity=o, stroke_linejoin="round", stroke_linecap="round")
    for i in range(-14, 24):
        t = i * step - .03
        if -.1 < t < 1.03:
            segs = [((t, -1.6), (t, -.06)), ((t, 1.06), (t, 2.6))]; segy = [((-1.6, t), (-.06, t)), ((1.06, t), (2.6, t))]
        else: segs = [((t, -1.6), (t, 2.6))]; segy = [((-1.6, t), (2.6, t))]
        for q in segs + segy: d.p(pts([iso(*p) for p in q], False), stroke="#4a4f9a", stroke_width=5, stroke_opacity=.35)
    for r, c in ((-.045, "#ffb35c"), (-.068, "#ff5f6d")): street([(r, r), (1 - r, r), (1 - r, 1 - r), (r, 1 - r), (r, r)], c, 5, .95)
    A, B, C = .102, .245, .898
    for P, c in [([(A, .30), (A, A), (.44, A), (.44, .25), (.245, .25), (.245, .44)], "#ffb35c"), ([(.555, .25), (.555, A), (C, A), (C, .44)], "#ff7a6b"), ([(C, .56), (C, C), (.555, C), (.555, .75), (.75, .75), (.75, .43)], "#ffb35c"),
                 ([(.44, .75), (.44, C), (A, C), (A, .70)], "#ff7a6b"), ([(.245, .56), (.245, .75), (.44, .75)], "#ffd08a"), ([(.555, .25), (.75, .25), (.75, .44)], "#ffd08a")]: street(P, c, 5, .95)
    d.p(quad(.348, .348, .65, .65), "#1f6b62"); d.p(quad(.36, .36, .638, .638), "#2b8a72")    # central park
    x, y = iso(.5, .5); d.e(x, y, 190, 104, "#63d3d8"); d.e(x, y, 190, 104, stroke="#d8fff5", stroke_width=6, stroke_opacity=.7); d.e(x, y, 330, 190, "#7ff0dc", opacity=.35, filter=d.blur(60))
    trees = [(rng.uniform(.365, .63), rng.uniform(.365, .63)) for _ in range(120)]
    trees = sorted([t for t in trees if math.hypot(t[0] - .5, t[1] - .5) > .098], key=sum)
    blds.sort(key=lambda b: b[0] + b[1] + b[2] + b[3]); done = False
    def bld(x0, y0, x1, y1, h, core):
        far = max(0, max(-x0, x1 - 1, -y0, y1 - 1)); fog = min(.8, far * .95)
        L, R_, T = ("#5a4bb0", "#38348c", "#ffd9a0") if core else (mix("#2a2f74", "#0f1338", fog), mix("#1c2058", "#0b0e2c", fog), mix("#3a4190", "#12163f", fog))
        d.p(pts([iso(x0, y1, h), iso(x1, y1, h), iso(x1, y1), iso(x0, y1)]), d.box("l", (0, L), (1, mix(L, "#ff9a6a", .3 if core else .08)), a='x1="0" y1="0" x2="0" y2="1"'))
        d.p(pts([iso(x1, y0, h), iso(x1, y1, h), iso(x1, y1), iso(x1, y0)]), d.box("l", (0, R_), (1, mix(R_, "#ff7a7a", .25 if core else .05)), a='x1="0" y1="0" x2="0" y2="1"'))
        ro = int(h // 21); s = {}
        for face in (0, 1):
            ln = (x1 - x0) if face == 0 else (y1 - y0); k = max(2, int(ln / .0125))
            for a in range(ro):
                for b in range(k):
                    if rng.random() > (.72 if core else .34 - fog * .2): continue
                    t0, t1 = (b + .24) / k, (b + .76) / k; z1 = h - 9 - a * 21; z0 = z1 - 11
                    g = (lambda t, z: iso(x0 + (x1 - x0) * t, y1, z)) if face == 0 else (lambda t, z: iso(x1, y0 + (y1 - y0) * t, z))
                    c = rng.choice(["#ffd27a", "#ffe6ad", "#ffb35c", "#ffe6ad"] + ([] if core else ["#8fd6ff"]))
                    s[c] = s.get(c, "") + pts([g(t0, z1), g(t1, z1), g(t1, z0), g(t0, z0)])
        for c, p in s.items(): d.p(p, c, opacity=round(1 - fog * .6, 2))
        d.p(quad(x0, y0, x1, y1, h), T if not core else d.lin(1990, 270, 1990, 1930, (0, "#fff0cf"), (1, "#ffc27d")))
        if core:
            i = .007; d.p(quad(x0 + i, y0 + i, x1 - i, y1 - i, h), "#ffe2b0", stroke="#e79a5c", stroke_width=2, stroke_opacity=.7)
        elif h > 150 and far > .15:
            p = iso((x0 + x1) / 2, (y0 + y1) / 2, h); d.p(f"M{n(p[0])} {n(p[1])}v-46", stroke="#5a62b8", stroke_width=4); d.c(p[0], p[1] - 48, 6, "#ff5566"); d.c(p[0], p[1] - 48, 20, "#ff5566", opacity=.35, filter=d.blur(9))
    for b in blds:
        if not done and b[0] + b[1] + b[2] + b[3] > 2.0:
            done = True
            for tx, ty in trees:
                p = iso(tx, ty); d.e(p[0] + 8, p[1] + 3, 17, 9, "#0d3f42", opacity=.6); d.c(p[0], p[1] - 15, 17, "#1f7a5e"); d.c(p[0] - 5, p[1] - 20, 10, "#58c08a")
        bld(*b)
    d.e(1990, 1090, 1700, 950, d.rad(1990, 1090, 1700, (0, "#ffb070", .22), (.6, "#ff7a9a", .08), (1, "#ff7a9a", 0), sy=.56))
    d.vignette(.86, "#05061a"); return d

# -------------------------------------------------------------- 04 Pencere
def leaf(x, y, a, l, w):
    c, s = math.cos(a), math.sin(a); P = lambda f, g: (x + c * l * f - s * w * g, y + s * l * f + c * w * g)
    q = [P(0, 0), P(.35, 1), P(1, 0), P(.35, -1)]
    return f"M{n(q[0][0])} {n(q[0][1])}Q{n(q[1][0])} {n(q[1][1])} {n(q[2][0])} {n(q[2][1])}Q{n(q[3][0])} {n(q[3][1])} {n(q[0][0])} {n(q[0][1])}Z"

def branch(x, y, a, L, bend, rng, lw=1.0, k=13):
    P = []; th = a
    for i in range(k + 1): P.append((x, y, th)); x += math.cos(th) * L / k; y += math.sin(th) * L / k; th += bend / k
    s = ""
    for i in range(2, k + 1):
        for sg in (-1, 1): s += leaf(P[i][0], P[i][1], P[i][2] + sg * rng.uniform(.55, .95), L * rng.uniform(.17, .23) * (1.15 - .4 * i / k), L * .033 * lw)
    return smooth([p[:2] for p in P]), s + leaf(*P[-1][:3], L * .17, L * .03 * lw)

def pencere():
    d = Doc("Maze Pencere", "Labirent kafesli pencereden duvara düşen akşam güneşi"); rng = random.Random(3)
    FL = 1770
    d.bg(d.lin(0, 0, W, H, (0, "#a4482f"), (.45, "#c4643f"), (1, "#9a4030")))
    f0 = d.filt('<feTurbulence type="fractalNoise" baseFrequency=".004 .007" numOctaves="5" seed="9"/><feColorMatrix values="0 0 0 0 1 0 0 0 0 .85 0 0 0 0 .7 0 1.6 0 0 -.62"/>')
    d.add(f'<rect width="{W}" height="{H}" filter="{f0}" opacity=".16"/>')
    d.e(2350, 800, 1900, 1200, d.rad(2350, 800, 1900, (0, "#ffb06b", .5), (.6, "#ff9a5c", .14), (1, "#ff9a5c", 0), sy=.63))
    # arched niche on the left, cut into the wall
    ar = "M420 1770V980A330 330 0 0 1 1080 980V1770Z"; d.p(ar, d.lin(420, 0, 1080, 0, (0, "#5f2320"), (.5, "#7c3228"), (1, "#94412f")))
    d.g(clip_path=d.clip(ar)); d.p("M300 1770V980A330 330 0 0 1 960 980V1770Z", "#8a3a2c", filter=d.blur(20)); d.p("M420 1770V980A330 330 0 0 1 1080 980", stroke="#3c1216", stroke_width=60, stroke_opacity=.5, filter=d.blur(28)); d.end()
    d.p("M1080 1770V980A330 330 0 0 0 750 650", stroke="#f39a66", stroke_width=6, stroke_opacity=.75)
    # floor
    d.r(0, FL, W, H - FL, d.lin(0, FL, 0, H, (0, "#7e3429"), (1, "#54201f"))); d.r(0, FL - 58, W, 58, d.lin(0, FL - 58, 0, FL, (0, "#d27a50"), (.12, "#b05636"), (1, "#93402f"))); d.r(0, FL, W, 60, "#2e0d14", opacity=.35, filter=d.blur(15))
    # sun patch: parallelogram through the lattice
    def f(u, v):
        x = 1690 + u * 1190 + v * 260; y = 250 + v * 1240 + u * 190
        return x, y
    fr = lambda a: pts([f(-a, -a), f(1 + a, -a), f(1 + a, 1 + a), f(-a, 1 + a)])
    light = d.lin(1700, 250, 3000, 1650, (0, "#fff0b8"), (.45, "#ffd27f"), (1, "#ffab5c"))
    mk = mark(f)
    d.p(fr(.05), "#ffb765", opacity=.55, filter=d.blur(70))
    msk = d.mask(f'<path d="{fr(.05)}" fill="#fff" filter="{d.blur(5)}"/><path d="{mk}" fill="#000" filter="{d.blur(6)}"/>')
    # patch + olive branch shadow inside it
    d.g(mask=msk); d.bg(light)
    for a in ((3260, 180, 2.5, 1050, -.5), (3330, 620, 2.75, 900, .5), (3130, 60, 2.0, 780, -.35), (3240, 1240, 3.3, 640, .5)):
        st, lv = branch(*a, rng); d.g(filter=d.blur(11), opacity=.62); d.p(st, stroke="#b4512f", stroke_width=11); d.p(lv, "#b4512f"); d.end()
    d.end()
    # light beams in the air
    d.p(pts([f(-.05, -.05), f(1.05, -.05), (W + 100, -350), (2700, -350)]), d.lin(3000, -200, 2300, 500, (0, "#ffe3a0", .30), (1, "#ffe3a0", .03)), filter=d.blur(40))
    d.p(pts([f(1.05, -.05), f(1.05, 1.05), (W + 100, 1150), (W + 100, -350)]), d.lin(W, 100, 2900, 900, (0, "#ffe3a0", .24), (1, "#ffe3a0", .02)), filter=d.blur(40))
    # floor reflection of the patch
    d.p(pts([(1950, FL + 8), (3260, FL + 8), (3560, H), (2130, H)]), d.lin(0, FL, 0, H, (0, "#ff9d58", .42), (1, "#ff9d58", 0)), filter=d.blur(34))
    # vase + olive branches in the niche, plus a stool-like plinth
    vx, vb = 750, 1712
    d.e(vx + 40, vb + 60, 330, 34, "#2a0b12", opacity=.6, filter=d.blur(16))
    d.p(f"M{vx - 210} {vb - 70}h420v150h-420Z", d.lin(vx - 210, 0, vx + 210, 0, (0, "#8c4a37"), (.7, "#dc8d62"), (1, "#f0a878"))); d.p(f"M{vx - 210} {vb - 70}h420v12h-420Z", "#ffc394", opacity=.8)
    b0 = vb - 70
    for a, L, b, c in ((-1.95, 560, -.5, "#3f4a2a"), (-1.2, 600, .5, "#59652f"), (-1.62, 700, .22, "#6d7a38"), (-.85, 430, .5, "#87904a"), (-2.3, 420, -.35, "#4a552c")):
        st, lv = branch(vx, b0 - 420, a, L, b, rng, 1.15); d.p(st, stroke="#3d2a1b", stroke_width=9); d.p(lv, c); d.p(lv, d.lin(vx - 300, 0, vx + 400, 0, (0, "#1f2a18", .5), (.6, "#d6d079", .05), (1, "#ffe09a", .55)))
    v = f"M{vx - 58} {b0 - 440}C{vx - 50} {b0 - 360} {vx - 185} {b0 - 330} {vx - 185} {b0 - 190}C{vx - 185} {b0 - 70} {vx - 110} {b0} {vx - 90} {b0}H{vx + 90}C{vx + 110} {b0} {vx + 185} {b0 - 70} {vx + 185} {b0 - 190}C{vx + 185} {b0 - 330} {vx + 50} {b0 - 360} {vx + 58} {b0 - 440}Z"
    d.p(v, d.lin(vx - 185, 0, vx + 185, 0, (0, "#5b6f70"), (.35, "#a9b9ae"), (.75, "#f3ead3"), (.92, "#fff6de"), (1, "#d9b48f")))
    d.g(clip_path=d.clip(v)); d.r(vx - 200, b0 - 60, 400, 60, "#3c4a50", opacity=.25, filter=d.blur(20))
    for y in (-250, -232, -140): d.p(f"M{vx - 200} {b0 + y}Q{vx} {b0 + y + 34} {vx + 200} {b0 + y}", stroke="#b4512f", stroke_width=9, stroke_opacity=.75)
    d.end(); d.e(vx, b0 - 440, 58, 13, "#39302b"); d.e(vx, b0 - 440, 58, 13, stroke="#fff0d4", stroke_width=5)
    for _ in range(130):
        x = rng.uniform(1700, W); y = rng.uniform(0, 1500); r = rng.uniform(1.5, 6)
        d.c(x, y, r, "#fff2c4", opacity=rng.uniform(.15, .75), filter=d.blur(1.5) if r > 3.5 else "none")
    d.vignette(.5, "#2a0a12"); d.grain(.14); return d

# -------------------------------------------------------------- 05 Buğu
def bugu():
    d = Doc("Maze Buğu", "Yağmurlu gecede buğulu cama parmakla çizilmiş işaret"); rng = random.Random(14)
    d.bg(d.lin(0, 0, 0, H, (0, "#0d1330"), (.5, "#24245a"), (.8, "#4a2a5e"), (1, "#1c1534")))
    def lights(seed, blur, op, rmul):
        q = random.Random(seed); d.g(filter=d.blur(blur), opacity=op)
        for _ in range(150):
            x = q.uniform(-100, W + 100); y = min(H + 60, max(-60, q.gauss(1240, 380))); r = q.uniform(34, 125) * rmul * (.6 + .5 * abs(y - 900) / 900)
            c = q.choice(["#ffb347", "#ff8a3c", "#ffd27a", "#ff4f5e", "#ff5fa2", "#4fd6e0", "#6d8bff", "#ffe9c0", "#ffb347"])
            d.c(x, y, r, c, opacity=q.uniform(.25, .7)); d.c(x, y, r * .96, stroke=mix(c, "#ffffff", .5), stroke_width=r * .06, stroke_opacity=.45)
        d.end()
    lights(4, 7, 1, 1)
    # condensation: a pale veil, wiped by the finger
    f = lambda u, v: (2310 + (u - .5) * 1180 + 9 * math.sin(v * 9 + u * 3), 960 + (v - .5) * 1180 + 9 * math.sin(u * 8 + 1))
    st = ""
    for x, y, w, h in RECTS:
        t = min(w, h) / 2; a, b = ((x + t * .8, y + t), (x + w - t * .8, y + t)) if w > h else ((x + t, y + t * .8), (x + t, y + h - t * .8))
        st += smooth([(p[0] + rng.uniform(-3, 3), p[1] + rng.uniform(-3, 3)) for p in (f(a[0] + (b[0] - a[0]) * i / 6, a[1] + (b[1] - a[1]) * i / 6) for i in range(7))])
    drips = []
    for u, v, L in ((.03, .97, 420), (.21, .86, 250), (.45, .985, 560), (.60, .975, 180), (.83, .985, 360), (.97, .98, 240), (.36, .71, 150), (.72, .70, 210), (.30, .69, 90)):
        x, y = f(u, v); w = rng.uniform(13, 21); drips.append((x, y, L, w))
    dp = [smooth([(x + math.sin(i * 1.3 + x) * 5, y + L * i / 6) for i in range(7)]) for x, y, L, w in drips]
    runs = []
    for _ in range(26):
        x = rng.uniform(0, W); y = rng.uniform(-300, 900); L = rng.uniform(400, 1500)
        if 1650 < x < 2960: continue
        runs.append((smooth([(x + math.sin(i * .9 + x) * 12, y + L * i / 9) for i in range(10)]), rng.uniform(9, 20), x + math.sin(9 * .9 + x) * 12, y + L))
    paint = lambda c, extra=0: "".join([f'<path d="{st}" fill="none" stroke="{c}" stroke-width="{54 + extra}" stroke-linecap="round" stroke-linejoin="round"/>'] +
            [f'<path d="{p}" fill="none" stroke="{c}" stroke-width="{n(q[3] + extra * .5)}" stroke-linecap="round"/>' for p, q in zip(dp, drips)] + [f'<path d="{p}" fill="none" stroke="{c}" stroke-width="{n(w + extra * .5)}" stroke-linecap="round"/>' for p, w, _, _ in runs])
    fog = d.mask(f'<rect width="{W}" height="{H}" fill="#fff"/><g filter="{d.blur(3)}">{paint("#000")}</g>')
    d.g(mask=fog)
    d.bg(d.lin(0, 0, 0, H, (0, "#7c8bb8", .62), (.55, "#b9a4c4", .60), (1, "#8d7fa8", .66)))
    lights(4, 60, .55, 1.5)
    fn = d.filt('<feTurbulence type="fractalNoise" baseFrequency=".35" numOctaves="2" seed="3"/><feColorMatrix values="0 0 0 0 1 0 0 0 0 1 0 0 0 0 1 0 0 2.4 0 -1.1"/>')
    d.add(f'<rect width="{W}" height="{H}" filter="{fn}" opacity=".20"/>')
    d.end()
    edge = d.mask(f'{paint("#fff", 13)}<g>{paint("#000", 0)}</g>'); d.bg("#eef2ff", mask=edge, opacity=.34)
    def drop(x, y, r, el=1.12):
        d.e(x + r * .1, y + r * .22, r, r * el, "#0a0a24", opacity=.4)
        d.e(x, y, r, r * el, d.box("l", (0, "#ffcf94"), (.35, "#c77b8f"), (.7, "#3a3470"), (1, "#121436"), a='x1=".3" y1="1" x2=".6" y2="0"'))
        d.e(x, y, r, r * el, d.box("r", (.6, "#fff", 0), (.93, "#e9edff", .45), (1, "#fff", .75)), opacity=.8)
        d.e(x - r * .34, y - r * .46, r * .22, r * .15, "#fff", opacity=.95)
        if r > 12: d.e(x + r * .25, y + r * .62, r * .36, r * .13, "#ffe2b0", opacity=.7)
    for x, y, L, w in drips: drop(x + math.sin(6 * 1.3 + x) * 5, y + L, w * .85, 1.35)
    for p, w, x, y in runs: drop(x, y, w * 1.05, 1.35)
    pl = []
    for _ in range(1500):
        r = 3 + 26 * rng.random() ** 5; x, y = rng.uniform(0, W), rng.uniform(0, H)
        if 1660 < x < 2960 and 310 < y < 1610 and r > 7: continue
        if any((x - a) ** 2 + (y - b) ** 2 < (r + c + 3) ** 2 for a, b, c in pl if c > 9): continue
        pl.append((x, y, r)); drop(x, y, r, rng.uniform(1, 1.2))
    d.vignette(.55, "#060818"); return d

# ---------------------------------------------------------------- 06 Tren
def pine(d, x, y, h, c, snow, rng):
    d.r(x - h * .025, y - h * .1, h * .05, h * .12, "#1a1530")
    for i in range(6):
        t = i / 6; w = h * (.075 + .21 * t); y0 = y - h * (1 - t * .86); y1 = y0 + h * .27
        d.p(f"M{n(x)} {n(y0)}Q{n(x + w * .35)} {n(y0 + (y1 - y0) * .65)} {n(x + w)} {n(y1)}Q{n(x)} {n(y1 + h * .035)} {n(x - w)} {n(y1)}Q{n(x - w * .35)} {n(y0 + (y1 - y0) * .65)} {n(x)} {n(y0)}Z", c)
        d.p(f"M{n(x)} {n(y0)}Q{n(x - w * .35)} {n(y0 + (y1 - y0) * .65)} {n(x - w)} {n(y1)}Q{n(x - w * .45)} {n(y1 - h * .05)} {n(x - w * .1)} {n(y1 - h * .055)}Q{n(x + w * .1)} {n(y0 + (y1 - y0) * .5)} {n(x)} {n(y0)}Z", snow, opacity=.85)

def tren():
    d = Doc("Maze Kış Treni", "Karlı vadide taş viyadükten geçen gece treni ve kar labirenti"); rng = random.Random(11)
    d.bg(d.lin(0, 0, 0, 1400, (0, "#0c1440"), (.45, "#2b3a86"), (.8, "#7a77bd"), (1, "#c9a7cd")))
    for _ in range(420):
        y = rng.uniform(0, 1000) * rng.random() ** .5; d.c(rng.uniform(0, W), y, rng.uniform(1, 3.6), "#fff", opacity=rng.uniform(.3, 1) * (1 - y / 1100))
    mx, my = 3060, 380; d.c(mx, my, 700, d.rad(mx, my, 700, (0, "#e8ecff", .55), (.25, "#b9c2ff", .22), (1, "#9aa6ff", 0))); d.c(mx, my, 128, "#fbf7ea")
    for a, b, r in ((-40, -30, 26), (30, 24, 36), (52, -46, 17), (-22, 58, 20)): d.c(mx + a, my + b, r, "#dcd8d6", opacity=.65)
    def range_(seed, y, amp, sc, k, lit, sh, snowline):
        r = random.Random(seed); x = -200; P = []
        while x < W + 200: P.append((x, y - r.uniform(.45, 1) * amp)); x += r.uniform(.5, .9) * sc; P.append((x, y - r.uniform(0, .25) * amp)); x += r.uniform(.4, .8) * sc
        fine = []
        for a, b in zip(P, P[1:]):
            for i in range(6): t = i / 6; fine.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + (r.uniform(-1, 1) * amp * .035 if i else 0)))
        d.p(pts(fine + [(W + 200, H), (-200, H)]), d.lin(0, y - amp, 0, y + 200, (0, sh), (1, mix(sh, "#a99ad0", .6))))
        for i in range(0, len(P) - 1, 2):                # moonlit right faces
            a, b = P[i], P[i + 1]; ln = fine[i * 6:i * 6 + 7]; back = []
            for j in range(7): t = j / 6; back.append((a[0] + (b[0] - a[0]) * t * .35 + r.uniform(-1, 1) * sc * .035, a[1] + (y + 120 - a[1]) * t))
            d.p(pts(ln + [(b[0], y + 120)] + back[::-1]), d.lin(0, y - amp, 0, y + 120, (0, lit), (1, mix(lit, "#a99ad0", .8))))
    range_(3, 1130, 640, 560, 0, "#aeb6ee", "#4c559f", 0); d.r(-100, 1010, W + 200, 160, "#c3b2dc", opacity=.5, filter=d.blur(60))
    range_(9, 1240, 380, 380, 0, "#d3d3fa", "#5d62ac", 0); d.r(-100, 1120, W + 200, 200, "#d8c0de", opacity=.55, filter=d.blur(70))
    xs = np.linspace(-50, W + 50, 80)
    y = 1270 + fbm1(5, xs, 900, 3) * 36
    for j in range(150):
        x = rng.uniform(0, W); pine(d, x, float(np.interp(x, xs, y)) + 25, rng.uniform(70, 150), "#4b5296", "#a5abe2", rng)
    d.p(pts(list(zip(xs, y)) + [(W + 50, H), (-50, H)]), d.lin(0, 1240, 0, 1700, (0, "#b4b4e6"), (1, "#8f96d4")))
    # viaduct
    top, dk = 1120, 58
    d.g(); span = 268
    path = f"M-50 {top}H{W + 50}V{top + dk}"
    x = W + 50
    a = [i * span - 60 for i in range(16)]
    s = f"M-60 {top}H{W + 60}V1560H-60Z"
    for x0 in a: s += f"M{x0 + 34} 1580V{top + dk + 118}A{(span - 68) / 2} {(span - 68) / 2} 0 0 1 {x0 + span - 34} {top + dk + 118}V1580Z"
    d.p(s, d.lin(0, top, 0, 1560, (0, "#544a86"), (.6, "#6f67a6"), (1, "#9a95cf")), fill_rule="evenodd")
    for x0 in a:
        r = (span - 68) / 2; d.p(f"M{x0 + 34} 1560V{top + dk + 118}A{r} {r} 0 0 1 {x0 + span - 34} {top + dk + 118}", stroke="#2f2a62", stroke_width=13); d.p(f"M{x0 + 34} 1560V{top + dk + 118}A{r} {r} 0 0 1 {x0 + 34 + r} {top + dk + 118 - r}", stroke="#cfcaf5", stroke_width=5, stroke_opacity=.55)
        for k in range(6): d.p(f"M{x0 - 32} {top + dk + 130 + k * 46}h64", stroke="#3b3570", stroke_width=3, stroke_opacity=.45)
    d.r(-60, top - 12, W + 120, 26, "#eceaff"); d.r(-60, top + 14, W + 120, 10, "#38326b", opacity=.8); d.end()
    # train, heading right
    ty = top - 14; x = 1010
    d.r(x - 10, ty - 90, 1640, 170, "#ffb255", opacity=.32, filter=d.blur(50))
    for i in range(5):
        X = x + i * 262; d.r(X, ty - 112, 250, 92, d.lin(0, ty - 112, 0, ty - 20, (0, "#c2353c"), (1, "#7c1c34")), rx=9); d.r(X, ty - 60, 250, 7, "#f4c66a"); d.p(f"M{X - 3} {ty - 108}Q{X + 125} {ty - 146} {X + 253} {ty - 108}Z", "#f2f1ff")
        for k in range(6): d.r(X + 17 + k * 37, ty - 97, 27, 32, "#ffe3a0", rx=4); d.r(X + 17 + k * 37, ty - 97, 27, 32, "#fff6d8", rx=4, opacity=.6 if rng.random() < .5 else 0)
        for k in (45, 80, 170, 205): d.c(X + k, ty - 13, 14, "#1c1736"); d.c(X + k, ty - 13, 6, "#8c86b8")
        d.r(X + 250, ty - 40, 14, 9, "#1c1736")
    X = x + 5 * 262
    d.r(X, ty - 118, 100, 98, "#7c1c34", rx=6); d.r(X + 22, ty - 100, 50, 40, "#ffe3a0", rx=4); d.r(X - 10, ty - 130, 124, 15, "#f2f1ff", rx=7)
    d.r(X + 96, ty - 92, 190, 72, d.lin(0, ty - 92, 0, ty - 20, (0, "#4a4478"), (.35, "#2b2652"), (1, "#15112f")), rx=26); d.p(f"M{X + 236} {ty - 88}l-8 -48h42l-8 48Z", "#1f1a40"); d.p(f"M{X + 140} {ty - 88}q0 -30 22 -30t22 30Z", "#e0a94c")
    for k, r in ((40, 22), (110, 27), (174, 27), (240, 19)): d.c(X + k, ty - r + 2, r, "#c2353c"); d.c(X + k, ty - r + 2, r * .72, "#1c1736"); d.c(X + k, ty - r + 2, r * .25, "#f4c66a")
    d.p(f"M{X + 270} {ty - 22}l46 24h-60Z", "#c2353c"); d.c(X + 288, ty - 62, 14, "#fff8dc")
    d.p(f"M{X + 290} {ty - 66}L{X + 1350} {ty - 190}V{ty + 60}L{X + 290} {ty - 56}Z", d.lin(X + 290, 0, X + 1350, 0, (0, "#fff0b8", .62), (1, "#fff0b8", 0)), filter=d.blur(10))
    for i in range(16):
        t = i / 15; d.c(X + 248 - t * 1250 - 14 * rng.random(), ty - 165 - 150 * t ** .7 + rng.uniform(-22, 22), 26 + 96 * t, "#eceaff", opacity=.55 * (1 - t) + .05, filter=d.blur(14))
    # foreground snowfield + snow maze
    cam = Cam(9.5, .46, 2300, cx=2480, cy=1290)
    y = 1520 + fbm1(15, xs, 1100, 3) * 30
    d.p(pts(list(zip(xs, y)) + [(W + 50, H), (-50, H)]), d.lin(0, 1480, 0, H, (0, "#c9caf4"), (.35, "#a7abe6"), (1, "#5f67b4")))
    sd, tp, g = walls(cam, 9.8, 0, 16.6, math.radians(11), .62)
    fl = pts([cam(*g(u, v), 0) for u, v in subdiv([(-.03, -.03), (1.03, -.03), (1.03, 1.03), (-.03, 1.03)], 6)])
    d.p(fl, "#ffb768", opacity=.42, filter=d.blur(60)); d.p(fl, d.lin(0, 1500, 0, 2100, (0, "#f3b183"), (1, "#e08a62")), opacity=.92)
    lamps = [(.1, .1), (.9, .1), (.1, .9), (.9, .9), (.25, .44), (.75, .25), (.75, .62), (.44, .1), (.56, .9), (.5, .5), (.25, .75), (.1, .5), (.9, .5)]
    d.g(clip_path=d.clip(fl))
    for u, v in lamps: q = cam(*g(u, v), 0); k = 2300 / (g(u, v)[1]); d.e(q[0], q[1], k * 1.25, k * .55, "#fff0b0", opacity=.85, filter=d.blur(24))
    d.end()
    for dist, q, nn, m_ in sd:
        l = max(0, nn[0] * .5 - nn[1] * .15); d.p(pts(q), d.box("l", (0, mix("#8d90d6", "#d9d8fa", l)), (1, mix("#f0a878", "#ffd39c", l)), a='x1="0" y1="0" x2="0" y2="1"'), stroke=mix("#c79ab4", "#efc9b8", l), stroke_width=.8)
    d.p(tp, d.lin(0, 1450, 0, 2100, (0, "#f4f3ff"), (1, "#ffffff")), stroke="#ffffff", stroke_width=3)
    for u, v in lamps:
        X0, Y0 = g(u, v); q = cam(X0, Y0, .35); k = 2300 / Y0; d.c(q[0], q[1], k * .32, "#ffd98a", opacity=.5, filter=d.blur(15)); d.c(q[0], q[1], k * .06, "#fffbe6")
    for x, y0, h in ((90, 1760, 520), (330, 1880, 660), (610, 1720, 400), (-20, 2100, 760), (820, 1800, 300), (3790, 1800, 560), (3620, 1690, 330), (1010, 1700, 230)): d.e(x + h * .1, y0 + 6, h * .3, h * .035, "#4b52a0", opacity=.45, filter=d.blur(12)); pine(d, x, y0, h, "#262a66", "#e6e6ff", rng)
    d.p(smooth([(-60, 2010), (500, 1960), (1000, 2070), (1500, 2170), (1700, 2250), (-60, 2250)], False) + "Z", d.lin(0, 1950, 0, 2160, (0, "#eceaff"), (1, "#a5a9e4")))
    for _ in range(620):
        r = 1.5 + 9 * rng.random() ** 3; d.c(rng.uniform(0, W), rng.uniform(0, H), r, "#fff", opacity=rng.uniform(.35, .95), filter=d.blur(3) if r > 5.5 else "none")
    d.vignette(.35, "#0a0e34"); return d

A = {"01-kapadokya": kapadokya, "02-koi": koi_pond, "03-sehir": city, "04-pencere": pencere, "05-bugu": bugu, "06-kis-treni": tren}
