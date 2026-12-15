"""Overslept: bütün modeller. Köşe rengi kanalları: R = gölgelenme (AO), G = vurgu rengi, B = parlak."""
import sys, os, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import importlib, kit, levels; importlib.reload(kit); importlib.reload(levels)
from kit import *
wipe(); t0 = time.time(); OUT = os.path.join(HERE, '..', 'web'); FONT = bpy.data.fonts.load(os.path.join(OUT, 'assets', 'fonts', 'PollerOne.ttf'), check_existing=True)
B, A, G_ = (1., 0., 0.), (1., 1., 0.), (1., 0., 1.)  # taş, vurgu, ışıltı
H = .5; OBJ = []; FOOT = []
MAT = [material('m')]

def foot_box(x, z, w, d, ry=0): FOOT.append(dict(x=x, z=z, w=w, d=d, ry=ry))
def foot_cyl(x, z, r): FOOT.append(dict(x=x, z=z, r=r))
def letter(g, txt, x, y, z, size, depth, col, flat=False):
    cu = bpy.data.curves.new('t', 'FONT'); cu.font = FONT; cu.body = txt; cu.size = size; cu.align_x = 'CENTER'; cu.extrude = depth / 2; cu.bevel_depth = 0 if flat else .035; cu.bevel_resolution = 1; cu.resolution_u = 5
    ob = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(ob); bpy.context.view_layer.update(); me = ob.to_mesh(); vs = [v.co[:] for v in me.vertices]; fs = [list(p.vertices) for p in me.polygons]; ob.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.curves.remove(cu)
    if flat: g.faces([(x + v[0], y, z - v[1]) for v in vs], fs, [[(0, 1, 0)] * len(f) for f in fs], col)
    else: g.faces([(x + v[0], y + v[1], z + v[2]) for v in vs], fs, None, col)
    return (min(v[0] for v in vs), max(v[0] for v in vs))

# ---------------------------------------------------------------- gözlemevi parçaları
def obelisk(g, w, h, **_):
    g.box(0, 0, 0, w * 1.5, .3, w * 1.5, B, .05); g.box(0, .3, 0, w * 1.2, .22, w * 1.2, A, .03)
    a, b, y = w / 2, w * .34, h - w * .75
    for k in range(4):
        with g.push(RY(90 * k)): g.quad((-a, .5, a), (a, .5, a), (b, y, b), (-b, y, b), B, 1, 8); g.faces([(-b, y, b), (b, y, b), (0, h, 0)], [[0, 1, 2]], None, A)
    foot_box(0, 0, w * 1.5, w * 1.5)
def tower(g, w, h, **_):
    g.box(0, 0, 0, w * 1.22, .34, w * 1.22, B, .05); g.box(0, .3, 0, w, h - 1.3, w, B, .04, .8); g.box(0, h - 1.1, 0, w * 1.24, .2, w * 1.24, A, .03)
    for sx in (-1, 1):
        for sz in (-1, 1): g.box(sx * w * .46, h - .92, sz * w * .46, w * .26, .5, w * .26, B, .02)
    g.box(0, h - .92, 0, w * .9, .12, w * .9, B, 0); g.lathe([(w * .5, 0), (w * .46, .24), (w * .28, .48), (0, .62)], A, 18, True, y=h - .62)
    for k in range(4):
        with g.push(RY(90 * k)): g.box(0, 1.0, w / 2 - .015, w * .24, .9, .06, A, 0); g.box(0, h - 2.2, w / 2 - .015, w * .24, .5, .06, A, 0)
    foot_box(0, 0, w * 1.22, w * 1.22)
def column(g, r, h, **_):
    g.lathe([(r * 1.35, 0), (r * 1.35, .22), (r * 1.15, .32)], B, 28); g.lathe([(r, .3), (r * .9, h - .6)], B, 28); g.lathe([(r * .9, h - .62), (r * 1.16, h - .42), (r * 1.25, h - .34)], A, 28); g.box(0, h - .34, 0, r * 2.7, .34, r * 2.7, B, .04)
    for y in (.9, h - 1.0): g.lathe([(r * .99, y), (r * .985, y + .12)], A, 28)
    foot_cyl(0, 0, r * 1.35)
