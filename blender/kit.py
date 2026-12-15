"""Küçük prosedürel modelleme kiti. Oyun koordinatları: x sağ, y yukarı, z kameraya doğru."""
import bpy, math, random
import numpy as np
from mathutils import Matrix, Vector

def lin(h):
    h = h.lstrip('#')
    if len(h) == 3: h = ''.join(q * 2 for q in h)
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i+2], 16) / 255
        out.append(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)
    return tuple(out)

def mul(c, f): return tuple(min(1, x * f) for x in c)
def mix(a, b, t): return tuple(a[i] * (1 - t) + b[i] * t for i in range(3))
_c = {}
def C(c):
    if isinstance(c, str):
        if c not in _c: _c[c] = lin(c)
        return _c[c]
    return c

def T(x=0, y=0, z=0): return Matrix.Translation((x, y, z))
def RY(deg): return Matrix.Rotation(math.radians(deg), 4, 'Y')
def RX(deg): return Matrix.Rotation(math.radians(deg), 4, 'X')
def RZ(deg): return Matrix.Rotation(math.radians(deg), 4, 'Z')
def SC(x, y=None, z=None):
    y = x if y is None else y; z = x if z is None else z
    return Matrix.Diagonal((x, y, z, 1))

class Geo:
    def __init__(s, seed=1):
        s.V = []; s.F = []; s.N = []; s.K = []; s.M = []
        s.stack = [Matrix.Identity(4)]; s.mat = 0; s.rng = random.Random(seed)
        s.jit = .05; s.colliders = []
    # --- matris yığını
    def push(s, *ms):
        m = s.stack[-1].copy()
        for k in ms: m = m @ k
        s.stack.append(m); return s
    def pop(s): s.stack.pop()
    def __enter__(s): return s
    def __exit__(s, *a): s.pop()
    def at(s, x=0, y=0, z=0, ry=0): return s.push(T(x, y, z), RY(ry))
    # --- yüz ekleme: pts ve normaller yerel uzayda
    def faces(s, pts, faces, norms=None, col='#fff', mat=None):
        m = s.stack[-1]; r3 = m.to_3x3(); nm = r3.inverted().transposed() if abs(r3.determinant()) > 1e-9 else r3
        flip = r3.determinant() < 0
        base = len(s.V); j = 1 + s.rng.uniform(-s.jit, s.jit)
        s.V.extend((m @ Vector(p))[:] for p in pts)
        fn = callable(col); cc = None if fn else mul(C(col), j)
        for fi, f in enumerate(faces):
            if norms is None:
                a, b, c = (Vector(pts[f[0]]), Vector(pts[f[1]]), Vector(pts[f[2]]))
                n = (b - a).cross(c - a)
                if n.length < 1e-10 and len(f) > 3: n = (c - a).cross(Vector(pts[f[3]]) - a)
                ns = [n] * len(f)
            else: ns = [Vector(q) for q in norms[fi]]
            ns = [(nm @ q).normalized()[:] for q in ns]
            ks = [mul(C(col(Vector(pts[i]), fi)), j) if fn else cc for i in f]
            idx = [base + i for i in f]
            if flip: idx.reverse(); ns.reverse(); ks.reverse()
            s.F.append(idx); s.N.append(ns); s.K.append(ks); s.M.append(s.mat if mat is None else mat)
    # --- ilkel şekiller
    def box(s, x, y, z, sx, sy, sz, col='#fff', b=.05, seg=1.4, mat=None):
        """Merkezi (x,z), tabanı y olan yuvarlatılmış kutu."""
        h = (sx / 2, sy / 2, sz / 2); b = min(b, min(h) * .95)
        def ax(hh):
            if b <= 0: 
                n = max(1, int(round(2 * hh / seg))); return [-hh + 2 * hh * i / n for i in range(n + 1)]
            n = max(1, int(round(2 * hh / seg))); i0 = hh - b
            return [-hh] + [-i0 + 2 * i0 * i / n for i in range(n + 1)] + [hh]
        A = [ax(q) for q in h]; pts = []; fs = []; ns = []; idx = {}
        def vert(p):
            if p in idx: return idx[p]
            q = [max(-(h[i] - b), min(h[i] - b, p[i])) for i in range(3)]
            d = Vector([p[i] - q[i] for i in range(3)])
            if b > 0 and d.length > 1e-9: d = d.normalized(); w = [q[i] + b * d[i] for i in range(3)]
            else: w = p
            idx[p] = (len(pts), tuple(d)); pts.append((x + w[0], y + h[1] + w[1], z + w[2])); return idx[p]
        for a in range(3):
            u, v = (a + 1) % 3, (a + 2) % 3
            for sg in (-1, 1):
                if a == 1 and sg == -1 and y <= .001: continue
                for i in range(len(A[u]) - 1):
                    for k in range(len(A[v]) - 1):
                        q = []
                        for (ii, kk) in ((i, k), (i + 1, k), (i + 1, k + 1), (i, k + 1)):
                            p = [0, 0, 0]; p[a] = sg * h[a]; p[u] = A[u][ii]; p[v] = A[v][kk]; q.append(vert(tuple(p)))
                        if sg < 0: q.reverse()
                        fs.append([w[0] for w in q]); n0 = [0, 0, 0]; n0[a] = sg
                        ns.append([w[1] if b > 0 else tuple(n0) for w in q])
        s.faces(pts, fs, ns, col, mat)
    def lathe(s, prof, col='#fff', n=12, soft=False, x=0, y=0, z=0, mat=None, a0=0, a1=360, r=1):
        """prof: [(yarıçap, y)] aşağıdan yukarı."""
        full = abs(a1 - a0) >= 360; pts = []; fs = []; ns = []; m = len(prof); nn = n if full else n + 1
        sn = []
        for i in range(m - 1):
            dr = prof[i+1][0] - prof[i][0]; dy = prof[i+1][1] - prof[i][1]; l = math.hypot(dr, dy) or 1
            sn.append((dy / l, -dr / l))
        def vn(i):
            a = sn[max(0, i - 1)]; b_ = sn[min(m - 2, i)]; q = (a[0] + b_[0], a[1] + b_[1]); l = math.hypot(*q) or 1
            return (q[0] / l, q[1] / l)
        ang = [math.radians(a0 + (a1 - a0) * k / n) for k in range(nn)]
        for (rr, yy) in prof:
            for a in ang: pts.append((x + rr * r * math.cos(a), y + yy, z + rr * r * math.sin(a)))
        for i in range(m - 1):
            na, nb = (vn(i), vn(i + 1)) if soft else (sn[i], sn[i])
            for k in range(n):
                k2 = (k + 1) % nn; A, B = ang[k], ang[k2]
                q = [i * nn + k, (i + 1) * nn + k, (i + 1) * nn + k2, i * nn + k2]
                qn = [(na[0] * math.cos(A), na[1], na[0] * math.sin(A)), (nb[0] * math.cos(A), nb[1], nb[0] * math.sin(A)),
                      (nb[0] * math.cos(B), nb[1], nb[0] * math.sin(B)), (na[0] * math.cos(B), na[1], na[0] * math.sin(B))]
                if prof[i][0] < 1e-6: q.pop(3); qn.pop(3)
                elif prof[i+1][0] < 1e-6: q.pop(2); qn.pop(2)
                fs.append(q); ns.append(qn)
        s.faces(pts, fs, ns, col, mat)
    def cyl(s, x, y, z, r0, r1, h, col='#fff', n=10, cap=True, b=0, mat=None):
        p = [(r0, 0)]
        if b: p += [(r1, h - b), (r1 - b, h)]
        else: p += [(r1, h)]
        if cap: p.append((0, h))
        s.lathe(p, col, n, False, x, y, z, mat)
    def tube(s, a, b, r, col='#fff', n=6, r2=None, mat=None, cap=True):
        a, b = Vector(a), Vector(b); d = b - a; L = d.length
        if L < 1e-6: return
        q = Vector((0, 1, 0)).rotation_difference(d).to_matrix().to_4x4()
        with s.push(Matrix.Translation(a), q):
            p = [(r, 0), (r if r2 is None else r2, L)]
            if cap: p = [(0, 0)] + p + [(0, L)]
            s.lathe(p, col, n, False, mat=mat)
    def ball(s, x, y, z, rx, ry=None, rz=None, col='#fff', n=14, m=9, mat=None, lo=-90, hi=90):
        ry = rx if ry is None else ry; rz = rx if rz is None else rz
        pts = []; fs = []; ns = []; P = []
        for i in range(m + 1):
            t = math.radians(lo + (hi - lo) * i / m); cy, cr = math.sin(t), math.cos(t)
            for k in range(n):
                a = 2 * math.pi * k / n; u = (cr * math.cos(a), cy, cr * math.sin(a)); P.append(u)
                pts.append((x + rx * u[0], y + ry * u[1], z + rz * u[2]))
        def nn(i): u = P[i]; return (u[0] / rx, u[1] / ry, u[2] / rz)
        for i in range(m):
            for k in range(n):
                k2 = (k + 1) % n; q = [i * n + k, (i + 1) * n + k, (i + 1) * n + k2, i * n + k2]
                if i == 0 and lo <= -90: q.pop(3)
                elif i == m - 1 and hi >= 90: q.pop(2)
                fs.append(q); ns.append([nn(w) for w in q])
        if callable(col):
            c0 = col; col = lambda p, fi: c0(Vector(((p.x - x) / rx, (p.y - y) / ry, (p.z - z) / rz)), fi)
        s.faces(pts, fs, ns, col, mat)
    def quad(s, a, b, c, d, col='#fff', nu=1, nv=1, two=False, mat=None):
        a, b, c, d = map(Vector, (a, b, c, d)); pts = []; fs = []
        for j in range(nv + 1):
            for i in range(nu + 1):
                u, v = i / nu, j / nv; pts.append(tuple((a * (1-u) + b * u) * (1-v) + (d * (1-u) + c * u) * v))
        for j in range(nv):
            for i in range(nu):
                q = [j*(nu+1)+i, j*(nu+1)+i+1, (j+1)*(nu+1)+i+1, (j+1)*(nu+1)+i]; fs.append(q)
                if two: fs.append(q[::-1])
        s.faces(pts, fs, None, col, mat)
    def torus(s, x, y, z, R, r, col='#fff', n=16, m=6, mat=None):
        pts = []; fs = []; ns = []
        for i in range(n):
            a = 2*math.pi*i/n
            for k in range(m):
                b = 2*math.pi*k/m; pts.append((x+(R+r*math.cos(b))*math.cos(a), y+r*math.sin(b), z+(R+r*math.cos(b))*math.sin(a)))
        for i in range(n):
            for k in range(m):
                i2, k2 = (i+1) % n, (k+1) % m; q = [(i,k),(i,k2),(i2,k2),(i2,k)]
                fs.append([a_*m+b_ for a_, b_ in q])
                ns.append([(math.cos(2*math.pi*b_/m)*math.cos(2*math.pi*a_/n), math.sin(2*math.pi*b_/m), math.cos(2*math.pi*b_/m)*math.sin(2*math.pi*a_/n)) for a_, b_ in q])
        s.faces(pts, fs, ns, col, mat)
    def text(s, txt, x, y, z, size, col='#fff', depth=.03, mat=None, maxw=None):
        """+z yönüne bakan, (x,y) merkezli kabartma yazı."""
        cu = bpy.data.curves.new('t', 'FONT'); cu.body = txt; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.resolution_u = 2; cu.offset = size * .018
        ob = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(ob)
        bpy.context.view_layer.update(); me = ob.to_mesh(); vs = [v.co[:] for v in me.vertices]; fs = [list(p.vertices) for p in me.polygons]
        ob.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.curves.remove(cu)
        if not vs: return
        w = max(v[0] for v in vs) - min(v[0] for v in vs); k = min(1, maxw / w) if maxw else 1
        s.faces([(x + v[0]*k, y + v[1]*k, z + depth) for v in vs], fs, [[(0, 0, 1)] * len(f) for f in fs], col, mat)
    # --- mimari parçalar
    def tile_roof(s, x, y, z, w, d, rise, col='#c2573a', over=.25, rib=.34, hip=False):
        """Sırtı x boyunca giden kiremit çatı."""
        W = w + over * 2; D = d / 2 + over; n = max(3, int(W / rib)); st = W / n; c = C(col)
        for sg in (1, -1):
            pts = []; fs = []; ns = []; rows = 4
            for j in range(rows + 1):
                t = j / rows; zz = sg * D * (1 - t); yy = rise * t
                for i in range(n * 2 + 1):
                    up = .07 if i % 2 else 0
                    pts.append((x - W/2 + st/2 * i, y + yy + up, z + zz))
            L = math.hypot(D, rise)
            for j in range(rows):
                for i in range(n * 2):
                    q = [j*(2*n+1)+i, j*(2*n+1)+i+1, (j+1)*(2*n+1)+i+1, (j+1)*(2*n+1)+i]
                    if sg < 0: q.reverse()
                    fs.append(q)
            cols = [mul(c, s.rng.uniform(.82, 1.14)) for _ in fs]
            s.faces(pts, fs, None, lambda p, fi: cols[fi])
        s.tube((x - W/2, y + rise + .05, z), (x + W/2, y + rise + .05, z), .1, mul(c, .9), 6)
        for sg in (1, -1):
            xx = x + sg * (w / 2); q = [(xx, y, z + d/2), (xx, y, z - d/2), (xx, y + rise * (d/2)/D, z)]
            s.faces(q if sg > 0 else q[::-1], [[0, 1, 2]], None, mul(c, 1.15))
    def awning(s, x, y, z, w, d, drop, c1, c2, stripe=.42):
        """z'den +z'ye doğru inen, dilimli kenarlı çizgili tente."""
        n = max(3, int(round(w / stripe))); n += (n % 2 == 0); st = w / n
        for i in range(n):
            x0 = x - w/2 + st*i; x1 = x0 + st; c = c1 if i % 2 == 0 else c2; k = 4
            prev = None
            for j in range(k + 1):
                t = j / k; yy = y - drop * (t ** 1.35); zz = z + d * t; cur = ((x0, yy, zz), (x1, yy, zz))
                if prev: s.quad(prev[0], cur[0], cur[1], prev[1], c, two=True)
                prev = cur
            yb = y - drop; zz = z + d; pts = [(x0, yb, zz), (x1, yb, zz)] + [(x1 - st * (.5 - .5*math.cos(math.pi*a/5)), yb - .12 - .12*math.sin(math.pi*a/5), zz + .02) for a in range(6)]
            f = [0, *range(2, 8)][::1]; f = [0] + list(range(7, 1, -1)) + [1]
            s.faces(pts, [f, f[::-1]], None, c)
        s.tube((x - w/2, y - drop, z + d), (x + w/2, y - drop, z + d), .03, '#6b4a33', 5)
        for sg in (-1, 1): s.tube((x + sg*(w/2 - .04), y - drop, z + d), (x + sg*(w/2 - .04), y - drop - .35, z), .025, '#6b4a33', 5)
    def arch(s, x, y, z, w, h, t, depth, col, n=8):
        """İki ayak + yarım daire kemer. w: iç açıklık, h: iç tepe yüksekliği."""
        r = w / 2; leg = h - r
        for sg in (-1, 1): s.box(x + sg * (r + t/2), y, z, t, leg, depth, col, .03)
        for i in range(n):
            a0, a1 = math.pi * i / n, math.pi * (i + 1) / n; R = r + t; zz = depth / 2
            p = lambda a, rr, q: (x + rr * math.cos(a), y + leg + rr * math.sin(a), z + q)
            c = col if i % 2 else mul(C(col), .86)
            s.quad(p(a0, r, zz), p(a0, R, zz), p(a1, R, zz), p(a1, r, zz), c); s.quad(p(a1, r, -zz), p(a1, R, -zz), p(a0, R, -zz), p(a0, r, -zz), c)
            s.quad(p(a0, R, zz), p(a0, R, -zz), p(a1, R, -zz), p(a1, R, zz), c); s.quad(p(a0, r, -zz), p(a0, r, zz), p(a1, r, zz), p(a1, r, -zz), c)
    # --- çarpışma kutusu / silindiri (yerel uzayda)
    def solid(s, x, z, sx, sz, h=3, y=0):
        m = s.stack[-1]; p = [(m @ Vector((x + a*sx/2, 0, z + b*sz/2))) for a, b in ((-1,-1),(1,-1),(1,1),(-1,1))]
        s.colliders.append({'p': [[q.x, q.z] for q in p], 'h': h, 'y': y})
    def solid_cyl(s, x, z, r, h=3, n=10):
        m = s.stack[-1]; s.colliders.append({'p': [[(m @ Vector((x + r*math.cos(2*math.pi*i/n), 0, z + r*math.sin(2*math.pi*i/n)))).x, (m @ Vector((x + r*math.cos(2*math.pi*i/n), 0, z + r*math.sin(2*math.pi*i/n)))).z] for i in range(n)], 'h': h, 'y': 0})

