"""Malhas em numpy: formas prontas, tubos esculpidos (loft), escultura por campos (SDF) e quebra de Voronoi."""
from .base import *
# materiais (o número vai para o desenho em glsl/mundo.glsl)
MAT = dict(liso=0, tecido=1, pele=2, cabelo=3, metal=4, concreto=5, tijolo=6, reboco=7, asfalto=8, grama=9, terra=10, areia=11, rocha=12, madeira=13, vidro=14, telha=15, folha=16, imagem=17, azulejo=18, cristal=19, lava=20, agua=21, luz=22, neve=23,
    miolo=24, janela=25, calcada=26, couro=27, borracha=28, pintura=29, boneco=30, folhagem=31, capim=32, fachada=33)
class Malha:
    """v posição, n normal, f triângulos, r coordenada da textura, c cor+aux (0-1), m material, g grupo (linha de contorno entre grupos), b ossos, w pesos."""
    def __init__(s, v, f, n=None, r=None, c=(.8, .8, .8), mat="liso", aux=0.0, g=1, osso=0, duro=False):
        s.v = np.asarray(v, "f4").reshape(-1, 3); s.f = np.asarray(f, "i4").reshape(-1, 3)
        if duro: s.r = None if r is None else np.asarray(r, "f4")[s.f.reshape(-1)]; s.v = s.v[s.f.reshape(-1)]; s.f = np.arange(len(s.v), dtype="i4").reshape(-1, 3); n = None
        else: s.r = None if r is None else np.asarray(r, "f4")
        k = len(s.v); s.n = s.normais() if n is None else np.asarray(n, "f4"); s.r = s.v.copy() if s.r is None else s.r
        c = np.asarray(cor(c) if isinstance(c, str) else c, "f4"); s.c = np.empty((k, 4), "f4"); s.c[:, :3] = c[..., :3]; s.c[:, 3] = aux
        s.m = np.full(k, MAT[mat] if isinstance(mat, str) else mat, "f4"); s.g = np.full(k, g, "f4"); s.b = np.zeros((k, 4), "u2"); s.b[:, 0] = osso; s.w = np.zeros((k, 4), "f4"); s.w[:, 0] = 1
    CAMPOS = ("v", "n", "r", "c", "m", "g", "b", "w")
    def normais(s):
        a, b, c = s.v[s.f[:, 0]], s.v[s.f[:, 1]], s.v[s.f[:, 2]]; fn = np.cross(b - a, c - a); N = np.zeros_like(s.v)
        for k in range(3): np.add.at(N, s.f[:, k], fn)
        return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    def copia(s): o = Malha.__new__(Malha); [setattr(o, k, getattr(s, k).copy()) for k in s.CAMPOS + ("f",)]; return o
    def move(s, p=(0, 0, 0), R=None, e=1.0, ref=False):
        """Move/gira/escala. ref=True leva a textura junto (use para objeto copiado em vários lugares)."""
        o = s.copia(); e = np.asarray(e, "f4") * np.ones(3, "f4"); o.v = o.v * e; o.n = o.n / e
        if R is not None: R = np.asarray(R, "f4"); o.v = o.v @ R.T; o.n = o.n @ R.T
        o.v = (o.v + np.asarray(p, "f4")).astype("f4"); o.n = (o.n / np.maximum(np.linalg.norm(o.n, axis=1, keepdims=True), 1e-9)).astype("f4")
        if e[0] * e[1] * e[2] < 0: o.f = o.f[:, ::-1].copy()
        if not ref: q = (np.abs(s.r - s.v) < 1e-5).all(1); o.r = np.where(q[:, None], o.v, s.r).astype("f4")
        return o
    def pinta(s, c=None, mat=None, aux=None, g=None, osso=None):
        if c is not None: s.c[:, :3] = np.asarray(cor(c) if isinstance(c, str) else c, "f4")[..., :3]
        if mat is not None: s.m[:] = MAT[mat] if isinstance(mat, str) else mat
        if aux is not None: s.c[:, 3] = aux
        if g is not None: s.g[:] = g
        if osso is not None: s.b[:] = 0; s.b[:, 0] = osso; s.w[:] = 0; s.w[:, 0] = 1
        return s
    def pesos(s, ossos, W):
        """W (n, k): os 4 maiores ficam."""
        W = np.asarray(W, "f4"); k = min(4, W.shape[1]); i = np.argsort(-W, 1)[:, :k]; w = np.take_along_axis(W, i, 1); s.b[:] = 0; s.w[:] = 0; s.b[:, :k] = np.asarray(ossos, "u2")[i]; s.w[:, :k] = w / np.maximum(w.sum(1, keepdims=True), 1e-9); return s
    def caixa_(s): return s.v.min(0), s.v.max(0)
