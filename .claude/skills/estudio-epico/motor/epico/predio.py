"""Construções que quebram: prédio, casa, loja, muro, torre, poste, árvore, carro e móveis, com parte de dentro."""
from .base import *
from .malha import *
from .fisica import Mundo
from . import detalhe as DE, natureza as NA
JANELA = dict(tijolo=(1.25, 1.45, .85), reboco=(1.2, 1.35, .9), concreto=(1.7, 1.5, .8), vidro=(2.3, 2.3, .28), casa=(1.3, 1.2, .95), loja=(1.3, 1.45, .85), pedra=(.9, 1.6, .9), futuro=(2.2, 1.1, 1.0), barraco=(.9, .9, 1.0))
def _prisma_hull(pol, e, O, R):
    """Cantos, planos e volume de um prisma convexo."""
    P = np.asarray(pol, float); n = len(P); d = np.roll(P, -1, 0) - P; N = np.c_[d[:, 1], -d[:, 0], np.zeros(n)]; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); V = np.r_[np.c_[P, np.zeros(n)], np.c_[P, np.full(n, e)]]; eq = np.r_[np.c_[N, -(N[:, :2] * P).sum(1)], [[0, 0, 1, -e], [0, 0, -1, 0]]]; W = V @ R.T + O; nn = eq[:, :3] @ R.T; return W, np.c_[nn, eq[:, 3] - nn @ O], abs(area2(P)) * e
class Obra:
    """Ajudante: desenha em coordenadas da construção e põe no mundo."""
    def __init__(s, F, p, g, focos, sem=0, det=1.0): s.F = F; s.p = pos3(p); s.R = rz(g); s.g = g; s.focos = [(np.asarray(c, float), r) for c, r in focos]; s.s = sem; s.k = 0; s.det = det; s.e = F.nest - 1
    def w(s, q): return s.R @ np.asarray(q, float) + s.p
    def painel(s, O, U, V, larg, alt, e, frente, fundo, lado, tipo, tam=1.15, buracos=(), fixa=False, dens=1.0):
        """Placa (larg x alt, espessura e para o lado U x V) quebrada em células. O = canto; U, V = direções."""
        U, V = np.asarray(U, float), np.asarray(V, float); R = s.R @ np.stack([U, V, np.cross(U, V)], 1); Ow = s.w(O); fo = []; s.k += 1
        for c, r in s.focos:
            q = R.T @ (c - Ow); 
            if abs(q[2] - e / 2) < r * .9 + .2 and -r < q[0] < larg + r and -r < q[1] < alt + r: fo.append((q[0], q[1], max(.35, math.sqrt(max(.05, r * r - min(abs(q[2] - e / 2), r * .9) ** 2)))))
        tam = tam / s.det; pts = pontos_quebra((0, 0, larg, alt), tam, fo, (s.s, s.k)); ids = []
        for c in voronoi2((0, 0, larg, alt), pts, buracos):
            if area2(c) < 0: c = c[::-1]
            d = np.linalg.norm(c - np.roll(c, 1, 0), axis=1) > .012; c = c[d]
            if len(c) < 3 or area2(c) < .004: continue
            H, eq, vo = _prisma_hull(c, e, Ow, R); ids.append(s.F.peca(prisma(c, e, frente, fundo, lado, Ow, R), tipo, fixa and H[:, 2].min() < s.F.chao + .25, pts=H, planos=eq, vol=vo, est=s.e))
        return ids
    def bloco(s, t, p, tipo="concreto", fixa=False, R=None, chanfro=0.0, **k):
        R0 = np.eye(3) if R is None else R; m = caixa(t, chanfro=chanfro, **k).move(s.w(p), s.R @ R0); h = np.array(t) / 2; V = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]) * h @ (s.R @ R0).T + s.w(p); return s.F.peca(m, tipo, fixa, pts=V, est=s.e)
    def malha(s, m, p=(0, 0, 0), tipo="movel", fixa=False, R=None, pts=None, **k): m = m.move(s.w(p), s.R @ (np.eye(3) if R is None else R)); return s.F.peca(m, tipo, fixa, pts=None if pts is None else np.asarray(pts) @ (s.R @ (np.eye(3) if R is None else R)).T + s.w(p), est=s.e, **k)
def _vidraca(o, O, U, V, w, h, perto):
    N = np.cross(U, V); g = dict(c="#9fc4d8", mat="vidro"); q = .05; fr = []
    R = o.R @ np.stack([U, V, N], 1); M = [caixa((w, q, .07), (w / 2, q / 2, 0), c=o.esq, mat="liso"), caixa((w, q, .07), (w / 2, h - q / 2, 0), c=o.esq, mat="liso"), caixa((q, h, .07), (q / 2, h / 2, 0), c=o.esq, mat="liso"), caixa((q, h, .07), (w - q / 2, h / 2, 0), c=o.esq, mat="liso")] + ([caixa((q * .8, h, .05), (w / 2, h / 2, 0), c=o.esq, mat="liso")] if w < 2 else [])
    m = junta(M).move(o.w(O), R); H = np.array([[x, y, z] for x in (0, w) for y in (0, h) for z in (-.03, .03)]) @ R.T + o.w(O); i = o.F.peca(m, "madeira", pts=H, vol=.02, est=o.e); o.painel(np.asarray(O) + np.asarray(N) * -.006, U, V, w, h, .012, g, g, g, "vidro", .5 if perto else 1.1); return i