def dome(g, r, h, **_): g.lathe([(r * 1.12, 0), (r * 1.12, .26), (r, .3), (r, h * .5)], B, 30); g.lathe([(r * 1.04, h * .5), (r * 1.04, h * .5 + .12)], A, 30); g.ball(0, h * .5 + .1, 0, r * .98, r * .8, r * .98, B, 30, 9, lo=0); g.lathe([(.1, 0), (.06, .2), (0, .42)], A, 10, True, y=h * .5 + r * .78); foot_cyl(0, 0, r * 1.12)
def poplar(g, r, h, **_): g.cyl(0, 0, 0, .1, .09, .6, B, 8); g.lathe([(0, .4), (r * .8, .62), (r, 1.0), (r * .82, h * .6), (r * .4, h * .86), (0, h)], A, 16, True); foot_cyl(0, 0, r * .5)
def arch_wall(g, x, w, h, t, ow):
    """Tek gözlü kemer dilimi; w genişlik, ow açıklık."""
    r = ow / 2; leg = h - r - .75; n = 14; side = (w - ow) / 2
    for s in (-1, 1): g.box(x + s * (ow / 2 + side / 2), 0, 0, side, leg, t, B, 0, .8); g.box(x + s * (ow / 2 + side / 2), 0, 0, side + .12, .26, t + .14, B, .03); g.box(x + s * (ow / 2 + side / 2), leg - .1, 0, side + .1, .14, t + .1, A, .02)
    top = h - .3
    for i in range(n):
        a0, a1 = math.pi * i / n, math.pi * (i + 1) / n; p0, p1 = (x + r * math.cos(a0), leg + r * math.sin(a0)), (x + r * math.cos(a1), leg + r * math.sin(a1))
        for z, rev in ((t / 2, False), (-t / 2, True)):
            q = [(p0[0], p0[1], z), (p0[0], top, z), (p1[0], top, z), (p1[0], p1[1], z)]; g.quad(*(q if not rev else q[::-1]), B, 1, 2)
        g.quad((*p0, -t / 2), (*p0, t / 2), (*p1, t / 2), (*p1, -t / 2), B)
    for s in (-1, 1):
        xa, xb = sorted((x + s * ow / 2, x + s * w / 2)); g.quad((xa, leg, t/2), (xb, leg, t/2), (xb, top, t/2), (xa, top, t/2), B); g.quad((xb, leg, -t/2), (xa, leg, -t/2), (xa, top, -t/2), (xb, top, -t/2), B)
        q = [(x + s*w/2, leg, t/2), (x + s*w/2, leg, -t/2), (x + s*w/2, top, -t/2), (x + s*w/2, top, t/2)]; g.quad(*(q if s > 0 else q[::-1]), B)
    for s in (-1, 1): foot_box(x + s * (ow / 2 + side / 2), 0, side + .1, t + .1)
def arcade(g, n, w, h, t, **_):
    s = w / n
    for i in range(n): arch_wall(g, -w / 2 + s * (i + .5), s, h, t, s * .62)
    g.box(0, h - .3, 0, w + .3, .18, t + .3, A, .03); g.box(0, h - .12, 0, w + .1, .2, t + .1, B, .03)
def arch(g, w, h, t, **_): arch_wall(g, 0, w, h, t, w * .56); g.box(0, h - .3, 0, w + .3, .2, t + .3, A, .03); g.box(0, h - .1, 0, w * .7, .22, t, B, .03)
def beam(g, l, h, **_):
    for s in (-1, 1): g.box(s * (l / 2 - .5), 0, 0, 1.0, .26, 1.2, B, .04); g.box(s * (l / 2 - .5), .24, 0, .72, h - .9, .9, B, .04, .8); g.box(s * (l / 2 - .5), h - .72, 0, .9, .14, 1.1, A, .02); foot_box(s * (l / 2 - .5), 0, 1.0, 1.2)
    g.box(0, h - .6, 0, l + .5, .6, 1.3, B, .05, 1); g.box(0, h - .4, 0, l + .54, .12, 1.34, A, 0)