def junta(ms):
    ms = [m for m in ms if m is not None and len(m.v)]; o = Malha.__new__(Malha)
    for k in Malha.CAMPOS: setattr(o, k, np.concatenate([getattr(m, k) for m in ms]))
    d = np.cumsum([0] + [len(m.v) for m in ms[:-1]]); o.f = np.concatenate([m.f + i for m, i in zip(ms, d)]).astype("i4"); return o
# ---- formas
def caixa(t=(1, 1, 1), p=(0, 0, 0), chanfro=0.0, **k):
    """Caixa com medidas totais t e centro p; chanfro arredonda as quinas."""
    t = np.array(t, float) / 2
    if chanfro <= 0:
        V, N, F = [], [], []
        for ax in range(3):
            for s in (-1, 1):
                u, w = (ax + 1) % 3, (ax + 2) % 3; q = []
                for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): e = np.zeros(3); e[ax], e[u], e[w] = s, a, b; q.append(e * t)
                i = len(V); V += q; n = np.zeros(3); n[ax] = s; N += [n] * 4; F += [[i, i + 1, i + 2], [i, i + 2, i + 3]] if s > 0 else [[i, i + 2, i + 1], [i, i + 3, i + 2]]
        return Malha(np.array(V) + p, F, np.array(N), **k)
    c = min(chanfro, *(t * .98)); V, N, F = [], [], []; idx = {}
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                s = np.array([sx, sy, sz])
                for ax in range(3): e = (t - c) * s; e[ax] = t[ax] * s[ax]; n = np.zeros(3); n[ax] = s[ax]; idx[(sx, sy, sz, ax)] = len(V); V.append(e); N.append(n * .86 + s * .18)
    def quad(a, b, c_, d):
        va, vb, vc = (np.array(V[i]) for i in (a, b, c_)); n = np.cross(vb - va, vc - va); F.extend([[a, b, c_], [a, c_, d]] if n @ (va + vc) > 0 else [[a, c_, b], [a, d, c_]])
    for ax in range(3):
        u, w = (ax + 1) % 3, (ax + 2) % 3
        for s in (-1, 1):
            q = []
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): e = [0] * 3; e[ax], e[u], e[w] = s, a, b; q.append(idx[(*e, ax)])
            quad(*q)
        for a in (-1, 1):
            for b in (-1, 1): e0, e1 = [0] * 3, [0] * 3; e0[ax], e1[ax] = -1, 1; e0[u] = e1[u] = a; e0[w] = e1[w] = b; quad(idx[(*e0, u)], idx[(*e1, u)], idx[(*e1, w)], idx[(*e0, w)])
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1): a, b, c_ = (idx[(sx, sy, sz, i)] for i in range(3)); F.append([a, b, c_] if sx * sy * sz > 0 else [a, c_, b])
    N = np.array(N); return Malha(np.array(V) + p, F, N / np.linalg.norm(N, axis=1, keepdims=True), **k)
def loft(centros, raios, seg=12, forma=2.0, R=None, fecha=True, suaviza=True, **k):
    """Pele por anéis. centros (n,3); raios (n,2)=(largura,fundura) meia-medida; forma 2=elipse, 4=quase caixa, 1.3=losango. R: matriz por anel (colunas: lado, fundo, eixo)."""
    C = np.asarray(centros, float); Ra = np.asarray(raios, float); Ra = np.stack([Ra, Ra], 1) if Ra.ndim == 1 else Ra; n = len(C); a = np.linspace(0, 2 * PI, seg, endpoint=False); ca, sa = np.cos(a), np.sin(a); fo = np.broadcast_to(np.asarray(forma, float), (n,))
    if R is None:
        T = np.gradient(C, axis=0); R = []; y = np.array([0, 1.0, 0])
        for t in T: M = base_z(t, y); y = M[:, 1]; R.append(M)
    V = []
    for i in range(n): q = 2 / fo[i]; x = np.sign(ca) * np.abs(ca) ** q * Ra[i, 0]; y = np.sign(sa) * np.abs(sa) ** q * Ra[i, 1]; V.append(C[i] + np.outer(x, R[i][:, 0]) + np.outer(y, R[i][:, 1]))
    V = np.concatenate(V); i, j = np.meshgrid(np.arange(n - 1), np.arange(seg), indexing="ij"); a0 = i * seg + j; b0 = i * seg + (j + 1) % seg; F = np.concatenate([np.stack([a0, b0, b0 + seg], -1).reshape(-1, 3), np.stack([a0, b0 + seg, a0 + seg], -1).reshape(-1, 3)])
    if fecha: m = len(V); V = np.concatenate([V, C[:1], C[-1:]]); j = np.arange(seg); F = np.concatenate([F, np.stack([np.full(seg, m), (j + 1) % seg, j], -1), np.stack([np.full(seg, m + 1), (n - 1) * seg + j, (n - 1) * seg + (j + 1) % seg], -1)])
    return Malha(V, F, duro=not suaviza, **k)
