"""Efeitos: poeira, fogo, faíscas, estilhaços, auras, feixes, raios, portais, clima. Tudo é fórmula do tempo: toca para frente, para trás e em câmera lenta."""
from .base import *
from .tela import parte
POEIRA = dict(concreto="#b9b3a8", tijolo="#b98f78", pedra="#a59a8c", terra="#9a7d5c", madeira="#a98e6e", gelo="#dfeaf2", cristal="#c9b8f0", areia="#d8bd8a", neve="#eef3f8", asfalto="#8d8a88", grama="#8f8a5e")
ENERGIA = dict(azul="#35b8ff", vermelho="#ff3a2e", dourado="#ffc02e", roxo="#a24bff", verde="#3dff8f", branco="#dfeaff", rosa="#ff5ec4", laranja="#ff8a1e", negro="#5a1fd0")
def _c(c, f=1.0): return np.array(cor(ENERGIA.get(c, c) if isinstance(c, str) else c)) ** (2.2 if f != 1 else 1) * f
def _dirs(g, n, d=None, abre=1.0):
    """n direções; d + abre: cone em volta de d (abre 0 = reto, 1 = meia esfera, 2 = tudo)."""
    V = g.normal(size=(n, 3)); V /= np.linalg.norm(V, axis=1, keepdims=True)
    if d is None: return V
    V = norm(d) + V * abre; return V / np.maximum(np.linalg.norm(V, axis=1, keepdims=True), 1e-6)
