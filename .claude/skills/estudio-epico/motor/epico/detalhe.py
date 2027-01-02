"""Os detalhes que fazem um lugar parecer vivo: fachadas, lojas, letreiros, varandas, telhados, coisas de calçada, fios e carros.
Cada peça nasce no zero, com a frente virada para +Y e o chão em z = 0."""
from .base import *
from .malha import *
from . import natureza as NA
_CUBO = caixa((2, 2, 2))
class Montagem:
    """Junta centenas de caixas de uma vez (rápido) com malhas avulsas."""
    def __init__(s): s.L = []; s.q = []
    def cx(s, t, p, c="#888888", mat="liso", aux=0.0, R=None): s.q.append((t, p, cor(c) if isinstance(c, str) else tuple(c)[:3], MAT[mat], aux, np.eye(3) if R is None else R)); return s
    def ad(s, *ms): s.L += [m for m in ms if m is not None]; return s
    def caixas(s):
        n = len(s.q)
        if not n: return None
        T, P, C, M, A, R = (np.array([x[i] for x in s.q], float) for i in range(6)); V = np.einsum("nij,nkj->nki", R, _CUBO.v[None] * T[:, None] / 2) + P[:, None]; N = np.einsum("nij,kj->nki", R, _CUBO.n); f = (_CUBO.f[None] + np.arange(n)[:, None, None] * 24).reshape(-1, 3); m = Malha(V.reshape(-1, 3), f, N.reshape(-1, 3)); m.c[:, :3] = np.repeat(C, 24, 0); m.c[:, 3] = np.repeat(A, 24); m.m[:] = np.repeat(M, 24); return m
    def malha(s): return junta([m for m in [s.caixas()] + s.L if m is not None])
# ---------------------------------------------------------------- letreiros e cartazes (um desenho só, com a versão acesa ao lado)
LOJAS = [("PADARIA", "pão quentinho", "#f2c14e", "#5a2d16"), ("CAFÉ", "expresso e bolo", "#3b2a22", "#f6e3c0"), ("LIVRARIA", "novos e usados", "#1f4e5f", "#f7f1dc"), ("FLORES", "buquês e vasos", "#f6dfe6", "#b03a6a"), ("MERCADO", "aberto até tarde", "#d8402f", "#ffffff"), ("FARMÁCIA", "24 horas", "#f4f7f5", "#1f8a5a"), ("PIZZARIA", "forno a lenha", "#a82a22", "#ffe08a"), ("LANCHES", "sucos e salgados", "#ffb02e", "#8a1f16"),
         ("SORVETES", "casquinha e picolé", "#bfe8ef", "#c0396b"), ("BRINQUEDOS", "jogos e pelúcias", "#4a55c8", "#ffe14a"), ("MÚSICA", "discos e violões", "#22203a", "#6fe3ff"), ("CINEMA", "sessão das oito", "#171a2e", "#ffcf4a"), ("BARBEARIA", "corte e barba", "#f1ece2", "#27406e"), ("HOTEL", "quartos", "#23324f", "#ffe7b0"), ("JOGOS", "fichas e prêmios", "#5a1f8a", "#8affd8"), ("RÁMEN", "caldo da casa", "#b3261e", "#fff2d8")]
_AT = {}
def atlas():
    """[letreiros, letreiros acesos, em pé + cartazes, idem acesos], 768 x 768 cada."""
    if _AT: return _AT["x"]
    import skia; from . import rosto as RO; N = 768; fo = lambda n, t: RO.fonte(n, t); tinta = lambda c, a=1.0: skia.Paint(AntiAlias=True, Color=skia.Color4f(*cor(c)[:3], a))
    def folha(): S = skia.Surface(N, N); c = S.getCanvas(); c.clear(0); return S, c
    def escreve(c, tx, f, x, y, larg, p): w = f.measureText(tx); k = min(1, larg / w); c.save(); c.translate(x, y); c.scale(k, k); c.drawString(tx, -w / 2, 0, f, p); c.restore()
    o = []
    for aceso in (0, 1):
        S, c = folha()
        for i, (n, sub, fu, le) in enumerate(LOJAS):
            x, y = (i % 2) * 384, (i // 2) * 96; c.save(); c.translate(x, y); c.clipRect(skia.Rect.MakeWH(384, 96)); c.drawRect(skia.Rect.MakeWH(384, 96), tinta(fu, .22 if aceso else 1)); e = i % 4; fs = ("Anton", "Poppins-Extra", "Bangers", "Luckiest")[e]
            if not aceso:
                c.drawRect(skia.Rect.MakeXYWH(0, 60, 384, 36), tinta("#000000", .07)); p = tinta(le, .9); p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(4); c.drawRect(skia.Rect.MakeXYWH(8, 8, 368, 80), p) if e in (1, 3) else c.drawRect(skia.Rect.MakeXYWH(0, 82, 384, 5), tinta(le, .9))
            escreve(c, n, fo(fs, 58), 192, 61, 320, tinta(le)); escreve(c, sub, fo("Poppins-Bold", 15), 192, 79, 300, tinta(le, .9)); c.restore()
        o.append(S)
        if aceso == 1: pass
    em = []
    for aceso in (0, 1):
        S, c = folha()
        for i in range(8):
            n, sub, fu, le = LOJAS[(i * 5 + 1) % 16]; x = i * 96; c.save(); c.translate(x, 0); c.clipRect(skia.Rect.MakeWH(96, 384)); c.drawRect(skia.Rect.MakeWH(96, 384), tinta(fu, .22 if aceso else 1)); f = fo("Poppins-Extra", 46); k = min(1, 340 / (len(n) * 46)); f.setSize(46 * k + 4); H = 46 * k
            for j, l in enumerate(n): c.drawString(l, 48 - f.measureText(l) / 2, 192 + (j - (len(n) - 1) / 2) * H + 17 * k, f, tinta(le))
            if not aceso: p = tinta(le, .9); p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(4); c.drawRect(skia.Rect.MakeXYWH(6, 6, 84, 372), p)
            c.restore()
        for i in range(4):
            x = i * 192; c.save(); c.translate(x, 384); c.clipRect(skia.Rect.MakeWH(192, 384)); a = .35 if aceso else 1
            if i == 0:   # montanha e sol
                c.drawRect(skia.Rect.MakeWH(192, 384), tinta("#ff9a5a", a)); c.drawCircle(96, 190, 62, tinta("#ffe48a", a)); [c.drawPath(_pol([(-10, 384), (x0, y0), (x1, 384)]), tinta(q, a)) for x0, y0, x1, q in ((50, 190, 150, "#7a4a8a"), (140, 160, 260, "#5a3a7a"), (90, 260, 240, "#3a2a5a"))]; escreve(c, "VIAJE", fo("Anton", 56), 96, 78, 160, tinta("#ffffff"))
            elif i == 1:   # show
                c.drawRect(skia.Rect.MakeWH(192, 384), tinta("#241a4a", a)); [c.drawCircle(96, 210, r_, tinta(q, a)) for r_, q in ((78, "#ff4a8a"), (62, "#241a4a"), (46, "#4ad8ff"), (30, "#241a4a"), (12, "#ffe14a"))]; escreve(c, "SHOW", fo("Bangers", 66), 96, 88, 160, tinta("#ffe14a")); escreve(c, "SÁBADO 20H", fo("Poppins-Extra", 24), 96, 340, 160, tinta("#ffffff"))
            elif i == 2:   # gato do café
                c.drawRect(skia.Rect.MakeWH(192, 384), tinta("#f4e6cc", a)); q = tinta("#3a2a2a", a); c.drawOval(skia.Rect.MakeXYWH(40, 150, 112, 96), q); c.drawPath(_pol([(46, 180), (50, 118), (92, 156)]), q); c.drawPath(_pol([(146, 180), (142, 118), (100, 156)]), q); [c.drawOval(skia.Rect.MakeXYWH(x_, 182, 18, 24), tinta("#ffd23a", a)) for x_ in (66, 108)]; [c.drawOval(skia.Rect.MakeXYWH(x_, 184, 6, 20), q) for x_ in (72, 114)]; escreve(c, "CAFÉ GATO", fo("Luckiest", 34), 96, 90, 164, tinta("#a83a2a")); escreve(c, "vem tomar um", fo("Poppins-Bold", 20), 96, 300, 160, tinta("#3a2a2a"))
            else:   # festival
                c.drawRect(skia.Rect.MakeWH(192, 384), tinta("#12607a", a)); g = rng("fest"); [c.drawCircle(float(g.uniform(0, 192)), float(g.uniform(110, 300)), float(g.uniform(4, 16)), tinta(["#ffd23a", "#ff7a5a", "#ffffff", "#8affd8"][k % 4], a)) for k in range(26)]; escreve(c, "FESTIVAL", fo("Anton", 46), 96, 70, 166, tinta("#ffffff")); escreve(c, "DE VERÃO", fo("Anton", 40), 96, 350, 166, tinta("#ffd23a"))
            c.restore()
        em.append(S)
    px = lambda S: np.array(S.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)); _AT["x"] = [px(o[0]), px(o[1]), px(em[0]), px(em[1])]; return _AT["x"]