def tubo(pts, r, seg=8, **k): pts = np.asarray(pts, float); r = np.asarray(r, float); return loft(pts, r if r.ndim == 2 else np.broadcast_to(r, (len(pts),)), seg, **k)
def cilindro(r=.5, h=1.0, p=(0, 0, 0), seg=20, r2=None, chanfro=0.0, **k):
    r2 = r if r2 is None else r2; c = min(chanfro, h / 2.1, r * .9); z = [0, 0, h, h] if c <= 0 else [0, 0, c, h - c, h, h]; R = [0, r, r2, 0] if c <= 0 else [0, r - c, r, r2, r2 - c, 0]; V = np.array([[q * math.cos(a), q * math.sin(a), y] for q, y in zip(R, z) for a in np.linspace(0, 2 * PI, seg, endpoint=False)]); m = len(z)
    F = [t for i in range(m - 1) for j in range(seg) for t in ((i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg), (i * seg + j, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j))]
    o = Malha(V, F); fn = np.cross(o.v[o.f[:, 1]] - o.v[o.f[:, 0]], o.v[o.f[:, 2]] - o.v[o.f[:, 0]]); A = np.linalg.norm(fn, axis=1); ok = A > 1e-10; F = o.f[ok]; fn = fn[ok] / A[ok, None]
    lado = np.abs(fn[:, 2]) < .7; P = []
    for sel in (lado, ~lado):
        if sel.any(): P.append(Malha(V + np.asarray(p), F[sel], **k))
    for q in P: u, inv = np.unique(q.f, return_inverse=True); [setattr(q, a, getattr(q, a)[u]) for a in Malha.CAMPOS]; q.f = inv.reshape(-1, 3).astype("i4"); q.n = q.normais()
    return junta(P)
def esfera(r=.5, p=(0, 0, 0), det=2, **k):
    f = (1 + 5 ** .5) / 2; V = [(-1, f, 0), (1, f, 0), (-1, -f, 0), (1, -f, 0), (0, -1, f), (0, 1, f), (0, -1, -f), (0, 1, -f), (f, 0, -1), (f, 0, 1), (-f, 0, -1), (-f, 0, 1)]; V = [norm(v) for v in V]
    F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    for _ in range(det):
        M, G = {}, []
        def mid(a, b):
            q = (min(a, b), max(a, b))
            if q not in M: M[q] = len(V); V.append(norm(V[a] + V[b]))
            return M[q]
        for a, b, c in F: x, y, z = mid(a, b), mid(b, c), mid(c, a); G += [(a, x, z), (b, y, x), (c, z, y), (x, y, z)]
        F = G
    V = np.array(V); return Malha(V * np.asarray(r) + p, F, V, **k)
