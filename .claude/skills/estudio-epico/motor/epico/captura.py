"""Captura de movimento -> pose do estúdio. Lê BVH (CMU e parecidos) e escreve clipes no mesmo vetor de pose que o resto do motor usa.
Um clipe guarda: X (n, NP) poses, r (n, 3) caminho da bacia no chão (x, y em pernas; giro em radianos), hz, e os instantes que interessam (golpe, pouso...)."""
import re
from .pose import *
C_ = np.array([[-1., 0, 0], [0, 0, 1], [0, 1, 0]])   # BVH (Y para cima, frente Z) -> estúdio (Z para cima, frente Y)
def _eul(a, ordem):
    """ângulos (n,3) em graus na ordem dos canais -> (n,3,3)"""
    a = np.radians(a); R = np.broadcast_to(np.eye(3), (len(a), 3, 3)).copy()
    for k, e in enumerate(ordem):
        c, s = np.cos(a[:, k]), np.sin(a[:, k]); M = np.zeros((len(a), 3, 3)); i, j = {"X": (1, 2), "Y": (2, 0), "Z": (0, 1)}[e]; m = "XYZ".index(e); M[:, m, m] = 1; M[:, i, i] = M[:, j, j] = c; M[:, i, j] = -s; M[:, j, i] = s; R = R @ M
    return R
def le_bvh(arq, passo=1):
    """-> nomes, posições (n, j, 3) e giros (n, j, 3, 3) no mundo, já com Z para cima; quadros por segundo."""
    tx = open(arq, encoding="latin-1").read(); cab, mov = tx.split("MOTION"); nomes, pais, off, can, pilha = [], [], [], [], []; fim = False
    for l in cab.splitlines():
        q = l.split()
        if not q: continue
        if q[0] in ("ROOT", "JOINT"): pais.append(pilha[-1] if pilha else -1); nomes.append(q[1]); off.append((0, 0, 0)); can.append([]); atual = len(nomes) - 1
        elif q[0] == "End": fim = True; atual = None
        elif q[0] == "{": pilha.append(atual if not fim else pilha[-1])
        elif q[0] == "}": pilha.pop(); fim = False if fim else fim
        elif q[0] == "OFFSET" and not fim: off[atual] = tuple(map(float, q[1:4]))
        elif q[0] == "CHANNELS": can[atual] = q[2:]
    L = mov.strip().splitlines(); dt = float(L[1].split(":")[1]); D = np.array([np.fromstring(x, sep=" ") for x in L[2:] if x.strip()][::passo]); n = len(D); P = np.zeros((n, len(nomes), 3)); R = np.zeros((n, len(nomes), 3, 3)); k = 0
    for j, c in enumerate(can):
        v = D[:, k:k + len(c)]; k += len(c); ps = [i for i, x in enumerate(c) if "position" in x]; rs = [i for i, x in enumerate(c) if "rotation" in x]; l = _eul(v[:, rs], [c[i][0] for i in rs]); o = np.array(off[j], float)
        if ps: o = np.zeros((n, 3)); o[:, ["XYZ".index(c[i][0]) for i in ps]] = v[:, ps]
        if pais[j] < 0: P[:, j] = o; R[:, j] = l
        else: p = pais[j]; P[:, j] = P[:, p] + (R[:, p] @ np.broadcast_to(o, (n, 3))[..., None])[..., 0]; R[:, j] = R[:, p] @ l
    return nomes, P @ C_.T, C_ @ R @ C_.T, 1 / dt / passo
def _liso(x, hz, s):
    from scipy.ndimage import gaussian_filter1d
    return gaussian_filter1d(x, s * hz, axis=0, mode="nearest") if s else x
def _angs(R):
    """Matrizes -> (inclina, tomba, gira) em graus, sem salto entre quadros. Inverso de euler()."""
    p = -np.arcsin(np.clip(R[:, 2, 1], -1, 1)); l = np.arctan2(-R[:, 2, 0], R[:, 2, 2]); g = np.arctan2(-R[:, 0, 1], R[:, 1, 1]); A = np.stack([p, l, g], 1)
    B = np.stack([PI - p, l + PI, g + PI], 1)   # a outra leitura do mesmo giro: escolhe a mais perto do quadro anterior
    for i in range(1, len(A)):
        c = [x[i] + 2 * PI * np.round((A[i - 1] - x[i]) / (2 * PI)) for x in (A, B)]; A[i] = min(c, key=lambda v: np.abs(v - A[i - 1]).sum())
    return np.degrees(A)
