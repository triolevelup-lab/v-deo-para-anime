"""Veículos: moto, carro, drone e nave seguindo um caminho com tempo. Roda gira pela distância, inclina na curva, empina e mergulha; quem monta vai junto com a mão no guidão."""
from .base import *
from . import sculta as SC
from .malha import junta
from .pose import POSES, pose, S, PUNHO
# medidas do modelo na escala 1: assento (bacia), mãos, pés, raio da roda, quanto inclina na curva
TIPOS_V = dict(moto_raio=dict(assento=(0, -.30, .93), maos=(.325, .285, .99), pes=(.215, -.20, .36), raio=.33, inclina=1.0, som="moto"), drone_vespa=dict(voa=True, som="drone"))
POSES["moto"] = pose("neutro", ar=1, qr=(30, 0, 0), b=(12, 0, 0), t=(10, 0, 0), c=(-38, 0, 0), me=(-.25, .62, -.42), md=(.25, .62, -.42), ce=50, cd=50, de=PUNHO, dd=PUNHO, ke=8, kd=8, fe=(-.14, .0, .36), fd=(.14, .0, .36), q=(0, 0, 0))
class Veiculo:
    def __init__(s, c, nome, pontos, escala=1.0, cores=None, t0=-1e9, t1=1e9, **k):
        """pontos: [(t, (x, y) ou (x, y, z))]. Entre um e outro o movimento é macio; dois pontos iguais = parado."""
        s.c, s.nome, s.esc = c, nome, escala; s.k = k = {**TIPOS_V.get(nome, {}), **k}; L = sorted((float(t), *pos3(p)) for t, p in pontos); L = [q for i, q in enumerate(L) if not i or q[0] > L[i - 1][0] + 1e-6]; s.T = np.array([q[0] for q in L]); s.P = np.array([q[1:] for q in L]); s.voa = k.get("voa", False); s.fixo_g = k.get("olha")
        if len(L) > 1:
            from scipy.interpolate import PchipInterpolator, CubicSpline
            D = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s.P, axis=0), axis=1))]; s._d = PchipInterpolator(s.T, D); q = np.r_[True, np.diff(D) > 1e-4]; s._c = CubicSpline(D[q], s.P[q], bc_type="natural") if q.sum() > 2 else None; s.D = D
        else: s._d = s._c = None
        t = np.arange(s.T[0] - .3, s.T[-1] + .3, 1 / 120); P = np.array([s._crua(x) for x in t]); v = np.gradient(P, 1 / 120, axis=0) if len(t) > 2 else P * 0; sp = np.hypot(v[:, 0], v[:, 1]); g = np.zeros(len(t)); g0 = math.radians(k.get("g", 0)) if sp.max() < .05 else None
        if g0 is None:
            b = np.where(sp > .15)[0]; h = np.unwrap(np.arctan2(-v[b, 0], v[b, 1])); g = np.interp(t, t[b], h)
        else: g[:] = g0
        if s.fixo_g is not None and not callable(s.fixo_g): g = np.arctan2(-(s.fixo_g[0] - P[:, 0]), s.fixo_g[1] - P[:, 1]); g = np.unwrap(g)
        m = lambda x, e: np.convolve(np.pad(x, e, "edge"), np.hanning(2 * e + 1) / np.hanning(2 * e + 1).sum(), "valid"); g = m(g, 10); w = np.gradient(g, 1 / 120); ac = np.gradient(m(sp, 8), 1 / 120); kl = k.get("inclina", .0 if not s.voa else .5)
        rl = np.clip(np.arctan2(sp * w, 9.8) * (1.15 if not s.voa else 1), -.85, .85) * kl; no_ar = P[:, 2] - c.chao > .06; pt = np.where(no_ar & (sp > .5), np.arctan2(v[:, 2], np.maximum(sp, .5)) * .6, 0) + np.clip(ac * (.011 if kl and not s.voa else -.035 if s.voa else .006), -.10, .30)
        if s.voa: f = np.stack([v[:, 0] * np.cos(g) + v[:, 1] * np.sin(g), -v[:, 0] * np.sin(g) + v[:, 1] * np.cos(g)], 1); pt = np.clip(-m(f[:, 1], 14) * .055, -.5, .5); rl = np.clip(-m(f[:, 0], 14) * .055, -.5, .5)
        s.t, s.g, s.rl, s.pt, s.sp = t, g, m(rl, 12), m(pt, 14), sp; s.dist = np.r_[0, np.cumsum(sp[1:]) / 120]; s.t0, s.t1 = t0, t1; s.seg = []
        for h, D_, T_ in k.get("empina", []): s.pt = s.pt + math.radians(h) * np.interp(t, [D_, D_ + .28, T_ - .2, T_ + .1], [0, 1, 1, 0])
        G = {}; [G.setdefault(n.split("_")[0], []).append(n) for n in SC.pecas(nome)]; s.grupos = {}
        for g_, ns in G.items():
            P_ = SC.pecas(nome); M = junta([SC.malha(P_[n], cores, 90 + i) for i, n in enumerate(ns)]); cx = (M.v.min(0) + M.v.max(0)) / 2 if g_.startswith(("roda", "helice")) else np.zeros(3); M.v = M.v - cx.astype("f4"); M.r = M.v.copy(); s.grupos[g_] = cx; c.movel(M, (lambda u, g_=g_, cx=cx: s._peca(g_, cx, u)), t0, t1)
    def _crua(s, t):
        t = lim(t, s.T[0], s.T[-1]); d = float(s._d(t)) if s._d is not None else 0.0
        if s._c is not None: return np.asarray(s._c(d), float)
        return s.P[0].copy() if s._d is None or s.D[-1] < 1e-6 else mix(s.P[0], s.P[-1], d / s.D[-1])
    def _v(s, a, t): return float(np.interp(t, s.t, a))
    def vel(s, t): return s._v(s.sp, t)
    def giro(s, t): return s._v(s.g, t)
    def quadro(s, t):
        """(giro 3x3, posição) do veículo em t."""
        p = s._crua(t); R = rz(s.giro(t))
        if s.voa: p = p + np.array([.05 * ruido1(t * .7, 3), .05 * ruido1(t * .6, 5), .07 * math.sin(t * 2.3)]) * s.esc; return R @ ry(-s._v(s.rl, t)) @ rx(s._v(s.pt, t) + .02 * math.sin(t * 3.1)), p
        a = s._v(s.pt, t); R2 = R @ ry(-s._v(s.rl, t)) @ rx(a); eixo_ = np.array([0, -.72 if a > 0 else .78, 0]) * s.esc; b = .004 * min(1, s.vel(t) / 8) * ruido1(t * 19, 2); return R2, p + R @ eixo_ - R2 @ eixo_ + [0, 0, b] if a else p + [0, 0, b]   # empina em volta da roda que fica no chão
    def _peca(s, g, cx, t):
        R, p = s.quadro(t); W = R
        if g.startswith("roda"): W = R @ rx(-s._v(s.dist, t) / (s.k.get("raio", .33) * s.esc))
        elif g.startswith("helice"): W = R @ rz(t * 83.0 * (1 if g[-1:] in "13" else -1))
        return W, p + R @ (cx * s.esc), s.esc
    def ponto(s, d, t): R, p = s.quadro(t); return p + R @ (np.asarray(d, float) * s.esc)
