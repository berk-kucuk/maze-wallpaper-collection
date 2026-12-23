"""The Monolit set: twelve dark reliefs. Same language (matte solid, one light, near-black), different form each."""
from lib import *
from scenes_dark import monolit, rounded, dense, fine_grain, hx, tohex

def area(q): return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1]))

class Look:
    """one light + one material"""
    def __init__(s, lx, ly, room, face, edge, bg="#050507", fall=1500, ang=None):
        s.lx, s.ly, s.room, s.face, s.edge, s.bg, s.fall = lx, ly, room, face, edge, bg, fall
        v = np.array([lx - W / 2, ly - H / 2]) if ang is None else np.array([math.cos(ang), math.sin(ang)])
        s.L = v / np.linalg.norm(v)
    def start(s, d):
        d.bg(s.bg); d.bg(d.rad(s.lx, s.ly, 2700, (0, s.room), (.38, mix(s.room, s.bg, .62)), (1, s.bg)))
    def fill(s, d, lift=0.0):
        hi, lo = s.face; hi = mix(hi, "#ffffff", lift * .10); lo = mix(lo, hi, lift * .25)
        return d.rad(s.lx, s.ly, 3000, (0, hi), (.22, mix(hi, lo, .42)), (.55, mix(hi, lo, .8)), (1, lo))

def relief(d, k, shapes, h=1.0, lift=0.0, gain=1.0, shadow=1.0, step=46, width=4.5, fill=None, glow=1.0):
    """shapes: [[ring, hole, ...], ...]; h scales wall height (shadow and side)."""
    m = "".join(pts(r) for s in shapes for r in s); lx, ly = k.L
    if shadow:
        for q, b, o in ((260, 90, .7), (104, 34, .75), (32, 9, .8)):
            d.p(m, "#000", opacity=o * shadow, fill_rule="evenodd", transform=f"translate({n(-lx * q * h)} {n(-ly * q * h)})", filter=d.blur(round(b * max(.35, h), 1)))
        for i in range(max(2, int(14 * h)), 0, -1): d.p(m, "#040406", fill_rule="evenodd", transform=f"translate({n(-lx * i * 2.8)} {n(-ly * i * 2.8)})")
    d.p(m, fill or k.fill(d, lift), fill_rule="evenodd"); B = {}
    for s in shapes:
        for j, r in enumerate(s):
            q = dense(r, step); sg = (1 if area(q) > 0 else -1) * (-1 if j else 1)
            for a, b in zip(q, q[1:] + q[:1]):
                tx, ty = b[0] - a[0], b[1] - a[1]; ln = math.hypot(tx, ty)
                if ln < 1e-6: continue
                if not (-60 < a[0] < W + 60 and -60 < a[1] < H + 60): continue
                f = math.exp(-(math.dist(a, (k.lx, k.ly)) / k.fall) ** 1.5)
                v = max(0, (ty * lx - tx * ly) / ln * sg) ** 1.4 * (.06 + .94 * f) * gain
                if v > .02: B.setdefault(min(24, round(v * 24)), []).append(f"M{n(a[0])} {n(a[1])}L{n(b[0])} {n(b[1])}")
    if glow:
        d.g(clip_path=d.clip(m, "evenodd")); d.g(filter=d.blur(16))
        for v, s in B.items(): d.p("".join(s), stroke=k.edge[0], stroke_width=46, stroke_opacity=min(.55, v / 24 * .6) * glow)
        d.end(); d.end()
    for v, s in B.items(): d.p("".join(s), stroke=mix(mix(k.edge[0], "#000000", .35), k.edge[1], v / 24), stroke_width=width, stroke_linecap="round", stroke_opacity=min(1, v / 24 * 1.3))

def done(d, v=.5): d.vignette(v); fine_grain(d); return d