CP = ("p", "v", "tb", "vida", "t0", "t1", "cor", "a", "tipo", "k", "g", "gi", "gv", "sem", "ex", "modo", "est", "q", "eixo")
class Fx:
    def __init__(s, chao=0.0, grav=9.8, sem=0): s.chao, s.grav = chao, grav; s.L = []; s.B = None; s.vivos = []; s.luzes = []; s.treme = []; s.ondas = []; s.tela = []; s.crat = []; s.g = rng("fx", sem); s.sons = []
    def solta(s, n, t, p, v, vida, tam, cor_, a=1.0, tipo=1, k=1.6, g=0.0, ao_longo=0.0, gira=1.0, ex=0.0, modo=0, est=0.0, quica=0, eixo=(0, 0, 1)):
        """Lote de n partículas. Cada campo aceita número, (min, max) em tupla ou vetor de n. tam = (começo, fim); ao_longo: espalha o nascimento (s)."""
        if n <= 0: return
        r = s.g; U = lambda x: r.uniform(x[0], x[1], n) if isinstance(x, tuple) else np.broadcast_to(np.asarray(x, float), (n,)); t0, t1 = tam; co = np.asarray(cor_, float); co = np.broadcast_to(co, (n, 3)) if co.ndim == 1 else co; p = np.asarray(p, float); v = np.asarray(v, float)
        f = r.uniform(.7, 1.3, n); s.L.append(dict(p=np.broadcast_to(p, (n, 3)), v=np.broadcast_to(v, (n, 3)), tb=U(t) + r.uniform(0, max(ao_longo, 1e-6), n), vida=U(vida), t0=U(t0) * f, t1=U(t1) * f, cor=co, a=U(a), tipo=np.full(n, tipo), k=U(k), g=np.full(n, float(g)), gi=r.uniform(0, 6.3, n) * (gira != 0), gv=r.normal(size=n) * gira, sem=r.random(n), ex=U(ex), modo=np.full(n, modo), est=np.full(n, float(est)), q=np.full(n, quica), eixo=np.broadcast_to(np.asarray(eixo, float), (n, 3)))); s.B = None
    def _junta(s): s.B = {k: np.concatenate([np.asarray(l[k], "f8") for l in s.L]) for k in CP} if s.L else {k: np.zeros((0, 3) if k in ("p", "v", "cor", "eixo") else 0) for k in CP}
    def em(s, t):
        """Linhas de partículas no tempo t."""
        if s.B is None: s._junta()
        B = s.B; m = (B["tb"] <= t) & (t < B["tb"] + B["vida"]); R = []
        if m.any():
            b = {k: v[m] for k, v in B.items()}; d = t - b["tb"]; u = d / b["vida"]; k = np.maximum(b["k"], 1e-3); e = (1 - np.exp(-k * d)) / k; P = b["p"] + b["v"] * e[:, None]; gr = b["g"] * s.grav; P[:, 2] -= gr * (d - e) / k; V = b["v"] * np.exp(-k * d)[:, None]; V[:, 2] -= gr * e; tp = b["tipo"]; qq = b["q"] > 0
            if qq.any():   # quica no chão: parábola sem arrasto
                i = np.where(qq)[0]; p0, v0, dd, gg = b["p"][i], b["v"][i], d[i], np.maximum(gr[i], .01); h = np.maximum(p0[:, 2] - s.chao, .0); t1 = (v0[:, 2] + np.sqrt(np.maximum(v0[:, 2] ** 2 + 2 * gg * h, 0))) / gg; v1 = (gg * t1 - v0[:, 2]) * .32; t2 = 2 * v1 / gg; a_ = np.minimum(dd, t1); b_ = np.clip(dd - t1, 0, t2); hz = a_ + b_ * .45; P[i, :2] = p0[:, :2] + v0[:, :2] * hz[:, None]; P[i, 2] = np.where(dd < t1, p0[:, 2] + v0[:, 2] * dd - .5 * gg * dd ** 2, s.chao + v1 * b_ - .5 * gg * b_ ** 2 + .015); V[i] = v0; V[i, 2] -= gg * dd; par = (dd > t1 + t2)
                d = d.copy(); d[i] = np.where(par, t1 + t2, dd)
            tam = b["t0"] + (b["t1"] - b["t0"]) * (1 - (1 - u) ** 2.2); a = b["a"] * np.minimum(1, u * 14 + .15); sm = tp == 1; a = np.where(sm, a * (1 - u) ** .8, np.where((tp == 14) | (tp == 5), b["a"] * np.minimum(1, (1 - u) * 7), a * (1 - u) ** 1.2)); lo = sm & (P[:, 2] < s.chao + tam * .35); P[lo, 2] = s.chao + tam[lo] * .35
            X = b["eixo"].copy(); mo = b["modo"]; sp = np.linalg.norm(V, axis=1); ar = (b["est"] > 0) & (mo == 1); X[ar] = V[ar] / np.maximum(sp[ar], 1e-6)[:, None]; h_ = np.where(ar, tam + sp * b["est"], tam); gi = b["gi"] + b["gv"] * np.where(sm, np.minimum(d, 2.0) * .35, d * 6)
            ca = (tp == 14) | (tp == 5)
            if ca.any(): i = np.where(ca)[0]; w = b["gv"][i] * 9 * d[i] + b["gi"][i]; X[i] = np.stack([np.cos(w) * np.cos(b["sem"][i] * 6.3), np.cos(w) * np.sin(b["sem"][i] * 6.3), np.sin(w)], 1)
            R.append(parte(P, np.stack([tam, h_], 1), gi, mo, b["cor"], a, tp, u, b["sem"], b["ex"], X))
        for a, b, f in s.vivos:
            if a <= t < b: r = f(t); R += r if isinstance(r, list) else [r]
        return np.concatenate([r for r in R if r is not None and len(r)]) if any(r is not None and len(r) for r in R) else np.zeros((0, 18), "f4")
    def luz_em(s, t): return [x for a, b, f in s.luzes if a <= t < b for x in [f(t)] if x is not None]
    def clarao_luz(s, t, p, cor_, raio=8.0, forca=6.0, dur=.35): c = _c(cor_, forca); p = pos3(p); s.luzes.append((t, t + dur, lambda u: (*p, raio, *(c * (1 - (u - t) / dur) ** 2))))
    def tremor(s, t, p, f): s.treme.append((t, pos3(p), f)); return s
    def onda(s, t, p, raio=6.0, forca=1.0, dur=.5): s.ondas.append((t, dur, pos3(p), raio, forca)); return s
    # ---- receitas
    def poeira(s, t, p, n=14, raio=.5, forca=2.5, cor_="concreto", d=None, abre=1.0, tam=(.25, 1.1), vida=(1.2, 2.8), a=.75, sobe=.4, ao_longo=.08):
        c = np.array(cor(POEIRA.get(cor_, cor_))); D = _dirs(s.g, n, d, abre); V = D * forca * s.g.uniform(.25, 1.1, (n, 1)) + [0, 0, sobe]; P = pos3(p) + s.g.normal(size=(n, 3)) * raio * .5; s.solta(n, t, P, V, vida, tam, np.clip(c * s.g.uniform(.86, 1.1, (n, 1)), 0, 1), (a * .7, a), 1, (1.6, 3.2), -.012, ao_longo, .5); return s
    def anel_poeira(s, t, p, raio=.4, vel=9.0, n=34, cor_="concreto", tam=(.35, 1.3), a=.7, vida=(.8, 1.9)):
        an = s.g.uniform(0, 6.3, n); D = np.stack([np.cos(an), np.sin(an), np.abs(s.g.normal(size=n)) * .10], 1); s.solta(n, t, pos3(p) + D * raio, D * vel * s.g.uniform(.55, 1.1, (n, 1)), vida, tam, np.array(cor(POEIRA.get(cor_, cor_))) * s.g.uniform(.88, 1.1, (n, 1)), a, 1, (2.4, 3.6), 0, .04, .5); return s
    def cacos(s, t, p, n=18, forca=5.0, cor_="concreto", d=None, abre=.9, tam=(.02, .07), vida=(1.5, 3.0), raio=.25):
        c = np.array(cor(POEIRA.get(cor_, cor_))); D = _dirs(s.g, n, d, abre); V = D * forca * s.g.uniform(.3, 1.3, (n, 1)) + [0, 0, forca * .28]; z = s.g.uniform(tam[0], tam[1], n); s.solta(n, t, pos3(p) + s.g.normal(size=(n, 3)) * raio * .5, V, vida, (z, z), c * s.g.uniform(.55, 1.0, (n, 1)), 1, 14, .05, 1.0, .03, 1.2, 0, 2, 0, 1); return s
    def vidro(s, t, p, n=40, forca=4.0, d=None, raio=.5): D = _dirs(s.g, n, d, .8); z = s.g.uniform(.012, .05, n); s.solta(n, t, pos3(p) + s.g.normal(size=(n, 3)) * raio * .45, D * forca * s.g.uniform(.3, 1.3, (n, 1)) + [0, 0, 1], (1.2, 2.6), (z, z * .9), np.array([.78, .92, 1.0]) * s.g.uniform(.8, 1.5, (n, 1)), .9, 14, .05, 1.0, .04, 1.6, 0, 2, 0, 1); return s
    def faiscas(s, t, p, n=26, forca=9.0, cor_="#ffb04a", d=None, abre=.9, vida=(.25, .8), brilho=5.0, tam=.016, g=.6): D = _dirs(s.g, n, d, abre); s.solta(n, t, pos3(p), D * forca * s.g.uniform(.25, 1.2, (n, 1)), vida, (tam, tam * .4), _c(cor_, brilho), 1, 3, 2.2, g, .03, 0, 0, 1, .035); return s
    def impacto(s, t, p, d=(0, 1, 0), forca=5.0, cor_="#fff2c8", sangue=False):
        """Estrela, anel, faíscas e lasca de vento no ponto do golpe."""
        f = forca / 5; d = norm(d); c = _c(cor_, 3.2); g = s.g; s.solta(1, t, p, (0, 0, 0), .085 + .015 * f, (.26 * f ** .55, .44 * f ** .55), c * .8, .95, 6, 1, 0, 0, 0); s.solta(1, t, p, (0, 0, 0), .16 + .04 * f, (.10, .9 * f ** .7), _c("#ffffff", 1.6), .8, 4, 1, 0, 0, 0, 0, 2, 0, 0, d); s.solta(1, t, p, (0, 0, 0), .12, (.5 * f ** .7, .7 * f ** .7), c * .28, .6, 0, 1, 0, 0, 0); s.faiscas(t, p, int(12 + 10 * f), 6 + 3.5 * f, cor_, d, .75)
        n = int(7 + 5 * f); D = _dirs(g, n, d, .55); s.solta(n, t, np.asarray(p) + D * .15, D * (9 + 5 * f) * g.uniform(.5, 1.1, (n, 1)), (.10, .22), (.022, .006), _c("#ffffff", 2.2), .9, 3, 5, 0, .02, 0, 0, 1, .07)
        if forca >= 5: s.onda(t, p, 1.6 + 1.1 * f, .55 * f, .26 + .05 * f)
        s.clarao_luz(t, np.asarray(p) + d * -.3 + [0, 0, .2], cor_, 3.2 + 1.6 * f, .9 * f ** .8, .16); s.tremor(t, p, .35 * f ** 1.3); return s
    def cratera(s, t, p, raio=2.0, brilho=0.0, forca=7.0, cor_="asfalto", buraco=True):
        p = pos3(p); s.crat.append((t, p, raio, brilho)) if buraco else None; s.anel_poeira(t, p, raio * .5, 7 + raio * 3, int(20 + raio * 10), cor_, (.35, .8 + raio * .38), vida=(.55, 1.3 + .12 * raio)); s.cacos(t, p + [0, 0, .1], int(40 + 40 * raio), 5 + raio * 1.8, cor_, (0, 0, 1), .85, (.03, .10 + .03 * raio), raio=raio * .7); s.poeira(t, p, int(8 + raio * 5), raio * .8, 3.5, cor_, (0, 0, 1), .7, (.4, 1.1 + raio * .36), vida=(.7, 1.5 + .25 * raio)); s.onda(t, p + [0, 0, .2], 3 + raio * 3, .9, .5); s.tremor(t, p, .5 + raio * .35); return s
    def explosao(s, t, p, raio=2.5, cor_="laranja", fumaca="#4a4440", brilho=9.0):
        p = pos3(p); g = s.g; n = int(16 + raio * 9); D = _dirs(g, n); s.solta(n, t, p + D * raio * .15, D * raio * 2.6 * g.uniform(.3, 1, (n, 1)) + [0, 0, .8], (.35, .85), (raio * .22, raio * .52), _c("#ffffff", 1.01), 1, 2, 3.2, -.06, .05, 1); n = int(18 + raio * 9); D = _dirs(g, n); s.solta(n, t + .05, p + D * raio * .25, D * raio * 2.3 * g.uniform(.3, 1, (n, 1)) + [0, 0, 1.3], (1.3, 3.2), (raio * .25, raio * .85), np.array(cor(fumaca)) * g.uniform(.8, 1.2, (n, 1)), .85, 1, 2.2, -.03, .12, .6, (.4, 1.0)); s.solta(1, t, p, (0, 0, 0), .16, (raio * 1.4, raio * 2.3), _c(cor_, 5), 1, 0, 1, 0, 0, 0); s.solta(1, t, p, (0, 0, 0), .34, (raio * .3, raio * 2.5), _c(cor_, 2.5), .9, 4, 1, 0, 0, 0); s.faiscas(t, p, int(40 + raio * 20), 8 + raio * 3, cor_, None, 1, (.4, 1.3)); s.cacos(t, p, int(26 + raio * 12), 6 + raio * 2, "#3a3430", (0, 0, 1), 1.0, (.03, .1)); s.anel_poeira(t, [p[0], p[1], s.chao + .2], raio * .4, 6 + raio * 2.4, int(24 + raio * 8)) if p[2] - s.chao < raio * 1.5 else None; s.clarao_luz(t, p + [0, 0, .5], cor_, raio * 7, brilho, .6); s.onda(t, p, raio * 3.2, 1.3, .55); s.tremor(t, p, .8 + raio * .3); s.sons.append((t, "explosao", p, raio)); return s
    def fogo(s, t0, t1, p, tam=.6, n=14, fumaca=True):
        """Fogueira ou incêndio que fica queimando."""
        p = pos3(p); R = s.g.random((n, 4)); k = int((t1 - t0) * 2.2)
        def f(t): u = (R[:, 0] + (t - t0) * (.9 + R[:, 1] * .7)) % 1; e = min(1, (t - t0) * 2, (t1 - t) * 2); return parte(p + np.stack([(R[:, 2] - .5) * tam * 1.3 * (1 - u * .5), (R[:, 3] - .5) * tam * 1.3 * (1 - u * .5), u * tam * 2.1 + tam * .2], 1), tam * (.75 - .35 * u) * e, 0, 0, (1, 1, 1), np.sin(PI * np.minimum(1, u * 1.15)) ** .5, 2, u, R[:, 1])
        s.vivos.append((t0, t1, f)); c = _c("laranja", 2.6); s.luzes.append((t0, t1, lambda t: (p[0], p[1], p[2] + tam, tam * 9, *(c * (.8 + .25 * math.sin(t * 17) * math.sin(t * 11.3)))))); (s.solta(k * 2, (t0, t1), p + [0, 0, tam * 1.8], (.15, .1, 1.3), (2.0, 4.0), (tam * .4, tam * 1.7), (.16, .15, .15), .6, 1, .35, 0, 0, .4) if fumaca and k else None); return s
    def fumaca(s, t0, t1, p, tam=.7, taxa=5, cor_="#6a6562", a=.55): n = int((t1 - t0) * taxa); s.solta(n, (t0, t1), pos3(p) + s.g.normal(size=(n, 3)) * tam * .4, s.g.normal(size=(n, 3)) * .25 + [.25, .1, 1.0], (2.5, 5.0), (tam * .5, tam * 2.2), np.array(cor(cor_)), a, 1, .4, 0, 0, .4); return s
    def aura(s, t0, t1, f_pe, alt=1.8, cor_="azul", forca=1.0, pedras=True):
        """Energia em volta do corpo. f_pe(t) = posição dos pés (ou do corpo no ar)."""
        g = s.g; n = int(20 + 12 * forca); R = g.random((n, 4)); c = _c(cor_, 1.5 * forca ** .5); C = _c(cor_, 2.6)
        def f(t):
            e = min(1, (t - t0) * 5, (t1 - t) * 4); u = (R[:, 0] + t * (1.5 + R[:, 1])) % 1; a = R[:, 2] * 6.3 + t * .7; r = alt * (.20 + .06 * np.sin(u * 6)) * forca ** .3; b = f_pe(t); P = b + np.stack([np.cos(a) * r, np.sin(a) * r, alt * (.05 + u * .95)], 1); L = [parte(P, np.stack([alt * .17 * (1 - u * .5), alt * .46 * (1 - u * .3)], 1), 0, 1, c, .54 * min(1, .12 + .88 * forca) * e * np.sin(PI * u) ** .7, 13, u, R[:, 3], 0, (0, 0, 1)), parte(b + [0, 0, alt * .55], (alt * 1.0, alt * 1.15), 0, 0, c * .32, .5 * min(1, .15 + .85 * forca) * e, 0, 0, 0, 1.2)]
            k = 10; q = (R[:k, 1] + t * .8) % 1; a = R[:k, 0] * 6.3; L.append(parte(b + np.stack([np.cos(a) * alt * .5, np.sin(a) * alt * .5, q * alt * 1.4], 1), np.stack([np.full(k, .010), .05 + .12 * (1 - q)], 1), 0, 1, C * 1.6, e * (1 - q), 3, q, 0, 0, (0, 0, 1))); return L
        s.vivos.append((t0, t1, f)); s.luzes.append((t0, t1, lambda t: (*(f_pe(t) + [0, 0, alt * .6]), alt * 3.6, *(C * forca ** .6 * .36 * min(1, (t - t0) * 5, (t1 - t) * 4) * (.88 + .12 * math.sin(t * 31))))))
        if pedras:
            p = f_pe(t0 + .1)
            if p[2] < s.chao + .6: k = int(26 * forca); a = g.uniform(0, 6.3, k); r = g.uniform(.5, 1.7, k); z = g.uniform(.02, .07, k); s.solta(k, (t0, max(t0 + .1, t1 - .6)), np.stack([p[0] + np.cos(a) * r, p[1] + np.sin(a) * r, np.full(k, p[2] + .05)], 1), np.stack([np.cos(a) * .2, np.sin(a) * .2, g.uniform(.5, 1.6, k)], 1), (.8, 1.6), (z, z), np.array([.42, .40, .38]), 1, 14, .2, 0, 0, .5, 0, 2); s.anel_poeira(t0, p, .5, 6, 26, tam=(.3, 1.0), a=.5)
        s.tremor(t0, f_pe(t0), .35 * forca); s.sons.append((t0, "aura", f_pe(t0), t1 - t0)); return s
    def esfera(s, t0, t1, f, raio=.3, cor_="azul", cresce=True, forca=1.0):
        c = _c(cor_, 1.9 * forca); g = s.g; R = g.random((18, 4))
        def q(t): e = suave(0, 1, (t - t0) / max(.05, (t1 - t0) * .8)) if cresce else 1.0; r = raio * (.25 + .75 * e) * (1 + .05 * math.sin(t * 47)); p = f(t); u = (R[:, 0] + t * 1.7) % 1; D = np.stack([np.cos(R[:, 1] * 6.3) * np.cos(R[:, 2] * 3), np.sin(R[:, 1] * 6.3) * np.cos(R[:, 2] * 3), np.sin(R[:, 2] * 3)], 1); return [parte(p, r, t, 0, c, 1, 12, 0, .3, 1), parte(p, r * 2.9, 0, 0, c * .55, .9, 0), parte(p, (r * 5.5, r * 1.2), 0, 0, c * .35, .8, 11), parte(p + D * r * (1 - u[:, None]) * 4.5, np.stack([np.full(18, .012), r * .55 * (1 - u) + .01], 1), 0, 1, c * 2, u, 3, 0, 0, 0, D)]
        s.vivos.append((t0, t1, q)); s.luzes.append((t0, t1, lambda t: (*f(t), raio * 22, *(c * .9)))); return s
    def feixe(s, t0, t1, f0, f1, raio=.45, cor_="azul", forca=1.0, chega=.10):
        """Rajada de energia de f0(t) até f1(t)."""
        c = _c(cor_, 2.0 * forca); g = s.g
        def q(t):
            a, b = np.asarray(f0(t), float), np.asarray(f1(t), float); k = suave(0, 1, (t - t0) / chega); b = a + (b - a) * k; e = raio * min(1, (t - t0) * 14) * suave(0, 1, (t1 - t) / .18) * (1 + .10 * math.sin(t * 61) + .05 * math.sin(t * 97)); d = b - a; L = np.linalg.norm(d); u = norm(d); m = (a + b) / 2; O = [parte(m, (e * 1.7, L / 2), 0, 1, c, 1, 10, 0, .1, L, u), parte(m, (e * 4.0, L / 2 + e), 0, 1, c * .16, .8, 0, 0, 0, 0, u), parte(a + u * e * .7, e * 1.15, t * 3, 0, c, 1, 12, 0, .7, .8), parte(a + u * e, e * 3.4, 0, 0, c * .4, 1, 0, 0, 0, .5), parte(b, e * 4.5, 0, 0, c * .6, 1, 0)]
            n = 26; r = rng("fx", int(t * 24)); w = r.random(n); D = _dirs(r, n); D -= u * (D @ u)[:, None]; O.append(parte(a + u * (w * L)[:, None] + D * e * r.uniform(.9, 2.2, (n, 1)), np.stack([np.full(n, .014), r.uniform(.15, .6, n)], 1), 0, 1, c * 1.5, .9, 3, 0, 0, 0, u)); return O
        s.vivos.append((t0, t1, q))
        for w in (.0, .5, 1.0): s.luzes.append((t0, t1, lambda t, w=w: (*mix(np.asarray(f0(t), float), np.asarray(f1(t), float), w), 7 + raio * 9, *(c * .8))))
        for u in np.arange(t0 + chega, t1, .07): p = np.asarray(f1(u), float); d = norm(np.asarray(f0(u), float) - p); s.faiscas(u, p, 8, 9, cor_, d, .9, (.2, .5)); s.poeira(u, p, 2, raio, 4, d=d, abre=.8, tam=(.3, 1.1)); 
        for u in np.arange(t0, t1, .14): s.tremor(u, f0(u), .28 * forca)
        s.sons.append((t0, "feixe", np.asarray(f0(t0), float), t1 - t0)); return s
    def raio(s, t0, t1, f0, f1, cor_="azul", n=3, grosso=.05, torto=.35):
        """Descarga elétrica entre dois pontos."""
        c = _c(cor_, 2.6)
        def q(t):
            O = []; a, b = np.asarray(f0(t), float), np.asarray(f1(t), float); L = np.linalg.norm(b - a); r = rng("raio", int(t * 20), n)
            for k in range(n):
                m = max(4, int(L / .35)); m = min(m, 26); P = a + (b - a) * np.linspace(0, 1, m + 1)[:, None] + r.normal(size=(m + 1, 3)) * torto * L / m ** .5 * .4 * np.sin(np.linspace(0, PI, m + 1))[:, None]; d = np.diff(P, axis=0); l = np.linalg.norm(d, axis=1); O.append(parte((P[1:] + P[:-1]) / 2, np.stack([np.full(m, grosso * (1 if k == 0 else .5)), l * .56], 1), 0, 1, c, 1 if k == 0 else .6, 7, 0, 0, 0, d / np.maximum(l, 1e-6)[:, None]))
            return O
        s.vivos.append((t0, t1, q)); s.luzes.append((t0, t1, lambda t: (*(np.asarray(f0(t), float) + np.asarray(f1(t), float)) / 2, 8, *(c * .5 * (.6 + .4 * math.sin(t * 90)))))); return s
    def relampago(s, t, p, cor_="branco"): p = pos3(p); q = p + [s.g.uniform(-6, 6), s.g.uniform(-6, 6), 45]; s.raio(t, t + .22, lambda u: q, lambda u: p, cor_, 4, .16, .5); s.clarao_luz(t, p + [0, 0, 3], cor_, 40, 8, .25); s.faiscas(t, p, 40, 9); s.tela.append((t, .16, dict(clarao=.5))); s.tremor(t, p, .8); s.sons.append((t, "trovao", p, 1)); return s
    def corte(s, t, p, n=(0, 0, 1), raio=1.1, cor_="branco", dur=.22, giro=0.0): s.solta(1, t, p, (0, 0, 0), dur, (raio, raio * 1.15), _c(cor_, 1.8), 1, 9, 1, 0, 0, 0, 0, 2, 0, 0, norm(n)); s.L[-1]["gi"] = np.array([float(giro)]); return s
    def rastro(s, t0, t1, f, cor_="branco", larg=.16, cauda=.22, n=14, forca=1.0):
        """Fita de luz atrás de algo rápido."""
        c = _c(cor_, 1.5 * forca)
        def q(t):
            u = np.linspace(max(t0, t - cauda), t, n + 1); P = np.array([f(x) for x in u]); d = np.diff(P, axis=0); l = np.linalg.norm(d, axis=1); k = np.linspace(.05, 1, n); m = l > 1e-3
            return parte((P[1:] + P[:-1])[m] / 2, np.stack([larg * k, l * .62], 1)[m], 0, 1, c, (k * .75 * min(1, (t1 - t) * 8))[m], 7, 0, 0, 0, (d / np.maximum(l, 1e-6)[:, None])[m]) if m.any() else None
        s.vivos.append((t0, t1, q)); return s
    def portal(s, t0, t1, p, n=(0, 1, 0), raio=1.5, cor_="roxo", cor2="azul"):
        """Círculo de energia que abre, gira e fecha. n = para onde ele está virado."""
        p = pos3(p); M = base_z(norm(n)); c, c2 = _c(cor_, 1.7), _c(cor2, 1.7); R = s.g.random((90, 4))
        def q(t):
            e = FACIL["volta"](lim((t - t0) / .5)) * suave(0, 1, (t1 - t) / .35); r = raio * max(.001, e); a = R[:, 0] * 6.3 + t * (1.5 + 2.5 * R[:, 1]); w = r * (.93 + .16 * R[:, 2] * np.sin(t * 5 + R[:, 3] * 9)); D = M[:, 0] * np.cos(a)[:, None] + M[:, 1] * np.sin(a)[:, None]; T = -M[:, 0] * np.sin(a)[:, None] + M[:, 1] * np.cos(a)[:, None]
            O = [parte(p, r, 0, 2, c, 1, 15, 0, .3, .8, n), parte(p, r * 1.7, 0, 2, c * .22, 1, 0, 0, 0, 0, n), parte(p + D * w[:, None], np.stack([np.full(90, .03 * raio), .10 + .42 * R[:, 1] * raio], 1), 0, 1, np.where(R[:, 2:3] > .5, c, c2) * 1.8, .9, 3, 0, 0, 0, T), parte(p, r * 1.09, t * 2, 2, c * 1.6, 1, 4, .9, .1, 0, n)]; k = 24; u = (R[:k, 3] + t * .7) % 1; O.append(parte(p + D[:k] * (r * (1 + u * 1.2))[:, None], .03 * (1 - u) + .005, 0, 0, c2 * 2, 1 - u, 0)); return O
        s.vivos.append((t0, t1, q)); s.luzes.append((t0, t1, lambda t: (*(p + M[:, 2] * .8), raio * 6, *(c * 1.3 * min(1, (t - t0) * 2, (t1 - t) * 3))))); s.onda(t0, p, raio * 3, .9, .6); s.faiscas(t0 + .1, p, 60, 8, cor_, n, 1.2); s.sons.append((t0, "portal", p, t1 - t0)); return s
    def espirro(s, t, p, n=40, forca=5.0, cor_="#cfe8ff"): D = _dirs(s.g, n, (0, 0, 1), .6); s.solta(n, t, pos3(p), D * forca * s.g.uniform(.3, 1.1, (n, 1)), (.5, 1.1), (.03, .07), np.array(cor(cor_)) * 1.2, .8, 1, .3, 1.0, .05, 0); s.solta(8, t, pos3(p), _dirs(s.g, 8, (0, 0, 1), .8) * forca * .4, (.5, 1.0), (.2, .7), np.array(cor(cor_)), .5, 1, 2, 0, .05); return s
    # ---- o que cai, voa ou flutua no ar em volta da câmera
    def ar(s, tipo, t, cam, dens=1.0, vento=(0, 0, 0)):
        n, L = dict(chuva=(1500, 14), neve=(1100, 14), folhas=(60, 14), petalas=(130, 12), brasas=(220, 11), poeira=(160, 8), cinzas=(420, 12), vagalumes=(70, 12), energia=(140, 12), areia=(420, 12))[tipo]; n = int(n * dens); R = rng("ar", tipo).random((n, 5)); w = np.asarray(vento, float); q = np.sin(t * (.6 + R[:, 3]) + R[:, 4] * 6.3); c = cam.p + cam.R[:, 1] * L * .42
        vz = dict(chuva=-13.0, neve=-1.1, folhas=-.9, petalas=-.7, brasas=.9, poeira=.03, cinzas=-.45, vagalumes=.05, energia=.5, areia=-.05)[tipo]; d = np.zeros((n, 3)); d[:, 2] = vz * (.7 + .6 * R[:, 3]) * t; d += w * t * (1.0 if tipo not in ("chuva",) else .6); amp = dict(folhas=.9, petalas=.7, neve=.35, brasas=.5, vagalumes=1.2, cinzas=.5).get(tipo, .1); d[:, 0] += q * amp; d[:, 1] += np.cos(t * (.5 + R[:, 4]) + R[:, 3] * 6) * amp; P = (R[:, :3] * L + d - c + L / 2) % L - L / 2 + c; m = P[:, 2] > s.chao; z = R[:, 3]; k = np.full(n, 1.0)
        if tipo == "chuva": v = np.array([w[0] * .6, w[1] * .6, -13.0]); O = parte(P, np.tile([.006, .26], (n, 1)), 0, 1, (1.2, 1.35, 1.6), .5, 8, 0, 0, 0, norm(v))
        elif tipo in ("folhas", "petalas"): an = t * (1 + 2 * z) + R[:, 4] * 6; X = np.stack([np.cos(an), np.sin(an), np.cos(an * 1.7)], 1); O = parte(P, np.stack([.045 + .03 * z, .07 + .03 * z], 1) * (1 if tipo == "folhas" else .55), an, 2, np.array(cor("#c8742a" if tipo == "folhas" else "#ff9fc4")) * (.7 + .6 * R[:, 4:5]), 1, 5, 0, z, 0, X)
        else: co = dict(neve=(1.1, 1.15, 1.25), brasas=(5.0, 1.6, .35), poeira=(1.0, .95, .8), cinzas=(.5, .47, .45), vagalumes=(2.6, 3.0, .8), energia=(2.0, 1.4, 4.0), areia=(1.0, .8, .5))[tipo]; ta = dict(neve=.03, brasas=.016, poeira=.014, cinzas=.02, vagalumes=.03, energia=.022, areia=.012)[tipo]; al = dict(poeira=.35, areia=.5, cinzas=.7).get(tipo, .95); O = parte(P, ta * (.6 + .8 * z), 0, 0, co, al * (.55 + .45 * np.sin(t * (3 + 5 * z) + z * 40) if tipo in ("brasas", "vagalumes", "energia") else k), 0)
        return O[m]
    # ---- da física: poeira, lascas e sons de tudo que quebrou
    def da_fisica(s, G, tipos, limite=1500):
        g = s.g; Q = G.quebras; cor_t = [POEIRA.get(k, {"vidro": None, "metal": "#8a8d94", "ferro": "#6b5a50", "movel": "#a98e6e", "planta": "#5f8a4a"}.get(k, "#b9b3a8")) for k in tipos]
        if len(Q):
            ch = np.round(np.c_[Q[:, 0] / .09, Q[:, 1:4] / .8]).astype(int); _, pr, inv = np.unique(ch, axis=0, return_index=True, return_inverse=True); vol = np.bincount(inv, Q[:, 4]); o = np.argsort(-vol)[:limite]
            for j in o:
                t, x, y, z, v, mt, sp = Q[pr[j]]; c = cor_t[int(mt)]; f = min(2.2, (vol[j] * 9) ** .4)
                if c is None: s.vidro(t, (x, y, z), int(8 + 16 * f), 1.5 + min(6, sp * .5)); continue
                s.poeira(t, (x, y, z), int(3 + 5 * f), .55, 1.0 + min(6, sp * .4), c, tam=(.3, .8 + .8 * f), a=.72, vida=(1.2, 3.4)); s.cacos(t, (x, y, z), int(3 + 6 * f), 1.5 + min(7, sp * .5), c, tam=(.015, .05 + .015 * f))
        B = G.batidas
        if len(B):
            k = np.round(np.c_[B[:, 0] / .12, B[:, 1:3] / 1.1]).astype(int); _, inv = np.unique(k, axis=0, return_inverse=True); E = np.bincount(inv, B[:, 4]); pr = np.zeros(len(E), int); pr[inv] = np.arange(len(B)); o = np.argsort(-E)[:limite]
            for j in o:
                if E[j] < 260: break
                t, x, y, z, _, mt = B[pr[j]]; c = cor_t[int(mt)]; f = min(3.0, (E[j] / 2500) ** .3)
                if c is None: s.vidro(t, (x, y, z), int(5 + 6 * f), 1.6); continue
                s.poeira(t, (x, y, z), int(1 + 2.4 * f), .35 * f, .9 + .9 * f, c, (0, 0, .5), 1.2, (.22 * f, .6 + .65 * f), a=.55); (s.cacos(t, (x, y, z), int(3 * f), 1.5 + f, c, (0, 0, 1), tam=(.015, .05)) if f > .8 else None)
                if E[j] > 60000: s.tremor(t, (x, y, z), min(1.2, (E[j] / 4e5) ** .4)); 
                if E[j] > 250000: s.anel_poeira(t, (x, y, s.chao + .2), 1.5, 10, 30, c, (.7, 2.6), .7, (1.5, 3.2))
        return s
    def escreve_tela(s, t): 
        e = {}
        for a, d, k in s.tela:
            if a <= t < a + d:
                for n, v in k.items(): e[n] = max(e.get(n, 0), v * (1 - (t - a) / d)) if n not in ("impacto",) else v
        return e