def canopy(g, r, h, **_):
    g.cyl(0, 0, 0, .34, .3, .16, B, 18); g.cyl(0, .1, 0, .09, .07, h - .3, B, 10)
    for i in range(16): # dilimli şemsiye
        a0, a1 = 2*math.pi*i/16, 2*math.pi*(i+1)/16; c = A if i % 2 else B; p = lambda a, q, y: (q*math.cos(a), y, q*math.sin(a))
        g.faces([p(a0, r, h - .5), p(a0, r*.6, h - .18), p(a1, r*.6, h - .18), p(a1, r, h - .5), (0, h, 0)], [[0, 1, 2, 3], [1, 4, 2]], None, c); g.faces([p(a0, r, h - .5), p(a1, r, h - .5), (0, h - .3, 0)], [[0, 1, 2]], None, c)
    g.ball(0, h, 0, .1, col=A, n=10, m=6); foot_cyl(0, 0, .34)
def ring(g, R, r, **_):
    cy = R + .55; n = 56
    pts = []; fs = []; sec = [(-1, -1), (-1, 1), (1, 1), (1, -1)]
    for k in range(n):
        a0, a1 = 2*math.pi*k/n, 2*math.pi*(k+1)/n
        def q(a, rr, z): return (rr*math.cos(a), cy + rr*math.sin(a), z)
        Ri, Ro, z = R - r, R + r, .5; c = A if k % 7 == 0 else B
        g.quad(q(a0, Ri, z), q(a0, Ro, z), q(a1, Ro, z), q(a1, Ri, z), c); g.quad(q(a1, Ri, -z), q(a1, Ro, -z), q(a0, Ro, -z), q(a0, Ri, -z), c); g.quad(q(a0, Ro, z), q(a0, Ro, -z), q(a1, Ro, -z), q(a1, Ro, z), c); g.quad(q(a0, Ri, -z), q(a0, Ri, z), q(a1, Ri, z), q(a1, Ri, -z), c)
    g.box(0, 0, 0, 2.6, .34, 1.7, B, .05); g.box(0, .3, 0, 1.9, .34, 1.3, A, .04); foot_box(0, 0, 2.6, 1.7)
def plinth(g, w, h, **_): g.box(0, 0, 0, w * 1.2, .24, w * 1.2, B, .04); g.box(0, .2, 0, w, h - .9, w, B, .04); g.box(0, h - .74, 0, w * 1.16, .14, w * 1.16, A, .02); g.ball(0, h - .1, 0, w * .46, col=B, n=22, m=14); foot_box(0, 0, w * 1.2, w * 1.2)
def mast(g, h, **_): g.lathe([(.75, 0), (.75, .24), (.42, .34), (.3, h - .3), (.42, h - .2), (.42, h - .02)], B, 22); g.lathe([(.36, .7), (.355, .84)], A, 22); foot_cyl(0, 0, .75)
def frame(g, l, h, **_):
    for s in (-1, 1):
        for q in (-1, 1): g.tube((s*l/2, 0, q*1.5), (s*l/2, h, 0), .17, B, 10, .14); g.cyl(s*l/2, 0, q*1.5, .36, .34, .2, A, 14); foot_cyl(s*l/2, q*1.5, .36)
        g.tube((s*l/2, h*.42, -.87), (s*l/2, h*.42, .87), .09, A, 8)
    g.tube((-l/2 - .4, h, 0), (l/2 + .4, h, 0), .17, B, 10); [g.ball(s*(l/2 + .4), h, 0, .25, col=A, n=14, m=9) for s in (-1, 1)]
def stair(g, l, h, t, **_):
    n = 16; st = l / n
    for i in range(n): hh = h * (i + 1) / n; g.box(-l/2 + st*(i + .5), 0, 0, st + .002, hh, t, B, 0, .8)
    for s in (-1, 1): # küpeşte
        for i in range(n): y0, y1 = h*(i + 1)/n, h*(i + 2)/n if i < n - 1 else h; g.tube((-l/2 + st*(i + .2), h*(i+.9)/n + .16, s*t/2), (-l/2 + st*(i + 1.2), h*(i + 1.9)/n + .16, s*t/2), .07, A, 6)
    g.box(l/2 + .42, 0, 0, .86, h + .06, t + .3, B, .04, .8); g.box(l/2 + .42, h + .02, 0, 1.0, .2, t + .46, A, .03); g.lathe([(.5, 0), (.42, .3), (0, .62)], B, 16, True, x=l/2 + .42, y=h + .2); foot_box(.2, 0, l + 1.2, t + .2)