def _rumo_cabeca(Rc): f = Rc[:, :2, 1].mean(0); return math.atan2(-f[0], f[1])
def _un(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def _esc(a, b): return (a * b).sum(-1, keepdims=True)
OSSO = dict(quadril="Hips", peito="Spine1", cabeca="Head", ombro="Arm", cotovelo="ForeArm", punho="Hand", coxa="UpLeg", joelho="Leg", pe="Foot", dedo="ToeBase")
def converte(nomes, P, R, hz, t0=0.0, t1=1e9, hz2=60, chao=None, mapa=None, fixo=False):
    """Trecho de captura -> dict(X, r, hz). Tudo em comprimentos de perna e de braço: serve para criança, herói ou gigante."""
    from .corpo import Medidas
    M = {**OSSO, **(mapa or {})}; J = {n: i for i, n in enumerate(nomes)}; i0, i1 = max(1, int(t0 * hz)), min(len(P), int(t1 * hz)); p = lambda n: P[i0:i1, J[n]]; rt = lambda n: R[i0:i1, J[n]]; n = i1 - i0; md = Medidas(dict(corpo="heroi"))
    Lm = np.median(np.linalg.norm(p("LeftUpLeg") - p("LeftLeg"), axis=1) + np.linalg.norm(p("LeftLeg") - p("LeftFoot"), axis=1)); Am = np.median(np.linalg.norm(p("LeftArm") - p("LeftForeArm"), axis=1) + np.linalg.norm(p("LeftForeArm") - p("LeftHand"), axis=1))
    L, La = md.coxa + md.canela, md.bra + md.ante; H = rt("Hips"); f = H[:, :, 1]; lad = H[:, :, 0]; f2 = np.stack([-lad[:, 1], lad[:, 0], lad[:, 2] * 0], 1); fr = np.where((np.linalg.norm(f[:, :2], axis=1) > .5)[:, None], f, f2); g = np.unwrap(np.arctan2(-fr[:, 0], fr[:, 1])); g = _liso(g, hz, .10) if not fixo else np.full(n, _rumo_cabeca(rt(M["cabeca"])))   # parado: a frente é para onde ele olha
    hp = p("Hips"); r2 = _liso(hp[:, :2], hz, .10) if not fixo else np.tile(np.median(hp[:, :2], 0), (n, 1)); z0 = chao if chao is not None else float(np.percentile(np.minimum(P[1:, J["LeftToeBase"], 2], P[1:, J["RightToeBase"], 2]), 4)); za = float(np.median([np.percentile(P[1:, J[a], 2], 8) for a in ("LeftFoot", "RightFoot")])) - z0
    c, s = np.cos(-g), np.sin(-g); G = np.zeros((n, 3, 3)); G[:, 0, 0] = c; G[:, 0, 1] = -s; G[:, 1, 0] = s; G[:, 1, 1] = c; G[:, 2, 2] = 1; loc = lambda v: (G @ v[..., None])[..., 0]; o = np.concatenate([r2, np.full((n, 1), z0)], 1); X = np.zeros((n, NP)); rel = lambda a: loc(p(a) - o) / Lm
    put = lambda nome, v: X.__setitem__((slice(None), S[nome]), v)
    hl = G @ H; h = (rel("LeftUpLeg") + rel("RightUpLeg")) / 2 + hl[:, :, 2] * .045 / L; put("q", np.stack([h[:, 0], h[:, 1], h[:, 2] - za / Lm + (md.torn - md.z_quadril) / L], 1))
    put("qr", _angs(hl)); T = G @ rt(M["peito"]); rb = np.swapaxes(hl, 1, 2) @ T; qm = np.array([quat(x) for x in rb]); meio = de_quat(qmix(np.tile([1., 0, 0, 0], (n, 1)), qm, .45)); put("b", _angs(meio)); put("t", _angs(np.swapaxes(meio, 1, 2) @ rb)); hd = np.swapaxes(T, 1, 2) @ G @ rt(M["cabeca"]); put("c", np.clip(_angs(hd), -75, 75))
    for l, lado, sg in (("e", "Left", -1), ("d", "Right", 1)):
        A, E_, W = (loc(p(lado + M[k])) for k in ("ombro", "cotovelo", "punho")); put("m" + l, (W - A) / Am); d = _un(W - A); pol = (E_ - A) - _esc(E_ - A, d) * d; forca = np.clip(np.linalg.norm(pol, axis=1, keepdims=True) / (.10 * Am), 0, 1); put("x" + l, _un(pol) * np.maximum(forca, .15)); put("c" + l, 10.0)
        ch = loc(p("Neck") if "Neck" in J else p("Spine1")); om = np.swapaxes(T, 1, 2) @ (A - ch)[..., None]; om = om[..., 0] / Am; put("o" + l, np.clip(np.stack([(om[:, 2] - np.median(om[:, 2])) * La / .045, (om[:, 1] - np.median(om[:, 1])) * La / .05], 1) * .8, -1.2, 1.8))
        # mão: giro do punho em relação ao antebraço, construído igual ao do personagem
        df = _un(W - E_); pp = np.where(forca > .3, _un(pol), pol + 1e-6); x = df * sg; y = -pp; y = _un(y - _esc(x, y) * x); Rb = np.stack([x, y, np.cross(x, y)], -1); Rh = G @ rt(lado + M["punho"]); q = np.swapaxes(Rb, 1, 2) @ Rh; tw = np.unwrap(np.arctan2(q[:, 2, 1], q[:, 1, 1])); tw = (np.degrees(_liso(tw, hz, .03)) * sg); tw -= 360 * np.round(np.median(tw) / 360); put("h" + l, np.stack([np.clip(-np.degrees(np.arcsin(np.clip(q[:, 2, 0], -1, 1))) * sg, -50, 50) * .7, np.clip(np.degrees(np.arcsin(np.clip(-q[:, 0, 1] * sg, -1, 1))), -25, 25) * .6, np.clip(tw, -110, 150)], 1))
        Q, K, F, D_ = (rel(lado + M[k]) for k in ("coxa", "joelho", "pe", "dedo")); d = _un(F - Q); pol = (K - Q) - _esc(K - Q, d) * d; fo = np.clip(np.linalg.norm(pol, axis=1, keepdims=True) / .06, 0, 1); Rp = G @ rt(lado + M["pe"]); pdir = np.stack([(Rp[:, :, 1] * 0 + _un(D_ - F))[:, i] for i in range(3)], 1)
        ny = rt(lado + M["pe"]); cima = G @ ny; up = _un(np.cross(cima[:, :, 0], pdir)); pit0 = math.asin(lim(float(-np.median(pdir[(F[:, 2] < np.percentile(F[:, 2], 30))][:, 2])), -1, 1)); eix = _un(np.cross(up, pdir) * -1); ca, sa = math.cos(pit0), math.sin(pit0); yd = _un(pdir * ca + up * sa); up = _un(up - _esc(up, yd) * yd)   # pé chapado no chão = sola reta
        put("P" + l, np.concatenate([yd, up], 1)); frente_ = (yd * np.array([1, 1, 0]) + np.array([0, 1e-3, 0])); put("y" + l, _un(_un(pol) * fo + _un(frente_) * (1 - fo) * .6)); pit = np.degrees(np.arcsin(np.clip(-yd[:, 2], -1, 1))); yaw = np.unwrap(np.arctan2(yd[:, 0], yd[:, 1])) * sg; yaw -= 2 * PI * np.round(np.median(yaw) / (2 * PI)); put("a" + l, np.stack([pit, np.degrees(yaw), 0 * pit], 1))
        W_ = F.copy(); W_[:, 2] += (md.torn - 0) / L - za / Lm; W_ *= L   # tornozelo no chão do personagem
        by = np.where(pit > 0, .088, -.05); cc = np.stack([0 * by, by, .02 - md.torn + 0 * by], 1); cy, sy = np.cos(-sg * np.radians(np.degrees(yaw))), np.sin(-sg * yaw); ori = np.zeros((n, 3, 3)); ori[:, 0, 0] = cy; ori[:, 0, 1] = -sy; ori[:, 1, 0] = sy; ori[:, 1, 1] = cy; ori[:, 2, 2] = 1; a = -np.radians(pit); ca_, sa_ = np.cos(a), np.sin(a); Rx = np.zeros((n, 3, 3)); Rx[:, 0, 0] = 1; Rx[:, 1, 1] = Rx[:, 2, 2] = ca_; Rx[:, 1, 2] = -sa_; Rx[:, 2, 1] = sa_
        fo_ = (W_ - np.array([sg * md.x_coxa, 0, md.torn]) - (ori @ cc[..., None])[..., 0] + (ori @ Rx @ cc[..., None])[..., 0]) / L; put("f" + l, fo_)
    put("de", MOLE); put("dd", MOLE); r = np.concatenate([(r2 - r2[0]) / Lm, (g - g[0])[:, None]], 1); c0, s0 = math.cos(-g[0]), math.sin(-g[0]); r[:, :2] = r[:, :2] @ np.array([[c0, s0], [-s0, c0]])
    t = np.arange(0, (n - 1) / hz, 1 / hz2); ti = np.arange(n) / hz; I = lambda V: np.stack([np.interp(t, ti, V[:, k]) for k in range(V.shape[1])], 1); return dict(X=I(X), r=I(r), hz=hz2)
