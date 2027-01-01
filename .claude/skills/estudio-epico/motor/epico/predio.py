"""Construções que quebram: prédio, casa, loja, muro, torre, poste, árvore, carro e móveis, com parte de dentro."""
from .base import *
from .malha import *
from .fisica import Mundo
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
def predio(F, p=(0, 0), larg=11.0, fundo=8.5, andares=4, frente=0.0, estilo="tijolo", cor_=None, pe=3.0, cor2=None, interior=True, focos=(), sem=0, tam=1.1, resist=2.0, det=1.0, terreo=True, telhado=True, cam=()):
    """frente: ângulo em graus; 0 = porta virada para +Y. focos: [(ponto, raio)] onde vai quebrar miúdo. Devolve o número da construção."""
    e = F.nova(f"predio{F.nest}", resist=resist); o = Obra(F, p, math.radians(frente), focos, sem, det); g = rng("predio", sem); cp = dict(tijolo="#a5543c", reboco="#d9b36a", concreto="#a9a8a4", vidro="#8fa3b5", casa="#e6d3a8", loja="#b8604a", pedra="#8d877c", futuro="#dfe4ea", barraco="#b5643f"); cw = cor_ or cp[estilo]; c2 = cor2 or ("#e8e2d4" if estilo in ("tijolo", "loja", "casa") else "#6c7078"); o.esq = "#e9e6de" if estilo in ("tijolo", "casa", "loja") else "#2c3038"; mt = dict(tijolo="tijolo", loja="tijolo", reboco="reboco", concreto="concreto", vidro="concreto", casa="reboco", pedra="rocha", futuro="liso", barraco="tijolo")[estilo]; tp = "tijolo" if mt in ("tijolo", "reboco") else "concreto"
    ext = dict(c=cw, mat=mt, aux=float(g.uniform(.0, .25))); it = [dict(c=c, mat="reboco", aux=.0) for c in ("#e7dfcf", "#cfdcd6", "#e6cdb4", "#d4d3e0")]; mi = dict(c="#9a5a44" if tp == "tijolo" else "#9b968d", mat="miolo"); ladr = dict(c="#9b968d", mat="miolo"); pisos = [dict(c="#8a5c3a", mat="madeira"), dict(c="#d9d4c8", mat="azulejo", aux=.8), dict(c="#8f7b66", mat="madeira", aux=.7)]; teto = dict(c="#e9e6de", mat="liso"); esp = .2; jw, jh, jp = JANELA[estilo]; X, Y = larg, fundo; fl = dict(c="#a8a49b", mat="concreto")
    def perto(q, r=3.0): return any(np.linalg.norm(o.w(q) - c) < r + rr for c, rr in o.focos)
    o.bloco((X + .3, Y + .3, .10), (0, 0, .0), c="#8c8a85", mat="concreto", fixa=True) if terreo else None
    for k in range(andares):
        z0, z1 = k * pe, (k + 1) * pe; h = pe - .22; zi = z0 if k else 0.0; lojas = k == 0 and terreo and estilo in ("loja", "tijolo", "reboco", "concreto", "vidro"); ip = it[(k + sem) % 4]
        # paredes de fora: 0 frente (+Y), 1 fundo, 2 direita, 3 esquerda
        for f, (O, U, L) in enumerate((((X / 2, Y / 2 - esp, zi), (-1, 0, 0), X), ((-X / 2, -Y / 2 + esp, zi), (1, 0, 0), X), ((X / 2 - esp, -Y / 2 + esp, zi), (0, 1, 0), Y - 2 * esp), ((-X / 2 + esp, Y / 2 - esp, zi), (0, -1, 0), Y - 2 * esp))):
            n = max(1, int(L // (jw + 1.15 if estilo != "vidro" else jw + .35))); pas = L / n; B = []
            for i in range(n):
                x = (i + .5) * pas
                if f == 0 and k == 0 and terreo and i == n // 2: B.append((x - .65, .0, x + .65, 2.25, "porta"))
                elif f == 0 and lojas: w = min(pas - .5, 2.6); B.append((x - w / 2, .55, x + w / 2, 2.35, "j"))
                elif f < 2 or estilo == "vidro" or (i % 2 == 0): B.append((x - jw / 2, jp, x + jw / 2, min(h - .25, jp + jh), "j"))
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
            moveis(F, o, (-X / 2 + .4, ym + .1, X / 2 - .4, Y / 2 - .4), zi + .01, g, k, anda_); moveis(F, o, (-X / 2 + .4, -Y / 2 + .4, X / 2 - .4, ym - .3), zi + .01, g, k + 1, anda_)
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
    return e
def moveis(F, o, ret, z, g, k, cam=()):
    """Mobília de um cômodo: cada móvel é um objeto solto."""
    x0, y0, x1, y1 = ret; W, D = x1 - x0, y1 - y0; e0 = o.e; prof = D > 2.2
    def mv(ms, p, a=0.0, tipo="movel"):
        V = np.concatenate([m.v for m in ms]) @ rz(a).T + np.asarray(p, float); lo, hi = V[:, :2].min(0) - .34, V[:, :2].max(0) + .34
        if len(cam) and np.any(np.all((cam > lo) & (cam < hi), 1)): return False   # alguém vai passar por aqui
        o.e = F.nova("movel", solta=True); R = rz(a)
        for m in ms: o.malha(m, p, tipo, R=R)
        o.e = e0; return True
    cs = ["#b5533c", "#3d6a8a", "#5a7a4a", "#8a5a8f", "#c9963f"]; c = cs[int(g.integers(5))]; x = x0 + .3
    while x < x1 - 1.6:
        q = int(g.integers(6)); yb = y0 + .45 if g.random() < .5 else y1 - .45; a = 0.0 if yb < (y0 + y1) / 2 else PI
        if q == 0 and prof: mv([caixa((1.9, .85, .42), (0, 0, .22), .07, c=c, mat="tecido"), caixa((1.9, .25, .5), (0, -.34, .62), .07, c=c, mat="tecido")], (x + 1.0, yb, z), a); x += 2.3
        elif q == 1: pode = mv([caixa((1.3, .65, .05), (0, 0, .73), c="#8a5c3a", mat="madeira"), *[caixa((.06, .06, .7), (sx * .58, sy * .26, .35), c="#5a3a24", mat="madeira") for sx in (-1, 1) for sy in (-1, 1)]], (x + .75, yb + (.25 if a == 0 else -.25), z), a); pode and mv([caixa((.52, .05, .33), (0, 0, .2), .01, c="#1d2026", mat="liso")], (x + .75, yb + (.2 if a == 0 else -.2), z + .77), a); mv([caixa((.45, .45, .06), (0, 0, .46), .02, c=c, mat="tecido"), caixa((.45, .06, .5), (0, -.2, .75), .02, c=c, mat="tecido"), cilindro(.03, .44, seg=6, c="#333", mat="metal")], (x + .75, yb + (1.0 if a == 0 else -1.0), z), a + PI); x += 1.7
        elif q == 2: mv([caixa((1.0, .36, 1.9), (0, 0, .95), c="#7a5236", mat="madeira"), *[caixa((.9, .1, .26), (0, .15, .4 + i * .45), c=cs[(i + k) % 5], mat="liso") for i in range(4)]], (x + .55, yb - (.2 if a == 0 else -.2), z), a); x += 1.4
        elif q == 3: pode = mv([cilindro(.22, .4, r2=.28, c="#b0603c", mat="terra")], (x + .4, yb, z)); pode and mv([esfera((.42, .42, .55), (0, 0, .95), 2, c="#3f8a45", mat="folha"), cilindro(.03, .5, (0, 0, .35), 6, c="#5a4028", mat="madeira")], (x + .4, yb, z + .03), tipo="planta"); x += 1.0
        elif q == 4 and prof: mv([caixa((1.5, 2.0, .35), (0, 0, .2), .05, c="#6a4a34", mat="madeira"), caixa((1.46, 1.95, .22), (0, 0, .48), .08, c="#e8e6f0", mat="tecido"), caixa((1.3, .4, .14), (0, -.7, .66), .06, c=c, mat="tecido")], (x + .9, yb + (.7 if a == 0 else -.7), z), a); x += 2.0
        else: mv([caixa((.55, .5, .95), (0, 0, .48), .03, c="#dfe3e6", mat="liso")], (x + .4, yb, z), a); x += .9
        x += float(g.uniform(.2, .9))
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
    for i in range(6): a = i * 1.05 + g.uniform(-.3, .3); r = alt * g.uniform(.17, .24); q = .0 if i == 0 else alt * .2; o.malha(esfera((r, r, r * .82), det=2, c=tuple(np.array(cor(cor_)) * g.uniform(.85, 1.15)), mat="folha", aux=.15), (math.cos(a) * q, math.sin(a) * q, h * 1.35 + (alt * .22 if i == 0 else g.uniform(-.25, .35))), "planta", fantasma=True)
    return F.nest - 1
def carro(F, p, g=0.0, cor_="#c8362c", tipo="carro"):
    """Carro em partes que amassam e se soltam."""
    F.nova("carro", solta=True); o = Obra(F, p, math.radians(g), ()); t = dict(c=cor_, mat="liso"); pr = dict(c="#1b1d22", mat="borracha"); al = 1.5 if tipo == "furgao" else .0; K = []
    o.bloco((1.72, 1.15, .52), (0, 1.62, .62), "metal", chanfro=.13, **t); o.bloco((1.76, 1.95, .58), (0, 0, .64), "metal", chanfro=.10, **t); o.bloco((1.72, 1.1, .56), (0, -1.58, .66), "metal", chanfro=.13, **t)
    if tipo == "furgao": o.bloco((1.72, 3.0, 1.15), (0, -.55, 1.5), "metal", chanfro=.14, **t)
    else: o.malha(loft([(0, -.10, .88), (0, -.10, .93), (0, -.16, 1.36), (0, -.17, 1.43), (0, -.17, 1.46)], [(.80, 1.16), (.79, 1.14), (.63, .72), (.58, .64), (.46, .50)], 32, 7, c=cor_, mat="liso"), tipo="metal")
    v = dict(c="#20303c", mat="vidro" if 0 else "metal", aux=.0); w = 1.34
    if tipo != "furgao":
        for y, a, h in ((.84, -.98, .62), (-.98, .95, .60)): o.malha(caixa((w, .03, h), chanfro=.01, c="#1c2a36", mat="metal", aux=.02), (0, y, 1.19), "vidro", R=rx(-a), some=True)
        for s_ in (-1, 1): o.malha(caixa((.03, 1.45, .34), chanfro=.01, c="#1c2a36", mat="metal", aux=.02), (s_ * .745, -.08, 1.2), "vidro", R=ry(-s_ * .36), some=True)
    else: o.malha(caixa((1.5, .04, .62), chanfro=.01, c="#1c2a36", mat="metal", aux=.02), (0, .98, 1.62), "vidro", R=rx(.12), some=True)
    for s_ in (-1, 1):
        for y in (1.35, -1.35): o.malha(junta([cilindro(.34, .22, chanfro=.05, c="#1b1d22", mat="borracha"), cilindro(.20, .235, (0, 0, -.005), 12, c="#b9bec6", mat="metal", aux=.3)]).move((0, 0, -.11)), (s_ * .80, y, .34), "metal", R=ry(PI / 2))
        o.malha(caixa((.34, .05, .15), chanfro=.03, c="#fff3d0", mat="luz", aux=.06), (s_ * .58, 2.19, .70), "vidro", some=True); o.malha(caixa((.30, .05, .13), chanfro=.02, c="#e02a2a", mat="luz", aux=.04), (s_ * .60, -2.13, .74), "vidro", some=True)
    o.malha(caixa((1.74, .14, .16), chanfro=.05, c="#2a2c32", mat="borracha"), (0, 2.20, .42), "metal"); o.malha(caixa((1.74, .14, .16), chanfro=.05, c="#2a2c32", mat="borracha"), (0, -2.14, .42), "metal"); return F.nest - 1
def objeto(F, malhas, p=(0, 0, 0), g=0.0, tipo="movel", solta=True, fixa=False, nome="objeto"):
    """Qualquer coisa sua: lista de malhas vira um objeto que pode voar e se partir."""
    F.nova(nome, solta=solta); o = Obra(F, p, math.radians(g), ()); [o.malha(m, tipo=tipo, fixa=fixa) for m in malhas]; return F.nest - 1