def arc(cx, cy, r0, r1, a0, a1, cap=True):
    """thick arc with round ends"""
    m = max(6, int(abs(a1 - a0) * r1 / 22)); rm, t = (r0 + r1) / 2, (r1 - r0) / 2
    at = lambda r, a: (cx + r * math.cos(a), cy + r * math.sin(a))
    o = [at(r1, a0 + (a1 - a0) * i / m) for i in range(m + 1)]; e = at(rm, a1); s = at(rm, a0)
    o += [(e[0] + t * math.cos(a1 + math.pi * i / 24), e[1] + t * math.sin(a1 + math.pi * i / 24)) for i in range(1, 24)] if cap else []
    o += [at(r0, a1 + (a0 - a1) * i / m) for i in range(m + 1)]
    o += [(s[0] + t * math.cos(a0 + math.pi + math.pi * i / 24), s[1] + t * math.sin(a0 + math.pi + math.pi * i / 24)) for i in range(1, 24)] if cap else []
    return o

def rot(ps, a, cx, cy):
    c, s = math.cos(a), math.sin(a); return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in ps]

# 02: circular labyrinth, copper
def halka(core=None):
    d = Doc("Maze Halka", "Dairesel labirentin duvarları, bakır ışık"); rng = random.Random(4)
    k = Look(1050, 330, "#33201a", ("#3b2b27", "#0a0808"), ("#c9764a", "#ffe9d8"), "#060404", 1550); k.start(d)
    cx, cy = 2950, 1720; S = [[[(cx + 210 * math.cos(t * math.pi / 40), cy + 210 * math.sin(t * math.pi / 40)) for t in range(80)]]]
    for i in range(1, 9):
        r = 210 + i * 330; w = 150; g = 190 / (r + w / 2); c = [1.25, 1.62, 1.12, 1.50, 1.05, 1.33, 1.12, 1.28][i - 1] * math.pi
        e = c + rng.uniform(1.6, 2.4)
        S += [[arc(cx, cy, r, r + w, c + g, e - g)], [arc(cx, cy, r, r + w, e + g, c + 2 * math.pi - g)]]
        if i in (2, 5, 7):                                 # radial wall between two rings
            a = c - .22; q = [(r + w - 30, -70), (r + 360, -70), (r + 360, 70), (r + w - 30, 70)]; S.append([rot(q, a, cx, cy)])
    relief(d, k, [s for s in S if len(s[0]) > 4])
    if core: core(d, k, cx, cy)
    return done(d)

# 03: a pit of nested terraces, petrol
def kuyu():
    d = Doc("Maze Kuyu", "Karanlığa inen iç içe teraslar, petrol yeşili ışık")
    k = Look(900, 260, "#0f2a2c", ("#1f3235", "#070b0c"), ("#3fa6a0", "#e2fffa"), "#030506", 2700); d.bg(k.fill(d))
    cx, cy, a = 2360, 1190, math.radians(17)
    for i in range(10):
        w = 2350 * .80 ** i; h = w * .78; a += math.radians(3.2); x, y = cx - 34 * i, cy - 22 * i
        hole = rounded(rot([(-w, -h), (w, -h), (w, h), (-w, h)], a, x, y), w * .20, 14); outer = [(-900, -900), (W + 900, -900), (W + 900, H + 900), (-900, H + 900)]
        t = i / 9; c0, c1 = mix("#1f3235", "#05090a", t ** .7), mix("#070b0c", "#020303", t)
        # this level's floor, then the upper level's rim shadow falling on it
        d.p(pts(hole), d.rad(x + w * .45, y + h * .5, w * 1.7, (0, mix(c0, "#2b4a4c", .25 * (1 - t))), (.5, c0), (1, c1)))
        d.g(clip_path=d.clip(pts(hole)))
        for q, b, o in ((190, 80, .75), (80, 28, .75), (22, 8, .8)):
            s = .80 ** i ** .8 if i else 1
            d.p(pts(outer) + pts(hole), "#000", fill_rule="evenodd", opacity=o, transform=f"translate({n(-k.L[0] * q * s)} {n(-k.L[1] * q * s)})", filter=d.blur(round(b * s, 1)))
        d.end()
        relief(d, k, [[outer, hole]], shadow=0, fill="none", gain=1.5 - .5 * t, width=4.5 * (1 - .35 * t), glow=0, step=30)
    return done(d)