def pedra(t=1.0, s=0, det=2, amassa=.28, duro=True, mat="rocha", **k):
    m = esfera(1, det=det); g = rng("pedra", s); D = g.normal(size=(9, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True); h = g.uniform(1 - amassa * 1.5, 1.0, 9); q = m.v @ D.T; e = np.min(np.where(q > .05, h / np.maximum(q, .05), 9), 1); v = m.v * np.minimum(e, 1.0)[:, None] * g.uniform(.75, 1.15, 3) * np.asarray(t) / 2 * 1.15
    return Malha(v, m.f, duro=duro, mat=mat, **k)
def plano(t=(10, 10), p=(0, 0, 0), div=1, altura=None, **k):
    nx, ny = (div, div) if np.isscalar(div) else div; x, y = np.meshgrid(np.linspace(-t[0] / 2, t[0] / 2, nx + 1), np.linspace(-t[1] / 2, t[1] / 2, ny + 1)); z = np.zeros_like(x) if altura is None else altura(x + p[0], y + p[1]); V = np.stack([x, y, z], -1).reshape(-1, 3) + p; i, j = np.meshgrid(np.arange(ny), np.arange(nx), indexing="ij"); a = i * (nx + 1) + j
    F = np.concatenate([np.stack([a, a + 1, a + nx + 2], -1).reshape(-1, 3), np.stack([a, a + nx + 2, a + nx + 1], -1).reshape(-1, 3)]); return Malha(V, F, **k)
def prisma(pol, e, frente=None, fundo=None, lado=None, O=(0, 0, 0), R=np.eye(3)):
    """Polígono convexo 2D (x,y) anti-horário com espessura e em Z (de 0 a e). frente/fundo/lado = dict(c, mat, aux)."""
    P = np.asarray(pol, float); n = len(P); i = np.arange(1, n - 1); leque = np.stack([np.zeros(n - 2, int), i, i + 1], 1); A = np.c_[P, np.full(n, e)]; B = np.c_[P, np.zeros(n)]; pd = dict(c=(.7, .7, .7), mat="concreto")
    a = Malha(A, leque, np.tile([0, 0, 1.0], (n, 1)), **(frente or pd)); b = Malha(B, leque[:, ::-1], np.tile([0, 0, -1.0], (n, 1)), **(fundo or frente or pd)); d = np.roll(P, -1, 0) - P; N = np.c_[d[:, 1], -d[:, 0], np.zeros(n)]; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); j = (np.arange(n) + 1) % n
    V = np.stack([B, B[j], A[j], A], 1).reshape(-1, 3); q = np.arange(n) * 4; L = Malha(V, np.concatenate([np.stack([q, q + 1, q + 2], 1), np.stack([q, q + 2, q + 3], 1)]), np.repeat(N, 4, 0), **(lado or dict(c=(.62, .6, .57), mat="miolo"))); o = junta([a, b, L]); o.v = (o.v @ np.asarray(R).T + O).astype("f4"); o.n = (o.n @ np.asarray(R).T).astype("f4"); o.r = o.v.copy(); return o
# ---- quebra de Voronoi
def corta2(P, p, n):
    """Corta polígono convexo: fica o lado onde (x-p)·n <= 0."""
    d = (P - p) @ n; m = len(P); out = []
    for i in range(m):
        j = (i + 1) % m
        if d[i] <= 0: out.append(P[i])
        if (d[i] < 0) != (d[j] < 0) and abs(d[i] - d[j]) > 1e-12: out.append(P[i] + (P[j] - P[i]) * (d[i] / (d[i] - d[j])))
    return np.array(out) if len(out) > 2 else None
def area2(P): x, y = P[:, 0], P[:, 1]; return .5 * float(x @ np.roll(y, -1) - y @ np.roll(x, -1))
def voronoi2(ret, pts, buracos=()):
    """Células convexas do retângulo (x0,y0,x1,y1) menos os buracos retangulares."""
    x0, y0, x1, y1 = ret; B = np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1]], float); pts = np.asarray(pts, float); S = []
    from scipy.spatial import cKDTree
    Dv, viz = (x.reshape(len(pts), -1) for x in cKDTree(pts).query(pts, k=len(pts)))   # todos, do mais perto ao mais longe: parar cedo demais deixa pedaços sobrepostos
    for i, p in enumerate(pts):
        c = B
        for z, j in enumerate(viz[i]):
            if c is None or (z % 4 == 0 and Dv[i, z] > 2 * np.sqrt(((c - p) ** 2).sum(1).max())): break
            if j != i: q = pts[j]; c = corta2(c, (p + q) / 2, q - p)
        if c is None: continue
        L = [c]
        for a0, b0, a1, b1 in buracos:
            M = []
            for q in L:
                if q[:, 0].max() <= a0 or q[:, 0].min() >= a1 or q[:, 1].max() <= b0 or q[:, 1].min() >= b1: M.append(q); continue
                for p_, n_ in (((a0, 0), (1, 0)), ((a1, 0), (-1, 0)), ((0, b0), (0, 1)), ((0, b1), (0, -1))):
                    if q is None: break
                    f = corta2(q, np.array(p_, float), np.array(n_, float)); q = corta2(q, np.array(p_, float), -np.array(n_, float))
                    if f is not None and abs(area2(f)) > 2e-3: M.append(f)
            L = M
        S += [q for q in L if abs(area2(q)) > 2e-3]
    return S
