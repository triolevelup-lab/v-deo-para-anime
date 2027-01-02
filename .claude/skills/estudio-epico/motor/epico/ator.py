"""Ator: um personagem com linha do tempo. Você diz O QUE ele faz e QUANDO; aqui saem ossos, olhar, rosto, pano e contato."""
from numba import njit
from .pose import *
from .corpo import Personagem, O, NO, OS, MAT
from .boneco import Boneco, OX, NX, _solta, _molas_m
from . import rosto as RO
from . import hitbox as HB
from . import clipes as CL
G = 9.8
def cruz(a, b):
    return np.array([a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]) if np.ndim(a) == 1 and np.ndim(b) == 1 else np.cross(a, b)
def _ik(A, T, l1, l2, polo):
    d = T - A; D = np.linalg.norm(d); D = lim(D, abs(l1 - l2) + .01, (l1 + l2) * .9985); u = norm(d); a = (l1 * l1 - l2 * l2 + D * D) / (2 * D); h = math.sqrt(max(0.0, l1 * l1 - a * a)); p = polo - u * (polo @ u); p = norm(p) if np.linalg.norm(p) > 1e-5 else norm(cruz(u, (1, .1, 0))); return A + u * a + p * h, A + u * D, p
def _dobra(d, polo, s):
    """Base do braço no osso: X = contra a ponta (E) ou a favor (D); Y = lado que dobra."""
    x = d * s; y = -polo; y = y - x * (x @ y); y = norm(y); return np.stack([x, y, cruz(x, y)], 1)
R_ = math.radians
_PARADOS = ("parado", "neutro", "espera", "atento", "impaciente"); _POST = {}
def _postura(c):
    """Vício de postura de quem foi filmado parado (cabeça caída, quadril para a frente, rosto virado): tira a média e deixa só o balanço."""
    if id(c) not in _POST:
        m = np.mean([c.pose(u, exagero=1.1) for u in np.linspace(0, c.dur, 30, endpoint=False)], 0); d = np.zeros_like(m); q, t, h = S["q"], S["t"], S["c"]; d[q] = m[q] * (.5, .85, 0); d[t] = (m[t][0] - lim(m[t][0], -3, .5), 0, m[t][2] * .4); d[h] = (m[h][0] - lim(m[h][0], -4, 3), m[h][1] * .6, m[h][2] - lim(m[h][2], -9, 9)); _POST[id(c)] = d
    return _POST[id(c)]
def resolve(md, X, pos, g, esc, olha=None, peso=1.0, mira=None, cabelo=None):
    """Pose -> (R (NO,3,3), p (NO,3)) no mundo. olha: ponto para a cabeça; mira: {osso: (ponto, peso)} puxa mão ou pé para um ponto do mundo."""
    B0 = md.P; BY = getattr(md, "by", (.088, -.05)); CLAV = getattr(md, "boneco", False); L, La = md.coxa + md.canela, md.bra + md.ante; x = lambda n: X[S[n]]; E = lambda n: euler(*[R_(a) for a in x(n)]); R = np.empty((NO, 3, 3)); p = np.empty((NO, 3)); H = rz(g); B = H @ E("corpo"); P0 = np.asarray(pos, float) / esc; ar = lim(float(x("ar")[0])); pq = P0 + H @ (np.array([0, 0, md.z_quadril]) + x("q") * L); piv = P0 + H @ (np.array([0, 0, md.z_quadril]) + x("q") * L * ar); pes = {}
    R[O["raiz"]], p[O["raiz"]] = H, P0; Rq = B @ E("qr")
    for l, s in (("e", -1), ("d", 1)):
        f, a = x("f" + l), x("a" + l); tor = np.array([s * md.x_coxa + f[0] * L, f[1] * L, f[2] * L + md.torn]); Rf = rz(-s * R_(a[1])) @ rx(-R_(a[0])); by = BY[0] if a[0] > 0 else BY[1]; c = np.array([0, by, .02 - md.torn]); ori = rz(-s * R_(a[1])); alvo = tor + ori @ c - Rf @ c; W = piv + B @ (alvo - np.array([0, 0, md.z_quadril])); k = "pe" + l.upper()
        if mira and k in mira: W = mix(W, np.asarray(mira[k][0]) / esc, mira[k][1])
        v = x("P" + l); w = math.sqrt(float(v @ v) / 2); pes[l] = (W, B @ (Rf if w < .02 else rmix(Rf, base_y(v[:3], v[3:]), min(1, w))), a)
    qd = Rq @ np.array([md.x_coxa, 0, md.z_coxa - md.z_quadril]); qe = Rq @ np.array([-md.x_coxa, 0, md.z_coxa - md.z_quadril])
    for _ in range(2):   # perna não alcança o chão: a bacia desce
        for l, q in (("e", qe), ("d", qd)):
            v = pq + q - pes[l][0]; h = math.hypot(v[0], v[1]); m = L * .9975
            if ar < .5 and v[2] > 0 and h < m and v @ v > m * m: pq = pq - np.array([0, 0, v[2] - math.sqrt(m * m - h * h)])
    R[O["quadril"]], p[O["quadril"]] = Rq, pq
    for a, b, n in (("quadril", "barriga", "b"), ("barriga", "peito", "t")): R[O[b]] = R[O[a]] @ E(n); p[O[b]] = p[O[a]] + R[O[a]] @ (B0[O[b]] - B0[O[a]])
    Rt, pt = R[O["peito"]], p[O["peito"]]; cc = x("c"); nk = Rt @ euler(*[R_(a * .4) for a in cc]); p[O["pescoco"]] = pt + Rt @ (B0[O["pescoco"]] - B0[O["peito"]]); hd = Rt @ E("c")
    if olha is not None:
        hp = p[O["pescoco"]] + nk @ (B0[O["cabeca"]] - B0[O["pescoco"]]) + hd @ np.array([0, .05, .1]); d = Rt.T @ norm(np.asarray(olha) / esc - hp); yaw = math.atan2(-d[0], d[1]); pit = math.asin(lim(d[2], -1, 1)); k = peso * suave(2.6, 1.7, abs(yaw)); al = euler(-lim(pit, -.7, .8) + .02, 0, lim(yaw, -1.15, 1.15)); hd = Rt @ rmix(Rt.T @ hd, al, k * .82); nk = Rt @ rmix(np.eye(3), Rt.T @ hd, .4)
    R[O["pescoco"]] = nk; p[O["cabeca"]] = p[O["pescoco"]] + nk @ (B0[O["cabeca"]] - B0[O["pescoco"]]); R[O["cabeca"]] = hd; R[O["cabelo"]] = hd if cabelo is None else cabelo @ hd; p[O["cabelo"]] = p[O["cabeca"]]
    for l, s in (("e", -1), ("d", 1)):
        U = l.upper(); i, j, m = O["braco" + U], O["antebraco" + U], O["mao" + U]; o = x("o" + l); el_ = math.asin(lim(float(norm(x("m" + l) + 1e-9)[2]), -1, 1)); o = np.array([o[0] + max(0.0, el_ + .45) * .62, o[1] + max(0.0, float(x("m" + l)[1]) - .35) * .45]) if CLAV else o; A = pt + Rt @ (B0[i] - B0[O["peito"]] + np.array([0, .05 * o[1], .045 * o[0]])); v = x("m" + l); T = A + B @ (v * La)
        if mira and "mao" + U in mira: w = mira["mao" + U]; T = mix(T, np.asarray(w[0]) / esc, w[1])
        d = norm(T - A); b = B @ np.array([s * .35, -.45, -1.0]); b = norm(b - d * (b @ d)); fora = B @ np.array([s, 0, .0]); pol = eixo(d, R_(abs(float(x("c" + l)[0]))) * lim(float(cruz(d, b) @ fora) / .25, -1, 1)) @ b if abs(x("c" + l)[0]) > .1 else b   # + leva o cotovelo para fora, sem pulo quando o braço sobe
        v = x("x" + l); w = math.sqrt(float(v @ v))
        if w > .01: v = B @ v / w; v = norm(v - d * (v @ d)); w = min(1, w * 1.3); pol = norm(pol * (1 - w) + v * w + 1e-9)
        M, F, pol = _ik(A, T, md.bra, md.ante, pol); R[i] = _dobra(norm(M - A), pol, s); p[i] = A; f = x("h" + l); df = norm(F - M); Rb = _dobra(df, pol if np.linalg.norm(cruz(df, pol)) > .05 else R[i][:, 1] * -1, s); tw = R_(f[2]) * s; R[j] = Rb @ rx(tw * .5); p[j] = M; R[m] = Rb @ rx(tw) @ rz(s * R_(f[1])) @ ry(s * R_(f[0])); p[m] = F; cu = x("d" + l)
        for d_ in range(5):
            a0, a1 = O[f"dedo{d_}0{U}"], O[f"dedo{d_}1{U}"]; k = cu[2] if d_ == 0 else cu[0] if d_ == 1 else cu[1]; p[a0] = F + R[m] @ (B0[a0] - B0[m])
            if d_ == 0: R[a0] = R[m] @ ry(s * .55 * k) @ rz(-s * .30 * k); R[a1] = R[a0] @ rz(-s * 1.05 * k) @ ry(s * .35 * k)
            else: ab = (2.5 - d_) * .06 * (1 - k); R[a0] = R[m] @ rz(s * ab) @ ry(s * 1.45 * k); R[a1] = R[a0] @ ry(s * 1.65 * k)
            p[a1] = p[a0] + R[a0] @ (B0[a1] - B0[a0])
        i, j, m, q = O["coxa" + U], O["canela" + U], O["pe" + U], O["ponta" + U]; A = pq + (qe if s < 0 else qd); W, Rf, a = pes[l]; pol = (B @ rz(-s * R_(a[1]) * .6) if ar < .5 else Rq) @ rz(-s * R_(float(x("k" + l)[0]))) @ np.array([0, 1.0, .12]); v = x("y" + l); w = math.sqrt(float(v @ v))
        if w > .01: pol = norm(norm(pol) * (1 - min(1, w)) + (B @ v / w) * min(1, w) + 1e-9)
        M, F, pol = _ik(A, W, md.coxa, md.canela, pol)
        def perna(d): z = -d; y = norm(pol - z * (pol @ z)); return np.stack([cruz(y, z), y, z], 1)
        R[i] = perna(norm(M - A)); p[i] = A; R[j] = perna(norm(F - M)); p[j] = M; R[m] = Rf; p[m] = F; R[q] = Rf @ rx(R_(max(0, a[0]) * .85 * (1 - ar) + a[2])); p[q] = F + Rf @ (B0[q] - B0[m])
    return R, p
def _soma_z(n, z): X = np.zeros_like(POSES["guarda"]); X[S[n].start + 2] = z; return X
def _soma_q(dz): X = np.zeros_like(POSES["guarda"]); X[S["q"]] = (0, 0, dz); return X
_JUNTO = dict(me=("xe",), md=("xd",), fe=("ye", "Pe"), fd=("yd", "Pd"))
def _trap(x, r):
    """Anda com saída e chegada curtas e velocidade constante no meio."""
    x = lim(x); r = max(r, 1e-4); return x * x / (2 * r * (1 - r)) if x < r else 1 - (1 - x) ** 2 / (2 * r * (1 - r)) if x > 1 - r else (x - r / 2) / (1 - r)