# 04: hexagonal columns, violet
def petek():
    d = Doc("Maze Petek", "Farklı yüksekliklerde altıgen sütunlar, mor ışık"); rng = random.Random(12)
    k = Look(3050, 380, "#231d3c", ("#302b49", "#09080f"), ("#7f6be0", "#f0ecff"), "#050409", 1500); k.start(d); R = 262
    lv = {0: [], 1: [], 2: [], 3: []}
    for j in range(-1, 8):
        for i in range(-1, 11):
            x, y = i * R * 1.732 + (j % 2) * R * .866 - 100, j * R * 1.5 - 60
            v = math.sin(i * .9 + j * .5) + math.cos(j * 1.1 - i * .4) + rng.uniform(-.8, .8); l = 0 if v < -.7 else 1 if v < .4 else 2 if v < 1.3 else 3
            q = [(x + (R - 13) * math.cos(math.pi / 6 + t * math.pi / 3), y + (R - 13) * math.sin(math.pi / 6 + t * math.pi / 3)) for t in range(6)]
            lv[l].append([rounded(q, 34)])
    for l in range(4): relief(d, k, lv[l], h=(.12, .4, .75, 1.15)[l], lift=(-.0, .2, .6, 1.1)[l], gain=(.35, .6, .85, 1.1)[l])
    return done(d)

# 05: flowing ridges, silver
def dalga():
    d = Doc("Maze Dalga", "Kesintisiz akan oyma sırtlar, gümüş ışık")
    k = Look(2700, 200, "#22252b", ("#33363d", "#08090a"), ("#8c97a8", "#ffffff"), "#040405", 1500, ang=-1.25); d.bg(k.bg); u = np.linspace(-200, W + 200, 90)
    f = lambda c: c + 230 * np.sin(u / 900 + c / 1300) + 120 * np.sin(u / 430 - c / 700 + 1) * np.exp(-((u - 2300) / 1100) ** 2)
    for c in np.arange(-420, H + 560, 128):                # far to near: each ridge overlaps the previous one
        t, b = f(c), f(c + 128) + 60; ring = list(zip(u, t)) + list(zip(u[::-1], b[::-1]))
        g = d.lin(0, c - 200, 0, c + 420, (0, "#2a2d34"), (.45, "#121317"), (1, "#050506"))
        d.p(smooth(list(zip(u, t))), stroke="#000", stroke_width=70, opacity=.75, filter=d.blur(26))
        d.p(pts(ring), g); top = list(zip(u, t)); B = {}
        for p, q in zip(top, top[1:]):
            s = (q[1] - p[1]) / (q[0] - p[0]); v = max(0, (.316 * s + .949) / math.hypot(1, s) - .72) / .28
            v *= .10 + .9 * math.exp(-(math.dist(p, (k.lx - 200, k.ly + 650)) / 1250) ** 2); B.setdefault(round(v * 24), []).append(f"M{n(p[0])} {n(p[1])}L{n(q[0])} {n(q[1])}")
        d.g(clip_path=d.clip(pts(ring))); d.g(filter=d.blur(20))
        for v, s in B.items(): d.p("".join(s), stroke="#7f8a9c", stroke_width=70, stroke_opacity=v / 24 * .55)
        d.end(); d.end()
        for v, s in B.items(): d.p("".join(s), stroke=mix("#30343c", "#ffffff", v / 24), stroke_width=4, stroke_linecap="round", stroke_opacity=min(1, .15 + v / 24))
    return done(d)