def lugar_porta(p=(0, 0), larg=11.0, fundo=8.5, frente=0.0, estilo="tijolo", esp=.2, **_):
    """Onde fica a porta da frente: (ponto no chão, direção para a rua, x da porta no desenho do prédio)."""
    jw = JANELA[estilo][0]; n = max(1, int(larg // (jw + 1.15 if estilo != "vidro" else jw + .35))); x = larg / 2 - (n // 2 + .5) * larg / n
    R = rz(math.radians(frente)); return R @ np.array([x, fundo / 2, 0.0]) + pos3(p), R @ np.array([0, 1.0, 0]), x
def _porta(o, M, N, U, c, estilo, fr):
    """Porta com almofadas, puxador e batente. Fica presa na parede pela física e gira na dobradiça quando alguém passa."""
    v = estilo in ("vidro", "futuro"); mt = "metal" if v else "madeira"; R = np.stack([U, -N, [0, 0, 1.0]], 1); k = tuple(np.asarray(cor(c)) * .78)
    L = [caixa((1.22, .07, 2.2), c=c, mat=mt), *[caixa((.44, .10, h), (x, 0, z), .02, c=k if not v else "#9fc4d8", mat=mt if not v else "liso") for x in (-.28, .28) for z, h in ((.52, .82), (-.52, .86))], *[caixa((.05, .06, .16), (.50, s_ * .07, -.06), .015, c="#d9b45a", mat="metal") for s_ in (-1, 1)]]
    V = np.array([[x, y, z] for x in (-.61, .61) for y in (-.035, .035) for z in (-1.1, 1.1)]); i = o.malha(junta(L), M, "madeira", R=R, pts=V)
    b = junta([caixa((.11, .30, 2.36), (x, 0, .07), .015, c=fr, mat=mt) for x in (-.70, .70)] + [caixa((1.51, .30, .12), (0, 0, 1.19), .015, c=fr, mat=mt)]); o.malha(b, np.array(M) - N * .02, "madeira", R=R, fantasma=True)
    o.F.portas.append(dict(i=i, dob=o.w(np.array(M) - np.array(U) * .61), c=o.w(M), n=o.R @ N, u=o.R @ np.array(U, float), e=o.e)); return i
def predio(F, p=(0, 0), larg=11.0, fundo=8.5, andares=4, frente=0.0, estilo="tijolo", cor_=None, pe=3.0, cor2=None, interior=True, focos=(), sem=0, tam=1.1, resist=2.0, det=1.0, terreo=True, telhado=True, cam=(), atl=None, letreiro=None, luz=0.0, vida=True):
    """frente: ângulo em graus; 0 = porta virada para +Y. focos: [(ponto, raio)] onde vai quebrar miúdo. Devolve o número da construção."""
    e = F.nova(f"predio{F.nest}", resist=resist); o = Obra(F, p, math.radians(frente), focos, sem, det); g = rng("predio", sem); cp = dict(tijolo="#b0604a", reboco="#ecc98a", concreto="#bdbcb6", vidro="#8fa3b5", casa="#e6d3a8", loja="#b8604a", pedra="#8d877c", futuro="#dfe4ea", barraco="#b5643f"); cw = cor_ or cp[estilo]; c2 = cor2 or ("#e8e2d4" if estilo in ("tijolo", "loja", "casa") else "#6c7078"); o.esq = "#e9e6de" if estilo in ("tijolo", "casa", "loja") else "#2c3038"; mt = dict(tijolo="tijolo", loja="tijolo", reboco="reboco", concreto="concreto", vidro="concreto", casa="reboco", pedra="rocha", futuro="liso", barraco="tijolo")[estilo]; tp = "tijolo" if mt in ("tijolo", "reboco") else "concreto"
    ext = dict(c=cw, mat=mt, aux=float(g.uniform(.0, .25))); it = [dict(c=c, mat="reboco", aux=.0) for c in ("#e7dfcf", "#cfdcd6", "#e6cdb4", "#d4d3e0")]; mi = dict(c="#9a5a44" if tp == "tijolo" else "#9b968d", mat="miolo"); ladr = dict(c="#9b968d", mat="miolo"); pisos = [dict(c="#8a5c3a", mat="madeira"), dict(c="#d9d4c8", mat="azulejo", aux=.8), dict(c="#8f7b66", mat="madeira", aux=.7)]; teto = dict(c="#e9e6de", mat="liso"); esp = .2; jw, jh, jp = JANELA[estilo]; X, Y = larg, fundo; fl = dict(c="#a8a49b", mat="concreto")
    def perto(q, r=3.0): return any(np.linalg.norm(o.w(q) - c) < r + rr for c, rr in o.focos)
    o.bloco((X + .3, Y + .3, .10), (0, 0, .0), c="#8c8a85", mat="concreto", fixa=True) if terreo else None; o.bloco((X - .44, Y - .44, .012), (0, 0, .052), **(dict(c="#b98a5e", mat="madeira") if estilo == "casa" else dict(c="#dcd3c2", mat="azulejo", aux=.7)), fixa=True) if terreo and interior and estilo != "barraco" else None
    for k in range(andares):
        z0, z1 = k * pe, (k + 1) * pe; h = pe - .22; zi = z0 if k else 0.0; lojas = k == 0 and terreo and estilo in ("loja", "tijolo", "reboco", "concreto", "vidro"); ip = it[(k + sem) % 4]
        # paredes de fora: 0 frente (+Y), 1 fundo, 2 direita, 3 esquerda
        if k == 0: VF = []; lojas0 = lojas
        for f, (O, U, L) in enumerate((((X / 2, Y / 2 - esp, zi), (-1, 0, 0), X), ((-X / 2, -Y / 2 + esp, zi), (1, 0, 0), X), ((X / 2 - esp, -Y / 2 + esp, zi), (0, 1, 0), Y - 2 * esp), ((-X / 2 + esp, Y / 2 - esp, zi), (0, -1, 0), Y - 2 * esp))):
            n = max(1, int(L // (jw + 1.15 if estilo != "vidro" else jw + .35))); pas = L / n; B = []
            for i in range(n):
                x = (i + .5) * pas
                if f == 0 and k == 0 and terreo and i == n // 2: B.append((x - .65, .0, x + .65, 2.25, "porta"))
                elif f == 0 and lojas: w = min(pas - .5, 2.6); B.append((x - w / 2, .55, x + w / 2, 2.35, "j"))
                elif f < 2 or estilo == "vidro" or (i % 2 == 0): B.append((x - jw / 2, jp, x + jw / 2, min(h - .25, jp + jh), "j"))
            VF += [(k, O[0] - (b[0] + b[2]) / 2, zi + b[1], zi + b[3], b[2] - b[0]) for b in B if b[4] == "j"] if f == 0 else []
            N = np.cross(U, (0, 0, 1.0)); o.painel(O, U, (0, 0, 1), L, h, esp, ext, ip, mi, tp, tam, [b[:4] for b in B], fixa=k == 0)
            for a0, b0, a1, b1, tipo in B:
                q = np.array(O, float) + np.array(U) * a0 + np.array([0, 0, b0]) + N * esp * .55
                if tipo == "porta": _porta(o, np.array(O) + np.array(U) * (a0 + a1) / 2 + [0, 0, 1.11] + N * esp * .5, N, U, c2 if estilo != "vidro" else "#3a4350", estilo, c2 if estilo != "vidro" else "#2a3038"); xp = (np.array(O) + np.array(U) * (a0 + a1) / 2)[0]; continue
                _vidraca(o, q, np.array(U, float), np.array([0, 0, 1.0]), a1 - a0, b1 - b0, perto(q))
                if estilo in ("tijolo", "loja", "casa", "reboco") and not (k == 0 and lojas and f == 0): m_ = np.array(O) + np.array(U) * (a0 + a1) / 2 + N * (esp + .05); o.bloco((a1 - a0 + .24, .16, .09) if abs(U[0]) else (.16, a1 - a0 + .24, .09), m_ + [0, 0, b0 - .045], "concreto", c=c2, mat="concreto"); (o.bloco((a1 - a0 + .24, .12, .16) if abs(U[0]) else (.12, a1 - a0 + .24, .16), m_ + [0, 0, b1 + .08], "concreto", c=c2, mat="concreto") if estilo != "reboco" else None)
        # colunas nos cantos de dentro
        nx = max(2, int(round(X / 4.6)) + 1); ny = max(2, int(round(Y / 4.6)) + 1)
        for i in range(nx):
            for j in range(ny):
                if 0 < i < nx - 1 and 0 < j < ny - 1 and not interior: continue
                x, y = mix(-X / 2 + esp + .15, X / 2 - esp - .15, i / (nx - 1)), mix(-Y / 2 + esp + .15, Y / 2 - esp - .15, j / (ny - 1)); q = g.uniform(.25, .75) * h
                if k == 0 and terreo and abs(x - xp) < 1.1 and y > Y / 2 - 1: continue
                for a, b in ((0, q), (q, h)): o.bloco((.3, .3, b - a), (x, y, zi + (a + b) / 2), "concreto", fixa=k == 0 and a == 0, c="#b5b1a8", mat="concreto")
        # laje de cima
        topo = k == andares - 1; ps = pisos[(k + 1 + sem) % 3] if not topo else dict(c="#8f8c86", mat="concreto"); xv = X / 2 - 1.5
        o.painel((-X / 2, -Y / 2, z1 - .22), (1, 0, 0), (0, 1, 0), X, Y, .22, ps, teto, ladr, "concreto", tam * 1.12)
        if interior:
            # divisórias: onde alguém cruza andando, ali existe um vão
            seg = [(a_, b_) for a_, b_ in cam if abs(a_[2] - zi) < 1.2]; anda_ = np.array([q_[:2] for a_, b_ in seg for q_ in (a_, b_)]).reshape(-1, 2)
            def vaos(L_, pad, ex, lim_):
                V_ = []
                for a_, b_ in seg:
                    if (a_[ex] - lim_) * (b_[ex] - lim_) <= 0 and a_[ex] != b_[ex]: m_ = lim(float((a_ + b_)[1 - ex]) / 2 - L_[0] - .5, .1, L_[1] - 1.1); V_ += [m_] if not any(abs(m_ - z_) < 1.1 for z_ in V_) else []
                return [(z_, 0, z_ + 1.0, 2.1) for z_ in sorted(V_ + [z_ for z_ in pad if not any(abs(z_ - y_) < 1.2 for y_ in V_)])]
            dv = dict(c=ip["c"], mat="reboco"); ym = Y * .08; o.painel((-X / 2 + esp, ym, zi), (1, 0, 0), (0, 0, 1), X - 2 * esp, h, .12, dv, it[(k + sem + 1) % 4], mi, "tijolo", tam, vaos((-X / 2 + esp, X - 2 * esp), (X * .22, X * .70), 1, ym), fixa=k == 0)
            if X > 8: xm = X * (.06 if k % 2 else -.10); o.painel((xm, -Y / 2 + esp, zi), (0, 1, 0), (0, 0, 1), ym + Y / 2 - esp - .12, h, .12, dv, dv, mi, "tijolo", tam, vaos((-Y / 2 + esp, ym + Y / 2 - esp - .12), (.9,), 0, xm), fixa=k == 0)
            fr_ = Y / 2 - (1.15 if lojas and vida else .4); moveis(F, o, (-X / 2 + .4, ym + .3, X / 2 - .4, fr_), zi + .01, g, k, anda_, lojas, luz); moveis(F, o, (-X / 2 + .4, -Y / 2 + .4, X / 2 - .4, ym - .3), zi + .01, g, k + 1, anda_, False, luz)
            if vida:
                vx = [v_[0] + .5 - X / 2 + esp for v_ in vaos((-X / 2 + esp, X - 2 * esp), (X * .22, X * .70), 1, ym)]; liv = [x_ for x_ in np.arange(-X / 2 + 1.0, X / 2 - .8, 1.25) if all(abs(x_ - q_) > 1.1 for q_ in vx)]
                _paredes(o, g, atl, zi, h, [((x_, ym), 0, 1.0) for x_ in liv[int(g.integers(2))::2]] + [((x_, ym - .12), 180, 1.0) for x_ in liv[int(g.integers(2))::2]], luz)
                for yl, tl in (((ym + Y / 2) / 2, .46), ((ym - Y / 2) / 2, .46)):
                    for xl in np.linspace(-X / 4, X / 4, 2): o.malha(junta([cilindro(.05, .05, (0, 0, -.05), 10, c="#e8e4da"), cilindro(.24, .09, (0, 0, -.14), 18, r2=.16, c="#fff0d2", mat="luz", aux=.10 if luz > .3 else .03)]), (xl, yl, z1 - .22), "vidro", some=True, fantasma=True)
        if estilo in ("tijolo", "loja", "reboco", "vidro") and (k == 0 or topo):
            for s_, L, ax in ((1, X, 0), (-1, X, 0), (1, Y, 1), (-1, Y, 1)):
                m = max(2, int(L / 2.2))
                for i in range(m): a = mix(-L / 2, L / 2, (i + .5) / m); o.bloco((L / m, .2, .22) if ax == 0 else (.2, L / m, .22), (a, s_ * (Y / 2 + .08), z1 - .11) if ax == 0 else (s_ * (X / 2 + .08), a, z1 - .11), "concreto", c=c2, mat="concreto")
    H = andares * pe
    if telhado and estilo not in ("casa",):
        for O, U, L in (((X / 2, Y / 2 - .16, H), (-1, 0, 0), X), ((-X / 2, -Y / 2 + .16, H), (1, 0, 0), X), ((X / 2 - .16, -Y / 2 + .16, H), (0, 1, 0), Y - .32), ((-X / 2 + .16, Y / 2 - .16, H), (0, -1, 0), Y - .32)): o.painel(O, U, (0, 0, 1), L, .75, .16, ext, ext, mi, tp, tam * 1.1)
        q = (X * .24, -Y * .18); [o.bloco((.09, .09, .7), (q[0] + a * .6, q[1] + b * .6, H + .35), "metal", c="#5a5f66", mat="metal", aux=.6) for a in (-1, 1) for b in (-1, 1)]; o.malha(junta([cilindro(.85, 1.35, chanfro=.08, c="#3f76b8" if estilo != "tijolo" else "#7a5236", mat="liso" if estilo != "tijolo" else "madeira"), cilindro(.9, .3, (0, 0, 1.35), r2=.12, c="#4a4f58", mat="liso")]), (q[0], q[1], H + .7), "movel"); o.bloco((1.1, .7, .75), (-X * .28, Y * .1, H + .38), "metal", chanfro=.04, c="#c9cdd0", mat="metal", aux=.7); o.bloco((.05, .05, 2.4), (-X * .1, -Y * .3, H + 1.2), "metal", c="#70757c", mat="metal")
    if estilo == "casa":
        m = 5; be = .45; al = Y * .32
        for s_ in (1, -1):
            L = math.hypot(Y / 2 + be, al); V = norm([0, -s_ * (Y / 2 + be), al]); U = np.array([-s_, 0, 0.0]); t_ = dict(c="#b4513a", mat="telha"); o.painel(np.array([s_ * (X / 2 + be), s_ * (Y / 2 + be), H - .02]), U, V, X + 2 * be, L, .12, t_, dict(c="#7a5236", mat="madeira"), mi, "madeira", tam)
        for s_ in (1, -1):
            pol = np.array([(-Y / 2, 0), (Y / 2, 0), (0, al * .93)]); R = o.R @ np.stack([(0, s_, 0), (0, 0, 1), (s_, 0, 0)], 1).astype(float); Ow = o.w((s_ * (X / 2 - esp), 0, H)); ps_ = pontos_quebra((-Y / 2, 0, Y / 2, al), tam, (), (sem, s_))
            for c in voronoi2((-Y / 2, 0, Y / 2, al), ps_):
                for a, b in ((pol[1], pol[2]), (pol[2], pol[0])):
                    if c is not None: d = b - a; c = corta2(c, a, np.array([d[1], -d[0]]))
                if c is not None and abs(area2(c)) > .01: c = c if area2(c) > 0 else c[::-1]; Hh, eq, vo = _prisma_hull(c, esp, Ow, R); F.peca(prisma(c, esp, ext, ext, mi, Ow, R), tp, pts=Hh, planos=eq, vol=vo, est=e)
    if vida: _vida(o, g, X, Y, andares, pe, estilo, VF, lojas0, c2, atl, letreiro, luz, xp if terreo else 0)
    return e
def _vida(o, g, X, Y, andares, pe, estilo, VF, lojas, c2, atl, letreiro, luz, xp):
    """Toldos, letreiro, ar-condicionado, varandas, cano e luminária: cada um é um pedaço preso na parede, e cai junto com ela."""
    y = Y / 2; alt = [v for v in VF if v[0] > 0]; baixo = [v for v in VF if v[0] == 0]; cx_ = lambda l, a, b, z0, z1: np.array([[q, p, z] for q in (-l / 2, l / 2) for p in (a, b) for z in (z0, z1)]); R1 = lambda m, p, pts, tipo="metal", **k: o.malha(m, p, tipo, pts=pts, **k); n = int(g.integers(16)); fu = DE.LOJAS[n][2]
    if lojas and baixo:
        for _, x, z0, z1, w in baixo: R1(DE.toldo(w + .3, .95, fu, "#f6efe2" if fu not in ("#f4f7f5", "#f6dfe6", "#f1ece2") else "#7a9a8a"), (x, y, z1 + .30), cx_(w + .3, .0, .95, -.45, .02), "madeira")
        if atl is not None and letreiro is not False:
            L = min(3.4, X - 1.0); a = L / 4; R1(DE.letreiro(n, atl if letreiro is None else letreiro, L, luz, "#2c3038") if letreiro is None else junta([caixa((L + .08, .12, a + .08), (0, .06, 0), .015, c="#2a2c32"), DE._quad(L, a, letreiro, 0, 0, 1, 1, luz, .125)]), (xp, y + .19, 2.52 + a / 2), cx_(L, -.19, .13, -a / 2, a / 2)); alt = [v for v in alt if not (v[0] == 1 and abs(v[1] - xp) < L / 2 + .75)]; [R1(DE.lampada(luz), (xp + s_ * .95, y, 2.18), cx_(.16, 0, .22, -.12, .12), "vidro", some=True) for s_ in (-1, 1)]
    if estilo in ("vidro", "futuro"): return
    if lojas:   # vitrine arrumada, com luz no teto
        for _, x, z0, z1, w in baixo:
            e0 = o.e; o.e = o.F.nova("vitrine", solta=True); m = DE.Montagem(); m.cx((w - .3, .34, .05), (0, 0, .42), "#c89a64", "madeira"); m.cx((w - .3, .24, .05), (0, -.08, .80), "#c89a64", "madeira"); [m.cx((.06, .3, .8), (s_ * (w / 2 - .22), -.02, .4), "#8a5c3a", "madeira") for s_ in (-1, 1)]; [m.cx((.15, .15, h_), (q_, .02, z_ + h_ / 2), [fu, "#f2c14e", "#e8e4da", "#4a8ab0", "#d8607a", "#6aa86a"][int(g.integers(6))]) for z_ in (.445, .825) for q_ in np.arange(-w / 2 + .36, w / 2 - .3, .24) for h_ in (float(g.uniform(.12, .27)),)]; o.malha(m.malha(), (x, y - .62, .06), "movel"); o.e = e0
            o.malha(caixa((w * .7, .12, .05), c="#fff0d0", mat="luz", aux=.30), (x, y - .9, pe - .26), "vidro", some=True, fantasma=True)
    xs = sorted({round(v[1], 2) for v in alt}); var = set(xs[int(g.integers(2))::3]) if estilo in ("reboco", "casa", "concreto") and len(xs) > 2 else set()
    for k, x, z0, z1, w in alt:
        if round(x, 2) in var:
            z = k * pe + .02; l = w + .9; m = DE.Montagem(); m.cx((l, .05, .05), (0, .87, 1.0), "#3a4048", "metal", .5); m.cx((l, .03, .03), (0, .87, .12), "#3a4048", "metal", .5); [m.cx((.022, .022, .86), (-l / 2 + .03 + (l - .06) * i / 15, .87, .56), "#3a4048", "metal", .5) for i in range(16)]; [(m.cx((.04, .88, .04), (s_ * (l / 2 - .02), .44, 1.0), "#3a4048", "metal", .5), [m.cx((.022, .022, .86), (s_ * (l / 2 - .02), q, .56), "#3a4048", "metal", .5) for q in (.2, .42, .65)]) for s_ in (-1, 1)]
            o.bloco((l, .92, .14), (x, y + .455, z), "concreto", c=c2, mat="concreto"); R1(m.malha(), (x, y, z + .05), cx_(l, .0, .9, .02, 1.02))
            if g.random() < .55: R1(DE.vaso(g, .17, "verde", [None, "#ff8aa8", "#ffd24a"][int(g.integers(3))]), (x + (l * .33) * (1 if g.random() < .5 else -1), y + .55, z + .07), cx_(.34, -.17, .17, 0, .5), "planta")
        elif g.random() < .26: R1(DE.ar_cond(), (x, y, z0 - .50), cx_(.84, 0, .38, -.3, .3))
        elif g.random() < .22: R1(DE.jardineira(g, w * .9), (x, y, z0 - .02), cx_(w * .9, 0, .34, -.16, .12), "madeira")
    q = (X / 2 - .14) * (1 if n % 2 else -1)
    for k in range(andares): R1(cilindro(.055, pe - .03, (0, .07, .02), 7, c="#7d8288", mat="metal", aux=.7), (q, y, k * pe), cx_(.11, 0, .13, .02, pe - .02))
def moveis(F, o, ret, z, g, k, cam=(), loja=False, luz=0.0):
    """Mobília de um cômodo: cada móvel é um objeto solto, feito de pedaços que voam separados. loja=True: balcão, gôndolas, geladeira e mesinhas."""
    x0, y0, x1, y1 = ret; W, D = x1 - x0, y1 - y0; e0 = o.e; prof = D > 2.2; md = dict(mat="madeira"); te = dict(mat="tecido")
    def mv(ms, p, a=0.0, tipo="movel"):
        V = np.concatenate([m.v for m in ms]) @ rz(a).T + np.asarray(p, float); lo, hi = V[:, :2].min(0) - .34, V[:, :2].max(0) + .34
        if len(cam) and np.any(np.all((cam > lo) & (cam < hi), 1)): return False   # alguém vai passar por aqui
        o.e = F.nova("movel", solta=True); R = rz(a)
        for m in ms: o.malha(m, p, tipo, R=R)
        o.e = e0; return True
    cs = ["#c05a42", "#3f78a8", "#5f8f7a", "#9a6aa0", "#d9a445"]; ma = ["#9a6a42", "#b8804c", "#7a5236"][int(g.integers(3))]; c = cs[int(g.integers(5))]; ps = ["#e0503a", "#f2c14e", "#e8e4da", "#4a8ab0", "#d8607a", "#6aa86a", "#f29a4a"]; x = x0 + .3; uq = -1
    def fila(l, y, z_, h0, h1, cores=ps, pas=.15, f=.16):
        M = DE.Montagem(); [M.cx((pas * float(g.uniform(.62, .9)), f, h_), (q_, y, z_ + h_ / 2), cores[int(g.integers(len(cores)))]) for q_ in np.arange(-l / 2 + pas * .6, l / 2 - pas * .4, pas) for h_ in (float(g.uniform(h0, h1)),)]; return M.malha()
    def movel(t, l, f, h, c_=None):   # mesa ou balcão de quatro pés numa peça só
        M = DE.Montagem(); M.cx((l, f, .05), (0, 0, h - .025), c_ or ma, "madeira"); M.cx((l - .12, f - .12, .07), (0, 0, h - .085), "#6a4630", "madeira"); [M.cx((.06, .06, h - .05), (sx * (l / 2 - .05), sy * (f / 2 - .05), (h - .05) / 2), "#6a4630", "madeira") for sx in (-1, 1) for sy in (-1, 1)]; return M.malha()
    def cadeira_(c_): M = DE.Montagem(); M.cx((.43, .43, .06), (0, 0, .46), c_, "tecido"); M.cx((.43, .05, .44), (0, -.20, .76), c_, "tecido"); [M.cx((.035, .035, .44), (a * .18, b * .18, .22), "#33363c", "metal", .5) for a in (-1, 1) for b in (-1, 1)]; return M.malha()
    while x < x1 - 1.6:
        q = int(g.integers(5 if loja else 7)); q = (q + 1) % (5 if loja else 7) if q == uq else q; uq = q; fr = g.random() < .5; yb = y0 + .45 if fr else y1 - .45; a = 0.0 if yb < (y0 + y1) / 2 else PI; d = 1 if a == 0 else -1
        if loja:
            if q in (0, 1):   # gôndola dos dois lados, com produtos
                M = DE.Montagem(); M.cx((1.5, .06, 1.35), (0, 0, .70), "#e8e4da"); [M.cx((1.5, .52, .04), (0, 0, z_), "#f4f1e8") for z_ in (.14, .56, .98)]; M.cx((1.5, .08, .16), (0, 0, 1.43), fu_ := ps[int(g.integers(len(ps)))]); ym_ = (y0 + y1) / 2 if prof else yb + d * .1; mv([M.malha(), *[junta([fila(1.42, s_ * .15, z_ + .02, .16, .30) for s_ in (-1, 1)]) for z_ in (.14, .56, .98)]], (x + .9, ym_ + (.5 * d if prof and q else 0), z), g.uniform(-.04, .04)); x += 2.1
            elif q == 2:      # balcão com caixa registradora
                mv([junta([caixa((1.7, .55, .95), (0, 0, .475), .03, c=ma, **md), caixa((1.8, .65, .06), (0, 0, .98), .02, c="#f2e8d4")]), junta([caixa((.38, .34, .18), (0, 0, 1.10), .03, c="#3a3f4a"), caixa((.30, .05, .22), (0, -.10, 1.28), .02, c="#3a3f4a"), caixa((.24, .01, .14), (0, -.072, 1.29), c="#7ae0ff", mat="luz", aux=.04)]), DE.caneca("#f2c14e").move((.55, .05, 1.01)), fila(.5, .0, 1.01, .10, .2).move((-.55, 0, 0))], (x + 1.0, yb + d * .1, z), a); x += 2.4
            elif q == 3:      # geladeira de bebidas
                M = DE.Montagem(); M.cx((.9, .6, 1.95), (0, 0, .975), "#d8402f"); M.cx((.76, .02, 1.45), (0, .305, .92), "#cfeaf2", "luz", .02); M.cx((.9, .64, .22), (0, .0, 1.86), "#f6f2e8"); [M.cx((.76, .03, .025), (0, .318, z_), "#e8e8ea") for z_ in (.55, .9, 1.25)]; mv([M.malha(), *[fila(.72, .335, z_, .18, .28, pas=.095, f=.05) for z_ in (.23, .565, .915, 1.265)]], (x + .55, yb - d * .1, z), a); x += 1.4
            else:             # mesinha redonda e banquetas
                t = (x + .7, yb + d * .35, z); ok = mv([junta([cilindro(.38, .05, (0, 0, .70), 18, c="#f2e8d4"), cilindro(.035, .70, seg=8, c="#3a3f4a", mat="metal"), cilindro(.24, .03, seg=14, c="#3a3f4a", mat="metal")]), DE.caneca().move((.12, .05, .75)), DE.caneca("#f2c14e").move((-.14, -.06, .75))], t); ok and [mv([cadeira_(c)], (t[0] + s_ * .72, t[1], z), -s_ * PI / 2) for s_ in (-1, 1)]; x += 2.0
        elif q == 0 and prof:  # sofá, almofadas, tapete e mesinha
            M = DE.Montagem(); M.cx((1.9, .85, .30), (0, 0, .15), c, "tecido"); s_f = junta([caixa((1.9, .85, .36), (0, 0, .25), .08, c=c, **te), caixa((1.9, .26, .55), (0, -.34, .62), .09, c=c, **te), *[caixa((.22, .82, .28), (s_ * .88, .02, .52), .08, c=c, **te) for s_ in (-1, 1)]]); ok = mv([s_f, *[caixa((.40, .15, .38), (s_ * .5, -.08, .62), .07, c=c2_, **te) for s_, c2_ in ((-1, "#f2e6cc"), (1, cs[(k + 2) % 5]))]], (x + 1.0, yb, z), a); ok and D > 3 and mv([movel("m", 1.0, .5, .42), DE.livros(3, g, .2).move((-.3, .05, .50), ry(PI / 2)), DE.caneca().move((.22, 0, .42))], (x + 1.0, yb + d * 1.15, z), a); x += 2.3
        elif q == 1:           # escrivaninha com computador
            ok = mv([movel("m", 1.3, .62, .75), junta([caixa((.54, .04, .33), (0, -.12, 1.03), .01, c="#1d2026"), caixa((.48, .01, .27), (0, -.097, 1.03), c="#5ac8ff", mat="luz", aux=.05), caixa((.2, .14, .02), (0, -.12, .76), c="#1d2026"), caixa((.04, .03, .12), (0, -.13, .82), c="#1d2026")]), DE.caneca(cs[k % 5]).move((.48, .1, .75)), DE.livros(4, g).move((-.60, -.12, .75)), caixa((.38, .13, .02), (0, .14, .76), c="#e8eaee")], (x + .75, yb + d * .05, z), a); ok and mv([cadeira_(c)], (x + .75, yb + d * .75, z), a + PI); x += 1.8
        elif q == 2:           # estante com livros, um pedaço por prateleira
            M = DE.Montagem(); [M.cx((.04, .34, 1.9), (s_ * .52, 0, .95), ma, "madeira") for s_ in (-1, 1)]; M.cx((1.04, .03, 1.9), (0, -.155, .95), "#6a4630", "madeira"); [M.cx((1.04, .33, .035), (0, 0, z_), ma, "madeira") for z_ in (.08, .50, .92, 1.34, 1.88)]; mv([M.malha(), *[(DE.livros(int(g.integers(12, 20)), g, .28) if i != 2 else junta([DE.vaso(g, .07).move((.2, 0, 0)), DE.livros(7, g, .26).move((.45, 0, 0))])).move((-.49, .0, z_)) for i, z_ in enumerate((.10, .52, .94, 1.36))]], (x + .6, yb - d * .22, z), a); x += 1.5
        elif q == 3: mv([DE.vaso(g, .24, "escura")], (x + .4, yb, z)); x += 1.0
        elif q == 4 and prof:  # cama
            mv([junta([caixa((1.4, 2.0, .30), (0, 0, .2), .04, c=ma, **md), caixa((1.4, .07, .95), (0, -1.0, .5), .03, c=ma, **md)]), caixa((1.34, 1.94, .22), (0, .02, .46), .08, c="#f4f2f8", **te), caixa((1.42, 1.25, .12), (0, .36, .58), .05, c=c, **te), *[caixa((.54, .36, .14), (s_ * .32, -.72, .64), .06, c="#ffffff", **te) for s_ in (-1, 1)]], (x + .9, yb + d * .7, z), a); x += 2.0
        elif q == 5:           # cômoda com abajur
            M = DE.Montagem(); M.cx((.9, .45, .82), (0, 0, .41), ma, "madeira"); [(M.cx((.82, .02, .22), (0, .232, z_), "#c89a64", "madeira"), M.cx((.12, .03, .025), (0, .25, z_), "#e8d8a8", "metal", .3)) for z_ in (.16, .41, .66)]; mv([M.malha(), DE.abajur(luz > .3).move((.24, 0, .82)), junta(DE.bichinho()).move((-.2, 0, .82))], (x + .55, yb - d * .1, z), a); x += 1.4
        else:                  # geladeira de casa
            M = DE.Montagem(); M.cx((.68, .62, 1.7), (0, 0, .86), "#dfe9ea"); M.cx((.64, .02, .02), (0, .315, 1.16), "#a8b4b6"); [M.cx((.03, .04, .28), (-.25, .33, z_), "#9aa0a6", "metal", .3) for z_ in (.92, 1.36)]; M.cx((.14, .01, .18), (.1, .316, .95), "#fdfbf4"); M.cx((.06, .012, .06), (.18, .317, 1.45), "#e0503a"); mv([M.malha()], (x + .45, yb - d * .05, z), a); x += 1.1
        x += float(g.uniform(.2, .8))
def _paredes(o, g, atl, z, h, L, luz=0.0, n=3):
    """Quadros, relógio, prateleira e luz de teto. L: [(ponto na parede, ângulo para onde a peça olha, largura livre)]. Presos na parede: caem com ela."""
    for (x, y), a, l in L:
        R = rz(math.radians(a)); m = int(g.integers(4)); P = (x, y, z); pt = lambda w, a0, a1, z0, z1: np.array([[q, p, t] for q in (-w / 2, w / 2) for p in (a0, a1) for t in (z0, z1)])
        if m < 2 and atl is not None: o.malha(DE.cartaz(int(g.integers(4)), atl, .44), (x, y, z + 1.62), "madeira", R=R, pts=pt(.5, 0, .05, -.46, .46))
        elif m == 2: o.malha(DE.relogio((int(g.integers(12)), int(g.integers(60)))), (x, y, z + 2.0), "madeira", R=R, pts=pt(.3, 0, .05, -.15, .15))
        else: o.malha(junta([caixa((.9, .20, .03), (0, .10, 0), c="#b07c4e", mat="madeira"), DE.livros(6, g, .22).move((-.40, .10, .015)), DE.vaso(g, .07).move((.28, .10, .015))]), (x, y, z + 1.55), "madeira", R=R, pts=pt(.9, 0, .2, -.02, .24))
def muro(F, a, b, alt=2.2, esp=.2, estilo="reboco", cor_="#d9c9a5", focos=(), sem=0, tam=.9):
    a, b = pos3(a), pos3(b); F.nova("muro", resist=3.0); d = b - a; L = float(np.linalg.norm(d[:2])); o = Obra(F, a, math.atan2(d[1], d[0]), focos, sem); m = dict(c=cor_, mat=estilo); o.painel((0, esp / 2, 0), (1, 0, 0), (0, 0, 1), L, alt, esp, m, m, dict(c="#9a5a44", mat="miolo"), "tijolo", tam, fixa=True); n = int(L / 1.6) + 1; [o.bloco((L / n, esp + .1, .08), ((i + .5) * L / n, 0, alt + .04), "concreto", c="#cfcabf", mat="concreto") for i in range(n)]; return F.nest - 1
def torre(F, p, r=1.6, alt=14.0, cor_="#9aa0a8", mat="concreto", tipo="concreto", focos=(), sem=0, seg=8, r2=None, topo=True):
    """Coluna, chaminé ou pilar de pedra em gomos."""
    F.nova("torre", resist=1.9); g = rng("torre", sem); z = 0.0; r2 = r if r2 is None else r2; p = pos3(p)
    while z < alt - .01:
        h = min(alt - z, float(g.uniform(.8, 1.5)) * max(.7, r * .6)); ra, rb = mix(r, r2, z / alt), mix(r, r2, (z + h) / alt); n = max(3, int(seg * .7))
        for i in range(n):
            a = np.linspace(i * 2 * PI / n, (i + 1) * 2 * PI / n, 3) + (.5 * (int(z * 3) % 2)); pol = np.r_[[[0, 0]], np.c_[np.cos(a) * ra, np.sin(a) * ra]]; m = prisma(pol, h, dict(c="#9b968d", mat="miolo"), dict(c="#9b968d", mat="miolo"), dict(c=cor_, mat=mat), p + [0, 0, z]); F.peca(m, tipo, fixa=z < .01)
        z += h
    return F.nest - 1
def poste(F, p, g=0.0, alt=5.5, acesa=False, cor_="#4a5058"):
    F.nova("poste", resist=6.0); o = Obra(F, p, math.radians(g), ()); o.malha(junta([cilindro(.16, .5, r2=.11, seg=10, c=cor_, mat="metal", aux=.5), cilindro(.085, alt * .5, seg=10, c=cor_, mat="metal", aux=.5)]), tipo="metal", fixa=True); o.malha(cilindro(.075, alt * .5, seg=10, c=cor_, mat="metal", aux=.5), (0, 0, alt * .5), "metal"); o.malha(junta([caixa((.09, 1.3, .08), (0, .6, 0), c=cor_, mat="metal", aux=.5), caixa((.28, .62, .12), (0, 1.15, -.04), .03, c=cor_, mat="metal", aux=.5), caixa((.2, .48, .03), (0, 1.15, -.11), c="#ffe2a8", mat="luz", aux=.9 if acesa else .05)]), (0, 0, alt), "metal"); return F.nest - 1
def arvore(F, p, alt=4.6, cor_="#3f8a3a", sem=0, tipo="folha"):
    F.nova("arvore", resist=6.0); g = rng("arv", sem); o = Obra(F, p, g.uniform(0, 6), ()); h = alt * .48; t = loft([(0, 0, 0), (.02, 0, .15), (.05, .02, h * .5), (0, 0, h), (.04, 0, h * 1.5)], [.24, .15, .12, .10, .05], 9, c="#6a4a30", mat="madeira", aux=.9); o.malha(t, tipo="madeira", fixa=True)
    if tipo == "palmeira":
        for i in range(9): a = i * .7; o.malha(loft([np.array([math.cos(a) * q * 1.9, math.sin(a) * q * 1.9, alt - h * .0 + .5 * math.sin(q * 2.4) - q * q * .9]) for q in np.linspace(0, 1, 7)], [(.05, .02), (.24, .02), (.28, .02), (.25, .02), (.2, .02), (.12, .02), (.01, .01)], 6, c=cor_, mat="liso"), tipo="planta", fantasma=True)
        return F.nest - 1
    tr, ga, fo = NA.arvore(int(sem) + int(g.integers(4)), g, alt * 1.12, tipo if tipo in NA.PALETA else "verde", partes=True); F.malhas.pop(); [getattr(F, n_).pop() for n_ in ("pts", "pl", "vol", "tipo", "fixa", "est", "fantasma", "some")]
    o.malha(tr, tipo="madeira", fixa=True); [o.malha(m, tipo="madeira", fantasma=True) for m in ga]; [o.malha(m, tipo="planta", fantasma=True) for _, m in fo]
    return F.nest - 1
def carro(F, p, g=0.0, cor_="#c8362c", tipo="carro", farol=False):
    """Carro em partes que amassam e se soltam. tipo: carro, hatch, furgao."""
    F.nova("carro", solta=True); o = Obra(F, p, math.radians(g), ()); [o.malha(m, tipo=t, some=q) for m, t, q in DE.carro(cor_, tipo, farol)]; return F.nest - 1
def objeto(F, malhas, p=(0, 0, 0), g=0.0, tipo="movel", solta=True, fixa=False, nome="objeto"):
    """Qualquer coisa sua: lista de malhas vira um objeto que pode voar e se partir."""
    F.nova(nome, solta=solta); o = Obra(F, p, math.radians(g), ()); [o.malha(m, tipo=tipo, fixa=fixa) for m in malhas]; return F.nest - 1
