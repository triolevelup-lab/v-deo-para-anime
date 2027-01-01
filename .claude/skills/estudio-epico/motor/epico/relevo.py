"""Relevo e camadas: recorte liso entre cores, peças costuradas por cima da roupa, músculo, dobra de pano e a cavidade escura que faz o volume aparecer."""
from .malha import *
def _liga(m, i, j, u):
    """Vértices novos entre i e j (fração u), com ossos misturados direito."""
    L = {a: getattr(m, a)[i] + (getattr(m, a)[j] - getattr(m, a)[i]) * u[:, None] for a in ("v", "n", "r", "c")}; L["n"] = L["n"] / np.maximum(np.linalg.norm(L["n"], axis=1, keepdims=True), 1e-9)
    k = len(i); nb = int(m.b.max()) + 1; D = np.zeros((k, nb), "f4"); l = np.repeat(np.arange(k), 4); np.add.at(D, (l, m.b[i].reshape(-1)), (m.w[i] * (1 - u[:, None])).reshape(-1)); np.add.at(D, (l, m.b[j].reshape(-1)), (m.w[j] * u[:, None]).reshape(-1))
    q = np.argsort(-D, 1)[:, :4]; w = np.take_along_axis(D, q, 1); q = np.pad(q, ((0, 0), (0, 4 - q.shape[1]))); w = np.pad(w, ((0, 0), (0, 4 - w.shape[1]))); L["b"] = q.astype("u2"); L["w"] = (w / np.maximum(w.sum(1, keepdims=True), 1e-9)).astype("f4"); L["m"] = m.m[i]; L["g"] = m.g[i]; return L
def _limpa(m, f):
    u, inv = np.unique(f, return_inverse=True); o = Malha.__new__(Malha); [setattr(o, a, getattr(m, a)[u].copy()) for a in Malha.CAMPOS]; o.f = inv.reshape(-1, 3).astype("i4"); return o
def corta(m, g):
    """Corta a malha exatamente na linha g = 0 (g: um número por vértice). Devolve (dentro: g > 0, fora), sem serrilhado."""
    g = np.asarray(g, float).copy(); g[np.abs(g) < 1e-6] = 1e-6; p = g > 0; q = p[m.f]; n = q.sum(1); din, fora = m.f[n == 3], m.f[n == 0]; x = np.where((n == 1) | (n == 2))[0]
    if not len(x): return _limpa(m, din), _limpa(m, fora)
    f = m.f[x]; s = q[x]; so = np.where(n[x] == 1, np.argmax(s, 1), np.argmin(s, 1)); r = np.arange(len(x)); a, b, c = f[r, so], f[r, (so + 1) % 3], f[r, (so + 2) % 3]
    E = np.concatenate([np.stack([a, b], 1), np.stack([a, c], 1)]); K = np.sort(E, 1); U, inv = np.unique(K, axis=0, return_inverse=True); inv = inv.reshape(-1); i, j = U[:, 0], U[:, 1]; L = _liga(m, i, j, (g[i] / (g[i] - g[j])).astype("f4")); nv = len(m.v); o = m.copia()
    for k in Malha.CAMPOS: setattr(o, k, np.concatenate([getattr(m, k), L[k]]).astype(getattr(m, k).dtype))
    ab, ac = nv + inv[:len(x)], nv + inv[len(x):]; t1 = np.stack([a, ab, ac], 1); t2 = np.concatenate([np.stack([ab, b, c], 1), np.stack([ab, c, ac], 1)]); um = n[x] == 1; d2 = np.r_[um, um]
    return _limpa(o, np.concatenate([din, t1[um], t2[~d2]])), _limpa(o, np.concatenate([fora, t1[~um], t2[d2]]))
def dentro(m, *gs):
    """Interseção de regiões; cada g recebe os pontos (n,3) e devolve um número por ponto (positivo = dentro)."""
    for g in gs:
        if not len(m.v): return m
        m = corta(m, g(m.v))[0]
    return m
def remendo(m, gs, alt=.005, c=None, mat=None, aux=None, g=None, chanfro=.45, base=.002):
    """Peça costurada por cima: copia a pele da roupa na região, sobe alt metros e fecha a lateral. É a base de bolso, placa, tira, lapela e friso."""
    p = dentro(m, *(gs if isinstance(gs, (list, tuple)) else [gs])).copia()
    if not len(p.v): return None
    return fecha(p, alt, base, chanfro).pinta(c, mat, aux, g)