# 06: field of towers seen from straight above, steel blue
def kuleler():
    d = Doc("Maze Kuleler", "Tam tepeden bakılan kule alanı; merkeze doğru derinleşen perspektif"); rng = random.Random(9)
    vx, vy, Z = 2300, 1000, 3000; d.bg("#030406"); B = []; c = 330
    for i in range(-9, 8):
        for j in range(-5, 6):
            x, y = i * c, j * c; r = math.hypot(x, y); h = 260 + 1000 * min(1, r / 2300) ** 1.3 + rng.uniform(-190, 260)
            if (i, j) == (0, 0): continue    # light well in the middle
            B.append((r, x, y, c * .43, h))
    P = lambda x, y, z: (vx + x * Z / (Z - z), vy + y * Z / (Z - z))
    d.e(vx, vy, 1500, 1100, d.rad(vx, vy, 1500, (0, "#86aeea", .8), (.12, "#4672bd", .55), (.4, "#22406f", .3), (1, "#0a1424", 0), sy=.73))
    for r, x, y, s, h in sorted(B, key=lambda b: -b[0]):
        q = [(x - s, y - s), (x + s, y - s), (x + s, y + s), (x - s, y + s)]; lum = math.exp(-(r / 1050) ** 1.25)
        for (a, b), (nx, ny) in zip(zip(q, q[1:] + q[:1]), ((0, -1), (1, 0), (0, 1), (-1, 0))):
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            if nx * mx + ny * my >= 0: continue              # only sides facing the well are visible
            w = lum * (-(nx * mx + ny * my) / math.hypot(mx, my)) ** .8; Q = [P(*a, 0), P(*b, 0), P(*b, h), P(*a, h)]
            m0, m1 = P(mx, my, 0), P(mx, my, h)
            d.p(pts(Q), d.lin(*m0, *m1, (0, mix("#070a12", "#8fb8ff", w)), (.5, mix("#06080e", "#34558f", w)), (1, mix("#05070b", "#1b2c4a", w))))
        top = rounded([P(*p, h) for p in q], 10, 3); g = P(x, y, h); f = math.exp(-(math.dist(g, (3300, 200)) / 1900) ** 2)
        d.p(pts(top), mix("#0a0d14", "#222d42", f)); d.p(pts(top), stroke=mix("#141c2c", "#7ea6ee", min(1, .85 * lum + .35 * f)), stroke_width=2.6, stroke_opacity=.8)
    return done(d, .55)

# 07: one slab, the solution path cut into it and glowing from within, ember
def yarik():
    d = Doc("Maze Yarık", "Tek parça kara taş; labirentin yolu içinden kor gibi parlıyor")
    d.bg(d.rad(2500, 700, 2700, (0, "#1d1a1a"), (.5, "#0e0c0d"), (1, "#060506")))
    c = 330; P = [(-1, 5), (1, 5), (1, 3), (3, 3), (3, 6), (5, 6), (5, 4), (7, 4), (7, 1), (4, 1), (4, -1)]; Q = [(13, 2), (10, 2), (10, 4), (12, 4), (12, 6), (9, 6), (9, 8)]; T = [(1, -1), (1, 1), (2, 1)]
    f = lambda p: rot([(p[0] * c - 1650, p[1] * c - 1080)], math.radians(-12), 1700, 1130)[0]
    def line(L):
        L = [f(p) for p in L]; o = [L[0]]
        for a, b, e in zip(L, L[1:], L[2:]):
            la, le = math.dist(a, b), math.dist(e, b); r = 110; p, q = [(b[0] + (z[0] - b[0]) / l * r, b[1] + (z[1] - b[1]) / l * r) for z, l in ((a, la), (e, le))]
            o += [tuple((1 - t) ** 2 * u + 2 * t * (1 - t) * v + t * t * w for u, v, w in zip(p, b, q)) for t in np.linspace(0, 1, 9)]
        return pts(o + [L[-1]], False)
    s = line(P); s2 = line(Q) + line(T); al = s + s2; K = dict(stroke_linecap="round", stroke_linejoin="round")
    d.p(al, stroke="#ff6a2a", stroke_width=230, opacity=.10, filter=d.blur(90), **K); d.p(s, stroke="#ff7a35", stroke_width=110, opacity=.20, filter=d.blur(38), **K)
    d.p(al, stroke=d.lin(0, 0, W, 0, (0, "#3a2c28"), (.6, "#8a5c48"), (1, "#3a2c28")), stroke_width=82, **K)
    d.p(al, stroke="#090606", stroke_width=75, **K)
    hot = d.rad(2250, 1000, 1900, (0, "#ffd9a8"), (.22, "#ff9a4d"), (.55, "#b8431a"), (1, "#3a130a")); d.p(al, stroke=hot, stroke_width=42, opacity=.55, filter=d.blur(12), **K); d.p(al, stroke=hot, stroke_width=17, filter=d.blur(3), **K)
    return done(d)

# 08: staggered plates, forest
def levha():
    d = Doc("Maze Levha", "Üst üste kayan büyük levhalar, koyu yeşil ışık")
    k = Look(3250, 260, "#12251d", ("#23382f", "#070a09"), ("#4fae82", "#e8fff3"), "#030504", 1700, ang=-.75); k.start(d)
    for i in range(7):
        w, h = 3300, 1500; q = rot([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], math.radians(-33 + i * 4.2), 2450 - i * 330, 560 + i * 285)
        relief(d, k, [[rounded(q, 210, 16)]], h=.95, lift=.75 - i * .1, gain=1.1 - i * .06, step=34)
    return done(d)