def quad(g, r, h, **_): # Jantar Mantar kadranı: çeyrek halka duvar
    n = 12
    for i in range(n):
        a0, a1 = math.radians(180 + 90*i/n), math.radians(180 + 90*(i+1)/n); p = lambda a, q, y: (q*math.cos(a), y, q*math.sin(a)); Ri, Ro = r - .3, r + .3; hh = h * (.45 + .55 * (i + 1) / n)
        g.quad(p(a1, Ri, 0), p(a0, Ri, 0), p(a0, Ri, hh), p(a1, Ri, hh), B); g.quad(p(a0, Ro, 0), p(a1, Ro, 0), p(a1, Ro, hh), p(a0, Ro, hh), B); g.quad(p(a0, Ri, hh), p(a0, Ro, hh), p(a1, Ro, hh), p(a1, Ri, hh), A if i % 2 else B)
        for a, f in ((a0, 1), (a1, -1)): q = [p(a, Ri, 0), p(a, Ro, 0), p(a, Ro, hh), p(a, Ri, hh)]; g.quad(*(q if f > 0 else q[::-1]), B)
        m = (a0 + a1)/2; foot_cyl(r*math.cos(m), r*math.sin(m), .36)
def clock(g, w, h, **_):
    g.box(0, 0, 0, w * 1.25, .4, w * 1.25, B, .06); g.box(0, .34, 0, w, h - 2.6, w, B, .05, .8); g.box(0, h - 2.4, 0, w * 1.2, .24, w * 1.2, A, .03); g.box(0, h - 2.16, 0, w, 1.3, w, B, .04)
    for k in range(4):
        with g.push(RY(90*k), T(0, h - 1.5, w/2 + .01), RX(90)): g.lathe([(w*.4, 0), (w*.4, .08), (w*.35, .08)], A, 28); g.lathe([(w*.35, .05), (0, .05)], B, 28); g.box(0, .06, -w*.12, .1, .05, w*.28, A, 0); g.box(0, .06, -w*.1, .13, .05, w*.2, A, 0)
        with g.push(RY(90*k)): g.box(0, 1.1, w/2 - .01, w*.2, 1.1, .06, A, 0)
    for k in range(4):
        with g.push(RY(90*k)): a = w*.62; g.faces([(-a, h - .86, a), (a, h - .86, a), (0, h + .5, 0)], [[0, 1, 2]], None, A)
    g.ball(0, h + .55, 0, .17, col=B, n=12, m=8); foot_box(0, 0, w * 1.25, w * 1.25)
PRIM = dict(obelisk=obelisk, tower=tower, column=column, dome=dome, poplar=poplar, arcade=arcade, arch=arch, beam=beam, canopy=canopy, ring=ring, plinth=plinth, mast=mast, frame=frame, stair=stair, quad=quad, clock=clock)

# ---------------------------------------------------------------- pişir ve nesneye çevir
def finish(g, name, ao=1.6, floor=True, samples=64, origin=(0, 0, 0)):
    if floor: n0 = len(g.F); g.quad((-12, -.001, 12), (12, -.001, 12), (12, -.001, -12), (-12, -.001, -12), B)
    index_loops(g); ob = to_object(g, 'b', mats=MAT); bpy.context.view_layer.update(); a = bake(ob, 'AO', samples, ao); bpy.data.objects.remove(ob)
    K = np.array([k for f in g.K for k in f], dtype=np.float32); K[:, 0] = np.clip(a * 1.06, 0, 1); out = np.concatenate([K, np.ones((len(K), 1))], axis=1)
    sel = range(n0) if floor else None; o_ = to_object(g, name, sel, out, origin=origin, mats=MAT); o_.hide_render = True; OBJ.append(o_); return o_