# ---------------------------------------------------------------- Blender'a dök
def b3(p): return (p[0], -p[2], p[1])

def to_object(g, name, sel=None, cols=None, alpha=None, origin=(0, 0, 0), mats=None, coll=None):
    fi = range(len(g.F)) if sel is None else sel
    remap = {}; seen = set(); vs = []; fs = []; ns = []; ks = []; mi = []
    off = getattr(g, 'loop_start', None)
    for f in fi:
        q = []
        sig = frozenset(g.F[f]); tw = sig in seen; seen.add(sig)
        for v0 in g.F[f]:
            v = v0; 
            if tw: remap.pop(v, None)
            if v not in remap:
                remap[v] = len(vs); p = g.V[v]; vs.append(b3((p[0]-origin[0], p[1]-origin[1], p[2]-origin[2])))
            q.append(remap[v])
        fs.append(q); ns.extend(b3(n) for n in g.N[f]); mi.append(g.M[f])
        if cols is None: ks.extend((*k, 1.0) for k in g.K[f])
        else: ks.extend(cols[g.loop_start[f]:g.loop_start[f] + len(g.F[f])].tolist())
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs)
    ca = me.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER'); ca.data.foreach_set('color', np.array(ks, dtype=np.float32).ravel())
    used = sorted(set(mi)); 
    if mats:
        for u in used: me.materials.append(mats[u])
        me.polygons.foreach_set('material_index', [used.index(q) for q in mi])
    me.polygons.foreach_set('use_smooth', [True] * len(fs))
    me.normals_split_custom_set(ns); me.update()
    ob = bpy.data.objects.new(name, me); (coll or bpy.context.scene.collection).objects.link(ob); ob.location = b3(origin)
    return ob