def monta(a, v, t0, t1, entra=.25):
    """O ator vai no veículo de t0 a t1: bacia no banco, mãos no guidão, pés no apoio."""
    k = v.k
    if "assento" not in k: raise SystemExit(f'"{v.nome}" não tem banco. Passe assento=, maos= e pes= ao criar o veículo.')
    ban, mao, pe = (np.array(k[n], float) for n in ("assento", "maos", "pes")); z0 = a.md.z_quadril * a.esc
    a.preso.append((t0, t1, lambda t: v.ponto(ban, t) - [0, 0, z0], v.giro)); P1, G1 = v.ponto(ban, t1) - [0, 0, z0], v.giro(t1); P1[2] = max(a.c.chao, v.quadro(t1)[1][2]); a.cam_ = [q for q in a.cam_ if q[0] < t0] + [(t1, t1, P1, P1, "lin", 0.0)]; a.gir = [q for q in a.gir if q[0] < t0] + [(t1, t1, G1, G1)]
    def ad(t):
        if not t0 <= t < t1: return None
        X = np.zeros_like(POSES["moto"]); X[S["corpo"]] = (-math.degrees(v._v(v.pt, t)), math.degrees(v._v(v.rl, t)), 0); X[S["c"]] = (math.degrees(v._v(v.pt, t)) * .5, -math.degrees(v._v(v.rl, t)) * .55, 0); return X
    a.adic.append(ad); a.acao(t0, t1 - t0, lambda t: POSES["moto"] + CLV(t, a.s), .001 if t0 <= 0 else entra, .16)
    for l, s in (("D", 1), ("E", -1)): a.miras.append(("mao" + l, t0, t1, (lambda t, s=s: v.ponto(mao * [s, 1, 1] + np.array([s * .005, -.055, .030]), t)), .001 if t0 <= 0 else entra, .10)); a.miras.append(("pe" + l, t0, t1, (lambda t, s=s: v.ponto(pe * [s, 1, 1] + np.array([0, -.07, .055]), t)), .001 if t0 <= 0 else entra, .10))
    a.rt.clear(); return a
def CLV(t, s):
    from . import clipes as CL
    return CL.viva(t + s, .25)
def ronco(v, W, sr):
    """Som do motor no relógio do filme: W = instante do mundo em cada amostra."""
    sp = np.interp(W, v.t, v.sp) * (1 if len(v.t) else 0); ac = np.gradient(np.interp(W, v.t, np.convolve(v.sp, np.ones(25) / 25, "same"))) * sr; u = np.clip(ac / 14, -.4, 1)
    if v.k.get("som") == "drone": f = 150 + sp * 9 + 8 * np.sin(W * 3.1); ph = 2 * PI * np.cumsum(f) / sr; return (np.sin(ph) * .4 + np.sin(ph * 2.01) * .35 + np.sin(ph * 3.02 + .5) * .22 + np.sin(ph * 5.03) * .12) * .5
    m = (sp / 7.5) % 1.0; m = np.where(sp > 22.5, .55 + (sp - 22.5) / 30, m); f = 46 + 62 * np.clip(.18 + .72 * m * (sp > .3) + .35 * np.maximum(u, 0), 0, 1.4); e = max(1, int(.06 * sr)); f = np.convolve(np.pad(f, e, "edge"), np.ones(2 * e + 1) / (2 * e + 1), "valid"); ph = 2 * PI * np.cumsum(f) / sr
    x = sum(np.sin(ph * n + n * n * .7) / n ** .85 for n in (1, 2, 3, 4, 6, 8, 11)) * (1 + .35 * np.sin(ph * .5)); return np.tanh(x * (.9 + .8 * np.maximum(u, 0))) * (.45 + .25 * np.clip(u + .3, 0, 1))