# 09: the whole mark, black on black, neutral
def muhur():
    d = Doc("Maze Mühür", "İşaretin tamamı, siyah üzerine siyah kabartma"); k = Look(3300, 260, "#1d1d20", ("#1e1e21", "#0a0a0b"), ("#a6a8b8", "#ffffff"), "#050506", 2300)
    d.bg(k.fill(d, .5)); f = place(1180, 2460, 1080); R = [rounded([f(*q) for q in r], 13) for r in rings()]
    s = area(max(R, key=lambda r: abs(area(r)))) > 0        # solids share the outer ring's winding, holes run the other way
    out = [r for r in R if (area(r) > 0) == s]; hole = [r for r in R if (area(r) > 0) != s]
    out.sort(key=lambda r: -abs(area(r)))
    relief(d, k, [[out[0]] + hole] + [[r] for r in out[1:]], h=.5, lift=.8, gain=1.7, step=26, width=3.4, glow=.7); return done(d, .6)

# 10: louvres, cyan steel
def lamel():
    d = Doc("Maze Lamel", "Eğik lameller; açıklıklar ortada genişleyip ışığı bırakıyor"); d.bg("#030507"); a = math.radians(-28)
    d.bg(d.rad(2350, 1000, 1500, (0, "#7fd3e6"), (.18, "#2f8299"), (.5, "#103241"), (1, "#04090d"))); y = -2600; i = 0
    while y < 2600:
        g = 6 + 74 * math.exp(-((y - 60) / 520) ** 2); w = 168; Q = rot([(-3200, y), (3200, y), (3200, y + w), (-3200, y + w)], a, W / 2, H / 2)
        s = (math.sin(-a), math.cos(a)); p0 = rot([(0, y)], a, W / 2, H / 2)[0]; p1 = rot([(0, y + w)], a, W / 2, H / 2)[0]
        d.p(pts(Q), d.lin(*p0, *p1, (0, "#1d2a33"), (.16, "#141d24"), (.7, "#0a0f13"), (1, "#050709")))
        for off, c, sw in ((2, "#dff8ff", 4), (w - 2, "#5fb9cf", 2.5)):
            l = rot([(-3200, y + off), (3200, y + off)], a, W / 2, H / 2); v = math.exp(-((y - 60) / 800) ** 2) if off > 9 else .25 + .75 * math.exp(-((y - 60) / 900) ** 2)
            d.p(pts(l, False), stroke=d.rad(2350, 1000, 1700, (0, c, v), (.5, c, v * .35), (1, c, .03)), stroke_width=sw)
        y += w + g
    return done(d, .6)

# 11: stacked cubes, rose
def kupler():
    d = Doc("Maze Küpler", "İzometrik küp yığını, gül kurusu ışık"); rng = random.Random(6); S = 250; d.bg("#050304"); c30, s30 = S * .866, S * .5
    iso = lambda x, y, z: (2050 + (x - y) * c30, 1330 + (x + y) * s30 - z * S); H_ = {}
    for x in range(-13, 10):
        for y in range(-13, 10): H_[x, y] = max(-3, min(4, round(-.36 * (x + y) * .5 + 1.5 * math.sin(x * .75) * math.cos(y * .65) + rng.uniform(-.75, .75))))
    for x, y in sorted(H_, key=lambda q: (q[0] + q[1])):
        z = H_[x, y]; g = iso(x + .5, y + .5, z)
        if not (-400 < g[0] < W + 400 and -500 < g[1] < H + 900): continue
        f = math.exp(-(math.dist(g, (2900, 520)) / 1350) ** 1.6); m = .5
        T = [iso(x, y, z), iso(x + 1, y, z), iso(x + 1, y + 1, z), iso(x, y + 1, z)]; b = z - 9
        ao = lambda dx, dy: max(0, H_.get((x + dx, y + dy), -3) - z)
        lz, rz = max(-6, H_.get((x, y + 1), z - 2)), max(-6, H_.get((x + 1, y), z - 2))
        for A_, B_, col, nz in ((T[3], T[2], "#3a2029", lz), (T[2], T[1], "#7d4453", rz)):
            hgt = (z - nz) * S
            if hgt <= 0: continue
            c = mix("#070506", col, f); d.p(pts([A_, B_, (B_[0], B_[1] + hgt), (A_[0], A_[1] + hgt)]), d.lin(0, min(A_[1], B_[1]), 0, max(A_[1], B_[1]) + hgt, (0, c), (1, mix(c, "#040303", .8))))
        dk = .22 * min(2, ao(-1, 0)) + .22 * min(2, ao(0, -1)); d.p(pts(T), mix(mix("#0d090b", "#4c2b36", f), "#050304", dk))
        d.p(pts([T[3], T[2], T[1]], False), stroke=mix("#1c1216", "#ffd9e0", f * .85), stroke_width=3.2, stroke_linejoin="round", stroke_opacity=.25 + .75 * f)
    return done(d, .6)