def _rampa_(a, b, x): x = np.clip((x - a) / max(b - a, 1e-6), 0, 1); return x * x * (3 - 2 * x)
def _inclina(g): X = np.zeros(NP); X[S["b"]] = (g * .35, 0, 0); X[S["t"]] = (g * .65, 0, 0); X[S["c"]] = (-g * .7, 0, 0); return X
class Ator:
    real = True   # usa movimentos capturados; a.real = False volta às poses desenhadas
    _mirando = []
    pes_ = None
    def __init__(s, cena, ficha, pos=(0, 0, 0), olha=None, base="parado"):
        s.c = cena; s.preso = []; s.f = ficha; s.n = ficha.get("nome", f"ator{len(cena.atores)}"); s.nome = s.n; s.P = (Boneco if ficha.get("molde") else Personagem)(ficha, 10 + len(cena.atores) * 80); s.md = s.P.md; s.esc = s.md.esc; s.h = s.md.alt; p = pos3(pos); s.cam_ = [(-9.0, -9.0, p, p, "lin", 0.0)]; s.gir = [(-9.0, -9.0, 0.0, 0.0)]; s.acoes = []; s.bases = [(-9.0, base, .25)]; s.exps = [(-9.0, "neutro", .1)]; s.olhos = [(-9.0, None, .2)]; s.miras = []; s.falas = []; s.marcas = []; s.vis = [(-9.0, True)]; s.alfa = []; s.itens = []; s.corr = []; s.s = (len(cena.atores) + 1) * 3.7; s.aura_ = []; s.rt = {}; s.adic = []; s.sumico = []; s.brilhos = []; s.OS_cab = O['cabeca']
        if olha is not None: s.gir = [(-9.0, -9.0, *(2 * [rumo(pos3(olha if not isinstance(olha, Ator) else olha.pos(0)) - p)]))]
    # ---- consultas
    def pos(s, t):
        for a, b, f, _ in s.preso:
            if a <= t < b: return f(t)
        r = s.cam_[0]
        for k in s.cam_:
            if k[0] <= t: r = k
            else: break
        t0, t1, a, b, c, arco = r
        if callable(c): return c(min(t, t1))
        u = FACIL[c](lim((t - t0) / max(1e-6, t1 - t0))); p = mix(a, b, u); return p + np.array([0, 0, arco * 4 * u * (1 - u)]) if arco else p
    def vel(s, t, d=.02): return (s.pos(t + d) - s.pos(t - d)) / (2 * d)
    def giro(s, t):
        for a, b, _, f in s.preso:
            if a <= t < b: return f(t)
        r = s.gir[0]
        for k in s.gir:
            if k[0] <= t: r = k
            else: break
        t0, t1, a, b = r
        if callable(a): return a(min(t, t1))
        d = (b - a + PI) % (2 * PI) - PI; return a + d * FACIL["suave"](lim((t - t0) / max(1e-6, t1 - t0)))
    def frente(s, t): g = s.giro(t); return np.array([-math.sin(g), math.cos(g), 0.0])
    def _base(s, nome, t):
        k = s.esc ** .5; u = t / k + s.s
        if callable(nome): return nome(t)
        if s.real and nome in CL.BASES:
            b = CL.BASES[nome]; c = CL.banco()[b if isinstance(b, str) else b[int(s.s / 3.7) % len(b)]]; f = min(.6, c.dur * .25); x = (t + s.s) / k % (c.dur - f); X = c.pose(x, exagero=1.1) if x >= f else mix(c.pose(x + c.dur - f, exagero=1.1), c.pose(x, exagero=1.1), suave(0, f, x)); return X - _postura(c) if nome in _PARADOS else X   # emenda o fim no começo, sem tranco
        q = math.sin(u * 2 * PI * .27); X = POSES[{"parado": "neutro", "luta": "guarda", "vilao": "guarda_vilao", "flutuar": "flutua", "voar": "voo"}.get(nome, nome)].copy(); am = 1.0 if nome != "deitado" else .3
        if nome in ("luta", "guarda"): b = math.sin(u * 2 * PI * 1.55); X[S["q"]] += (.012 * math.sin(u * 4.8), .008 * b, .016 * b); X[S["t"]] += (1.2 * b, 0, 1.5 * math.sin(u * 2.1)); X[S["me"]] += (.01 * math.sin(u * 3.1), .012 * b, .022 * math.sin(u * 9.7 + 1)); X[S["md"]] += (0, .01 * b, .02 * math.sin(u * 9.7)); return X
        if nome in ("cansado",): q = math.sin(u * 2 * PI * .9); X[S["t"]] += (5 * q, 0, 0); X[S["oe"]] += (.5 * q, 0); X[S["od"]] += (.5 * q, 0); return X
        if nome in ("flutuar", "flutua", "voar", "voo", "voo_rapido"): X[S["q"]] += (.03 * math.sin(u * 1.1), 0, .05 * math.sin(u * 1.9)); X[S["fd"]] += (0, .02 * math.sin(u * 1.5), 0); return X
        if s.real and nome not in ("deitado", "brucos"): return X + CL.viva(u, 1.0 if nome not in ("bracos_cruzados", "maos_cintura", "sentado") else .5)
        X[S["t"]] += (-1.3 * q * am, .6 * ruido1(u * .31, 1), 1.6 * ruido1(u * .23, 2)); X[S["oe"]] += (.12 * q, 0); X[S["od"]] += (.12 * q, 0); X[S["q"]] += (.012 * ruido1(u * .27, 3), 0, .002 * q) if nome != "deitado" else 0; X[S["c"]] += (1.5 * ruido1(u * .4, 4), 1.5 * ruido1(u * .33, 5), 3 * ruido1(u * .29, 6)); X[S["me"]] += (-.006 * q, .01 * ruido1(u * .5, 7), 0); X[S["md"]] += (.006 * q, .01 * ruido1(u * .5, 8), 0); return X
    def pose(s, t):
        i = max(k for k, b in enumerate(s.bases) if b[0] <= t); X = s._base(s.bases[i][1], t); w = suave(0, 1, (t - s.bases[i][0]) / max(.01, s.bases[i][2]))
        if w < 1 and i: X = mix(s._base(s.bases[i - 1][1], t), X, w)
        for t0, t1, f, fi, fo, parte in s.acoes:
            if t0 - 1e-6 <= t < t1 + fo:
                w = suave(0, 1, (t - t0) / fi) if fi > 0 else 1.0; w *= 1 - suave(0, 1, (t - t1) / fo) if fo > 0 and t > t1 else 1.0
                if w <= 0: continue
                Y = f(t)
                if parte: Z = X.copy(); [Z.__setitem__(S[n], Y[S[n]]) for m in parte for n in (m, *_JUNTO.get(m, ()))]; Y = Z
                X = mix(X, Y, w)
        for f in s.adic:
            a = f(t)
            if a is not None: X = X + a
        if s.pes_ is not None:
            x = lim((t - s.t_pes) * s.hz_pes, 0, len(s.pes_) - 1.001); i = int(x); q = s.pes_[i] + (s.pes_[i + 1] - s.pes_[i]) * (x - i)
            if np.abs(q).max() > 1e-4: L = s.esc * (s.md.coxa + s.md.canela); H = rz(-s.giro(t)); X = X.copy(); X[S["fe"]] += H @ q[:3] / L; X[S["fd"]] += H @ q[3:6] / L; X[S["q"]] += (0, 0, q[6] / L)
        return X
    def _solto(s, t):
        """Parado e sem ninguém para olhar: olha para a frente, com a cabeça passeando de leve. Devolve (ponto, peso)."""
        i = max(k for k, b in enumerate(s.bases) if b[0] <= t); w = suave(0, 1, (t - s.bases[i][0]) / .3) if i else 1.0; ok = lambda n: n in ("parado", "neutro", "espera", "atento", "impaciente")
        w = mix(float(ok(s.bases[i - 1][1])) if i else 0.0, float(ok(s.bases[i][1])), w)
        for t0, t1, f, fi, fo, parte in s.acoes:
            if not parte and t0 - .25 < t < t1 + .35: w *= 1 - suave(t0 - .25, t0 + .05, t) * (1 - suave(t1, t1 + .35, t))
        if w < .01: return None, 0.0
        f = s.frente(t); u = t + s.s; return s.pos(t) + f * 5 + np.array([f[1], -f[0], 0]) * 1.3 * ruido1(u * .33, 11) + [0, 0, s.h * .93 + .35 * ruido1(u * .27, 12)], .74 * w
    def _olha(s, t):
        r = (None, 0.0); ant = None
        for t0, a, fd in s.olhos:
            if t0 <= t: ant, r = r, (a, suave(0, 1, (t - t0) / fd), fd)
        def pt(a): return None if a is None else a.osso("cabeca", t, simples=True) + np.array([0, 0, .08]) if isinstance(a, Ator) else np.asarray(a(t) if callable(a) else a, float)
        q = lambda a: (pt(a), 1.0) if a is not None else s._solto(t); (A, wa), (B_, wb) = q(ant[0]) if ant else (None, 0.0), q(r[0]); w = r[1]
        if A is None and B_ is None: return None, 0
        return (A if B_ is None else B_ if A is None else mix(A, B_, w)), mix(wa, wb, w)
    def esqueleto(s, t, simples=False):
        k = (round(t, 5), simples)
        if k in s.rt: return s.rt[k]
        if s in Ator._mirando: return s.esqueleto(t, True) if not simples else resolve(s.md, s.pose(t), s.pos(t), s.giro(t), s.esc, None, 0, {}, None)   # um mira no outro ao mesmo tempo
        m = {}
        if not simples:
            Ator._mirando.append(s)
            try:
                for osso, t0, t1, f, a, b in s.miras:
                    if t0 - a < t < t1 + b: m[osso] = (f(t), suave(t0 - a, t0, t) * (1 - suave(t1, t1 + b, t)))
            finally: Ator._mirando.pop()
        ol, w = (None, 0) if simples else s._olha(t); r = resolve(s.md, s.pose(t), s.pos(t), s.giro(t), s.esc, ol, w, m, None if simples else s._lag(t))
        if Ator._mirando and not simples: return r   # meia conta: não guarda, para dar igual em qualquer ordem
        if len(s.rt) > 400: s.rt.clear()
        s.rt[k] = r; return r
    def osso(s, n, t, simples=False, d=(0, 0, 0)):
        """Ponto do mundo de um osso (d = deslocamento no osso, em metros do desenho)."""
        R, p = s.esqueleto(t, simples); i = O[n]; return (p[i] + R[i] @ np.asarray(d, float)) * s.esc
    def cabeca(s, t): return s.osso("cabeca", t, d=(0, 0, .11 * s.md.cb))
    def peito(s, t): return s.osso("peito", t, d=(0, 0, .10))
    # ---- hitbox: uma caixa por parte do corpo
    @property
    def hb(s):
        if getattr(s, "_hb", None) is None: s._hb = HB.Hitbox(s.P)
        return s._hb
    def hitbox(s, t):
        """[(parte, centro, giro, meia-medida)] de cabeca, pescoco, peito, barriga, quadril, braco, antebraco, mao, coxa, canela e pe (D e E)."""
        R, p = s.esqueleto(t); return s.hb.caixas(R, p, s.esc)
    def alvo(s, parte, t, de=None):
        """Centro de uma parte do corpo. Sem dizer o lado (coxa, braco...), usa o mais perto de de."""
        if parte == "pes" and de is None: return s.pos(t)
        q = HB.SINONIMOS.get(parte, parte); R, p = s.esqueleto(t); L = [q] if q in HB.PARTES else [q + "D", q + "E"]; X = [(p[o] + R[o] @ c) * s.esc for n in L for o, c, _ in [s.hb.cx[n]]]; x = X[0] if len(X) == 1 or de is None else min(X, key=lambda v: dist(v, de)); return x + (R[O["cabeca"]] @ np.array([0, .03, -.05]) * s.esc if parte == "queixo" else 0)
    def atingido(s, a, b, t, raio=.0):
        """Bala, feixe ou lâmina de a até b: (parte, ponto) da primeira caixa no caminho, ou None."""
        L = [(u, n) for n, C, R, h in s.hitbox(t) for u in [HB.reta_caixa(a, b, C, R, h, raio)] if u is not None]; u, n = min(L) if L else (0, None); return (n, mix(np.asarray(a, float), np.asarray(b, float), u)) if n else None
    def _encosta(s, arma, alvo, parte, dr, t):
        """Onde pôr o punho (ou pé) para a pele dele tocar a pele do outro: (centro da parte atingida, recuo total)."""
        C = alvo.alvo(parte, t, s.pos(t) + [0, 0, 1.0 * s.esc]); R, p = alvo.esqueleto(t, True); q = HB.SINONIMOS.get(parte, parte); n = q if q in HB.PARTES else min((q + l for l in "DE"), key=lambda n: dist(alvo.alvo(n, t), C)); V = alvo.hb.pele(n, R, p, alvo.esc); o_, c_, _ = alvo.hb.cx[n]; d = V - ((p[o_] + R[o_] @ c_) * alvo.esc + (C - alvo.alvo(n, t))); al = d @ dr; la = np.linalg.norm(d - al[:, None] * dr, axis=1); k = la < .055 * alvo.esc; sup = -al[k].min() if k.any() else .1 * alvo.esc
        R, p = s.esqueleto(t, True); an = arma if arma in HB.PARTES else arma.replace("joelho", "canela") if arma.startswith("joelho") else "maoD"; V = s.hb.pele(an, R, p, s.esc) - p[O[an]] * s.esc; fr = float(np.percentile(V @ dr, 97)); return C, sup, fr
    def _lag(s, t):
        if not s.corr or "cab" not in s.sim: return None
        x = s._sim("cab", t); return eixo((1, 0, 0), x[0]) @ eixo((0, 1, 0), x[1])
    # ---- ordens (tempos no relógio da cena)
    def _mov(s, t0, t1, b, curva="suave", arco=0.0): a = s.pos(t0); s.cam_ = [k for k in s.cam_ if k[0] < t0]; s.cam_.append((t0, t1, a, pos3(b) if len(b) == 3 else np.array([b[0], b[1], a[2]]), curva, arco)); s.rt.clear(); return s
    def acao(s, t, dur, f, entra=.12, sai=.18, partes=None): s.acoes.append((t, t + dur, f, entra, sai, partes)); s.acoes.sort(key=lambda a: a[0]); s.rt.clear(); return s
    def base(s, nome, t=-5.0, troca=.28):
        if not any(nome in d for d in (CL.BASES, POSES, CL.banco(), ("parado", "luta", "vilao", "flutuar", "voar"))): raise SystemExit(f'Não tenho a base "{nome}". As que existem: {", ".join(sorted({"vilao", "flutuar", "voar", *CL.BASES, *POSES}))}')
        s.bases.append((t, nome, troca)); s.bases.sort(key=lambda b: b[0]); s.rt.clear(); return s
    def _nome_base(s, t): r = "parado"; [r := n for a, n, _ in s.bases if a <= t + .05]; return r
    def posa(s, nome, t, dur=1.0, entra=.22, sai=.28, partes=None, **k): X = pose(nome, **k); s.acao(t, dur, lambda u: X + (CL.viva(u + s.s, .8) if s.real and nome not in ("deitado", "brucos") else _vida(u, s.s)), entra, sai, partes); return s
    def faz(s, nome, t, vel=1.0, de=0.0, ate=None, exagero=1.0, esq=False, entra=.14, sai=.24, anda=True, partes=None, tempo=None, **k):
        """Movimento real do banco (ou um .bvh): o corpo todo, com o passo e o giro dele. vel = velocidade; de/ate = trecho do clipe; esq = espelhado; tempo = [(segundo do filme, segundo do clipe)]. Devolve o instante em que termina."""
        c = CL.clipe(nome); ate = c.dur if ate is None else min(ate, c.dur); u = CL.tempo(tempo) if tempo else (lambda w: de + lim((w - t) * vel, 0, ate - de)); fim = tempo[-1][0] if tempo else t + (ate - de) / vel
        s.acao(t, fim - t, lambda w: c.pose(u(w), esq, exagero), entra, sai, partes)
        if anda: s._raiz(c, u, t, fim, esq)
        return fim
    def _raiz(s, c, u, t, fim, esq=False, warp=None):
        p0, g0 = s.pos(t), s.giro(t); r0, h0 = c.raiz(u(t), esq); e = s.esc * (s.md.coxa + s.md.canela); H = rz(g0 - h0); w = warp or (lambda q: 0.0)
        f = lambda q: p0 + H @ (c.raiz(u(q), esq)[0] - r0) * e + w(q); s.cam_ = [k for k in s.cam_ if k[0] < t]; s.cam_.append((t, fim, p0, None, f, 0)); g = lambda q: g0 + c.raiz(u(q), esq)[1] - h0; s.gir = [k for k in s.gir if k[0] < t]; s.gir.append((t, fim, g, None)); s.rt.clear()
    def gesto(s, nome, t, dur=.9, entra=.16, sai=.22):
        """Só braços e tronco: serve andando ou falando. Nomes: aponta, explica, ergue_mao, da_ombros, maos_cabeca, comemora, bracos_cruzados, pensa, acena, nega, concorda."""
        if nome == "acena": return s.acao(t, dur, lambda u: pose("ergue_mao", md=(.34 + .12 * math.sin((u - t) * 15), .22, .78), hd=(0, 0, 0)), entra, sai, ("md", "cd", "hd", "dd", "od"))
        if s.real and nome in ("explica", "discute"): return s.fala_mao(t, dur, 1 if nome == "explica" else 4, 1.0, entra, sai)
        if nome in ("nega", "concorda"): i = 2 if nome == "nega" else 0; return s.acao(t, dur, lambda u: pose("neutro", c=tuple(13 * math.sin((u - t) * 13) * (k == i) + (5 if i == 0 and k == 0 else 0) for k in range(3))), .1, .15, ("c",))
        return s.posa(nome, t, dur, entra, sai, ("me", "md", "ce", "cd", "he", "hd", "de", "dd", "oe", "od", "t", "c"))
    def fala_mao(s, t, dur, k=None, forca=.85, entra=.25, sai=.35):
        """As mãos e o tronco de alguém conversando de verdade (serve parado, andando ou sentado). k escolhe o trecho: 0 calmo ... 5 bravo."""
        n, a, b = CL.FALANDO[int((s.s * 1.7 + t * .9) * 1.31) % 4 if k is None else k % len(CL.FALANDO)]; c = CL.clipe(n); esq = int(t * 3.1 + s.s) % 2 == 1; base = lambda u: s._base(s._nome_base(u), u)
        def f(u):
            x = (u - t) % (2 * (b - a)); x = x if x < b - a else 2 * (b - a) - x; B = base(u); Y = c.pose(a + x, esq, 1.05); Z = B + (Y - B) * forca; Z[S["c"]] = B[S["c"]] + (Y[S["c"]] - c.media[S["c"]]) * .5 * forca; return Z
        return s.acao(t, dur, f, entra, sai, CL.ALTO)
    def rosto(s, nome, t, troca=.12, **k): (RO.expr(nome) if not isinstance(nome, str) or nome in RO.EXPR else (_ for _ in ()).throw(SystemExit(f"Não conheço o rosto \"{nome}\". Use um destes: " + ", ".join(RO.EXPR)))); s.exps.append((t, RO.expr(nome, **k) if k else nome, troca)); s.exps.sort(key=lambda b: b[0]); return s
    def olha(s, alvo, t, troca=.22): s.olhos.append((t, alvo if isinstance(alvo, Ator) or callable(alvo) or alvo is None else pos3(alvo), troca)); s.olhos.sort(key=lambda b: b[0]); s.rt.clear(); return s
    def vira(s, para, t, dur=.3):
        p = para if np.isscalar(para) else rumo((para.pos(t + dur) if isinstance(para, Ator) else pos3(para)) - s.pos(t)); g = s.giro(t); s.gir = [k for k in s.gir if k[0] < t]; s.gir.append((t, t + dur, g, p)); s.rt.clear(); return s
    def anda(s, para, t, dur=None, jeito="andar", vel=None, curva=None, vira=True):
        """Anda ou corre até o ponto, com o passo casado com o chão. jeito: andar, confiante, triste, cansado, furtivo, pesado, trote, correr, disparada, ninja, recuar. Devolve o instante em que chega."""
        a = s.pos(t); b = pos3(para) if len(para) == 3 else np.array([para[0], para[1], a[2]]); D = dist(a, b); v = vel or CL.VEL.get(jeito, 1.45) * s.esc ** .5; dur = dur or D / v; cv0 = curva; curva = curva or ("lin" if dur < .6 or jeito in ("correr", "disparada", "ninja") else "suave"); g0 = s.giro(t); s._mov(t, t + dur, b, curva)
        if vira and D > .05: s.vira(rumo(b - a) + (PI if jeito == "recuar" else 0), t - .05, min(.25, dur * .5))
        if s.real and jeito in CL.JEITOS and D > .25:
            perna = s.esc * (s.md.coxa + s.md.canela); c, ps, k = CL.passo(jeito, D / dur, perna); n = max(1, round(D / ps * 2)); q = D / (n / 2); (ps, k) = (q, k * q / ps) if .72 < q / ps < 1.3 else (ps, k); fim = D / ps * 2 % 1; f0 = .25
            if cv0 is None: r = lim(min(.34, D / dur * .16) / dur, .02, .5); f = lambda u: a + (b - a) * _trap((u - t) / dur, r); s.cam_[-1] = (t, t + dur, a, b, f, 0.0)
            else: r = None
            inv = (lambda y: _inv_f(lambda x: _trap(x, r), y)) if r else (lambda y: _inv(curva, y)); pe = (lambda u: f0 + dist(s.pos(u), a) / ps); s.acao(t, dur, lambda u: CL.passada(c, pe(u), k), min(.22, dur * .3), min(.26, dur * .3)); lean = lim((D / dur / s.esc ** .5 - 1.9) * 5.5, 0, 21) * (-1 if jeito == "recuar" else 1)
            if lean: s.adic.append(lambda u: _inclina(lean * (1.35 - .35 * suave(t + .1, t + .5, u)) * suave(t - .05, t + .16, u) * (1 - suave(t + dur - .30, t + dur - .08, u)) - lean * .8 * suave(t + dur - .22, t + dur - .02, u) * (1 - suave(t + dur + .04, t + dur + .3, u))) if t - .05 < u < t + dur + .3 else None)   # corre inclinado para a frente e freia jogando o corpo para trás
            s.marcas += [(t + dur * inv(x), "passo", s.esc * (1.5 if jeito in ("correr", "pesado") else 1)) for i in range(int(D / ps * 2) + 1) for x in [(i * .5 + .29) * ps / D] if x <= 1]; return t + dur
        ps = PASSO.get(jeito, 1.5) * s.esc * (s.md.coxa + s.md.canela) / .8; f0 = (s.s * .37) % 1; s.acao(t, dur, lambda u: ciclo(f0 + dist(s.pos(u), a) / ps, jeito), .12 if jeito != "disparada" else .05, .16)
        st = .5; n = int(D / ps * 2); s.marcas += [(t + dur * _inv(curva, (k + .2) / max(1e-6, D / ps * 2)), "passo", s.esc * (1.5 if jeito in ("correr", "disparada", "pesado") else 1)) for k in range(n + 1) if (k + .2) / max(1e-6, D / ps * 2) <= 1]
        return t + dur
    def pula(s, para, t, dur=None, altura=None, prepara=.16, pousa="agachado", giro=0):
        """Salto em arco; giro = mortais (1 = um mortal para a frente, -1 para trás)."""
        a = s.pos(t); b = pos3(para) if len(para) == 3 else np.array([para[0], para[1], a[2]]); altura = altura if altura is not None else max(.6, dist(a, b) * .28, b[2] - a[2] + .5); dur = dur or max(.45, 2 * math.sqrt(2 * altura / G) * .8); h = max(0.0, altura - (b[2] - a[2]) * .5); s.acao(t - prepara, prepara, lambda u: POSES["impulso"], prepara * .9, .05); s._mov(t, t + dur, b, "lin", h)
        if dist(a[:2], b[:2]) > .1: s.vira(rumo(a - b if giro < 0 else b - a), t - prepara, .18)   # mortal para trás vai de costas
        c = None
        if s.real and giro in (0, -1) and pousa == "agachado": c = CL.clipe("mortal_tras" if giro else "pulo_longo" if dist(a[:2], b[:2]) > 2.2 else "pulo_frente")
        if c is not None:
            i, j, _ = CL.voo(c); pr = min(i, prepara * 1.5); cai = min(c.dur - j, .55); s.acoes = [k for k in s.acoes if abs(k[0] - (t - prepara)) > 1e-6]; u_ = CL.tempo([(t - prepara, i - pr), (t, i), (t + dur, j), (t + dur + .55, j + cai)]); fundo = lim(altura - .8, 0, 1.6) * .16
            s.acao(t - prepara, prepara + dur + .55, lambda u: CL.no_ar(c, u_(u)) + (_soma_q(-fundo * suave(t + dur - .02, t + dur + .09, u) * (1 - suave(t + dur + .12, t + dur + .5, u))) if fundo and u > t + dur - .02 else 0), min(.14, prepara * .9), .22); s.marcas.append((t + dur, "pouso", s.esc)); s.marcas.append((t, "salto", s.esc)); return t + dur
        def ar(u):
            q = (u - t) / dur; X = mix(POSES["salto"], POSES["no_ar"], suave(.15, .5, q)); X = mix(X, pose("caindo", fe=(-.06, .16, .05), fd=(.06, .0, .08), ae=(6, 0, 0), ad=(10, 0, 0)), suave(.62, .95, q))
            v_ = math.sin(PI * q) * min(1.0, dur / .7); X = X.copy(); w_ = (u - t) * 7.5 + s.s; X[S["me"]] += np.array([-.10 - .05 * math.sin(w_), .10 * math.cos(w_), .26 * suave(.3, 1, q) + .08 * math.sin(w_)]) * v_; X[S["md"]] += np.array([.10 + .05 * math.sin(w_ + 2), .10 * math.cos(w_ + 2), .26 * suave(.3, 1, q) + .08 * math.sin(w_ + 2)]) * v_; X[S["fe"]] += np.array([0, .13 * math.sin(w_ * .6), .05]) * v_; X[S["fd"]] += np.array([0, -.13 * math.sin(w_ * .6), .05]) * v_; X[S["t"]] += np.array([8 * (1 - 2 * q), 0, 10 * math.sin(w_ * .5)]) * v_
            if giro: X = mix(X, pose("no_ar", fe=(-.04, .32, .60), fd=(.04, .30, .58), me=(-.1, .6, -.3), md=(.1, .6, -.3), t=(28, 0, 0), b=(14, 0, 0), c=(24, 0, 0)), math.sin(PI * q)); X[S["corpo"]] += (360 * giro * suave(.06, .94, q), 0, 0)
            return X
        s.acao(t, dur, ar, .05, .03); X = POSES[pousa]; s.acao(t + dur, .10 if pousa == "agachado" else .55, lambda u: X, .035, .30); s.marcas.append((t + dur, "pouso", s.esc)); s.marcas.append((t, "salto", s.esc)); return t + dur
    def voa(s, para, t, dur=None, vel=14.0, jeito="voo", chega="flutuar", curva="suave"):
        """Voo de herói até um ponto 3D (ou lista de pontos = trajetória curva)."""
        P = [pos3(q) for q in para] if np.ndim(para[0]) else [pos3(para)]; a = s.pos(t); Q = [a] + P; d = np.cumsum([0] + [dist(x, y) for x, y in zip(Q, Q[1:])]); dur = dur or max(.3, d[-1] / vel); ks = [(x / d[-1], q) for x, q in zip(d, Q)]; f = lambda u: spline(FACIL[curva](lim((u - t) / dur)), ks); s.cam_ = [k for k in s.cam_ if k[0] < t]; s.cam_.append((t, t + dur, a, P[-1], f, 0)); g0 = s.giro(t)
        def X(u):
            v = (f(u + .02) - f(u - .02)) / .04; h = math.hypot(v[0], v[1]); sp = norm(v); k = suave(1, 6, np.linalg.norm(v)); Y = POSES[jeito].copy(); el = math.degrees(math.atan2(v[2], max(h, .01))); Y[S["corpo"]] = (Y[S["corpo"]][0] - el, 0, 0); g1 = rumo(f(u + .12) - f(u)) if h > .3 else 0; g2 = rumo(f(u + .01) - f(u - .11)) if h > .3 else 0; Y[S["corpo"]][1] = lim(math.degrees((g2 - g1 + PI) % (2 * PI) - PI) * 1.6, -50, 50); return mix(s._base("flutuar", u), Y, k)
        s.acao(t, dur, X, .15, .3)
        for i in range(max(1, int(dur / .12))): u = t + i * .12; v = f(u + .05) - f(u); (s.vira(rumo(v), u, .12) if math.hypot(v[0], v[1]) > .05 else None)
        s.base(chega, t + dur * .6, .5); s.marcas.append((t, "voo", s.esc)); s.aura_.append((t, t + dur, "rastro")); return t + dur
    def arremessado(s, v, t, grav=.45, gira=0.0, chao=0.0, ate=None, cai="deitado", desliza=1.0, pose_ar="arremesso", eixo_giro="frente", depois="cai"):
        """Voa com velocidade v (m/s) depois de um golpe. ate = tempo máximo de voo (bate em algo); depois: "cai" no chão ou "flutua". Devolve o instante em que para."""
        v = pos3(v); a = s.pos(t); g = G * grav; cai_ = (v[2] + math.sqrt(max(0, v[2] ** 2 + 2 * g * max(0.0, a[2] - chao)))) / g if g > 0 else 9.0; no_chao = ate is None or cai_ <= ate; T = cai_ if no_chao else ate; f = lambda u: a + v * (u - t) + np.array([0, 0, -.5 * g * (u - t) ** 2]); s.cam_ = [k for k in s.cam_ if k[0] < t]; s.cam_.append((t, t + T, a, f(t + T), f, 0)); s.vira(rumo(-v) if abs(v[0]) + abs(v[1]) > .1 else s.giro(t), t, .08)
        if s.real and no_chao and cai == "deitado" and eixo_giro == "frente" and pose_ar == "arremesso": return s._tombo(v, t, T, f, gira, chao, desliza)
        def X(u):
            q = u - t; Y = POSES[pose_ar].copy(); el = math.degrees(math.atan2(v[2] - g * q, math.hypot(v[0], v[1]) + .01)); Y[S["corpo"]] = (-30 * suave(0, .2, q) - 360 * gira * q * 1.0 if eixo_giro == "frente" else -40, 0, 360 * gira * q if eixo_giro != "frente" else 0); tr = .05; Y[S["me"]] += (0, .0, tr * math.sin(q * 23)); Y[S["md"]] += (0, 0, tr * math.sin(q * 27)); Y[S["fd"]] += (0, 0, tr * math.sin(q * 19)); return Y
        s.acao(t, T, X, .045, .05); e = t + T
        if not no_chao and (depois != "cai" or g <= 0): s.base("flutuar", e, .2); return e
        if not no_chao:   # bateu em algo: escorrega e desaba
            b = f(e); q = max(0.0, b[2] - chao); T2 = max(.12, math.sqrt(2 * q / G)); b = b + [v[0] * .05, v[1] * .05, 0]; b[2] = chao; s._mov(e, e + T2, b, "puxa"); s.acao(e, T2, lambda u: pose(pose_ar, q=(0, 0, 0)), .03, .10); s.base(cai, e + T2 - .03, .10); s.marcas.append((e + T2, "tombo", s.esc * 1.3)); return e + T2 + .15
        h = math.hypot(v[0], v[1]); s.marcas.append((e, "tombo", s.esc * (1 + h * .08)))
        if cai: d = h * .11 * desliza; b = f(e) + (norm([v[0], v[1], 0]) * d); b[2] = chao; s._mov(e, e + .28 + d * .16, b, "sai"); s.base(cai, e - .02, .07); s.acao(e + .03, .12, lambda u: POSES["deitado"] + 0 if cai != "deitado" else pose("deitado", q=(0, 0, -.97 + .10 * math.sin(lim((u - e - .03) / .2) * PI)), fe=(-.1, .2, .2), fd=(.1, .3, .3)), .05, .12); return e + .28 + d * .16
        return e
    def _tombo(s, v, t, T, f, gira, chao, desliza):
        """Voo de quem levou o golpe: dobra no impacto, abre, vai deitando no ar, bate no chão, quica (ou rola, se veio rápido) e para."""
        h = math.hypot(v[0], v[1]); n = round(gira * T); e = t + T; A = -92 - 360 * n; rola = h * desliza > 8; k = s.s; d = h * .11 * desliza + (.9 if rola else 0); Tr = (.62 if rola else .34) * max(1.0, s.esc) ** .4; di = norm([v[0], v[1], 0]); p1 = f(e); pulo = (.34 if rola else .15 * lim(abs(v[2]) / 4, .5, 1.3)) * s.esc
        def X(u):
            q = u - t; x = q / T; Y = mix(POSES["arremesso"], POSES["arremesso_aberto"], suave(.26, .78, x) * .85); sobe_ = v[2] - G * .45 * q; cai_ = suave(1.5, -3.5, sobe_) * suave(.15, .4, x); Y[S["me"]] += np.array([.10, .10, .34]) * cai_; Y[S["md"]] += np.array([-.12, .22, .22]) * cai_; Y[S["fe"]] += np.array([0, .10, .12]) * cai_; Y[S["fd"]] += np.array([0, -.06, .04]) * cai_; Y[S["corpo"]] = (-26 * suave(0, .12, q) + (A + 26) * suave(.05, 1.0, x) * (.55 + .45 * x), 10 * math.sin(q * 5 + k) * x, 16 * math.sin(q * 3.4 + k) * x); Y[S["q"]] = (0, 0, -.90 * suave(.25, 1, x)); m = lim(h / 9, .3, 1.2)
            Y[S["me"]] += np.array([.05 * math.sin(q * 17), .09 * math.sin(q * 13 + 1), .11 * math.sin(q * 15 + 2)]) * m; Y[S["md"]] += np.array([.05 * math.sin(q * 16 + 2), .09 * math.sin(q * 14), .11 * math.sin(q * 13 + 4)]) * m; Y[S["fe"]] += np.array([0, .07 * math.sin(q * 11 + 1), .07 * math.sin(q * 12)]) * m; Y[S["fd"]] += np.array([0, .07 * math.sin(q * 12 + 3), .07 * math.sin(q * 10 + 2)]) * m; Y[S["c"]] += (10 * math.sin(q * 9) * m, 0, 8 * math.sin(q * 7)); return Y
        s.acao(t, T, X, .045, 0); enrola = pose("no_ar", q=(0, 0, -.90), fe=(-.06, .34, .62), fd=(.06, .20, .50), me=(-.30, .62, -.20), md=(.34, .50, .10), t=(26, 0, 0), b=(14, 0, 0), c=(28, 0, 0))
        def Z(u):
            x = lim((u - e) / Tr); D = POSES["deitado"].copy(); Y = mix(D, enrola, math.sin(PI * min(1, x * 1.12)) ** .7 * .9) if rola else D; w = math.sin(PI * x) * (1 - x * .4); Y[S["corpo"]] = (A - (360 * suave(0, .92, x) if rola else 0) + (88 - 92) * 0 + 4 * suave(0, 1, x), (10 if rola else 5) * w, 0)
            if not rola: Y[S["fe"]] += (0, .10 * w, .34 * w); Y[S["fd"]] += (0, .06 * w, .22 * w); Y[S["me"]] += (.06 * w, .30 * w, 0); Y[S["md"]] += (-.06 * w, .34 * w, 0); Y[S["c"]] += (26 * w, 0, 0); Y[S["t"]] += (12 * w, 0, 0)
            return Y
        def P(u):
            x = (u - e) / Tr; z = pulo * (4 * x / .62 * (1 - x / .62) if x < .62 else .22 * 4 * (x - .62) / .38 * (1 - (x - .62) / .38)) if 0 <= x < 1 else 0.0; q = p1 + di * d * FACIL["sai"](lim((u - e) / (Tr + .22))); q[2] = chao + max(0.0, z); return q
        s.cam_ = [c for c in s.cam_ if c[0] < e]; s.cam_.append((e, e + Tr + .22, p1, P(e + Tr + .22), P, 0)); s.acao(e, Tr, Z, 0, 0); s.base("deitado", e, 0.01); s.marcas += [(e, "tombo", s.esc * (1 + h * .08)), (e + Tr * .62, "tombo", s.esc * .7)]; s.rt.clear(); return e + Tr + .22
    def levanta(s, t, dur=1.5, para="luta"):
        """Levanta do chão do jeito que caiu (de costas ou de bruços)."""
        if s.real:
            c = CL.clipe("levanta_brucos" if s._nome_base(t) == "brucos" else "levanta_costas"); de = max(0.0, c.dur - dur * 2.3); s.faz(c, t, c.dur * .0 + (c.dur - de) / dur, de, entra=min(.3, dur * .3), sai=.3); s.base(para, t + dur * .6, dur * .3); return t + dur
        s.acao(t, dur * .45, lambda u: POSES["levanta1"], dur * .35, dur * .3); s.acao(t + dur * .55, dur * .2, lambda u: POSES["ajoelhado"], dur * .25, dur * .3); s.base(para, t + dur * .6, dur * .35); return t + dur
    def golpe(s, nome, alvo, t, forca=5.0, parte=None, avanca=True, esq=False, reage="auto", dist_=None, lado=0.0, freia=True, fx=True, **k):
        """Golpe que ACERTA em t. forca: 1 tapa, 5 soco de cinema, 9 atravessa parede. alvo: Ator ou ponto. Devolve o instante em que termina."""
        if s.real and CL.golpe(nome): return s._golpe_real(CL.golpe(nome), nome, alvo, t, forca, parte, avanca, esq, reage, fx, k)
        if nome not in GOLPES: raise SystemExit(f'Não tenho o golpe "{nome}". Os que existem: {", ".join(sorted({*GOLPES, *(n for n, c in CL.banco().items() if c.m.get("tipo") == "golpe")}))}')
        d = GOLPES[nome]; kt = s.esc ** .4; ks = d["ks"]; t0 = t - d["bate"] * kt; parte = parte or d["alvo"]; arma = d["arma"]; ar = d.get("ar")
        if esq: arma = arma[:-1] + ("E" if arma[-1] == "D" else "D")
        PA = (alvo.alvo(parte, t) if isinstance(alvo, Ator) else pos3(alvo)); bp = alvo.pos(t) if isinstance(alvo, Ator) else PA; me = s.pos(t0 - .02); v = bp - me; v[2] = 0; dr = norm(v) if np.linalg.norm(v) > .05 else s.frente(t0); D = (dist_ or d["dist"]) * s.esc + (.10 * alvo.esc if isinstance(alvo, Ator) else 0)
        if avanca: para = bp - dr * D; para[2] = (bp[2] if ar or bp[2] > .3 else me[2]); far = dist(me, para); td = lim(far / 16, .10, .38) if far > .3 else .12; s._mov(t - td - .01, t - .01, para, "entra" if far > 1 else "suave"); (s.acao(t - td - .12, td + .02, lambda u: pose("ninja_") if 0 else ciclo(.15 + (u - t) * 2.2, "ninja"), .08, .05) if far > 2.2 and not ar else None); s.marcas.append((t - td, "arranque", far)) if far > 2.2 else None
        s.vira(rumo(dr), t0 - .05, .1); f = lambda u: (espelha if esq else (lambda x: x))(toca(ks, (u - t0) / kt)); s.acao(t0, ks[-1][0] * kt, f, .05, .16)
        memo = {}
        def P(u):
            if not isinstance(alvo, Ator): return PA - dr * .08 * s.esc
            if "x" not in memo or memo["v"] != (len(s.acoes), len(alvo.acoes)): memo["x"] = s._encosta(arma, alvo, parte, dr, t); memo["v"] = (len(s.acoes), len(alvo.acoes))
            C, sup, fr = memo["x"]; return alvo.alvo(parte, min(u, t + .02), s.pos(t) + [0, 0, s.esc]) - dr * (sup + fr - .012 + memo.get("ex", 0.0))
        if arma.startswith(("mao", "pe")): s.miras.append((arma, t - .005, t + .03, P, .05 * kt, .09 * kt))
        if avanca and isinstance(alvo, Ator) and arma != "lamina": s._alcanca(arma, alvo, parte, dr, t, P, memo, {"direto": .93, "jab": .95, "chute_frontal": .95, "chute_alto": .96}.get(nome, 0))
        s.rt.clear(); s.marcas.append((t0 + d["bate"] * kt * .55, "vento", forca)); s.c.golpes.append(dict(t=t, de=s, em=alvo if isinstance(alvo, Ator) else None, p=PA - dr * .1, dir=dr, forca=forca, nome=nome, fx=fx, parte=parte, arma=arma))
        if isinstance(alvo, Ator) and reage: alvo.apanha(dr, t, forca, parte, "voa" if reage == "auto" and forca >= 7 else "recua" if reage == "auto" else reage, nome=nome, **k)
        return t0 + ks[-1][0] * kt
    def _golpe_real(s, c, nome, alvo, t, forca, parte, avanca, esq, reage, fx, k):
        """Golpe de gente de verdade com a batida do anime: recolhe e PRENDE, dispara em 2 ou 3 quadros, trava no impacto, e o corpo termina o movimento."""
        m = c.m; kt = s.esc ** .4; rc, b = m["recolhe"], m["bate"]; arma = m["arma"]; parte = parte or m["alvo"]; lam = getattr(s, "lamina", None) if nome.startswith(("corte", "estocada")) else None
        if esq and not lam: arma = arma[:-1] + ("E" if arma[-1] == "D" else "D")
        else: esq = False
        ant = max([g["t"] for g in s.c.golpes if g["de"] is s and g["t"] < t - .01] + [-9.0]); F = lim((b - rc) * .55, .07, .12) * kt; pre = lim(t - ant - .09, F + .08, (.36 + .018 * forca) * kt); seg = pre - F; prende = seg * .34; de = max(0.0, rc - (seg - prende) * 1.35); t0 = t - pre; h = (.035 + .007 * forca) * kt; sobra = min(c.dur - b - .02, .85); fim = t + h + sobra / 1.15; ex = 1.16 + .034 * forca
        ini, pos_ = CL.tempo([(t0, de), (t0 + seg - prende, rc - .025), (t - F, rc)]), CL.tempo([(t, b), (t + h, b + .018), (fim, b + .02 + sobra)]); u = lambda q: ini(q) if q < t - F else pos_(q) if q > t else rc + (b - rc) * lim((q - t + F) / F) ** 1.35
        if not any(q[1] is not None and q[0] <= t0 for q in s.olhos[-1:]): s.olha(alvo if isinstance(alvo, Ator) else pos3(alvo), t0 - .12, .12)
        if isinstance(alvo, Ator) and not any(q[1] is not None and q[0] <= t0 for q in alvo.olhos[-1:]): alvo.olha(s, t0 - .05, .15)
        PA = alvo.alvo(parte, t) if isinstance(alvo, Ator) else pos3(alvo); bp = alvo.pos(t) if isinstance(alvo, Ator) else PA; me = s.pos(t0); g0 = s.giro(t0); v = bp - s.pos(t0 - .02); v[2] = 0; dr = norm(v) if np.linalg.norm(v) > .05 else s.frente(t0)
        R, p = resolve(s.md, c.pose(b, esq, ex), (0, 0, 0), 0, s.esc); on = O[arma]; W = (p[on] + (R[on] @ (norm((.25, 1, .15)) * lam * .68 + [.07, 0, 0]) if lam else 0)) * s.esc; q = W - p[O["quadril"]] * s.esc; gC = rumo(dr) - rumo([q[0], q[1], 0]); rb, hb = c.raiz(b, esq); e = s.esc * (s.md.coxa + s.md.canela); H = rz(gC - hb); zA = bp[2] if bp[2] > .3 and isinstance(alvo, Ator) else me[2]
        Pc = [PA - rz(gC) @ W - dr * ((.10 if isinstance(alvo, Ator) else .04) * s.esc)]; Pc[0][2] = zA; sobe = [0.0]; afasta = (.24 if arma[0] == "p" else .46) * s.esc * (1 if avanca else 0)
        def crua(x):
            d = H @ (c.raiz(u(x), esq)[0] - rb) * e
            if x > t: f = d @ dr; d = d * .55 - dr * max(0.0, f * .55 - .22 * s.esc)   # passou do alvo: o corpo não atravessa o outro
            return Pc[0] + d - dr * afasta * (1 - suave(t - F * 1.7, t - .004, x))   # prepara de longe e entra junto com o golpe
        longe = dist(crua(t0)[:2], me[:2]) if avanca else 0; corre_ = longe > 1.5 * s.esc; td = lim(longe / (15 * s.esc ** .5), .12, min(.42 * kt, max(.12, t - ant - pre))) if corre_ else 0
        if corre_: me = s.pos(t0 - td); s.cam_ = [k_ for k_ in s.cam_ if k_[0] < t0 - td]; s.cam_.append((t0 - td, t0, me, None, lambda x: mix(me, crua(t0), FACIL["entra"](lim((x - t0 + td) / td)) * .35 + .65 * lim((x - t0 + td) / td)), 0)); s.acao(t0 - td - .08, td + .03, lambda x: CL.passada(CL.banco()["c_correr"], .25 + (x - t0) * 2.3 / kt, 1.3) if longe < 5 * s.esc else ciclo(.15 + (x - t0) * 2.2 / kt, "ninja"), .09, .07); s.marcas.append((t0 - td, "arranque", longe)); g0 = rumo(dr)
        if avanca:
            w0 = (lambda: 0.0) if corre_ else (lambda: me - crua(t0)); cai = lambda: max(.16, math.sqrt(2 * sobe[0] / G)); f = lambda x: crua(x) + w0() * (1 - suave(t0, t - .03, x)) + np.array([0, 0, sobe[0] * suave(t - .16, t - .01, x) * (1 - lim((x - t - .08) / cai()) ** 2)]); s.cam_ = [k_ for k_ in s.cam_ if k_[0] < t0]; s.cam_.append((t0, max(fim, t + .6), me, None, f, 0))
        gy = lambda x: gC + c.raiz(u(x), esq)[1] - hb; d0 = (g0 - gy(t0) + PI) % (2 * PI) - PI; s.gir = [k_ for k_ in s.gir if k_[0] < t0 - td]
        if corre_: s.gir.append((t0 - td, t0, s.giro(t0 - td), rumo(dr)))
        volta = fim - .22; s.gir.append((t0, volta, lambda x: gy(x) + d0 * (1 - suave(t0, t - F * .6, x)), None)); gv = gy(volta); s.gir.append((volta, volta + .3, gv, rumo(dr)))
        s.acao(t0, fim - t0 - .16, lambda x: c.pose(u(x), esq, ex), min(.10, pre * .4), .26); memo = {}
        def P(x):
            if not isinstance(alvo, Ator): return PA - dr * .05 * s.esc
            if "x" not in memo or memo["v"] != (len(s.acoes), len(alvo.acoes)): memo["x"] = s._encosta(arma, alvo, parte, dr, t); memo["v"] = (len(s.acoes), len(alvo.acoes))
            C, sup, fr = memo["x"]; return alvo.alvo(parte, min(x, t + .02), s.pos(t) + [0, 0, s.esc]) - dr * (sup + fr - .012 + memo.get("ex", 0.0))
        if lam: s._lamina(arma, lam, PA, dr, t, Pc, avanca)
        else:
            s.miras.append((arma, t - .004, t + .03 + h * .5, P, .05 * kt, .10 * kt))
            if avanca and isinstance(alvo, Ator): s._alcanca(arma, alvo, parte, dr, t, P, memo, min(.95, m["ext"] * .97), (Pc, sobe))
        s.rt.clear(); s.marcas.append((t - F * .5, "vento", forca)); s.c.golpes.append(dict(t=t, de=s, em=alvo if isinstance(alvo, Ator) else None, p=PA - dr * .1, dir=dr, forca=forca, nome=nome, fx=fx, parte=parte, arma="lamina" if lam else arma))
        if isinstance(alvo, Ator) and reage: alvo.apanha(dr, t, forca, parte, "voa" if reage == "auto" and forca >= 7 else "recua" if reage == "auto" else reage, nome=nome, **k)
        return fim
    def _lamina(s, arma, comp, PA, dr, t, Pc, avanca):
        """Espada: o fio passa pelo alvo na hora certa (acerta a altura das mãos e a distância dos pés)."""
        dz = [0.0]; La = (s.md.bra + s.md.ante) * s.esc; fio = lambda: s.osso(arma, t, True, norm((.25, 1, .15)) * comp * .68 + [.07, 0, 0])
        def ad(u):
            if not dz[0] or not t - .3 < u < t + .3: return None
            X = np.zeros(NP); X[S["me"]] = X[S["md"]] = (0, 0, dz[0] * suave(t - .3, t - .02, u) * (1 - suave(t + .04, t + .3, u))); return X
        s.adic.append(ad)
        for _ in range(6):
            s.rt.clear(); e = PA - fio(); dz[0] = lim(dz[0] + e[2] / La * .8, -.55, .45)
            if avanca: Pc[0] = Pc[0] + [e[0], e[1], 0]
            if np.linalg.norm(e[:2]) < .01 and abs(e[2]) < .05: break
        s.rt.clear()
    def _fundo(s, arma, alvo, parte, dr, t):
        """Quanto a arma já entrou na pele do outro na linha do golpe (metros; negativo = ainda falta)."""
        C, _, _ = s._encosta(arma, alvo, parte, dr, t); R, p = s.esqueleto(t); V = s.hb.pele(arma.replace("joelho", "canela"), R, p, s.esc) - C; R, p = alvo.esqueleto(t); q = HB.SINONIMOS.get(parte, parte); n = q if q in HB.PARTES else min((q + l for l in "DE"), key=lambda n: dist(alvo.alvo(n, t), C)); T = alvo.hb.pele(n, R, p, alvo.esc) - C; la = lambda X, c: np.linalg.norm((X - c) - ((X - c) @ dr)[:, None] * dr, axis=1)
        k = la(V, np.zeros(3)) < .07 * alvo.esc; V = V[k] if k.any() else V; f = V[np.argmax(V @ dr)]; k = la(T, f) < .06 * alvo.esc; T = T[k] if k.any() else T; return float(f @ dr - (T @ dr).min())
    def _alcanca(s, arma, alvo, parte, dr, t, P, memo, estica=0, real=None):
        """Ajusta onde o lutador para (e se precisa saltar) até o golpe encostar de verdade, seja o alvo criança ou gigante."""
        i = next((k for k in range(len(s.cam_) - 1, -1, -1) if abs(s.cam_[k][1] - (t - .01)) < 1e-6), None); sobe = 0.0; jo = arma.startswith("joelho"); est = [0.0]; s.adic.append(lambda u: (_soma_q(est[0] * suave(t - .14, t - .02, u) * (1 - suave(t + .06, t + .26, u))) if est[0] and t - .15 < u < t + .27 else None))   # estica as pernas e fica na ponta dos pés
        if i is None and real is None: return
        if jo:   # joelho na altura do alvo (criança): sobe menos a perna
            y = s.osso(arma.replace("joelho", "canela"), t)[2] - alvo.alvo(parte, t, s.pos(t))[2]; b = lim(y / s.esc - .03, 0, .45); pn = "fd" if arma[-1] == "D" else "fe"
            if b > .02: s.adic.append(lambda u: (_soma_z(pn, -b * suave(t - .2, t - .03, u) * (1 - suave(t + .08, t + .26, u))) if t - .2 < u < t + .26 else None))
        for volta in range(10):
            s.rt.clear(); alvo.rt.clear(); fu = s._fundo(arma, alvo, parte, dr, t) - .018
            if jo: y = s.osso(arma.replace("joelho", "canela"), t); e = -dr * fu + [0, 0, lim(alvo.alvo(parte, t, y)[2] - y[2] - .02, 0, .9)]
            else:
                e = P(t) - s.osso(arma, t)
                if np.linalg.norm(e) < .012: memo["ex"] = lim(memo.get("ex", 0.0) + fu * .9, -.32, .30); s.rt.clear(); e = P(t) - s.osso(arma, t)   # o braço alcança: afina; senão, primeiro chega perto
            x = 0.0
            if estica and volta < 7 and not (jo or sobe):   # soco reto e chute batem com o membro esticado: se chegou perto demais, o corpo fica mais atrás
                R, p = s.esqueleto(t); o = O[("braco" if arma[:3] == "mao" else "coxa") + arma[-1]]; L = ((s.md.bra + s.md.ante) if arma[:3] == "mao" else (s.md.coxa + s.md.canela)) * estica; d = P(t) / s.esc - p[o]; h = d @ dr; la = d @ d - h * h
                if d @ d < L * L and L * L > la: x = (math.sqrt(L * L - la) - h) * s.esc
            if np.linalg.norm(e) < .006 and abs(fu) < .008 and x < .02: break
            e = e - dr * x * .9
            v = np.array([dr[0], dr[1], 0]) * float(e @ dr); z = max(0.0, e[2]) if e[2] > .012 or sobe else 0.0; q = min(z / s.esc, max(0.0, .035 - s.pose(t)[S["q"]][2])); est[0] += q; z = max(0.0, z - q * s.esc); z = z if z > .03 or sobe else 0.0; sobe += z
            if real: real[0][0] = real[0][0] + v; real[1][0] = sobe; continue
            k = list(s.cam_[i]); k[3] = np.asarray(k[3], float) + v + [0, 0, z]; s.cam_[i] = tuple(k)
        s.rt.clear()
        if sobe > .02 and not real: q = np.asarray(s.cam_[i][3], float).copy(); q[2] -= sobe; s._mov(t + .10, t + .10 + max(.2, math.sqrt(2 * sobe / G)), q, "entra")
    def contato(s, g):
        """Ponto exato do toque de um golpe (pele com pele)."""
        al = g["em"]
        if al is None: return g["p"]
        C, sup, _ = s._encosta(g["arma"], al, g["parte"], g["dir"], g["t"]); return C - g["dir"] * sup
    def apanha(s, dr, t, forca=5.0, parte="cabeca", jeito="recua", sobe=None, nome="", rosto="dor", **k):
        """Reação: recua, dobra, cabeca, bloqueia, voa."""
        dr = norm([dr[0], dr[1], 0]); loc = rz(-s.giro(t)).dot(dr); fx, fy = loc[0], loc[1]; f = lim(forca / 6, .25, 1.3)
        if jeito != "bloqueia" and rosto: s.rosto(rosto, t, .03); s.rosto("raiva", t + .55 + .1 * forca, .2)
        if jeito == "voa": sob = (forca * .26 if sobe is None else sobe); v = (dr * forca * 1.9 + np.array([0, 0, sob + (4.5 if nome == "uppercut" else 0)])) * max(1.0, s.esc) ** .5; return s.arremessado(v, t + .015, **{**dict(gira=.62 if nome == "uppercut" or forca >= 9 else 0.0), **k})
        q_ = HB.SINONIMOS.get(parte, parte); cabe = q_ in ("cabeca", "pescoco"); up = nome == "uppercut"; base_ = q_.rstrip("DE"); perna, braco = base_ in ("coxa", "canela", "pe"), base_ in ("braco", "antebraco", "mao"); al_ = s.alvo(parte, t, s.pos(t) - dr + [0, 0, s.esc]) if perna or braco else None; la = ("D" if (rz(-s.giro(t)) @ (al_ - s.pos(t)))[0] > 0 else "E") if al_ is not None else "D"
        p0_ = s.pos(t); Lp = s.esc * (s.md.coxa + s.md.canela); tam = forca * (.05 if jeito == "bloqueia" else .13) * s.esc; kt = max(1.0, s.esc) ** .4
        def pisa(Y, u):   # os pés ficam no chão e dão dois passos para trás, em vez de escorregar
            d = rz(-s.giro(u)) @ (s.pos(u) - p0_) / Lp; pes = sorted(("fe", "fd"), key=lambda n: -(Y[S[n]][0] * fx + Y[S[n]][1] * fy))
            for n, a, b in zip(pes, (.0, .14), (.12, .30)): w = suave(a, b, (u - t) / kt); Y[S[n]] += -d * (1 - w) * [1, 1, 0] + [0, 0, .11 * math.sin(PI * lim(((u - t) / kt - a) / (b - a))) * min(1, tam / .35)]
        if perna and forca >= 6: return s.arremessado(dr * (1.2 + .25 * forca) + np.array([0, 0, 1.6]), t + .015, **{**dict(gira=0), **k})   # rasteira: perde o chão
        def X(u):
            q = (u - t) / kt; a = math.exp(-q * 5.5) * min(1, q / .03); b = suave(0, .05, q) * (1 - suave(.18, .5, q)); Y = (s._base("luta", u) + 0) if s.real else pose("guarda", q=(0, 0, -.14)); Y[S["q"]] += (fx * .10 * b, fy * .16 * b, 0)
            if s.real: pisa(Y, u)
            if jeito == "bloqueia": Y = pose("guarda", q=(0, -.10 * b, -.2), me=(.14, .40, .34), md=(-.14, .40, .34), ce=50, cd=50, t=(10 - 12 * a, 0, 0), c=(14, 0, 24)); return Y
            if perna: Y[S["f" + la.lower()]] += np.array([fx * .50, fy * .52 - .05, .20]) * f * b; Y[S["q"]] += (fx * .06 * b, fy * .04 * b, -.36 * f * b); Y[S["t"]] += (40 * f * b, (16 if la == "D" else -16) * f * b, 0); Y[S["c"]] += (14 * f * b, 0, 0); Y[S["me"]] += np.array([-.30, .0, -.10]) * f * b; Y[S["md"]] += np.array([.30, .0, -.10]) * f * b; return Y
            if braco: Y[S["m" + la.lower()]] += np.array([(.62 if la == "D" else -.62), fy * .55, -.20]) * f * b; Y[S["t"]] += (4 * b, 0, (-58 if la == "D" else 58) * (1 if fy < 0 else -1) * f * b); Y[S["c"]] += (0, 0, (-20 if la == "D" else 20) * f * a); return Y
            if q_ == "peito": Y[S["t"]] += (-44 * f * b * (1 if fy < 0 else -1), 0, 10 * fx * f * b); Y[S["c"]] += (44 * f * a * (1 if fy < 0 else -1), 0, 0); Y[S["me"]] += np.array([-.28, .34, .10]) * f * b; Y[S["md"]] += np.array([.28, .34, .10]) * f * b; Y[S["q"]] += (0, fy * .05 * b, -.03 * b); return Y
            if cabe: Y[S["c"]] += ((-54 if fy < 0 else 40) * f * a * (1.2 if up else 1), 26 * fx * f * a, (34 * (1 if nome == "gancho" else .5)) * f * a); Y[S["t"]] += (-24 * f * b * (1 if fy < 0 else -1), 12 * fx * f * b, 20 * f * b); Y[S["me"]] += np.array([-.20, -.25, -.30]) * f * b; Y[S["md"]] += np.array([.24, -.20, -.34]) * f * b
            else: Y[S["b"]] += (26 * f * b, 0, 0); Y[S["t"]] += (34 * f * b, 0, 0); Y[S["c"]] += (16 * f * b, 0, 0); Y[S["qr"]] += (8 * b, 0, 0); Y[S["me"]] = mix(Y[S["me"]], np.array([.10, .62, -.40]), b); Y[S["md"]] = mix(Y[S["md"]], np.array([-.10, .62, -.40]), b); Y[S["q"]] += (0, -.10 * b, -.06 * b)
            return Y
        s.acao(t, .42 * kt, X, .012, .25 * kt); s._mov(t + .01, t + .34 * kt, s.pos(t) + dr * tam, "sai"); s.marcas.append((t + .04, "arrasta", tam)); return t + .5 * kt
    def carrega(s, t, dur=1.5, cor="#35b8ff", tipo="poder"): s.posa(tipo, t, dur, .25, .3); s.aura(t, t + dur + .3, cor); s.rosto("furia" if tipo == "poder" else "determinado", t, .15); return t + dur
    def aura(s, t0, t1, cor="#35b8ff", forca=1.0): s.aura_.append((t0, t1, cor, forca)); return s
    def mira(s, mao, t0, t1, ponto, entra=.15, sai=.2): f = ponto if callable(ponto) else (lambda u: np.asarray(ponto, float)); s.miras.append((mao, t0, t1, f, entra, sai)); s.rt.clear(); return s
    def some(s, t): s.vis.append((t, False)); return s
    def aparece(s, t): s.vis.append((t, True)); return s
    def desfaz(s, t, dur=.5): s.sumico.append((t, dur, 1)); s.vis.append((t + dur, False)); return s
    def materializa(s, t, dur=.5): s.sumico.append((t, dur, -1)); s.vis.append((-8.0, False)); s.vis.append((t, True)); s.vis.sort(key=lambda b: b[0]); return s
    def dissolve(s, t):
        r = 0.0
        for a, d, k in s.sumico:
            if a <= t < a + d: u = (t - a) / d; r = u if k > 0 else 1 - u
        return r
    def brilha(s, t): return max([f * (1 - (t - a) / d) for a, d, f in s.brilhos if a <= t < a + d] or [0.0])
    def teleporta(s, para, t, dur=.16): s.desfaz(t, dur); s.vis.append((t + dur + .05, True)); s.vis.sort(key=lambda b: b[0]); s.sumico.append((t + dur + .05, dur, -1)); s._mov(t + dur + .01, t + dur + .02, para, "lin"); return t + 2 * dur + .05
    def visivel(s, t): r = True; [r := v for a, v in s.vis if a <= t]; return r
    def monta(s, veiculo, t0=0.0, t1=1e9, entra=.25):
        """Pilota a moto (ou outro veículo com banco) de t0 a t1. Para descer, use pula(t1, destino)."""
        from .veiculo import monta
        return monta(s, veiculo, t0, t1, entra)
    def leva(s, objeto, mao="D", t0=-9, t1=1e9, R=None, p=(0, 0, 0)):
        """Objeto preso no corpo. mao: "D", "E" ou o nome de qualquer osso ("peito", "antebracoE", "cabeca"...)."""
        s.itens.append((objeto, "mao" + mao if mao in ("D", "E") else mao, t0, t1, np.eye(3) if R is None else R, np.asarray(p, float))); return s
    # ---- pano, cabelo longo e peso do cabelo: simulados uma vez, guardados
    def _planta(s, fim, hz=60):
        """Pé plantado: acha no filme inteiro quando cada sola está apoiada, encosta ela no chão e tira o escorregão."""
        s.pes_ = None; s.rt.clear(); e = s.esc; n = int((fim + .6) * hz) + 2; t0 = -.5; T = t0 + np.arange(n) / hz; Q = []
        for k in ("peE", "peD"):
            if k not in s.hb.pv: return
            b, q = s.hb.pv[k]; z = q[:, 2] + s.md.P[b][:, 2]; w = np.where(z < z.min() + .016)[0]; w = w[np.linspace(0, len(w) - 1, 40).astype(int)]; Q.append((b[w], q[w]))
        V = np.zeros((n, 2, 40, 3)); z0 = np.zeros(n); ok = np.ones(n, bool)
        viv = s._vivo(T)
        for i, t in enumerate(T):
            if not viv[i] and i: z0[i], V[i], ok[i] = z0[i - 1], V[i - 1], False; continue
            R, p = s.esqueleto(t); z0[i] = s.pos(t)[2]; X = s.pose(t); ok[i] = float(X[S["ar"]][0]) < .3 and np.abs(X[S["corpo"]]).max() < 25 and not any(a <= t < b for a, b, _, _ in s.preso) and s._nome_base(t) not in ("flutuar", "flutua", "voar", "voo", "voo_rapido", "deitado", "brucos", "sentado")
            for f, (b, q) in enumerate(Q): V[i, f] = (p[b] + np.einsum("nij,nj->ni", R[b], q)) * e
        ok &= np.abs(np.gradient(z0) * hz) < .15; vc = np.linalg.norm(np.gradient(np.stack([s.pos(t)[:2] for t in T]), axis=0), axis=1) * hz; O_ = np.zeros((n, 7)); k_ = e ** .5; ap = np.zeros((n, 2), bool); dv = np.gradient(V, axis=0) * hz
        for f in range(2):
            j = V[:, f, :, 2].argmin(1); h = V[np.arange(n), f, j, 2] - z0; vm = dv[np.arange(n), f, j]; c = ok & (h < .065 * e) & (np.linalg.norm(vm, axis=1) < (.65 + .22 * vc) * k_); o = np.zeros((n, 3)); i = 0; C = []
            while i < n:   # trechos de apoio: tapa buraquinho, ignora toque de raspão
                if c[i]:
                    a = i
                    while i < n and (c[i] or (c[i:i + 4].any() and ok[i])): i += 1
                    if i - a >= .08 * hz: C.append((a, i))
                i += 1
            for a, b in C: d = -np.cumsum(vm[a:b, :2] / hz, 0); d -= (d.max(0) + d.min(0)) / 2; m = np.linalg.norm(d, axis=1).max(); d *= min(1, .17 * e / max(m, 1e-6)); o[a:b, :2] = d; o[a:b, 2] = -h[a:b]; ap[a:b, f] = True
            L = [(0, 0)] + C + [(n, n)]
            for (a0, a1), (b0, b1) in zip(L, L[1:]):   # no ar o acerto some aos poucos
                if b0 <= a1: continue
                g = np.arange(a1, b0); u = (g - a1 + 1) / (b0 - a1 + 1); A, B = (o[a1 - 1] if a1 else 0 * o[0]), (o[b0] if b0 < n else 0 * o[0]); cur = (b0 - a1) < .30 * hz; w0 = 1 - _rampa_(0, 1 if cur else min(1, .16 * hz / (b0 - a1)), u); w1 = _rampa_(0 if cur else 1 - min(1, .16 * hz / (b0 - a1)), 1, u); o[g] = A * w0[:, None] + B * w1[:, None]
            o[:, 2] = np.where(ok, np.maximum(o[:, 2], -h), o[:, 2])   # nunca entra no chão
            for _ in range(2): o[1:-1] = (o[:-2] + 2 * o[1:-1] + o[2:]) / 4
            O_[:, f * 3:f * 3 + 3] = o * np.where(ok | ap[:, f], 1, 0)[:, None]
        b = np.where(ap, O_[:, [2, 5]], 0).sum(1) / np.maximum(ap.sum(1), 1); w = np.hanning(int(.22 * hz) | 1); O_[:, 6] = np.convolve(np.pad(b, len(w) // 2, mode="edge"), w / w.sum(), "valid")[:n] * .7; s.pes_, s.t_pes, s.hz_pes, s.apoio = np.clip(O_, -.2 * e, .2 * e), t0, hz, ap; s.rt.clear()
    def prepara(s, fim, hz=60):
        """Simula cabelo, capa, cachecol e saia do filme inteiro (uma vez só)."""
        s.sim = {}; s.corr_rt = list(s.P.correntes); s.corr = []; n = int((fim + .6) * hz) + 2; s.hz, s.t_sim = hz, -.5; B0 = s.md.P; cab = np.zeros((n, 2)); v, x = np.zeros(2), np.zeros(2); ant = None; caps = [("quadril", "peito", .135), ("coxaE", "canelaE", .085), ("coxaD", "canelaD", .085), ("canelaE", "peE", .065), ("canelaD", "peD", .065), ("peito", "pescoco", .125)]
        Rs, Ps, Ws = np.zeros((n, NO, 3, 3)), np.zeros((n, NO, 3)), np.zeros((n, 3))
        viv = s._vivo(s.t_sim + np.arange(n) / hz)
        for i in range(n):
            if not viv[i] and i: Rs[i], Ps[i], Ws[i], cab[i] = Rs[i - 1], Ps[i - 1], Ws[i - 1], x; continue
            t = s.t_sim + i / hz; R, p = s.esqueleto(t); Rs[i], Ps[i] = R[:NO], p[:NO]; hc = p[O["cabeca"]] * s.esc; Rc = R[O["cabeca"]]; vel = np.zeros(3) if ant is None else (hc - ant) * hz; ant = hc; w = Ws[i] = s.c.vento(t, hc); al = np.clip(np.array([(vel - w) @ Rc[:, 1] * .035, -((vel - w) @ Rc[:, 0]) * .035]), -.55, .55)
            for _ in range(2): v += ((al - x) * 190 - v * 13) / hz / 2; x = x + v / hz / 2
            cab[i] = x
        CA, CB = (np.stack([Ps[:, O[q[k]]] for q in caps], 1) * s.esc for k in (0, 1)); r = np.array([(q[2] * (s.md.k["tronco"] if q[2] > .1 else s.md.k["perna"]) + .012) * s.esc for q in caps])
        for c in s.corr_rt:
            Q = np.array(c["P"], float); pi = c["pai"]; Rep = (Ps[:, pi][:, None, None] + np.einsum("abk,njk->nabj", Q - B0[pi], Rs[:, pi])) * s.esc; leve = bool(c.get("leve")); rig = 38.0 if leve else 110.0 if c["nome"].startswith("asa") else 9.0 if c["nome"] != "saia" else 60.0
            s.sim[c["nome"]] = _panos(Rep, Ws, CA, CB, r, np.linalg.norm(np.diff(Q, axis=0), axis=2) * s.esc, np.linalg.norm(np.roll(Q, -1, 1) - Q, axis=2) * s.esc, float(hz), 2, s.c.chao + .015, leve, rig, bool(c["fechado"]), G, Ps[:, pi] * s.esc + Rs[:, pi, :, 2] * (Q[0, :, 2].max() - B0[pi][2]) * s.esc, Rs[:, pi, :, 2].copy(), {"capa": .05 * s.esc, "saia": .0}.get(c["nome"], 1e9))   # teto: capa e saia enchem para trás, nunca viram por cima da cabeça
        if s.P.boneco and len(s.P.js):
            k = s.P; nb = NO + NX; RB, PB = np.zeros((n, nb, 3, 3)), np.zeros((n, nb, 3)); RB[:, :NO], PB[:, :NO] = Rs, Ps * s.esc
            for i in range(n):
                if not viv[i] and i: RB[i, NO:], PB[i, NO:] = RB[i - 1, NO:], PB[i - 1, NO:]; continue
                a, b = k.extras(Rs[i], Ps[i]); RB[i, NO:], PB[i, NO:] = a, b * s.esc
            hc = np.stack([PB[:, O["cabeca"]] + np.einsum("nij,j->ni", Rs[:, O["cabeca"]], np.array(q)) * s.esc * s.md.k["cabeca"] for q in ((0, .0, .10), (0, .012, .075))], 1); CA2, CB2 = np.concatenate([CA, hc[:, :1], hc[:, 1:]], 1), np.concatenate([CB, hc[:, :1] + 1e-4, hc[:, 1:] + 1e-4], 1); r2 = np.r_[np.array([.105, .078, .078, .055, .055, .070]) * s.esc, np.array([.108, .092]) * s.esc * s.md.k["cabeca"]]
            s.sim["molas"] = _solta(RB, PB, Ws, k.mp, k.mt, k.mk, k.mpai, nb, k.P0[:nb], CA2, CB2, r2, float(hz), s.esc)
        s.sim["cab"] = cab; s.corr = s.corr_rt or [dict(nome=None)]; s.rt.clear()
    def _vivo(s, T):
        """Em que instantes vale a conta: quando aparece, com um segundo de folga para o pano assentar."""
        v = np.array([s.visivel(t) for t in T]); h = int(round(1 / max(T[1] - T[0], 1e-3))); k = np.convolve(v, np.ones(2 * h + 1), "same") > 0; return k
    _CALC = ("pes_", "t_pes", "hz_pes", "apoio", "sim", "hz", "t_sim")
    def _chave(s, fim):
        """Assinatura do movimento: amostras do esqueleto e do vento. Igual = não precisa simular de novo."""
        import hashlib, json; d = os.path.dirname(os.path.abspath(__file__)); h = hashlib.sha1(repr((fim, s.c.chao, s.vis, [p[:2] for p in s.preso])).encode() + json.dumps(s.f, sort_keys=True, default=str).encode()); [h.update(open(os.path.join(d, a), "rb").read()) for a in ("ator.py", "corpo.py", "boneco.py", "acessorio.py", "clipes.py", "pose.py")]
        T = np.unique(np.round(np.r_[np.arange(-.5, fim + .5, .125), [x for a in s.c.atores for m in a.miras for x in (m[1] - .03, m[1], m[2])], [e["t"] + .02 for e in s.c.golpes]], 3)); viv = s._vivo(np.arange(-.5, fim + .6, 1 / 60))
        for t in T:
            if viv[min(int((t + .5) * 60), len(viv) - 1)]: R, p = s.esqueleto(float(t)); h.update(np.round(R[:NO], 3).astype("f4").tobytes()); h.update(np.round(p[:NO] * s.esc, 3).astype("f4").tobytes()); h.update(np.round(s.c.vento(float(t), p[0] * s.esc), 2).astype("f4").tobytes())
        return h.hexdigest()[:20]
    def _sim(s, nome, t):
        A = s.sim[nome]; x = lim((t - s.t_sim) * s.hz, 1, len(A) - 3); i = int(x); u = x - i; p0, p1, p2, p3 = (A[i + k].astype(float) for k in (-1, 0, 1, 2)); return .5 * (2 * p1 + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (3 * p1 - p0 - 3 * p2 + p3) * u ** 3)
    def matrizes(s, t):
        """(n,3,4) de todos os ossos, com as correntes."""
        R, p = s.esqueleto(t); M = np.zeros((s.P.nos, 3, 4)); e = s.esc; M[:NO, :, :3] = R * e; M[:NO, :, 3] = p * e - np.einsum("nij,nj->ni", R * e, s.md.P)
        if s.P.boneco:
            k = s.P; RX, PX = k.extras(R[:NO], p[:NO], s._mira_olho(t)); nb = NO + NX; M[NO:nb, :, :3] = RX * e; M[NO:nb, :, 3] = PX * e - np.einsum("nij,nj->ni", RX * e, k.PX0)
            if len(k.js):
                RB, PB = np.concatenate([R[:NO], RX]), np.concatenate([p[:NO], PX]) * e; X = s._sim("molas", t) if "molas" in s.__dict__.get("sim", {}) else None
                if X is None: X = np.array([PB[q] + e * RB[q] @ (k.mt[i] - k.P0[q]) if q < nb else np.zeros(3) for i, q in enumerate(k.mpai)], "f4")
                M[nb:nb + len(k.js)] = _molas_m(RB, PB, np.ascontiguousarray(X, "f4"), k.mp, k.mt, k.mpai, nb, k.P0[:nb], e)
        for c in s.corr:
            if not c.get("nome"): continue
            X = s._sim(c["nome"], t); Q = np.array(c["P"]); nf, nc = Q.shape[:2]; pi = c["pai"]; gd = lambda Z: np.gradient(Z, axis=0); D0, D1 = gd(Q), gd(X)
            if nc > 1: W = lambda Z: (np.roll(Z, -1, 1) - np.roll(Z, 1, 1)) if c["fechado"] else np.gradient(Z, axis=1); A0, A1 = W(Q), W(X)
            else: A0 = np.tile(np.array([1.0, 0, 0]), (nf, 1, 1)); A1 = np.tile(R[pi][:, 0], (nf, 1, 1))
            def F(d, a): d = d / np.maximum(np.linalg.norm(d, axis=-1, keepdims=True), 1e-9); a = a - d * (a * d).sum(-1, keepdims=True); a = a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9); return np.stack([a, d, cruz(a, d)], -1)
            K = np.einsum("...ij,...kj->...ik", F(D1, A1), F(D0, A0)) * e; i = c["i0"]; n = nf * nc; M[i:i + n, :, :3] = K.reshape(n, 3, 3); M[i:i + n, :, 3] = (X - np.einsum("...ij,...j->...i", K, Q)).reshape(n, 3)
        return M
    # ---- rosto
    def _mira_olho(s, t):
        """Para onde a íris aponta (-1 a 1, -1 a 1)."""
        r = (0.0, 0.0)
        for t0, n, tr in s.exps:
            if t0 <= t: q = (RO.expr(n) if isinstance(n, str) else n)["olhar"]; w = suave(0, 1, (t - t0) / max(tr, .01)); r = (mix(r[0], q[0], w), mix(r[1], q[1], w))
        ol, w = s._olha(t + .10); gx = gy = 0   # o olho acha o alvo primeiro; a cabeça chega depois
        if ol is not None and w > .05: R, p = s.esqueleto(t); d = R[O["cabeca"]].T @ norm(ol / s.esc - p[O["cabeca"]] - R[O["cabeca"]] @ np.array([0, .05, .1])); gx, gy = lim(d[0] * 1.9, -1, 1) * w, lim(d[2] * 1.7, -1, 1) * w
        sac = ruido1(math.floor(t * 1.7 + s.s) * 1.37, 3) * .10; return lim(r[0] + gx + sac, -1, 1), lim(r[1] + gy, -1, 1)
    def expressao(s, t, boca=None):
        r, a = RO.expr("neutro"), None
        for t0, n, tr in s.exps:
            if t0 <= t: r = RO.mistura(r, RO.expr(n) if isinstance(n, str) else n, suave(0, 1, (t - t0) / max(tr, .01)))
        # piscadas e olhar (a íris do boneco gira em _mira_olho)
        k = math.floor((t + s.s) / 2.9); tp = k * 2.9 - s.s + 1.1 + 1.3 * ((k * .618) % 1); pis = max([suave(-.055, -.005, t - a) * (1 - suave(.015, .13, t - a)) for a in [tp, *(q[0] + .06 for q in s.olhos[1:] if abs(t - q[0]) < .3)]])
        if not getattr(s, "sem_piscar", 0) and r["arco"] < .5 and r["fecha"] < .5 and r["olho"] > .15: r["olho"] *= 1 - pis * .97
        ol, w = s._olha(t); gx = gy = 0
        if ol is not None and w > .05: R, p = s.esqueleto(t); d = R[O["cabeca"]].T @ norm(ol / s.esc - p[O["cabeca"]] - R[O["cabeca"]] @ np.array([0, .05, .1])); gx, gy = lim(d[0] * 1.5, -1, 1) * w, lim(d[2] * 1.5, -1, 1) * w
        sac = ruido1(math.floor(t * 1.7 + s.s) * 1.37, 3) * .10; r["olhar"] = (lim(r["olhar"][0] + gx + sac, -1, 1), lim(r["olhar"][1] + gy, -1, 1))
        if boca is not None: q = boca[0]; r["ab"] = max(min(r["ab"], .1) if q < .02 else r["ab"] * .3, q); r["lar"] = mix(r["lar"], boca[1], .6); r["bico"] = boca[2]; r["dentes"] *= .45; r["sob"] += .18 * q; r["arco"] = r["arco"] if q < .02 else r["arco"]
        return r
@njit(cache=True, fastmath=True)
def _panos(Rep, W, CA, CB, r, L, La, hz, sub, piso, leve, rig, fechado, G, TQ, TU, teto):
    n, nf, nc, _ = Rep.shape; out = np.zeros((n, nf, nc, 3), np.float32); X = Rep[0].copy(); V = np.zeros((nf, nc, 3)); h = 1 / hz / sub; atr = .10 if nc == 2 else .05; dobra = 90.0 if nc == 2 else 30.0; ar = 1.7 if leve else 6.5 if nc == 2 else 3.0; fim_ = .25 if leve else .35; d = np.zeros(3); E = np.zeros((nf, nc, 3))
    for i in range(n):
        for q in range(sub):
            u = (q + 1) / sub; a = max(i - 1, 0); t = (a + u) / hz; X0 = X.copy(); w = W[a] * (1 - u) + W[i] * u; wn = math.sqrt(w[0] ** 2 + w[1] ** 2 + w[2] ** 2); k = .4 + .12 * wn
            tu = (1.6 * math.sin(t * 4.1) * math.sin(t * 1.7 + 1), 1.6 * math.sin(t * 3.3 + 2) * math.sin(t * 2.1), .8 * math.sin(t * 5.3 + 4))
            for f in range(nf):
                mo = rig * 1.3 * (1 + (fim_ - 1) * (f - 1) / max(nf - 2, 1))
                for c in range(nc):
                    on = math.sin(t * 5.1 + c * 1.3 - f * .8) * .55
                    for e in range(3):
                        rp = Rep[a, f, c, e] * (1 - u) + Rep[i, f, c, e] * u
                        if f == 0: X[f, c, e] = rp; continue
                        V[f, c, e] += h * (((w[e] + (tu[e] + on) * k) - V[f, c, e]) * ar - (G * .9 if e == 2 else 0) + mo * (rp - X[f, c, e]) + (dobra * (2 * X[f - 1, c, e] - X[f - 2, c, e] - X[f, c, e]) if f > 1 else 0.0)); V[f, c, e] = min(max(V[f, c, e], -25.0), 25.0); X[f, c, e] += V[f, c, e] * h   # dobra: o pano não enrola em caracol
            for _ in range(5):
                for f in range(1, nf):
                    for c in range(nc):
                        l = 0.0
                        for e in range(3): d[e] = X[f, c, e] - X[f - 1, c, e]; l += d[e] * d[e]
                        l = math.sqrt(l); al = L[f - 1, c]; m = min(max(l, al * .92), al * 1.02) / max(l, 1e-6)
                        for e in range(3): X[f, c, e] = X[f - 1, c, e] + d[e] * m
                if nc > 1:
                    for f in range(1, nf):
                        for c in range(nc):
                            b = (c + 1) % nc; l = 0.0
                            if b == 0 and not fechado:
                                for e in range(3): E[f, c, e] = 0
                                continue
                            for e in range(3): d[e] = X[f, b, e] - X[f, c, e]; l += d[e] * d[e]
                            l = math.sqrt(l); g = (l - La[f, c]) / max(l, 1e-6) * .25
                            for e in range(3): E[f, c, e] = d[e] * g
                        for c in range(nc):
                            for e in range(3): X[f, c, e] += E[f, c, e] - E[f, (c - 1) % nc, e]
                if teto < 1e8:
                    for f in range(1, nf):
                        for c in range(nc):
                            g = -teto
                            for e in range(3): g += (X[f, c, e] - TQ[a, e] * (1 - u) - TQ[i, e] * u) * TU[i, e]
                            if g > 0:
                                for e in range(3): X[f, c, e] -= g * TU[i, e]
                for z in range(len(r)):
                    ax, ay, az = (CA[a, z, 0] * (1 - u) + CA[i, z, 0] * u, CA[a, z, 1] * (1 - u) + CA[i, z, 1] * u, CA[a, z, 2] * (1 - u) + CA[i, z, 2] * u); bx, by, bz = (CB[a, z, 0] * (1 - u) + CB[i, z, 0] * u - ax, CB[a, z, 1] * (1 - u) + CB[i, z, 1] * u - ay, CB[a, z, 2] * (1 - u) + CB[i, z, 2] * u - az); bb = bx * bx + by * by + bz * bz + 1e-9
                    for f in range(1, nf):
                        for c in range(nc):
                            g = ((X[f, c, 0] - ax) * bx + (X[f, c, 1] - ay) * by + (X[f, c, 2] - az) * bz) / bb; g = min(max(g, 0.0), 1.0); d[0] = X[f, c, 0] - ax - g * bx; d[1] = X[f, c, 1] - ay - g * by; d[2] = X[f, c, 2] - az - g * bz; l = math.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2)
                            if l < r[z]:
                                for e in range(3): X[f, c, e] += d[e] / max(l, 1e-6) * (r[z] - l)
                for f in range(1, nf):
                    for c in range(nc): X[f, c, 2] = max(X[f, c, 2], piso)
            for f in range(nf):
                for c in range(nc):
                    for e in range(3): V[f, c, e] = min(max((X[f, c, e] - X0[f, c, e]) / h, -40.0), 40.0) * .995
            for f in range(1, nf):   # atrito de dentro do pano: a ponta não vira chicote
                for c in range(nc):
                    for e in range(3): V[f, c, e] += (V[f - 1, c, e] - V[f, c, e]) * atr
        out[i] = X.astype(np.float32)
    return out
def _vida(u, s): X = np.zeros(NP); X[S["t"]] = (1.0 * math.sin(u * 1.9 + s), 0, .8 * ruido1(u * .4, s)); X[S["c"]] = (1.2 * ruido1(u * .6, s + 1), 1.2 * ruido1(u * .5, s + 2), 1.6 * ruido1(u * .45, s + 3)); return X
def _inv_f(f, y):
    a, b = 0.0, 1.0
    for _ in range(20): m = (a + b) / 2; a, b = (m, b) if f(m) < y else (a, m)
    return (a + b) / 2
def _inv(c, y):
    """Tempo (0-1) em que a curva chega a y."""
    a, b = 0.0, 1.0
    for _ in range(20): m = (a + b) / 2; a, b = (m, b) if FACIL[c](m) < y else (a, m)
    return (a + b) / 2
