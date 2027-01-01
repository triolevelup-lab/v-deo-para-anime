"""Hitbox: uma caixa por parte do corpo, medida no próprio boneco (com a roupa). Diz onde o golpe encosta, qual parte foi atingida e se alguém está entrando em alguém."""
from .corpo import *
PARTES = {"cabeca": ("cabeca",), "pescoco": ("pescoco",), "peito": ("peito",), "barriga": ("barriga",), "quadril": ("quadril",)}
for _l in "DE": PARTES.update({f"braco{_l}": (f"braco{_l}",), f"antebraco{_l}": (f"antebraco{_l}",), f"mao{_l}": (f"mao{_l}", *[f"dedo{d}{j}{_l}" for d in range(5) for j in range(2)]), f"coxa{_l}": (f"coxa{_l}",), f"canela{_l}": (f"canela{_l}",), f"pe{_l}": (f"pe{_l}", f"ponta{_l}")})
CORES_PARTES = dict(cabeca="#e9e4dc", pescoco="#b9bcc6", peito="#6c7078", barriga="#565a63", quadril="#3c4048", bracoD="#8a4df0", antebracoD="#5526b8", maoD="#45e0c8", coxaD="#1647d8", canelaD="#18b4ff", peD="#0fb04a", bracoE="#ff68b8", antebracoE="#d1268a", maoE="#ffb054", coxaE="#f5262c", canelaE="#ff9a0c", peE="#ffe11a")
NOMES_PARTES = dict(cabeca="CABEÇA", pescoco="PESCOÇO", peito="PEITO", barriga="BARRIGA", quadril="QUADRIL", braco="BRAÇO", antebraco="ANTEBRAÇO", mao="MÃO", coxa="COXA", canela="CANELA", pe="PÉ")
SINONIMOS = dict(queixo="cabeca", rosto="cabeca", pernas="canela", perna="coxa", joelho="canela", costas="peito", ombro="braco", pes="pe", tronco="peito", estomago="barriga")
class Hitbox:
    """Medida uma vez no corpo em pose T; depois acompanha os ossos em qualquer instante."""
    def __init__(s, P):
        m, s.md = P.m, P.md; d = m.b[np.arange(len(m.v)), m.w.argmax(1)]; ok = (m.m != MAT["cabelo"]) | (d != O["cabeca"]); s.cx, s.pv = {}, {}
        for n, ossos in PARTES.items():
            k = np.where(np.isin(d, [O[o] for o in ossos]) & ok)[0]
            if len(k) < 8: continue
            o = O[ossos[0]]; v = m.v[k].astype(float); q = v - P.md.P[o]; lo, hi = np.percentile(q, 1.5, 0), np.percentile(q, 98.5, 0); s.cx[n] = (o, (lo + hi) / 2, (hi - lo) / 2); e = k[:: max(1, len(k) // 900)]; s.pv[n] = (d[e], m.v[e].astype(float) - P.md.P[d[e]])
    def caixas(s, R, p, esc):
        """[(parte, centro, giro 3x3, meia-medida)] no mundo."""
        return [(n, (p[o] + R[o] @ c) * esc, R[o], h * esc) for n, (o, c, h) in s.cx.items()]
    def pele(s, n, R, p, esc): b, q = s.pv[n]; return (p[b] + np.einsum("nij,nj->ni", R[b], q)) * esc
def nome_parte(n, lado="D"):
    n = SINONIMOS.get(n, n); return n if n in PARTES else n + lado if n + lado in PARTES else "cabeca"
def reta_caixa(a, b, C, R, h, folga=0.0):
    """Fração de a->b onde a reta entra na caixa (None se não entra)."""
    p, d = R.T @ (np.asarray(a, float) - C), R.T @ (np.asarray(b, float) - np.asarray(a, float)); d = np.where(np.abs(d) < 1e-9, 1e-9, d); h = h + folga; t0, t1 = (-h - p) / d, (h - p) / d; en, sa = np.minimum(t0, t1).max(), np.maximum(t0, t1).min(); return float(max(en, 0)) if en <= sa and sa >= 0 and en <= 1 else None
def colore(m):
    """O boneco pintado por partes, com corte reto entre uma e outra (igual às fichas de montagem de personagem)."""
    o2p = np.full(int(m.b.max()) + 1, -1); [o2p.__setitem__(O[x], i) for i, xs in enumerate(PARTES.values()) for x in xs if O[x] < len(o2p)]; N = list(PARTES); o2p[O["cabelo"]] = 0 if O["cabelo"] < len(o2p) else 0; cab = (m.m == MAT["cabelo"]) | (m.m == MAT["imagem"]); base = _so(m, cab); corpo = _so(m, ~cab); W = lambda q: np.stack([np.where(o2p[q.b] == i, q.w, 0).sum(1) for i in range(len(N))], 1); L = [base] if base is not None else []; resto = corpo
    for i, n in enumerate(N):
        if resto is None or not len(resto.v): break
        w = W(resto); g = w[:, i] - np.delete(w, i, 1).max(1)
        if (g > 0).any(): d, resto = corta(resto, g); d.pinta(CORES_PARTES[n], "liso", .0); L.append(d)
    if resto is not None and len(resto.v): L.append(resto.pinta("#9a9ea8", "liso"))
    return junta(L)
def _so(m, ok): f = m.f[ok[m.f].all(1)]; return _limpa_(m, f) if len(f) else None
def _limpa_(m, f):
    from .relevo import _limpa
    return _limpa(m, f)