def plate(seed=0):
    """Güneş saatinin gövdesi: kadran + altında basamaklı, ucu sivrilen taş."""
    g = Geo(3); g.jit = 0; R = 8.2
    # üst yüz: AO almaması için ince halkalar
    rr = [0, .6, 1.2, 1.8, 2.4, 3, 3.6, 4.2, 4.8, 5.4, 6, 6.6, 7.2, 7.8, R - .06]
    for a, b in zip(rr, rr[1:]): g.lathe([(b, 0), (a, 0)], B, 72)
    g.lathe([(R, -.07), (R - .06, 0)], B, 72); g.lathe([(R, -.5), (R, -.07)], B, 72); g.lathe([(R + .16, -.72), (R + .16, -.5), (R, -.5)], A, 72); g.lathe([(R - .35, -1.15), (R - .35, -.72), (R + .16, -.72)], B, 72)
    W = 7.45  # kule gövdesi: geceye doğru iner
    g.lathe([(W, -1.75), (W + .12, -1.5), (R - .35, -1.15)], B, 72)
    for y0, y1 in ((-1.75, -6.1), (-6.5, -11.5), (-11.9, -17), (-17, -40)): g.lathe([(W, y1), (W, y0)], B, 72)
    for y in (-6.1, -11.5): g.lathe([(W, y - .4), (W + .3, y - .32), (W + .3, y - .08), (W, y)], A, 72)
    for k in range(36): # korniş dişleri
        with g.push(RY(10 * k), T(0, -1.5, W + .2)): g.box(0, 0, 0, .42, .5, .42, B, .03)
    def niche(a, y, w, h, c):
        n = 7; r = w / 2; P = [(-r, 0), (r, 0)] + [(r * math.cos(math.pi*i/n), h - r + r * math.sin(math.pi*i/n)) for i in range(n + 1)]
        with g.push(RY(a), T(0, y, W + .03)): g.faces([(x, q, 0) for x, q in P], [list(range(len(P)))], [[(0, 0, 1)] * len(P)], c); g.box(0, -.16, .06, w + .3, .16, .22, B, .02)
    for k in range(24): niche(15 * k + 7.5, -4.9, .8, 2.3, G_ if k % 24 in (1, 22, 12) else A)
    for k in range(24): niche(15 * k, -10.0, .62, 1.5, G_ if k % 24 in (2, 20, 23, 9) else A)
    return g
g = plate(); finish(g, 'plate', 1.2, False)
g = Geo(4); g.jit = 0; R = 8.2  # kakma çizgiler
g.lathe([(7.72, .006), (7.62, .006)], A, 96); g.lathe([(6.55, .006), (6.5, .006)], A, 96)
for k in range(72):
    with g.push(RY(5 * k)): L = .95 if k % 6 == 0 else (.5 if k % 3 == 0 else .26); w = .09 if k % 6 == 0 else .045; g.quad((-w/2, .007, 7.62), (w/2, .007, 7.62), (w/2, .007, 7.62 - L), (-w/2, .007, 7.62 - L), A)
finish(g, 'ticks', .1, False, 4)

out = []
for i, lv in enumerate(levels.LEVELS):
    g = Geo(20 + i); g.jit = 0; FOOT.clear(); feet = []
    for p in lv['p']:
        FOOT.clear(); kw = {k: v for k, v in p.items() if k not in ('k', 'x', 'z', 'ry')}; ry = p.get('ry', 0); a = math.radians(ry)
        with g.at(p['x'], 0, p['z'], ry): PRIM[p['k']](g, **kw)
        for f in FOOT: f = dict(f); x, z = f['x'], f['z']; f['x'] = p['x'] + x*math.cos(a) + z*math.sin(a); f['z'] = p['z'] - x*math.sin(a) + z*math.cos(a); ('ry' in f) and f.__setitem__('ry', a); feet.append({k: round(v, 4) for k, v in f.items()})
    finish(g, f'L{i+1}'); d = {k: v for k, v in lv.items() if k != 'p'}; d['feet'] = feet; out.append(d)
json.dump(out, open(os.path.join(OUT, 'src', 'levels.json'), 'w'))