def index_loops(g):
    g.loop_start = []; n = 0
    for f in g.F: g.loop_start.append(n); n += len(f)
    g.nloops = n

def wipe():
    for c in (bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.curves, bpy.data.cameras, bpy.data.images):
        for o in list(c):
            if c is bpy.data.images and o.name == 'Render Result': continue
            c.remove(o)

def material(name, color=(1, 1, 1), metal=0, rough=.8, emit=0, alpha=1, vcol=True):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough; b.inputs['Alpha'].default_value = alpha
    if vcol:
        a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Color'; nt.links.new(a.outputs[0], b.inputs['Base Color'])
        if emit: nt.links.new(a.outputs[0], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = emit
    return m

def bake(ob, kind, samples=48, dist=2.2):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = samples; sc.cycles.use_denoising = False
    try:
        pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'METAL'; pr.get_devices()
        for d in pr.devices: d.use = True
        sc.cycles.device = 'GPU'
    except Exception as e: print('gpu yok', e)
    if sc.world is None: sc.world = bpy.data.worlds.new('w')
    sc.world.light_settings.distance = dist
    me = ob.data; nm = 'bake_' + kind
    at = me.color_attributes.new(nm, 'FLOAT_COLOR', 'CORNER'); me.color_attributes.active_color = at
    for o in bpy.context.view_layer.objects: o.select_set(False)
    ob.select_set(True); bpy.context.view_layer.objects.active = ob
    sc.render.bake.target = 'VERTEX_COLORS'
    if kind == 'AO': bpy.ops.object.bake(type='AO')
    else:
        sc.render.bake.use_pass_direct = True; sc.render.bake.use_pass_indirect = False; sc.render.bake.use_pass_color = False
        bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT'})
    out = np.zeros(len(me.loops) * 4, dtype=np.float32); me.color_attributes[nm].data.foreach_get('color', out)
    out = out.reshape(-1, 4)[:, :3].mean(axis=1); me.color_attributes.remove(me.color_attributes[nm]); return out

def export(path, objs, **kw):
    for o in bpy.context.view_layer.objects: o.select_set(False)
    for o in objs: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_apply=False, export_animations=False,
        export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True, export_yup=True, export_extras=True, export_texcoords=False, export_materials='EXPORT', **kw)