def fecha(p, alt=.0, base=.002, chanfro=.45, so=None):
    """Sobe a pele alt metros e fecha as bordas abertas com uma lateral de base metros (so: filtro de quais bordas, pelos pontos)."""
    e = np.sort(np.concatenate([p.f[:, [0, 1]], p.f[:, [1, 2]], p.f[:, [2, 0]]]), 1); D = np.concatenate([p.f[:, [0, 1]], p.f[:, [1, 2]], p.f[:, [2, 0]]]); _, inv, ct = np.unique(e, axis=0, return_inverse=True, return_counts=True); bo = D[ct[inv.reshape(-1)] == 1]; bo = bo if so is None else bo[so(p.v[bo[:, 0]]) & so(p.v[bo[:, 1]])]; v0 = p.v.copy(); p.v = (p.v + p.n * alt).astype("f4")
    if len(bo):   # lateral: normal meio para fora, para pegar luz na quina
        a, b = bo[:, 0], bo[:, 1]; t = v0[b] - v0[a]; nf = np.cross(t, p.n[a]); nf /= np.maximum(np.linalg.norm(nf, axis=1, keepdims=True), 1e-9); k = np.arange(len(a)) * 4; V = np.concatenate([p.v[a], p.v[b], v0[b] - p.n[b] * base, v0[a] - p.n[a] * base]).reshape(4, -1, 3).transpose(1, 0, 2).reshape(-1, 3); s = Malha.__new__(Malha); ix = np.stack([a, b, b, a], 1).reshape(-1); [setattr(s, q, getattr(p, q)[ix].copy()) for q in Malha.CAMPOS]; s.v = V.astype("f4"); s.n = np.repeat(nf, 4, 0).astype("f4"); s.n = s.n * (1 - chanfro * .5) + p.n[ix] * chanfro * .5; s.n = (s.n / np.linalg.norm(s.n, axis=1, keepdims=True)).astype("f4"); s.f = np.concatenate([np.stack([k + 1, k, k + 3], 1), np.stack([k + 1, k + 3, k + 2], 1)]).astype("i4"); p = junta([p, s])
    return p
def cores(m, g, c, grupo=None):
    """Pinta a região g > 0 com borda lisa (e traço de desenho na divisa, se grupo)."""
    d, f = corta(m, g(m.v) if callable(g) else g)
    if len(d.v): d.pinta(c, g=grupo)
    return junta([d, f])
# ---- regiões prontas
def faixa(f, larg): return [lambda P: f(P) + larg / 2, lambda P: larg / 2 - f(P)]   # tira de largura larg em volta da curva f = 0
def poligono(pts, ix=0, iz=2, y=None):
    """Polígono convexo no plano (ix, iz), anti-horário ou horário. y=1 só a frente, -1 só as costas."""
    L = []; P0 = np.asarray(pts, float); c = P0.mean(0)
    for a, b in zip(P0, np.roll(P0, -1, 0)):
        n = np.array([-(b - a)[1], (b - a)[0]]); n = n / (np.linalg.norm(n) + 1e-9); n = n if n @ (c - a) > 0 else -n; L.append(lambda P, a=a, n=n: (P[:, ix] - a[0]) * n[0] + (P[:, iz] - a[1]) * n[1])
    return L + ([lambda P: P[:, 1] * y] if y else [])
# ---- escultura
def esculpe(m, d, cav=18.0, lim_=.34):
    """Empurra a superfície d metros para fora e escurece as cavidades (é isso que faz o relevo ser lido em qualquer luz)."""
    d = np.asarray(d, float); n0 = m.n.copy(); m.v = (m.v + n0 * d[:, None]).astype("f4"); n1 = m.normais(); m.n = np.where((n1 * n0).sum(1, keepdims=True) < 0, n0, n1).astype("f4")
    return m, np.clip(d * cav, -lim_, lim_ * .35)