# 12: truchet arcs, indigo
def kivrim(core=None):
    d = Doc("Maze Kıvrım", "Çeyrek yaylardan örülmüş, kıvrılarak akan duvarlar"); rng = random.Random(31)
    k = Look(1000, 380, "#171c3d", ("#272c4c", "#07080f"), ("#5a6be0", "#eef0ff"), "#030409", 1650); k.start(d); C = 620; t = 105; segs = {}
    for i in range(-1, 8):
        for j in range(-1, 5):
            x, y = i * C - 260, j * C - 330; m = lambda a, b: (2 * i + a, 2 * j + b); N_, E_, S_, W_ = m(1, 0), m(2, 1), m(1, 2), m(0, 1); h = math.pi / 2
            A = [((x, y), 0, h, E_ and N_, W_), ((x + C, y + C), 2 * h, 3 * h, S_, E_)] if rng.random() < .5 else [((x + C, y), h, 2 * h, E_, N_), ((x, y + C), 3 * h, 4 * h, W_, S_)]
            A = [(c, a0, a1) for c, a0, a1, *_ in A]
            for c, a0, a1 in A:
                p = [(c[0] + C / 2 * math.cos(a0 + (a1 - a0) * q / 14), c[1] + C / 2 * math.sin(a0 + (a1 - a0) * q / 14)) for q in range(15)]
                segs[len(segs)] = p
    key = lambda p: (round(p[0]), round(p[1])); left = list(segs.values()); chains = []
    while left:
        ch = left.pop(); go = True
        while go:
            go = False
            for q in left:
                if key(q[0]) == key(ch[-1]): ch = ch + q[1:]
                elif key(q[-1]) == key(ch[-1]): ch = ch + q[::-1][1:]
                elif key(q[-1]) == key(ch[0]): ch = q[:-1] + ch
                elif key(q[0]) == key(ch[0]): ch = q[::-1][:-1] + ch
                else: continue
                left.remove(q); go = True; break
        chains.append(ch)
    sh = []
    for ch in chains:
        cl = key(ch[0]) == key(ch[-1]); m = len(ch); L_, R_ = [], []
        if cl: ch = ch[:-1]; m -= 1
        for i in range(m):
            a, b = (ch[i - 1], ch[(i + 1) % m]) if cl else (ch[max(0, i - 1)], ch[min(m - 1, i + 1)]); l = math.dist(a, b) or 1; nx, ny = -(b[1] - a[1]) / l, (b[0] - a[0]) / l
            L_.append((ch[i][0] + nx * t, ch[i][1] + ny * t)); R_.append((ch[i][0] - nx * t, ch[i][1] - ny * t))
        sh.append(sorted([L_, R_], key=lambda r: -abs(area(r))) if cl else [L_ + R_[::-1]])
    relief(d, k, sh, h=.9)
    if core: core(d, k, [tuple(np.mean(s[1], 0)) for s in sh if len(s) == 2 and abs(area(s[0])) < 1.2e6])
    return done(d)

SET = {"01-monolit": monolit, "02-halka": halka, "03-kuyu": kuyu, "04-petek": petek, "05-dalga": dalga, "06-kuleler": kuleler, "07-yarik": yarik,
       "08-levha": levha, "09-muhur": muhur, "10-lamel": lamel, "11-kupler": kupler, "12-kivrim": kivrim}
