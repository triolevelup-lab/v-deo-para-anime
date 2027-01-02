"""Câmeras: cada função devolve uma câmera viva f(t) -> Cam. Enquadram sozinhas para caber em pé (9:16) ou deitado (16:9)."""
from .base import *
from .tela import Cam
def _pt(a, t, parte="peito"):
    if hasattr(a, "osso"): return a.alvo(parte, t)
    return np.asarray(a(t) if callable(a) else pos3(a), float)
def _mole(f, t, atraso=.10):
    """Média curta: tira tremida do alvo sem perder a ação."""
    w = (.1, .2, .3, .25, .15); return sum(k * f(t - atraso + i * .05) for i, k in enumerate(w))
class Cams:
    """Use como c.cam.rosto(kai), c.cam.segue(...). ang: graus em volta do personagem (0 = de frente para ele, 90 = lado direito dele, 180 = costas)."""
    def __init__(s, cena): s.c = cena
    asp = property(lambda s: s.c.f.W / s.c.f.H)
    def _dist(s, alt, fov, larg=None):
        """Distância para caber alt metros de altura e larg de largura."""
        tf = math.tan(math.radians(fov) / 2); return max(alt / 2 / tf, (larg or 0) / 2 / (tf * s.asp))
    # ---- presets de gente
    def rosto(s, a, ang=25, alt=2, fov=30, perto=1.0, sobe=0.0, chega=0.0, fixo=True, ref=None):
        """Close. chega: metros que aproxima por segundo; fixo: a câmera não gira quando o personagem gira."""
        h = a.md.cb * a.esc; H = .62 * h / perto; D = s._dist(H, fov, .48 * h / perto); gi = {}
        def f(t):
            t0 = s.c._t0(t) if fixo else t; g = a.giro(ref if ref is not None else t0); p = _mole(lambda u: a.osso("cabeca", u, d=(0, .03, .055)), t); an = g + math.radians(-ang); d = np.array([-math.sin(an), math.cos(an), 0]) * math.cos(math.radians(alt)) + [0, 0, math.sin(math.radians(alt))]; return Cam(p + d * max(.35, D - chega * s.c._tf()) + [0, 0, sobe], p - [0, 0, .015 * h], fov)
        f.foco = lambda t: a.osso("cabeca", t, d=(0, .1, .05)); f.quem = [a]; return f
    def _corpo(s, a, alt_, cent, ang, alt, fov, chega, fixo, larg, orb=0.0):
        D = s._dist(alt_ * a.h, fov, larg * a.h)
        def f(t):
            t0 = s.c._t0(t); g = a.giro(t0 if fixo else t); p = _mole(lambda u: a.pos(u) * 1.0, t) + [0, 0, cent * a.h]; an = g - math.radians(ang + orb * s.c._tf()); d = np.array([-math.sin(an), math.cos(an), 0]) * math.cos(math.radians(alt)) + [0, 0, math.sin(math.radians(alt))]; q = p + d * (D - chega * s.c._tf()); q[2] = max(q[2], s.c.chao + .18); return Cam(q, p, fov)
        f.quem = [a]; return f
    def meio(s, a, ang=25, alt=3, fov=32, chega=0.0, fixo=True, gira=0.0): return s._corpo(a, .62, .76, ang, alt, fov, chega, fixo, .50, gira)
    def corpo(s, a, ang=25, alt=4, fov=36, chega=0.0, fixo=True, gira=0.0, folga=1.0): return s._corpo(a, 1.28 * folga, .52, ang, alt, fov, chega, fixo, .85 * folga, gira)
    def heroi(s, a, ang=18, fov=42, chega=.15, folga=1.0): return s._corpo(a, 1.35 * folga, .60, ang, -13, fov, chega, True, .9 * folga)   # de baixo para cima: imponente
    def ombro(s, a, b, lado=1, fov=34, perto=1.0, chega=0.0):
        """Por cima do ombro de a, olhando para b."""
        def f(t):
            A, B = _mole(a.cabeca, t), _mole(b.cabeca, t); d = norm(B - A); r = norm(np.cross(d, (0, 0, 1))) * lado; t0 = s.c._t0(t); k = a.h / 1.75; return Cam(A - d * (1.15 / perto - chega * s.c._tf()) * k + r * (.50 if s.asp > 1 else .34) * k + [0, 0, .14 * k], B - r * .10 * k + [0, 0, -.06], fov)
        f.quem = [b]; return f
    def dois(s, a, b, lado=1, alt=3, fov=34, folga=1.0, chega=0.0, corpo=True, gira=0.0, diagonal=True):
        """Os dois de lado. Se estão longe um do outro, a câmera vai para a diagonal (o a fica mais perto), para ninguém virar formiga no vídeo em pé."""
        def f(t):
            A, B = _mole(a.pos, t), _mole(b.pos, t); m = (A + B) / 2; L0 = dist(A[:2], B[:2]); cabe = (2.5 if s.asp < .8 else 5.5) * max(a.h, b.h) / 1.75; gr = math.degrees(math.acos(lim(cabe / max(L0, .01), .42, 1))) if diagonal else 0; L = L0 * math.cos(math.radians(gr)) + abs(A[2] - B[2]) * .3 + 1.0 * max(a.h, b.h) / 1.75; H = (max(a.h, b.h) * (1.22 if corpo else .62) + abs(A[2] - B[2])) * folga; D = s._dist(H, fov, L * folga) + L0 / 2 * math.sin(math.radians(gr)) * .8; d = norm([B[0] - A[0], B[1] - A[1], 0]) if dist(A[:2], B[:2]) > .2 else np.array([1.0, 0, 0]); n = np.array([d[1], -d[0], 0]) * lado; t0 = s.c._t0(t); n = rz(math.radians(gira * s.c._tf() - gr * lado)) @ n; e = math.radians(alt); c = m + [0, 0, max(a.h, b.h) * (.54 if corpo else .78)]; q = c + (n * math.cos(e) + [0, 0, math.sin(e)]) * (D - chega * s.c._tf()); q[2] = max(q[2], s.c.chao + .2); return Cam(q, c, fov)
        f.quem = [a, b]; return f
    def grupo(s, quem, ang=0, alt=6, fov=40, folga=1.0, chega=0.0, gira=0.0, rumo_=None):
        """Enquadra todo mundo. ang em graus do mundo: 0 = câmera ao norte olhando para o sul (+Y olhando -Y)."""
        def f(t):
            P = np.array([_mole(lambda u, a=a: a.pos(u) if hasattr(a, "pos") else _pt(a, u), t) for a in quem]); H = max(getattr(a, "h", .6) for a in quem); m = (P.min(0) + P.max(0)) / 2; t0 = s.c._t0(t); an = math.radians(ang + gira * s.c._tf()); d = np.array([math.sin(an), math.cos(an), 0]); lat = np.array([d[1], -d[0], 0]); w = np.ptp(P @ lat) + H * .75; h = np.ptp(P[:, 2]) + H * 1.15; pr = np.ptp(P @ d) / 2; D = s._dist(h * folga, fov, w * folga) + pr; e = math.radians(alt); c = m + [0, 0, H * .52]; q = c + (d * math.cos(e) + [0, 0, math.sin(e)]) * (D - chega * s.c._tf()); q[2] = max(q[2], s.c.chao + .2); return Cam(q, c, fov)
        f.quem = [a for a in quem if hasattr(a, "osso")]; return f
    def junto(s, quem, ang=25, **k):
        """Anda na frente do grupo, vendo os rostos. ang: 0 = bem de frente, 90 = de lado, 180 = pelas costas."""
        g = {}
        def f(t):
            t0 = s.c._t0(t)
            if t0 not in g: q = quem[0].giro(t0 + .15); g[t0] = s.grupo(quem, math.degrees(-q) + ang, **k)
            return g[t0](t)
        f.quem = list(quem); return f
    def dentro(s, a, ang=20, dist_=3.0, fov=60, alt=None):
        """Acha sozinha um lugar com visão limpa do ator entre paredes e móveis (interiores, corredores, destroços) e fica ali acompanhando."""
        g = {}
        def acha(t0, t1):
            T = np.linspace(t0, t1, 9); H = np.array([a.cabeca(t) for t in T]); P = np.array([a.peito(t) for t in T]); m = P[5]; an = a.giro(T[-1]); lo, hi = map(np.concatenate, zip(*[s.c.caixas(x_, True) for x_ in (t0, (t0 + t1) / 2, t1 - .05)])) if s.c.grv is not None else s.c.caixas(t0, True); k = np.all((lo < m + 7) & (hi > m - 7), 1) if len(lo) else np.zeros(0, bool); lo, hi = lo[k] - .06, hi[k] + .06; best = None; z0 = max(s.c.chao, min(a.pos(t)[2] for t in T)); z0 = max([h[2] for l, h in zip(lo, hi) if h[2] < m[2] and np.all(l[:2] < m[:2]) and np.all(h[:2] > m[:2])] + [s.c.chao]) 
            for dd in (1.0, .8, 1.25, .62, .45):
                for da in range(0, 360, 20):
                    for zz in (1.5, .55, 2.1) if alt is None else (alt,):
                        x = an + math.radians(-ang + da); q = np.array([m[0] - math.sin(x) * dist_ * dd, m[1] + math.cos(x) * dist_ * dd, z0 + zz]); 
                        if np.any(np.all((q > lo - .12) & (q < hi + .12), 1)): continue
                        v = 0
                        for p in (*H, *P): d = p - q; d = np.where(np.abs(d) < 1e-6, 1e-6, d); u0, u1 = (lo - q) / d, (hi - q) / d; en, sa = np.minimum(u0, u1).max(1), np.maximum(u0, u1).min(1); v += not np.any((en < sa) & (sa > 0) & (en < .93))
                        fr = m - q; fr[2] = 0; lat = np.array([-fr[1], fr[0], 0]) / max(np.linalg.norm(fr), .1); w = 0
                        for p in (m + [0, 0, -.7], m + [0, 0, -.35], m + lat * .6, m - lat * .6, m + lat * .6 + [0, 0, -.5], m - lat * .6 + [0, 0, -.5], m + lat * .9 + [0, 0, .5], m - lat * .9 + [0, 0, .5]): d = p - q; d = np.where(np.abs(d) < 1e-6, 1e-6, d); u0, u1 = (lo - q) / d, (hi - q) / d; en, sa = np.minimum(u0, u1).max(1), np.maximum(u0, u1).min(1); w += not np.any((en < sa) & (sa > 0) & (en < .60))
                        n = v + w * 1.1 - 1.5 * sum(dist(h_, q) < .95 for h_ in P) - 1.7 * (1 - math.cos(x - an)) - abs(dd - 1) * 2.2 - (zz != 1.5) * .25
                        if best is None or n > best[0]: best = (n, q)
            return best[1] if best else m + [0, 2, .5]
        def f(t):
            i = s.c._faixa(t)
            if i not in g: g[i] = acha(*i)
            return Cam(g[i], _mole(lambda u: a.peito(u) + [0, 0, .05], t, .06), fov)
        f.livre = True; f.quem = [a]; return f
    # ---- movimento
    def fixa(s, p, alvo, fov=40, rola=0.0, atraso=.1):
        """Parada num ponto, acompanhando o alvo (ator, ponto ou função)."""
        p = pos3(p); f = lambda t: Cam(p, _mole(lambda u: _pt(alvo, u), t, atraso), fov, math.radians(rola)); f.livre = True; f.quem = [alvo] if hasattr(alvo, "osso") else []; return f
    def caminho(s, pts, alvo, t0=None, dur=None, fov=40, curva="suave", rola=0.0):
        """Drone ou grua: passa pelos pontos [(x,y,z), ...] durante o plano, olhando para o alvo (ou lista de alvos no tempo)."""
        P = [pos3(q) for q in pts]; n = len(P) - 1; fo = fov if isinstance(fov, (tuple, list)) else (fov, fov)
        def f(t):
            a, b = s.c._faixa(t); a = t0 if t0 is not None else a; d = dur or b - a; u = FACIL[curva](s.c._u() if t0 is None and dur is None else lim((t - a) / max(d, 1e-3))); q = spline(u * n, list(enumerate(P))); al = spline(u * (len(alvo) - 1), list(enumerate([pos3(x) for x in alvo]))) if isinstance(alvo, list) else _mole(lambda x: _pt(alvo, x), t); return Cam(q, al, mix(fo[0], fo[1], u), math.radians(rola))
        f.livre = True; f.quem = [alvo] if hasattr(alvo, "osso") else []; return f
    def orbita(s, alvo, raio=4.0, de=0, ate=180, alt=1.2, fov=40, sobe=0.0, curva="lin"):
        """Gira em volta (graus do mundo)."""
        def f(t): a, b = s.c._faixa(t); u = FACIL[curva](s.c._u()); an = math.radians(mix(de, ate, u)); p = _mole(lambda x: _pt(alvo, x), t); return Cam(p + [math.sin(an) * raio, math.cos(an) * raio, alt + sobe * u], p, fov)
        f.quem = [alvo] if hasattr(alvo, "osso") else []; return f
    def segue(s, a, tras=3.2, lado=.6, alto=.9, fov=50, frente=False, atraso=.16):
        """Corre ou voa junto: atrás (ou na frente, frente=True) com atraso de mola."""
        def f(t):
            p = _mole(lambda u: a.peito(u), t, .05); q = _mole(lambda u: a.peito(u), t, atraso + .1); v = a.pos(t) - a.pos(t - .12); d = norm(v) if np.linalg.norm(v) > .05 else a.frente(t); d2 = norm([d[0], d[1], d[2] * .6]); r = norm(np.cross(d2, (0, 0, 1))); c = (p if frente else q) + d2 * (tras if frente else -tras) + r * lado + [0, 0, alto]; c[2] = max(c[2], s.c.chao + .25); return Cam(c, p + d2 * (0 if frente else .8), fov)
        f.quem = [a] if frente else []; return f
    def pov(s, a, alvo=None, fov=62):
        def f(t): R, p = a.esqueleto(t); i = a.OS_cab; o = a.osso("cabeca", t, d=(0, .2, .06)); return Cam(o, _pt(alvo, t, "cabeca") if alvo is not None else o + R[i][:, 1] * 3, fov)
        f.quem = [alvo] if hasattr(alvo, "osso") else []; f.esconde = a; f.livre = True; return f
    def vertigem(s, a, ang=10, de=24, ate=70, altura=.5):
        """Dolly-zoom: o fundo foge e o rosto fica do mesmo tamanho."""
        def f(t): x, y = s.c._faixa(t); u = suave(0, 1, s.c._u()); fv = mix(de, ate, u); g = a.giro(x) - math.radians(ang); p = a.osso("cabeca", t, d=(0, 0, .04)); d = np.array([-math.sin(g), math.cos(g), .04]); return Cam(p + d * s._dist(altura * a.h / 1.75, fv, altura * .62 * a.h / 1.75), p, fv)
        f.quem = [a]; return f
    def chicote(s, f1, f2, t, dur=.22):
        """Vira num borrão da câmera f1 para a f2 no instante t."""
        def f(u):
            k = FACIL["dois"](lim((u - t) / dur + .5)); A, B = f1(u), f2(u)
            if k <= 0: return A
            if k >= 1: return B
            R = rmix(A.R, B.R, k); p = mix(A.p, B.p, k); return Cam(p, p + R[:, 1] * mix(dist(A.p, A.alvo), dist(B.p, B.alvo), k), mix(A.fov, B.fov, k))
        f.quem = getattr(f2, "quem", []); return f
    def na_mao(s, f, forca=1.0):
        """Câmera na mão (respiração e tremidinha de documentário)."""
        def q(t): C = f(t); D = dist(C.p, C.alvo); k = .012 * forca; j = np.array([ruido1(t * 1.1, 1) + .4 * ruido1(t * 3.1, 4), ruido1(t * 1.3, 2), ruido1(t * .9, 3) + .4 * ruido1(t * 2.7, 5)]); return Cam(C.p + j * k * D * .5, C.alvo + j[[1, 2, 0]] * k * D, C.fov, .006 * forca * ruido1(t * .8, 6))
        q.__dict__.update(f.__dict__); return q
    def inclina(s, f, graus=10):
        def q(t): C = f(t); return Cam(C.p, C.alvo, C.fov, math.radians(graus))
        q.__dict__.update(f.__dict__); return q
    def zoom(s, f, de=1.0, ate=.6, t=None, dur=.12, curva="sai"):
        """Zoom seco (crash zoom): multiplica a abertura de de até ate."""
        def q(u): C = f(u); a, b = s.c._faixa(u); x = a if t is None else t; k = mix(de, ate, FACIL[curva](lim((u - x) / dur))); return Cam(C.p, C.alvo, C.fov * k)
        q.__dict__.update(f.__dict__); return q