def _pol(P):
    import skia; p = skia.Path(); p.moveTo(*P[0]); [p.lineTo(*q) for q in P[1:]]; p.close(); return p
def _quad(larg, alt, cam, u0, v0, u1, v1, luz=0.0, y=0.0):
    """Retângulo virado para +Y mostrando um pedaço da folha (v de baixo para cima)."""
    V = np.array([(-1, 0, -1), (1, 0, -1), (1, 0, 1), (-1, 0, 1)], float) * (larg / 2, 0, alt / 2) + [0, y, 0]; m = Malha(V, [(0, 2, 1), (0, 3, 2)], np.tile([0, 1.0, 0], (4, 1)), [(u1, v0, cam), (u0, v0, cam), (u0, v1, cam), (u1, v1, cam)], c="#808080", mat="pintura", aux=luz); return m
def letreiro(i, atl, larg=3.0, luz=0.0, moldura="#2a2c32"):
    """Letreiro deitado (proporção 4:1) número i, já com a caixa."""
    a = larg / 4; x, y = (i % 2) * .5, 1 - (i % 16 // 2 + 1) / 8; return junta([caixa((larg + .08, .12, a + .08), (0, .06, 0), .015, c=moldura), _quad(larg, a, atl, x + .002, y + .002, x + .498, y + .123, luz, .125)])
def letreiro_pe(i, atl, alt=2.4, luz=0.0):
    """Letreiro em pé, saindo da parede (dois lados)."""
    l = alt / 4; i = i % 8; q = lambda s_: _quad(l, alt, atl - 2, i / 8 + .002, .502, (i + 1) / 8 - .002, .998, luz); return junta([caixa((.14, l + .06, alt + .06), (0, .18 + l / 2, 0), .02, c="#2a2c32"), q(1).move((.075, .18 + l / 2, 0), rz(-PI / 2)), q(1).move((-.075, .18 + l / 2, 0), rz(PI / 2)), *[caixa((.05, .2, .05), (0, .1, z), c="#3a3d44", mat="metal", aux=.5) for z in (-alt * .35, alt * .35)]])
def cartaz(i, atl, larg=.9, luz=0.0, moldura="#3a3d44"): i = i % 4; return junta([caixa((larg + .08, .05, larg * 2 + .08), (0, .025, 0), c=moldura), _quad(larg, larg * 2, atl - 2, i / 4 + .002, .002, (i + 1) / 4 - .002, .498, luz, .056)])
# ---------------------------------------------------------------- pedaços de fachada (parede em y = 0, rua para +Y)
def toldo(l=2.6, prof=1.0, c1="#c8392f", c2="#f6efe2", cai=.42):
    """Toldo listrado com babado."""
    M = Montagem(); n = max(4, int(round(l / .32))); w = l / n; a = math.atan2(cai, prof); L = math.hypot(prof, cai); R = rx(-a)
    for i in range(n): x = -l / 2 + (i + .5) * w; c = c1 if i % 2 == 0 else c2; M.cx((w, L, .035), (x, prof / 2, -cai / 2), c, "tecido", .0, R); M.cx((w, .03, .17), (x, prof, -cai - .075), c, "tecido"); M.cx((w * .62, .03, .07), (x, prof, -cai - .185), c, "tecido")
    for s_ in (-1, 1): M.cx((.03, prof, .03), (s_ * (l / 2 - .02), prof / 2, -cai + .02), "#4a4d55", "metal", .5)
    return M.malha()
def ar_cond():
    """Aparelho de ar-condicionado com hélice, pé e cano."""
    M = Montagem(); M.cx((.82, .30, .56), (0, .22, 0), "#e6e7e4"); M.cx((.86, .34, .03), (0, .22, .29), "#d2d4d0"); [M.cx((.05, .36, .05), (x, .18, -.30), "#5a5f66", "metal", .5) for x in (-.28, .28)]; [M.cx((.012, .30, .46), (.415, .22, 0), "#c4c6c4") for _ in (0,)]
    M.ad(cilindro(.215, .02, seg=18, c="#3a3e45").move((-.13, .375, 0), rx(-PI / 2)), cilindro(.19, .01, seg=18, c="#8a8f96", mat="metal", aux=.6).move((-.13, .396, 0), rx(-PI / 2))); [M.cx((.40, .014, .016), (-.13, .408, z), "#e6e7e4") for z in (-.12, -.06, 0, .06, .12)]; M.cx((.11, .01, .40), (.26, .375, 0), "#c9cbc8"); return M.malha()
def jardineira(g, l=1.1): M = Montagem(); M.cx((l, .28, .2), (0, .15, -.06), "#8a4a34", "madeira"); M.ad(*[NA.arbusto(g, .17, "verde", ["#ff6a8a", "#ffd24a", "#ffffff"][int(g.integers(3))], 20).move((x, .15, .02)) for x in np.linspace(-l / 2 + .16, l / 2 - .16, 3)]); return M.malha()
def lampada(luz=0.0): return junta([caixa((.10, .05, .26), (0, .025, 0), c="#2c3038"), caixa((.05, .12, .04), (0, .09, .10), c="#2c3038"), cilindro(.06, .17, (0, .14, -.08), 10, r2=.045, c="#ffe2a8", mat="luz", aux=.7 if luz > .5 else .04), cilindro(.085, .04, (0, .14, .09), 10, r2=.03, c="#2c3038")])
def janela(M, x, z, w, h, tipo=0, c="#f0ece2", perto=True, g=None):
    """Janela com caixilho, peitoril e, às vezes, veneziana ou jardineira."""
    M.cx((w, .05, h), (x, .012, z), "#26313c", "janela"); e = .07
    for a, b, p, q in ((w + e, e, 0, h / 2), (w + e, e, 0, -h / 2), (e, h, -w / 2, 0), (e, h, w / 2, 0)): M.cx((a, .10, b), (x + p, .05, z + q), c)
    M.cx((.045, .08, h), (x, .045, z), c)
    if perto: M.cx((w, .07, .04), (x, .045, z + h * .18), c)
    M.cx((w + .28, .20, .07), (x, .10, z - h / 2 - .06), "#d6d0c4", "concreto")
    if tipo == 1 and perto: [(M.cx((w * .46, .05, h + .06), (x + s_ * (w / 2 + w * .25), .035, z), "#3f6a5c"), [M.cx((w * .40, .03, .03), (x + s_ * (w / 2 + w * .25), .065, z + k * h / 9), "#54836f") for k in range(-4, 5)]) for s_ in (-1, 1)]
    if tipo == 2: M.cx((w + .24, .16, .14), (x, .07, z + h / 2 + .11), "#d6d0c4", "concreto")
    if tipo == 3 and perto and g is not None: M.cx((w * .9, .26, .2), (x, .22, z - h / 2 + .03), "#8a4a34", "madeira"); M.ad(*[NA.arbusto(g, .16, "verde", ["#ff6a8a", "#ffd24a", "#ffffff"][int(g.integers(3))], 16).move((x + d * w, .22, z - h / 2 + .1)) for d in (-.3, 0, .3)])
def varanda(M, x, z, w, prof=.95, tipo=0, c="#e9e4d8", g=None, perto=True):
    """Varanda com porta de vidro, grade e coisas de quem mora ali. z = piso."""
    M.cx((w, prof, .14), (x, prof / 2, z - .03), c, "concreto"); dw = min(w - .5, 1.9); M.cx((dw, .05, 2.1), (x, .012, z + 1.1), "#26313c", "janela"); [M.cx((.07, .09, 2.16), (x + q, .04, z + 1.1), "#f0ece2") for q in (-dw / 2, 0, dw / 2)]; M.cx((dw + .1, .1, .08), (x, .05, z + 2.2), "#f0ece2")
    if tipo == 1: M.cx((w, .05, .82), (x, prof - .03, z + .48), c, "reboco"); [M.cx((.05, prof, .82), (x + s_ * (w / 2 - .025), prof / 2, z + .48), c, "reboco") for s_ in (-1, 1)]; M.cx((w + .04, .10, .05), (x, prof - .03, z + .91), "#8f8d88")
    else:
        M.cx((w, .05, .05), (x, prof - .03, z + .98), "#3a4048", "metal", .5); M.cx((w, .03, .03), (x, prof - .03, z + .14), "#3a4048", "metal", .5); n = int(w / (.13 if perto else .3)); [M.cx((.022, .022, .84), (x - w / 2 + .03 + (w - .06) * i / max(1, n - 1), prof - .03, z + .56), "#3a4048", "metal", .5) for i in range(n)]; [(M.cx((.04, prof, .04), (x + s_ * (w / 2 - .02), prof / 2, z + .98), "#3a4048", "metal", .5), [M.cx((.022, .022, .84), (x + s_ * (w / 2 - .02), prof * q, z + .56), "#3a4048", "metal", .5) for q in (.25, .5, .75)]) for s_ in (-1, 1)]
    if g is not None and perto:
        q = g.random()
        if q < .35:   # roupa no varal
            M.cx((w * .86, .01, .01), (x, prof * .62, z + 1.86), "#dddddd"); k = x - w * .38
            while k < x + w * .34: a = float(g.uniform(.26, .5)); h = float(g.uniform(.36, .7)); M.cx((a, .02, h), (k + a / 2, prof * .62, z + 1.85 - h / 2), ["#f2f4f6", "#7ab0d8", "#f0c94a", "#e0707a", "#8ac08a", "#f2f4f6"][int(g.integers(6))], "tecido"); k += a + .08
        elif q < .75: M.ad(*[junta([cilindro(.13, .22, seg=9, r2=.16, c="#b0603c", mat="terra"), NA.arbusto(g, .24, "verde", [None, "#ff8aa8", "#ffd24a"][int(g.integers(3))], 22).move((0, 0, .2))]).move((x + s_ * w * .36, prof * .66, z + .04)) for s_ in ((-1, 1) if q < .5 else (1,))])
def loja(M, x0, x1, g, atl, nome, luz=0.0, perto=True, fechada=False, alt=3.0):
    """Térreo comercial: rodapé, vitrine, porta, toldo, letreiro e coisas na porta. Ocupa de x0 a x1."""
    w = x1 - x0; cx_ = (x0 + x1) / 2; fu = LOJAS[nome % 16][2]; fr = ["#2c3038", "#5a3a26", "#e8e4da", "#24443c", "#6a2a2a"][int(g.integers(5))]; M.cx((w, .10, alt - .1), (cx_, .03, alt / 2), fr, "madeira" if fr in ("#5a3a26",) else "liso"); M.cx((w, .18, .36), (cx_, .07, .18), "#6a6660", "concreto"); pd = 1.05; lado = 1 if g.random() < .5 else -1; xp = cx_ + lado * (w / 2 - pd / 2 - .22)
    if fechada: n = 15; M.cx((w - .5, .06, 2.35), (cx_, .10, 1.24), "#a8adb2", "metal", .9); [M.cx((w - .5, .03, .05), (cx_, .14, .15 + i * 2.3 / n), "#8d9298", "metal", .9) for i in range(n)]
    else:
        a, b = (x0 + .2, xp - pd / 2 - .12) if lado > 0 else (xp + pd / 2 + .12, x1 - .2); vw = b - a; vx = (a + b) / 2; M.cx((vw, .05, 1.75), (vx, .075, 1.36), "#26313c", "janela"); [M.cx((.06, .07, 1.82), (a + vw * i / 3, .11, 1.36), fr) for i in range(4)]; [M.cx((vw + .06, .09, .07), (vx, .11, z), fr) for z in (.47, 2.25)]; M.cx((pd, .05, 2.2), (xp, .075, 1.13), "#26313c", "janela"); [M.cx((.08, .09, 2.3), (xp + s_ * pd / 2, .12, 1.15), fr) for s_ in (-1, 1)]; M.cx((pd, .09, .08), (xp, .12, 2.28), fr); M.cx((pd, .09, .26), (xp, .11, .22), fr); M.cx((.04, .07, .5), (xp - lado * pd * .36, .16, 1.1), "#d9b45a", "metal", .2); M.cx((pd + .3, .5, .05), (xp, .3, .025), "#7a766e", "concreto")
        M.ad(toldo(vw + .3, .95, fu, "#f6efe2" if fu not in ("#f4f7f5", "#f6dfe6", "#f1ece2") else "#7a9a8a").move((vx, .12, 2.52))) if g.random() < .8 else None
        if perto and atl is not None and g.random() < .5: M.ad(cartaz(int(g.integers(4)), atl, .42, luz).move((a + .3, .10, 1.5)))
    L = min(w - .4, 3.6)
    if atl is not None: M.ad(letreiro(nome, atl, L, luz, fr).move((cx_, .08, 2.58 + L / 8 + .05))); [M.cx((.05, .34, .05), (cx_ + s_ * L * .3, .32, 2.72 + L / 4), "#2c3038", "metal", .5) for s_ in (-1, 1)]; [M.cx((.13, .13, .12), (cx_ + s_ * L * .3, .46, 2.66 + L / 4), "#ffe2a8", "luz", .5 if luz > .5 else .03) for s_ in (-1, 1)]
def telhado(M, W, D, H, g, det=2, c="#8a867e"):
    """O que existe em cima de um prédio: caixa-d'água, casa de máquinas, antenas, dutos, grade."""
    for a, b, x, y in ((W + .24, .22, 0, D / 2 + .02), (W + .24, .22, 0, -D / 2 - .02), (.22, D, W / 2 + .02, 0), (.22, D, -W / 2 - .02, 0)): M.cx((a, b, .62), (x, y, H + .25), c, "concreto"); M.cx((a + .1, b + .12, .09), (x, y, H + .58), "#b8b2a6", "concreto")
    q = g.random(); x, y = W * g.uniform(-.3, .3), -D * .1; M.cx((2.6, 2.4, 2.3), (x, y, H + 1.1), "#a8a296", "reboco", .2); M.cx((2.9, 2.7, .14), (x, y, H + 2.3), "#7d786e", "concreto"); M.cx((.9, .06, 1.9), (x, y + 1.22, H + .95), "#5a6470", "metal", .6)
    if q < .6:
        t = x + (3.0 if x < 0 else -3.0); [M.cx((.09, .09, 1.5), (t + a * .7, y + b * .7, H + .75), "#565b63", "metal", .6) for a in (-1, 1) for b in (-1, 1)]; M.cx((1.9, 1.9, .1), (t, y, H + 1.5), "#565b63", "metal", .6); M.ad(cilindro(1.0, 1.5, (t, y, H + 1.55), 16, c=["#3f76b8", "#7a5236", "#d8dcda"][int(g.integers(3))], mat="liso"), cilindro(1.06, .42, (t, y, H + 3.05), 16, r2=.1, c="#4a4f58"))
    if det > 0:
        for i in range(int(g.integers(1, 4))): M.cx((1.1, .8, .8), (W * g.uniform(-.38, .38), D * g.uniform(.12, .36), H + .42), "#cfd2d2", "metal", .9); 
        a = W * g.uniform(-.4, .4); M.cx((.05, .05, 3.2), (a, -D * .3, H + 1.6), "#70757c", "metal", .6); [M.cx((w, .03, .03), (a, -D * .3, H + z), "#70757c", "metal", .6) for w, z in ((1.0, 2.9), (.8, 2.6), (.6, 2.3))]
        [M.ad(cilindro(.12, .8, (W * u_, -D * .2, H + .1), 8, c="#8d9298", mat="metal", aux=.7), cilindro(.2, .14, (W * u_, -D * .2, H + .9), 8, c="#6d7278", mat="metal", aux=.7)) for u_ in (-.18, .36)]
def fachada(M, W, H, andares, pe, estilo, g, atl=None, luz=0.0, det=2, c2="#d6d0c4", lojas=True):
    """Frente inteira de um prédio de fundo."""
    perto = det > 1; z0 = 0
    if lojas:
        n = max(1, int(round(W / 5.2))); w = (W - .3) / n; z0 = 1
        for i in range(n): x0 = -W / 2 + .15 + i * w; loja(M, x0 + .06, x0 + w - .06, g, atl, int(g.integers(16)), luz, perto, g.random() < .15, pe)
        M.cx((W + .10, .34, .20), (0, .12, pe + .32), c2, "concreto")
    if estilo in ("vidro", "futuro"):
        n = max(2, int(W // 1.7)); 
        for k in range(z0, andares): M.cx((W - .3, .06, pe - .42), (0, .03, k * pe + pe / 2 + .14), "#26313c", "janela"); M.cx((W, .14, .36), (0, .06, k * pe + .18), "#c8d0d6", "metal", .8)
        [M.cx((.07, .16, (andares - z0) * pe), (-W / 2 + .15 + (W - .3) * i / n, .08, (andares + z0) * pe / 2), "#d5dade", "metal", .7) for i in range(n + 1)]; return
    tj = int(g.integers(4)); jw = dict(tijolo=1.25, reboco=1.2, concreto=1.9).get(estilo, 1.3); jh = 1.45; n = max(2, int((W - .8) // (jw + (1.3 if tj == 1 else .95)))); pas = (W - .6) / n; cv = set(int(x) for x in g.choice(n, max(1, n // 3), replace=False)) if estilo != "tijolo" and g.random() < .75 else set(); tv = int(g.integers(2)); cj = ["#f0ece2", "#3a3f48", "#e8e2d2", "#5a3a28"][int(g.integers(4))]
    for k in range(z0, andares):
        if k > z0 and k % 1 == 0 and estilo != "reboco": M.cx((W + .04, .10, .14), (0, .04, k * pe + .02), c2, "concreto")
        for i in range(n):
            x = -W / 2 + .3 + (i + .5) * pas; z = k * pe + pe * .55
            if i in cv: varanda(M, x, k * pe + .1, min(pas - .1, 2.7), .95, tv, c2, g, perto); continue
            janela(M, x, z, jw, jh, tj if tj != 3 or g.random() < .5 else 0, cj, perto, g)
            if perto and k > 0 and g.random() < .20: M.ad(ar_cond().move((x + .05, 0, z - jh / 2 - .46)))
    if perto: x = (W / 2 - .16) * (1 if g.random() < .5 else -1); M.ad(cilindro(.055, H - .4, (x, .09, .2), 7, c="#7d8288", mat="metal", aux=.7)); [M.cx((.2, .12, .05), (x, .07, z), "#6d7278", "metal", .7) for z in np.arange(1.4, H, 2.4)]
    M.cx((W + .2, .30, .22), (0, .10, H - .12), c2, "concreto"); M.cx((W + .36, .44, .12), (0, .14, H + .04), c2, "concreto")
    if atl is not None and g.random() < .6: a = 2.4 if andares > 3 else 1.7; M.ad(letreiro_pe(int(g.integers(8)), atl, a, luz).move(((W / 2 - .5) * (1 if g.random() < .5 else -1), .04, pe * 1.35 + a / 2 + .4)))
CORES = dict(tijolo=["#b0604a", "#9a5040", "#c07a62", "#8a5a50"], reboco=["#ecc98a", "#d6ddd0", "#e8a892", "#a8c6cc", "#f0e4ca", "#cbb2d0", "#f2d0b0", "#b8ccb0"], concreto=["#bdbcb6", "#a6aaac", "#cfcac0"], vidro=["#7a8ea2", "#8aa0ac"], futuro=["#dfe4ea"])
def predio_fundo(W, D, andares, estilo="reboco", cor_="#c8b08a", sem=0, pe=3.0, atl=None, luz=0.0, det=2, lojas=True):
    """Prédio que só enfeita (não quebra). Frente em +Y; o centro fica em (0, 0)."""
    g = rng("fundo", sem, 2); H = andares * pe; M = Montagem(); mt = dict(tijolo="tijolo", reboco="reboco", concreto="concreto", vidro="concreto", futuro="liso")[estilo]; M.cx((W, D, H), (0, 0, H / 2), cor_, mt, float(g.uniform(0, .5)) if estilo == "reboco" else 0.0); F = Montagem(); fachada(F, W, H, andares, pe, estilo, g, atl, luz, det, lojas=lojas)
    for s_ in (-1, 1):   # lados e fundos: simples
        for k in range(1, andares):
            for i in range(max(1, int(D // 3.6))): M.cx((.08, 1.2, 1.35), (s_ * W / 2, -D / 2 + (i + .5) * D / max(1, int(D // 3.6)), k * pe + pe * .55), "#26313c", "janela"); M.cx((.14, 1.36, .07), (s_ * W / 2, -D / 2 + (i + .5) * D / max(1, int(D // 3.6)), k * pe + pe * .55 - .71), "#d6d0c4", "concreto")
    for k in range(andares): [M.cx((1.2, .08, 1.35), (-W / 2 + (i + .5) * W / max(1, int(W // 3.6)), -D / 2, k * pe + pe * .55), "#26313c", "janela") for i in range(max(1, int(W // 3.6)))]
    telhado(M, W, D, H, g, det); return junta([M.malha(), F.malha().move((0, D / 2, 0))])
def torre_longe(W, D, H, g, c="#8fa0b0"):
    """Prédio do horizonte: janelas desenhadas na própria parede."""
    M = Montagem(); a = float(g.choice([.1, .5, .9])); M.cx((W, D, H), (0, 0, H / 2), c, "fachada", a)
    if g.random() < .6: q = float(g.uniform(.5, .8)); h = H * float(g.uniform(.12, .3)); M.cx((W * q, D * q, h), (0, 0, H + h / 2), c, "fachada", a); H += h
    M.cx((W * .3, D * .3, 2.6), (W * .1, 0, H + 1.3), "#7a7f86", "concreto")
    if g.random() < .5: M.cx((.25, .25, 9), (-W * .1, 0, H + 4.5), "#5a6068", "metal", .6); M.cx((.5, .5, .5), (-W * .1, 0, H + 9.2), "#ff4a3a", "luz", .35)
    return M.malha()
# ---------------------------------------------------------------- coisas de calçada
def banco(): M = Montagem(); [M.cx((1.8, .09, .04), (0, y, .46), "#a8703e", "madeira") for y in (-.16, -.05, .06, .17)]; [M.cx((1.8, .04, .09), (0, -.24, z), "#a8703e", "madeira") for z in (.64, .78, .92)]; [(M.cx((.06, .44, .05), (x, 0, .42), "#33383f", "metal", .5), M.cx((.06, .06, .42), (x, .17, .21), "#33383f", "metal", .5), M.cx((.06, .06, .95), (x, -.20, .48), "#33383f", "metal", .5), M.cx((.06, .36, .05), (x, .0, .66), "#33383f", "metal", .5)) for x in (-.78, .78)]; return M.malha()
def lixeira(c="#3f6a52"): return junta([cilindro(.25, .72, (0, 0, .1), 14, r2=.28, c=c, mat="metal", aux=.9), cilindro(.30, .07, (0, 0, .80), 14, c="#2c3038"), cilindro(.28, .15, (0, 0, .87), 14, r2=.10, c=c, mat="metal", aux=.9), cilindro(.20, .1, (0, 0, 0), 10, c="#2c3038")])
def hidrante(c="#d8402f"): return junta([cilindro(.15, .10, (0, 0, 0), 12, c=c), cilindro(.10, .52, (0, 0, .08), 12, c=c), cilindro(.145, .06, (0, 0, .56), 12, c=c), cilindro(.12, .14, (0, 0, .62), 12, r2=.05, c=c), *[cilindro(.055, .17, seg=10, c="#e8e4da").move((0, 0, .42), rz(a) @ rx(-PI / 2)) for a in (PI / 2, -PI / 2, 0)]])
def maquina(luz=0.0, c="#d8402f"):
    """Máquina de bebidas acesa."""
    M = Montagem(); M.cx((1.0, .72, 1.86), (0, 0, .95), c); M.cx((.86, .03, .92), (0, .365, 1.32), "#eef4f8", "luz", .10 if luz > .5 else .01); g = rng("maq"); [M.cx((.085, .03, .19), (-.34 + i * .115, .39, 1.06 + j * .29), ["#e0503a", "#3f8ac8", "#58b068", "#f2b53a", "#f4f4f4", "#8a5ac0"][int(g.integers(6))]) for j in range(3) for i in range(7)]; [M.cx((.86, .05, .03), (0, .385, .94 + j * .29), "#b8bcc0") for j in range(4)]; M.cx((.62, .04, .2), (-.08, .36, .40), "#22252b"); M.cx((.14, .03, .26), (.36, .37, .68), "#2c3038"); M.cx((.90, .03, .10), (0, .366, .12), "#22252b"); M.cx((1.04, .76, .05), (0, 0, 1.9), "#2c3038"); return M.malha()
def correio(c="#3a62b0"): return junta([caixa((.5, .42, .74), (0, 0, .74), .03, c=c), cilindro(.21, .5, seg=16, c=c).move((-.25, 0, 1.11), ry(PI / 2)), caixa((.34, .03, .05), (0, .215, .98), c="#1d2026"), caixa((.28, .02, .18), (0, .215, .74), c="#f2efe6"), *[caixa((.06, .06, .4), (x * .18, y * .14, .2), c="#2c3038") for x in (-1, 1) for y in (-1, 1)]])
def placa_rua(k=0):
    cs = [("#d8402f", "#ffffff"), ("#2f62b0", "#ffffff"), ("#f2b53a", "#22252b")][k % 3]; L = [cilindro(.035, 2.6, seg=8, c="#9aa0a6", mat="metal", aux=.5)]
    if k % 3 == 0: L += [cilindro(.34, .03, seg=8, c=cs[1]).move((0, .04, 2.4), rx(-PI / 2) @ rz(PI / 8)), cilindro(.30, .03, seg=8, c=cs[0]).move((0, .065, 2.4), rx(-PI / 2) @ rz(PI / 8)), caixa((.36, .03, .09), (0, .105, 2.4), c=cs[1])]
    elif k % 3 == 1: L += [cilindro(.32, .03, seg=22, c=cs[1]).move((0, .04, 2.4), rx(-PI / 2)), cilindro(.28, .03, seg=22, c=cs[0]).move((0, .065, 2.4), rx(-PI / 2)), caixa((.07, .03, .30), (0, .105, 2.36), c=cs[1]), caixa((.2, .03, .06), (.03, .105, 2.5), c=cs[1])]
    else: L += [caixa((.5, .03, .5), (0, 0, 0), c=cs[1]).move((0, .055, 2.4), ry(PI / 4)), caixa((.46, .03, .46), (0, 0, 0), c=cs[0]).move((0, .08, 2.4), ry(PI / 4)), caixa((.06, .03, .24), (0, .11, 2.44), c=cs[1]), caixa((.06, .03, .06), (0, .11, 2.26), c=cs[1])]
    return junta(L)
def cone(): return junta([caixa((.36, .36, .04), (0, 0, .02), c="#e8622a"), cilindro(.14, .56, (0, 0, .03), 14, r2=.035, c="#f0702e"), cilindro(.112, .09, (0, 0, .20), 14, r2=.098, c="#f6f4ee"), cilindro(.080, .07, (0, 0, .36), 14, r2=.068, c="#f6f4ee")])
def vaso(g, r=.26, tipo="verde", flor=None): return junta([cilindro(r * .8, r * 1.5, (0, 0, 0), 14, r2=r * 1.05, c=["#b0603c", "#d8d2c4", "#4a5058", "#7a8a9a"][int(g.integers(4))], mat="concreto"), cilindro(r * 1.12, .05, (0, 0, r * 1.45), 14, c="#c9c2b4", mat="concreto"), NA.arbusto(g, r * 1.5, tipo, flor, 44).move((0, 0, r * 1.35))])
def canteiro(g, l=2.4, flor=None): M = Montagem(); M.cx((l, .6, .42), (0, 0, .21), "#b8b2a6", "concreto"); M.cx((l - .14, .46, .05), (0, 0, .41), "#5a4032", "terra"); M.ad(*[NA.arbusto(g, .30, "verde", flor if i % 2 else None, 40).move((x, 0, .40)) for i, x in enumerate(np.arange(-l / 2 + .35, l / 2 - .2, .52))]); return M.malha()
def cavalete(atl, i=2): return junta([cartaz(i, atl, .46, 0, "#5a3a26").move((0, .10, .52), rx(.16)), cartaz(i + 1, atl, .46, 0, "#5a3a26").move((0, -.10, .52), rz(PI) @ rx(.16))])
def bicicleta(c="#3f8ac8"):
    """Bicicleta encostada no descanso (comprida em X)."""
    L = []; roda = lambda x: [loft([(x + math.cos(a) * .33, 0, .34 + math.sin(a) * .33) for a in np.linspace(0, 2 * PI, 19)], [.018] * 19, 6, fecha=False, c="#22252b"), *[tubo([(x - math.cos(a) * .32, 0, .34 - math.sin(a) * .32), (x + math.cos(a) * .32, 0, .34 + math.sin(a) * .32)], .004, 4, c="#b8bcc0") for a in np.linspace(0, PI, 5)[:-1]]]; L += roda(-.52) + roda(.52); t = lambda a, b, r=.016, q=c: L.append(tubo([a, b], r, 7, c=q, mat="liso")); S, P, G, T = (-.16, 0, .78), (-.06, 0, .30), (.36, 0, .80), (.52, 0, .34)
    t(S, P); t(S, G); t(P, G); t(P, (-.52, 0, .34)); t(S, (-.52, 0, .34)); t((.33, 0, .92), T); t((.33, 0, .9), (.30, 0, 1.0), .014, "#9aa0a6"); t((.30, -.27, 1.02), (.30, .27, 1.02), .014, "#9aa0a6"); t(S, (-.18, 0, .9), .012, "#9aa0a6"); L += [caixa((.25, .13, .05), (-.19, 0, .92), .02, c="#3a2a22"), cilindro(.09, .02, seg=14, c="#9aa0a6", mat="metal").move((-.06, .03, .30), rx(-PI / 2)), caixa((.28, .24, .18), (.50, 0, .96), .01, c="#a8804e", mat="madeira"), tubo([(-.1, 0, .3), (-.16, .22, .02)], .01, 5, c="#9aa0a6")]; return junta(L).move((0, 0, 0), rx(-.06))
def caixas_(g): M = Montagem(); [M.cx((.5, .36, .28), (x, y, z), ["#b8864a", "#a8763e", "#4a7ac0"][i % 3], "madeira" if i % 3 < 2 else "liso", 0, rz(a)) for i, (x, y, z, a) in enumerate(((0, 0, .14, .05), (.56, .03, .14, -.1), (.22, 0, .42, .12)))]; M.ad(*[esfera(.055, (x, y, .30), 1, c=["#e0503a", "#f2a03a", "#8ac04a"][int(g.integers(3))]) for x in np.linspace(.38, .74, 4) for y in (-.08, .04, .14)]); return M.malha()
def jornaleiro(atl, luz=0.0): M = Montagem(); M.cx((2.2, 1.3, .12), (0, 0, .06), "#5a5f66", "concreto"); M.cx((2.1, .9, 2.2), (0, -.16, 1.2), "#2f7a5a"); M.cx((2.5, 1.7, .10), (0, .06, 2.36), "#245c46"); M.cx((1.8, .05, 1.1), (0, .30, 1.55), "#f6e8c8", "luz", .05 if luz > .5 else .0); g = rng("jor"); [M.cx((.2, .04, .27), (-.78 + i * .26, .34, 1.18 + j * .34), ["#e0503a", "#3f8ac8", "#f2b53a", "#f4f4f4", "#58b068", "#c86ab0"][int(g.integers(6))]) for i in range(7) for j in range(3)]; M.cx((2.0, .4, .8), (0, .45, .52), "#245c46"); M.ad(letreiro(2, atl, 1.9, luz, "#245c46").move((0, .84, 2.55))) if atl is not None else None; return M.malha()
def ponto_onibus(atl, luz=0.0): M = Montagem(); [M.cx((.07, .07, 2.4), (x, y, 1.2), "#4a5058", "metal", .5) for x in (-1.5, 1.5) for y in (-.5,)]; M.cx((3.4, 1.4, .08), (0, .05, 2.44), "#3f6a8a", "metal", .7); M.cx((2.9, .04, 1.6), (0, -.52, 1.35), "#9fc4d8", "vidro"); M.cx((2.0, .36, .05), (-.3, -.28, .48), "#a8703e", "madeira"); [M.cx((.05, .3, .46), (x, -.28, .24), "#4a5058", "metal", .5) for x in (-1.1, .5)]; M.ad(cartaz(1, atl, .8, max(luz, 0), "#4a5058").move((1.5, .05, 1.15), rz(PI / 2)), cartaz(3, atl, .8, max(luz, 0), "#4a5058").move((1.48, .05, 1.15), rz(-PI / 2))) if atl is not None else None; return M.malha()
def lampiao(acesa=False, alt=3.4):
    c = "#2f3a3a"; return junta([cilindro(.13, .3, seg=10, r2=.09, c=c, mat="metal", aux=.6), cilindro(.05, alt - .3, (0, 0, .28), 10, c=c, mat="metal", aux=.6), cilindro(.10, .06, (0, 0, alt * .5), 10, c=c, mat="metal", aux=.6), caixa((.5, .04, .04), (0, 0, alt - .32), c=c, mat="metal", aux=.6), cilindro(.10, .34, (0, 0, alt), 8, r2=.15, c="#ffe7b4", mat="luz", aux=.8 if acesa else .03), cilindro(.19, .14, (0, 0, alt + .34), 8, r2=.03, c=c, mat="metal", aux=.6)])
def semaforo(k=0): cs = ("#e0402f", "#f2b53a", "#48d06a"); return junta([cilindro(.11, .4, seg=10, r2=.07, c="#3a4048", mat="metal", aux=.5), cilindro(.06, 4.6, seg=10, c="#3a4048", mat="metal", aux=.5), caixa((.06, 2.6, .06), (0, 1.3, 4.5), c="#3a4048", mat="metal", aux=.5)] + [caixa((.30, .30, .95), (0, y, 4.2 if y > 1 else 2.8), .03, c="#22252b") for y in (.16, 2.5)] + [cilindro(.10, .03, seg=14, c=c, mat="luz", aux=.35 if i == k % 3 else .0).move((s_ * .155, y, z + .3 - i * .3), ry(s_ * PI / 2)) for y, z in ((.16, 2.8), (2.5, 4.2)) for i, c in enumerate(cs) for s_ in (-1, 1)])
def arvore_rua(g, tipo="verde", alt=5.0): M = Montagem(); M.cx((1.2, 1.2, .05), (0, 0, .0), "#5a4a3c", "terra"); [M.cx((1.3, .08, .09), (0, s_ * .62, .02), "#a8a296", "concreto") for s_ in (-1, 1)]; [M.cx((.08, 1.3, .09), (s_ * .62, 0, .02), "#a8a296", "concreto") for s_ in (-1, 1)]; M.ad(NA.arvore(int(g.integers(4)) * 2 + 1, g, alt, tipo, ("redonda", "alta")[int(g.integers(2))])); return M.malha()
def poste_fiacao(alt=8.4, trafo=False):
    """Poste de concreto com cruzetas, isoladores e, às vezes, transformador."""
    M = Montagem(); M.ad(cilindro(.17, alt, seg=10, r2=.11, c="#a8a59c", mat="concreto")); [(M.cx((.1, 2.0, .1), (0, 0, z), "#6a5a48", "madeira"), [M.ad(cilindro(.045, .14, (0, y, z + .05), 7, c="#e8e4da")) for y in (-.85, -.3, .3, .85)]) for z in (alt - .35, alt - 1.25)]; (M.ad(cilindro(.27, .8, (.38, 0, alt - 2.9), 14, c="#8d9298", mat="metal", aux=.9), cilindro(.20, .1, (.38, 0, alt - 2.1), 14, c="#6d7278", mat="metal", aux=.9)), M.cx((.5, .08, .08), (.18, 0, alt - 2.5), "#6a6f76", "metal", .6)) if trafo else None; M.cx((.28, .2, .36), (.2, 0, 2.2), "#9aa0a6", "metal", .9); return M.malha()
def fios(a, b, n=8, barriga=.5, r=.016, c="#22242a"): a, b = np.asarray(a, float), np.asarray(b, float); u = np.linspace(0, 1, n + 1); return tubo([mix(a, b, x) - [0, 0, barriga * 4 * x * (1 - x)] for x in u], r, 4, c=c, mat="borracha")
# ---------------------------------------------------------------- carros
def carro(cor_="#c8362c", tipo="carro", farol=False):
    """Lista de peças (malha, material da física, some quando quebra). Frente em +Y."""
    fg = tipo == "furgao"; hb = tipo == "hatch"; esc = tuple(np.array(cor(cor_)) * .55); t = dict(c=cor_, mat="liso"); pt = dict(c="#1e2126", mat="borracha"); vd = dict(c="#1c2a36", mat="metal", aux=.02); P = []; R_ = np.stack([(-1, 0, 0), (0, 0, 1), (0, 1, 0)], 1).astype(float)
    lof = lambda A, f=4.6, **k: loft([(0, y, z) for y, z, _, _ in A], [(w, h) for _, _, w, h in A], 28, f, R=[R_] * len(A), **k); pe_ = lambda ms, tp="metal", some=False: P.append((junta(ms) if isinstance(ms, list) else ms, tp, some)); tr = -1.72 if hb else -2.16
    fr = [(.86, .645, .885, .345), (1.3, .64, .885, .335), (1.75, .615, .865, .30), (2.02, .59, .82, .262), (2.15, .565, .74, .215), (2.20, .55, .60, .15)]; me = [(-.92, .66, .885, .36), (0, .655, .89, .36), (.86, .645, .885, .345)]; at = [(tr - .02, .62, .62, .17), (tr + .04, .63, .76, .24), (tr + .18, .65, .84, .30), (tr + .5, .665, .875, .35), (-.92, .66, .885, .36)]
    arco = lambda y: [cilindro(.395, .05, seg=22, c="#15171b").move((s_ * .842 - (.0 if s_ > 0 else .05), y, .405), ry(PI / 2)) for s_ in (-1, 1)]; yr = (1.36, -1.20 if hb else -1.38)
    saia = lambda y, l: [caixa((.03, l, .09), (s_ * .875, y, .33), .01, **pt) for s_ in (-1, 1)]
    pe_([lof(fr, **t), *arco(yr[0]), caixa((1.50, .10, .15), (0, 2.14, .39), .04, **pt), caixa((.86, .05, .17), (0, 2.185, .60), .03, c="#15171b"), *[caixa((.82, .03, .018), (0, 2.215, .55 + i * .045), c="#8d9298", mat="metal", aux=.3) for i in range(3)], caixa((.44, .02, .13), (0, 2.215, .41), c="#f2f0e8"), *[caixa((.012, .95, .012), (s_ * .62, 1.45, .935 if s_ else .9), c=esc) for s_ in (-1, 1)], caixa((1.5, .05, .03), (0, .98, .985), **pt)])
    lat = [caixa((.012, .012, .52), (s_ * .892, y, .72), c=esc) for s_ in (-1, 1) for y in (.80, -.10, -.88)] + [caixa((.03, .17, .035), (s_ * .90, y, .80), .008, c="#c4c8cc", mat="metal", aux=.3) for s_ in (-1, 1) for y in (.06, -.76)] + [caixa((.02, 1.75, .03), (s_ * .892, 0, .60), .006, c=esc) for s_ in (-1, 1)]
    if fg:
        cor3 = [(-2.12, 1.24, .80, .70), (-2.02, 1.25, .86, .76), (-.9, 1.27, .885, .80), (.35, 1.27, .88, .80), (.62, 1.24, .86, .76)]; pe_([lof(me, **t), *lat, *saia(0, 1.7)]); pe_([lof(at, **t), *arco(yr[1]), caixa((1.5, .1, .16), (0, tr - .01, .40), .04, **pt), caixa((.44, .02, .13), (0, tr - .05, .66), c="#f2f0e8")]); pe_([lof(cor3, 6, **t), *[caixa((.02, 1.5, .02), (s_ * .887, -1.1, 1.35), c=esc) for s_ in (-1, 1)], caixa((1.3, 2.2, .04), (0, -.9, 2.07), .01, c="#d5d8da")]); pe_(loft([(0, .62, .94), (0, .70, 1.0), (0, .48, 1.72), (0, .44, 1.9)], [(.84, .36), (.83, .42), (.76, .30), (.72, .22)], 24, 5, **vd), "vidro", True)
    else:
        pe_([lof(me, **t), *lat, *saia(0, 1.7)]); pe_([lof(at, **t), *arco(yr[1]), caixa((1.5, .1, .16), (0, tr, .40), .04, **pt), caixa((.44, .02, .13), (0, tr - .035, .62), c="#f2f0e8"), *[cilindro(.035, .1, seg=10, c="#8d9298", mat="metal").move((s_ * .5, tr - .02, .30), rx(PI / 2)) for s_ in (-1, 1)]])
        cy, l0, l1 = (-.30, 1.28, .86) if hb else (-.14, 1.30, .74); pe_(loft([(0, cy, .92), (0, cy, 1.0), (0, cy - .07, 1.36), (0, cy - .07, 1.42)], [(.82, l0), (.80, l0 - .07), (.635, l1 + .05), (.59, l1 - .03)], 32, 5, **vd), "vidro", True)
        Q = lambda s_, a, z, m=.0: (s_ * (.725 + m - .160 * (z - 1.0) / .36), a, z); pil = []; kb = .875
        for s_ in (-1, 1):
            for y0, y1, q, m in ((cy + l0 * kb - .03, cy - .07 + l1 * kb, .045, 0), (cy - .04, cy - .07, .035, .078), (cy - l0 * kb + .03, cy - .07 - l1 * kb, .06, 0)): pil.append(tubo([Q(s_, y0, .97, m), Q(s_, y1, 1.40, m)], [(.040, q), (.034, q)], 8, **t))
            pil.append(caixa((.17, .10, .11), (s_ * .93, cy + .84, 1.03), .03, **t)); pil.append(caixa((.13, .012, .08), (s_ * .93, cy + .785, 1.03), c="#a8c4d4", mat="metal", aux=.0))
        pe_([loft([(0, cy - .07, 1.37), (0, cy - .07, 1.415), (0, cy - .07, 1.46), (0, cy - .07, 1.478)], [(.645, l1 + .075), (.655, l1 + .08), (.60, l1 - .02), (.42, l1 - .28)], 32, 4.6, **t), *pil])
    for s_ in (-1, 1):
        for y in yr: pe_(junta([cilindro(.335, .225, chanfro=.05, seg=24, c="#1b1d22", mat="borracha"), cilindro(.215, .235, (0, 0, -.005), 20, c="#aeb4bb", mat="metal", aux=.3), cilindro(.165, .242, (0, 0, -.0085), 20, c="#3a3e45"), *[caixa((.05, .36, .246), (0, 0, .1125), c="#c9ced4", mat="metal", aux=.3).move((0, 0, 0), rz(k * PI / 3)) for k in range(3)], cilindro(.05, .256, (0, 0, -.0155), 10, c="#8d9298", mat="metal")]).move((0, 0, -.1125)).move((s_ * .805, y, .335), ry(s_ * PI / 2)))
        fa = dict(c="#fff3d0", mat="luz", aux=.5 if farol else .06); pe_(junta([caixa((.34, .20, .14), (s_ * .56, 2.07, .655), .045, **fa), caixa((.15, .05, .07), (s_ * .60, 2.17, .44), .02, c="#ffcf8a", mat="luz", aux=.03)]), "vidro", True); pe_(caixa((.34, .18, .13), (s_ * .56, tr + .06, .735), .04, c="#e02a2a", mat="luz", aux=.16 if farol else .04), "vidro", True)
    return P
# ---------------------------------------------------------------- dentro de casa
def cortina(l=.5, h=1.7, c="#e8d8c0", n=7, aberta=True):
    """Pano franzido pendurado (topo em z = 0)."""
    x = np.linspace(-l / 2, l / 2, n * 4 + 1); y = .05 * np.sin(x / l * 2 * PI * n); Z = np.linspace(0, -h, 6); V = np.array([(a * (1 + .10 * abs(z) / h), b * (1 + .25 * abs(z) / h), z) for z in Z for a, b in zip(x, y)]); m = len(x); f = [t for i in range(5) for j in range(m - 1) for t in ((i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1), (i * m + j, (i + 1) * m + j + 1, i * m + j + 1))]; return Malha(V, f, c=c, mat="tecido")
def tapete(l=2.4, w=1.6, c1="#c85a4a", c2="#f2e2c4"): M = Montagem(); M.cx((l, w, .018), (0, 0, .009), c1, "tecido"); M.cx((l - .22, w - .22, .02), (0, 0, .011), c2, "tecido"); M.cx((l - .36, w - .36, .022), (0, 0, .012), c1, "tecido"); [M.cx((.16, .16, .024), (x, 0, .013), c2, "tecido", 0, rz(PI / 4)) for x in np.linspace(-l / 2 + .45, l / 2 - .45, 5)]; [M.cx((.02, .07, .008), (s_ * (l / 2 + .02), y, .006), c2, "tecido") for s_ in (-1, 1) for y in np.linspace(-w / 2 + .05, w / 2 - .05, 14)]; return M.malha()
def livros(n, g, alt=.24): M = Montagem(); x = 0.0; cs = ["#c8503c", "#3f6ab0", "#d9a24a", "#4a8a5a", "#8a5a9a", "#e8e0d0", "#2c3a5a", "#d86a8a"]; [(M.cx((w, .17, h), (x + w / 2, 0, h / 2), cs[int(g.integers(8))], "liso", 0, ry(-.12) if i == n - 1 and n > 3 else None), M.cx((w * .7, .01, .02), (x + w / 2, .087, h * .75), "#f2e8c8") if h > .2 and i < n - 1 else None, (x := x + w + .003)) for i in range(n) for w, h in ((float(g.uniform(.025, .05)), float(alt * g.uniform(.72, 1.0))),)]; return M.malha()
def abajur(aceso=True, c="#f2d9a8"): return junta([cilindro(.07, .02, seg=14, c="#4a3a30"), cilindro(.015, .24, (0, 0, .02), 8, c="#4a3a30"), cilindro(.13, .17, (0, 0, .22), 16, r2=.085, c=c, mat="luz", aux=.03 if aceso else .0)])
def caneca(c="#e0503a"): return junta([cilindro(.038, .09, seg=12, c=c), cilindro(.032, .006, (0, 0, .088), 12, c="#3a2418"), tubo([(.036, 0, .07), (.066, 0, .06), (.066, 0, .03), (.036, 0, .02)], .007, 6, c=c)])
def bichinho(c="#e8c8a0"): return [esfera((.10, .09, .11), (0, 0, .10), 2, c=c, mat="tecido"), esfera(.085, (0, 0, .255), 2, c=c, mat="tecido"), *[esfera(.032, (s_ * .06, 0, .325), 1, c=c, mat="tecido") for s_ in (-1, 1)], esfera((.035, .03, .028), (0, .07, .24), 1, c="#f6ead6", mat="tecido"), *[esfera(.010, (s_ * .032, .078, .275), 1, c="#1d1a1a") for s_ in (-1, 1)], *[esfera((.035, .05, .035), (s_ * .075, .05, .04), 1, c=c, mat="tecido") for s_ in (-1, 1)], *[esfera((.03, .035, .05), (s_ * .105, .02, .13), 1, c=c, mat="tecido") for s_ in (-1, 1)]]
def mochila(c="#3f6ab0"): return [caixa((.32, .18, .42), (0, 0, .22), .07, c=c, mat="tecido"), caixa((.25, .08, .2), (0, .11, .15), .04, c=c, mat="tecido"), caixa((.24, .01, .012), (0, .152, .2), c="#e8b53a"), caixa((.1, .03, .05), (0, 0, .44), .01, c="#22252b")]
def relogio(h=(10, 10)): L = [cilindro(.16, .03, seg=26, c="#2c3038").move((0, .0, 0), rx(-PI / 2)), cilindro(.14, .034, seg=26, c="#f6f4ee").move((0, .0, 0), rx(-PI / 2)), caixa((.012, .01, .08), (0, .04, .03), c="#22252b").move((0, 0, 0), ry(h[0] / 12 * 2 * PI)), caixa((.008, .01, .11), (0, .042, .045), c="#22252b").move((0, 0, 0), ry(h[1] / 60 * 2 * PI))]; return junta(L)
def luzinhas(a, b, n=14, barriga=.18, acesa=True): a, b = np.asarray(a, float), np.asarray(b, float); cs = ["#ffd98a", "#ffb0c8", "#a8e0ff", "#ffe9b8"]; P = [mix(a, b, u) - [0, 0, barriga * 4 * u * (1 - u)] for u in np.linspace(0, 1, n)]; return junta([fios(a, b, 10, barriga, .006, "#2f4a3a")] + [esfera((.016, .016, .024), q - [0, 0, .025], 1, c=cs[i % 4], mat="luz", aux=.22 if acesa else .02) for i, q in enumerate(P)])
def violao(): return junta([esfera((.19, .055, .16), (0, 0, .18), 2, c="#c87a3a", mat="madeira"), esfera((.145, .052, .13), (0, 0, .42), 2, c="#c87a3a", mat="madeira"), cilindro(.05, .01, seg=16, c="#2a1a12").move((0, .052, .32), rx(-PI / 2)), caixa((.05, .03, .55), (0, .03, .80), c="#4a2e1e", mat="madeira"), caixa((.075, .03, .15), (0, .025, 1.13), .01, c="#3a2418", mat="madeira"), caixa((.11, .02, .03), (0, .062, .17), c="#3a2418")])
def porta_casa(c="#e9e2d2"): M = Montagem(); M.cx((.86, .05, 2.05), (0, .02, 1.03), c, "madeira" if c.startswith("#8") else "liso"); [M.cx((.30, .07, h), (x, .02, z), tuple(np.array(cor(c)) * .9)) for x in (-.19, .19) for z, h in ((.50, .7), (1.45, .95))]; [M.cx((.08, .09, 2.13), (x, .03, 1.06), "#f6f2e8") for x in (-.47, .47)]; M.cx((1.02, .09, .08), (0, .03, 2.14), "#f6f2e8"); M.cx((.10, .10, .03), (.34, .07, 1.0), "#c4a24a", "metal", .2); return M.malha()
def quadro_negro(l=3.4): M = Montagem(); M.cx((l, .04, 1.2), (0, .02, 1.55), "#2f5a48"); [M.cx(t, p, "#8a5c3a", "madeira") for t, p in (((l + .1, .07, .06), (0, .03, .92)), ((l + .1, .06, .06), (0, .03, 2.18)), ((.06, .06, 1.3), (-l / 2, .03, 1.55)), ((.06, .06, 1.3), (l / 2, .03, 1.55)))]; g = rng("lousa"); [M.cx((float(g.uniform(.3, .9)), .005, .018), (x, .044, 1.95 - j * .15), "#eef2ea") for j in range(6) for x in (-l * .25,)]; [M.cx((.014, .005, .5), (l * .22 + k * .2, .044, 1.5), "#eef2ea", "liso", 0, ry(a)) for k, a in ((0, .5), (1, -.5))]; M.cx((.5, .005, .014), (l * .27, .044, 1.28), "#ffd98a"); M.cx((.22, .05, .04), (l * .3, .07, .97), "#d8d2c4"); return M.malha()