def pontos_quebra(ret, tam, focos=(), s=0):
    """Sementes: pedaços de ~tam metros, bem menores perto dos focos [(x,y,raio)]."""
    x0, y0, x1, y1 = ret; g = rng("vq", s, ret); w, h = x1 - x0, y1 - y0; n = max(2, int(round(w * h / tam ** 2))); P = [np.stack([g.uniform(x0, x1, n), g.uniform(y0, y1, n)], 1)]
    for fx, fy, fr in focos:
        k = int(10 + 26 * min(fr, 2.5)); r = fr * np.sqrt(g.random(k)) * 1.25; a = g.random(k) * 2 * PI; q = np.stack([fx + r * np.cos(a), fy + r * np.sin(a)], 1); P.append(q[(q[:, 0] > x0) & (q[:, 0] < x1) & (q[:, 1] > y0) & (q[:, 1] < y1)])
    P = np.concatenate(P)
    for _ in range(2):   # afasta sementes coladas
        if len(P) < 3: break
        D = P[:, None] - P[None]; d = np.sqrt((D ** 2).sum(-1)) + np.eye(len(P)); P = np.clip(P + (D / d[..., None] * np.clip(tam * .35 - d, 0, None)[..., None]).sum(1) * .25, [x0 + 1e-3, y0 + 1e-3], [x1 - 1e-3, y1 - 1e-3])
    return P
# ---- escultura por campo de distância
GROSSO = [1.0]   # > 1 = malha mais leve (figurantes)
class SDF:
    """Junte formas com união suave e peça .malha(h). Cada forma: f(P)->distância, cor, material, peso de osso."""
    def __init__(s, k=.03): s.L = []; s.k = k
    def add(s, f, lo, hi, k=None, tipo="+"): s.L.append((f, np.array(lo, float), np.array(hi, float), s.k if k is None else k, tipo)); return s
    def capsula(s, a, b, r1, r2=None, k=None, tipo="+", achata=(1, 1, 1)):
        a, b = np.array(a, float), np.array(b, float); r2 = r1 if r2 is None else r2; E = np.array(achata, float); ba = (b - a) / E; q = max(ba @ ba, 1e-9)
        def f(P): p = (P - a) / E; t = np.clip(p @ ba / q, 0, 1); return (np.linalg.norm(p - t[:, None] * ba, axis=1) - (r1 + (r2 - r1) * t)) * E.min()
        r = max(r1, r2) * E.max() + .02; return s.add(f, np.minimum(a, b) - r, np.maximum(a, b) + r, k, tipo)
    def elipse(s, c, r, R=None, k=None, tipo="+"):
        c, r = np.array(c, float), np.array(r, float) * np.ones(3); M = np.eye(3) if R is None else np.asarray(R)
        def f(P): p = (P - c) @ M; k0 = np.linalg.norm(p / r, axis=1); k1 = np.linalg.norm(p / (r * r), axis=1); return np.where(k1 < 1e-6, -r.min(), k0 * (k0 - 1) / np.maximum(k1, 1e-6))
        m = r.max() + .02; return s.add(f, c - m, c + m, k, tipo)
    def bloco(s, c, t, rd=.02, R=None, k=None, tipo="+"):
        c, t = np.array(c, float), np.array(t, float) / 2 - rd; M = np.eye(3) if R is None else np.asarray(R)
        def f(P): q = np.abs((P - c) @ M) - t; return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - rd
        m = np.linalg.norm(t) + rd + .02; return s.add(f, c - m, c + m, k, tipo)
    def aneis(s, C, R, forma=2.4, k=None, tipo="+"):
        """Corpo por anéis em Z: C [(x,y,z)], R [(meia largura, meia fundura)]."""
        C, R = np.array(C, float), np.array(R, float); z = C[:, 2]
        def f(P):
            h = P[:, 2]; cx, cy, a, b = (np.interp(h, z, q) for q in (C[:, 0], C[:, 1], R[:, 0], R[:, 1])); x, y = np.abs(P[:, 0] - cx) / a, np.abs(P[:, 1] - cy) / b; d = ((x ** forma + y ** forma) ** (1 / forma) - 1) * np.minimum(a, b); return np.maximum(d, np.maximum(z[0] - h, h - z[-1]))
        m = R.max() + .03; return s.add(f, (C[:, 0].min() - m, C[:, 1].min() - m, z[0] - .02), (C[:, 0].max() + m, C[:, 1].max() + m, z[-1] + .02), k, tipo)
    def campo(s, P):
        D = np.full(len(P), 9.0)
        for f, lo, hi, k, tipo in s.L:
            i = np.nonzero(((P > lo - .06) & (P < hi + .06)).all(1))[0]
            if not len(i): continue
            d, a = f(P[i]), D[i]
            if tipo == "+": h = np.maximum(k - np.abs(a - d), 0) / max(k, 1e-6); D[i] = np.minimum(a, d) - h * h * k * .25
            else: d = -d; h = np.maximum(k - np.abs(a - d), 0) / max(k, 1e-6); D[i] = np.maximum(a, d) + h * h * k * .25
        return D
    def malha(s, h=.012, extra=None, **k):
        h = h * GROSSO[0]
        pos = [q for q in s.L if q[4] == "+"]; lo = np.min([q[1] for q in pos], 0) - h * 2; hi = np.max([q[2] for q in pos], 0) + h * 2; n = np.ceil((hi - lo) / h).astype(int) + 1; ax = [lo[i] + np.arange(n[i]) * h for i in range(3)]
        campo = s.campo if extra is None else (lambda P: extra(P, s.campo(P)))
        # grosso primeiro, fino só perto da pele
        B = 4; G = np.stack(np.meshgrid(*[a[::B] for a in ax], indexing="ij"), -1); gs = G.shape[:3]; dg = campo(G.reshape(-1, 3)).reshape(gs); D = np.repeat(np.repeat(np.repeat(dg, B, 0), B, 1), B, 2)[:n[0], :n[1], :n[2]]; perto = np.abs(D) < h * B * 2.4; I = np.stack(np.nonzero(perto), 1); D[perto] = campo(lo + I * h)
        return _nets(D, lo, h, campo, **k)