def sombreia(m, s): m.c[:, :3] = np.clip(m.c[:, :3] * (1 + np.asarray(s)[:, None]), 0, 1); return m
def _g(P, c, r): return np.exp(-(((P - np.asarray(c)) / np.asarray(r)) ** 2).sum(1))
def _dobra(f): f = np.abs(np.sin(f)); return 1 - 2 * (1 - f) ** 2.2   # crista larga, vale fino: pano de verdade
def musculos_tronco(P, md, forca=1.0, busto=0.0):
    k, z = md.k, md.z_coxa; o = k["ombro"]; f = P[:, 1] > 0; x = np.abs(P[:, 0]); h = P[:, 2] - z; Q = np.stack([x, h], 1); d = np.zeros(len(P)); G = lambda cx, ch, rx, rh: np.exp(-((x - cx) / rx) ** 2 - ((h - ch) / rh) ** 2)
    if busto < .2:
        pe = np.clip(1.25 * np.exp(-(np.abs((x - .064 * o) / (.062 * o)) ** 3) - np.abs((h - .352) / .050) ** 3), 0, 1); d += f * (.013 * pe - .0055 * np.exp(-(x / .009) ** 2) * (h > .05) * (h < .40) - .005 * np.exp(-((h - .296 - .25 * np.clip(x - .05, 0, 1)) / .008) ** 2) * (x < .125 * o))
        for i, c in enumerate((.252, .206, .158)): d += f * .0075 * np.clip(1.3 * np.exp(-np.abs((x - .030) / .023) ** 3 - np.abs((h - c) / .020) ** 3), 0, 1)
        d += f * .004 * G(.045, .09, .025, .035) - f * .003 * np.exp(-((x - .062 - .06 * np.clip(h - .1, 0, 1)) / .007) ** 2) * (h > .09) * (h < .28)
        for c in (.275, .245, .215): d += f * .004 * np.exp(-((h - c - .5 * (x - .1)) / .009) ** 2 - ((x - .108 * o) / .018) ** 2)
    else: d += f * (-.0025 * np.exp(-(x / .008) ** 2) * (h > .08) * (h < .24) + .003 * G(.03, .2, .02, .06))
    d += f * .004 * np.exp(-((h - .432 + .10 * (x - .05)) / .008) ** 2) * (x > .02) * (x < .15 * o)   # clavícula
    t = ~f; d += t * (.008 * G(.075 * o, .36, .045, .065) - .006 * np.exp(-(x / .010) ** 2) * (h < .44) + .006 * G(.03, .12, .022, .07) + .006 * G(.05, .43, .05, .03) + .005 * G(.105 * o, .27, .03, .07))
    return d * forca
def musculos_braco(q, a, md, forca=1.0):
    """q: metros do ombro para a mão; a: ângulo em volta (0 = para cima na pose T, pi/2 = frente)."""
    L = md.bra + md.ante; G = lambda c, r: np.exp(-((q - c) / r) ** 2); fr, tr = np.clip(np.sin(a), 0, 1), np.clip(-np.sin(a), 0, 1)
    return forca * (.010 * G(.035, .045) * (.55 + .45 * np.cos(a)) + .011 * G(md.bra * .55, .055) * fr ** .8 + .009 * G(md.bra * .50, .06) * tr + .007 * G(md.bra + .065, .05) * (.6 + .4 * np.cos(a)) - .005 * G(md.bra * .28, .012) * (.4 + .6 * np.abs(np.sin(a))) - .004 * G(md.bra, .012) * fr)
def musculos_perna(q, a, md, forca=1.0):
    """a: 0 = frente, pi/2 = lado de fora."""
    G = lambda c, r: np.exp(-((q - c) / r) ** 2); fr, tr = np.clip(np.cos(a), 0, 1), np.clip(-np.cos(a), 0, 1)
    return forca * (.009 * G(md.coxa * .52, .11) * fr + .008 * G(md.coxa * .5, .12) * tr + .010 * G(md.coxa - .055, .03) * np.clip(np.cos(a + .8), 0, 1) + .008 * G(md.coxa - .07, .03) * np.clip(np.cos(a - .8), 0, 1) + .009 * G(md.coxa + .005, .026) * fr - .005 * G(md.coxa + .045, .012) * fr + .014 * G(md.coxa + .10, .06) * tr)
def dobras(q, a, juntas, sem=0, amp=.006, fundo=.0016):
    """Dobras de manga e calça: apertam perto das juntas [(metros, alcance, força)] e correm em diagonal em volta do tubo."""
    g = rng("dobra", sem); f1, f2, f3 = g.uniform(0, 6.3, 3); d = fundo * _dobra(q * 26 + 1.5 * np.sin(a + f1) + f2)
    for i, (c, r, k) in enumerate(juntas): e = np.exp(-((q - c) / r) ** 2); d = d + amp * k * e * _dobra((q - c) * PI / .030 + (.9 + .25 * i) * np.sin(a + f1 + i) + .45 * np.sin(2 * a + f2 * i) + f3) * (.62 + .38 * np.sin(a + f2 + i * 1.7))
    return d
def dobras_tronco(P, md, amp=.0045, sem=0):
    """Pano no corpo: puxa das axilas para o meio e amassa na cintura."""
    g = rng("dobrat", sem); f1, f2 = g.uniform(0, 6.3, 2); x, h = P[:, 0], P[:, 2] - md.z_coxa; ax = np.abs(x); w = np.exp(-((h - .10) / .065) ** 2); s = np.exp(-((h - .33) / .09) ** 2) * np.clip((ax - .05) / .07, 0, 1); y = np.sign(P[:, 1] + 1e-6)
    return amp * (w * _dobra(h * 62 + 9 * x * y + 1.2 * np.sin(x * 22 + f1) + f2) + .8 * s * _dobra(h * 46 - 34 * ax + f1)) + amp * .25 * _dobra(x * 34 + 8 * h + f2) * np.clip(1 - np.abs(h - .2) / .25, 0, 1)
def canelado(a, n=44, amp=.0016): return amp * _dobra(a * n / 2)   # punho e barra de malha