# ---------------------------------------------------------------- ana kadran: harfler ve rakamlar
def word(txt, z, size, gap):
    ws = []; tmp = []
    for ch in txt: g = Geo(1); g.jit = 0; a, b = letter(g, ch, 0, 0, 0, size, .95, B); tmp.append((ch, a, b)); ws.append(b - a)
    x = -(sum(ws) + gap * (len(txt) - 1)) / 2
    for k, (ch, a, b) in enumerate(tmp): g = Geo(1); g.jit = 0; letter(g, ch, 0, 0, 0, size, .95, B); cx = x - a + 0; finish(g, f'T{"" if z < 0 else "b"}{k}', 1.0, True, 48); OBJ[-1].location = b3((cx, 0, z)); x += ws[k] + gap
word('OVER', -1.9, 3.5, .2); word('SLEPT', 1.9, 3.5, .16)
for i, n in enumerate(('I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII')):
    a = math.radians(30 * (i + 1)); g = Geo(1); g.jit = 0; letter(g, n, 0, 0, .34, 1.0, 0, A, True); o_ = finish(g, f'N{i+1}', .1, False, 4); o_.location = b3((6.95 * math.sin(a), .012, -6.95 * math.cos(a)))

# ---------------------------------------------------------------- gece parçası
g = Geo(1); g.jit = 0 # gövde: damla; ucu shader ile bükülüyor
g.lathe([(0, 0), (.26, .0), (.4, .06), (.46, .2), (.45, .36), (.38, .54), (.28, .72), (.19, .9), (.12, 1.08), (.07, 1.24), (0, 1.38)], B, 28, True); finish(g, 'body', .1, False, 4)
g = Geo(1); g.jit = 0
def star3(g, R, r, t, col):
    P = [(math.sin(math.pi*k/5)*(R if k % 2 == 0 else r), math.cos(math.pi*k/5)*(R if k % 2 == 0 else r)) for k in range(10)]
    for s in (1, -1):
        for k in range(10): a, b = P[k], P[(k+1) % 10]; q = [(0, 0, s*t), (b[0], b[1], 0), (a[0], a[1], 0)]; g.faces(q if s > 0 else q[::-1], [[0, 1, 2]], None, col)
star3(g, .42, .2, .16, G_); finish(g, 'star', .1, False, 4)
g = Geo(1); g.jit = 0; g.lathe([(1.02, 0), (1.02, .1), (.92, .14), (.82, .1), (.82, 0)], A, 44); [g.push(RY(30*k), T(0, .1, .92)) and (g.box(0, 0, 0, .1, .09, .22, B, .01), g.pop()) for k in range(12)]; finish(g, 'hatch', .2, False, 16)
# hareketli gölge verenler
g = Geo(1); g.jit = 0; l, w = 10.4, 1.9
g.box(0, -.16, 0, 1.0, .32, 1.0, A, .04); g.box(0, -.1, 0, l, .2, .24, B, .03)
for s in (-1, 1):
    for k in range(4): g.box(s*(1.5 + k*1.12), -.07, 0, .98, .14, w, B if k % 2 else A, .02)
finish(g, 'rotor', .8, False, 48)
g = Geo(1); g.jit = 0
for (x, y, z, r) in ((0, 0, 0, 1.0), (-.95, -.12, .1, .72), (.95, -.1, -.05, .76), (.2, .1, .62, .7), (-.3, .05, -.6, .68)): g.ball(x, y, z, r, r*.74, r, B, 24, 14)
finish(g, 'cloud', .9, False, 48)
g = Geo(1); g.jit = 0; g.ball(0, 0, 0, 1.35, col=lambda p, f: A if abs(p.y) < .16 else B, n=40, m=26); g.lathe([(.3, 1.25), (.3, 1.4), (.12, 1.5)], A, 16); g.tube((0, 1.4, 0), (0, 4.0, 0), .045, B, 8); finish(g, 'bob', .5, False, 48)
for o_ in OBJ: o_.hide_render = False
bpy.context.view_layer.update(); export(os.path.join(OUT, 'assets', 'raw', 'overslept.glb'), OBJ)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'overslept.blend'))
print('TAMAM', len(OBJ), sum(len(p.vertices) - 2 for o_ in OBJ for p in o_.data.polygons), round(time.time() - t0, 1), 'sn')