def _nets(D, lo, h, campo, **k):
    S = D < 0; nx, ny, nz = D.shape; c = sum(S[i:nx - 1 + i, j:ny - 1 + j, l:nz - 1 + l].astype("i1") for i in (0, 1) for j in (0, 1) for l in (0, 1)); cel = np.stack(np.nonzero((c > 0) & (c < 8)), 1)
    if not len(cel): return Malha(np.zeros((3, 3)), [[0, 1, 2]], **k)
    cant = np.array([(i, j, l) for i in (0, 1) for j in (0, 1) for l in (0, 1)]); vals = np.stack([D[tuple((cel + q).T)] for q in cant], 1); A = np.zeros((len(cel), 3)); W = np.zeros(len(cel))
    for a in range(8):
        for b in range(a + 1, 8):
            if np.abs(cant[a] - cant[b]).sum() != 1: continue
            m = (vals[:, a] < 0) != (vals[:, b] < 0); t = vals[m, a] / (vals[m, a] - vals[m, b]); A[m] += cant[a] + (cant[b] - cant[a]) * t[:, None]; W[m] += 1
    V = lo + (cel + A / W[:, None]) * h; e = h * .5
    for it in range(2): g = np.stack([campo(V + np.eye(3)[i] * e) - campo(V - np.eye(3)[i] * e) for i in range(3)], 1); gn = np.linalg.norm(g, axis=1, keepdims=True); g /= np.maximum(gn, 1e-9); V = V - g * np.clip(campo(V), -h * .6, h * .6)[:, None]
    idx = np.full((nx, ny, nz), -1, "i4"); idx[tuple(cel.T)] = np.arange(len(cel)); F = []
    for ax in range(3):
        u, w = (ax + 1) % 3, (ax + 2) % 3; s0 = [slice(1, -1)] * 3; s1 = [slice(1, -1)] * 3; s0[ax] = slice(0, -1); s1[ax] = slice(1, None); a, b = S[tuple(s0)], S[tuple(s1)]; E = np.stack(np.nonzero(a != b), 1); off = np.ones(3, int); off[ax] = 0; E = E + off; din = S[tuple(E.T)]; du, dw = np.zeros(3, int), np.zeros(3, int); du[u] = 1; dw[w] = 1
        q = [idx[tuple((E - x).T)] for x in (du + dw, dw, np.zeros(3, int), du)]; ok = np.all([x >= 0 for x in q], 0); q = [x[ok] for x in q]; din = din[ok]; f1 = np.stack([q[0], q[1], q[2]], 1); f2 = np.stack([q[0], q[2], q[3]], 1); T = np.concatenate([f1, f2]); dd = np.concatenate([din, din]); T[~dd] = T[~dd][:, ::-1]; F.append(T)
    return Malha(V, np.concatenate(F), g, **k)
