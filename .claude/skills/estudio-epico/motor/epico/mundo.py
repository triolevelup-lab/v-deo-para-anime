"""Lugares e climas. Tudo que é c.rua(), c.planeta(), c.dimensao()... Medidas em metros, centro da ação em (0, 0)."""
from .base import *
from .malha import *
from . import predio as PR, natureza as NA, detalhe as DE
CLIMAS = dict(
    dia=dict(sol=(.62, -.24, .75), zenite="#2a6cdc", horizonte="#bfe6fb", nuvens=.42, cumulos=.8, raios=.35),
    manha=dict(sol=(.80, -.18, .44), sol_cor="#ffdcae", sol_forca=1.6, zenite="#4d8ee0", horizonte="#ffe3c0", nuvens=.4, cumulos=.6, raios=.7, nevoa="#ffe0c0", nevoa_dens=.006, amb="#a8b8e8"),
    tarde=dict(sol=(-.80, -.17, .46), sol_cor="#ffbe88", sol_forca=1.5, zenite="#3a4fa6", horizonte="#ffb27a", nuvem="#ffd6ae", nuvem_s="#8a68a0", nuvens=.55, cumulos=1.0, raios=.9, amb="#8f92dc", nevoa="#f2b48c", nevoa_dens=.006, tom_s=(.96, .94, 1.08)),
    anoitecer=dict(sol=(-.75, .35, .22), sol_cor="#ff8a5c", sol_forca=1.4, zenite="#1d1b52", horizonte="#e0688a", nuvem="#f09aa0", nuvem_s="#4a3a7a", nuvens=.55, cumulos=1.0, raios=.8, amb="#7a74c8", estrelas=.5, noite=.6, nevoa="#a0608c", nevoa_dens=.006),
    noite=dict(sol=(.5, -.4, .66), sol_cor="#a8c0ff", sol_forca=.62, zenite="#070d28", horizonte="#22305e", nuvem="#4a5a8c", nuvem_s="#1a2244", nuvens=.35, cumulos=.5, estrelas=1.0, noite=1.0, amb="#5468b0", amb_forca=.62, nevoa="#1c2850", nevoa_dens=.007, rim="#9fb8ff", rim_forca=.9, brilho=.6, brilho_de=1.0, planetas=[dict(dir=(.5, .9, .6), raio=.05, cor="#f4f0dc", cor2="#c8c4b0")]),
    chuva=dict(sol=(.35, -.3, .8), sol_cor="#c8d4e4", sol_forca=.7, zenite="#4a5866", horizonte="#8a98a4", nuvem="#a4b0ba", nuvem_s="#5a6672", nuvens=.95, cumulos=.9, amb="#8a9ab4", nevoa="#8494a2", nevoa_dens=.016, molhado=.9, sat=.96, ar="chuva", noite=.35),
    tempestade=dict(sol=(.4, -.3, .7), sol_cor="#a8b4d0", sol_forca=.5, zenite="#1a2030", horizonte="#4a566c", nuvem="#5a667c", nuvem_s="#1c2230", nuvens=1.0, cumulos=1.1, amb="#6a7ca8", nevoa="#3a465c", nevoa_dens=.014, molhado=1.0, noite=.8, rim="#b8c8ff", rim_forca=1.0, ar="chuva"),
    apocalipse=dict(sol=(-.7, .3, .36), sol_cor="#ff7a48", sol_forca=1.5, zenite="#2a1420", horizonte="#c8502e", nuvem="#a85a44", nuvem_s="#2a1620", nuvens=.9, cumulos=1.1, raios=.8, amb="#9a6a78", nevoa="#8a4434", nevoa_dens=.013, ar="brasas", noite=.5),
    neve=dict(sol=(.6, -.4, .45), sol_cor="#fff0e0", sol_forca=1.25, zenite="#6a94c8", horizonte="#dce8f2", nuvens=.6, cumulos=.7, amb="#a8c0e8", nevoa="#d4e2ee", nevoa_dens=.014, ar="neve"),
    espaco=dict(sol=(.6, -.35, .5), sol_cor="#fff6e8", sol_forca=1.9, zenite="#04030c", horizonte="#0a0718", abaixo="#04030c", estrelas=1.2, nebulosa=.9, nevoa_dens=0.0, amb="#5a62a8", amb_forca=.55, rim="#a8c8ff", rim_forca=1.0, planetas=[dict(dir=(.15, 1, .42), raio=.3, cor="#e08a4a", cor2="#7a3b2a", anel=1, faixas=1), dict(dir=(-.5, 1, .8), raio=.07, cor="#9adcff", cor2="#3a68a0")]),
    marte=dict(sol=(.65, -.35, .42), sol_cor="#ffd8b0", sol_forca=1.6, zenite="#7a4636", horizonte="#eab084", nuvens=.25, cumulos=.35, amb="#b88a88", nevoa="#dca07a", nevoa_dens=.010, estrelas=.35, ar="poeira", planetas=[dict(dir=(-.5, 1, .55), raio=.12, cor="#d8a888", cor2="#8a5848"), dict(dir=(.55, .9, .8), raio=.04, cor="#e8dcc8", cor2="#a89888")]),
    alien=dict(sol=(-.6, -.35, .5), sol_cor="#ffe8f6", sol_forca=1.5, zenite="#2a1a6e", horizonte="#5ce0c8", nuvem="#ffc8f0", nuvem_s="#6a5ac0", nuvens=.4, cumulos=.7, estrelas=.6, amb="#8a9ce8", nevoa="#58c8c0", nevoa_dens=.008, ar="energia", raios=.6, planetas=[dict(dir=(.35, 1, .5), raio=.34, cor="#ff9a6a", cor2="#a83a6e", anel=1, faixas=1), dict(dir=(-.6, .9, .7), raio=.09, cor="#b8f0ff", cor2="#4a8ad0")]),
    lava=dict(sol=(.5, -.3, .5), sol_cor="#ffb47c", sol_forca=1.9, zenite="#2a0a10", horizonte="#c8401c", nuvem="#6a2a20", nuvem_s="#1a0808", nuvens=.9, cumulos=.9, amb="#c07a78", nevoa="#8a2c14", nevoa_dens=.010, ar="brasas", rim="#ff8a4a", rim_forca=1.1, noite=.6, brilho=.5),
    dimensao=dict(sol=(.3, -.3, .8), sol_cor="#e8d0ff", sol_forca=1.3, zenite="#12021f", horizonte="#4a1060", abaixo="#1a0430", vortice=1.0, vortice_dir=(0, 1, .55), vortice_cor="#8a3cff", estrelas=.6, amb="#9a6ad8", nevoa="#3a1050", nevoa_dens=.008, rim="#d8a8ff", rim_forca=1.1, ar="energia"),
    dimensao_luz=dict(sol=(.4, -.3, .8), sol_cor="#fff6dc", sol_forca=1.6, zenite="#8ac8ff", horizonte="#fff4e0", abaixo="#ffe8f4", vortice=.0, aurora=.8, nuvens=.5, cumulos=.9, nuvem="#ffffff", nuvem_s="#d8c8f0", amb="#c8c8f0", nevoa="#fff0e8", nevoa_dens=.008, ar="poeira", raios=.8),
    sombras=dict(sol=(.2, .4, .8), sol_cor="#ff5a6a", sol_forca=.8, zenite="#06020a", horizonte="#3a0616", abaixo="#08020a", nebulosa=.5, neb_a="#8a1030", neb_b="#30104a", estrelas=.4, amb="#6a4a78", nevoa="#1c0410", nevoa_dens=.016, rim="#ff5a7a", rim_forca=1.2, ar="cinzas", noite=1.0),
    aurora=dict(sol=(.45, -.35, .7), sol_cor="#c0d4ff", sol_forca=.7, zenite="#04102a", horizonte="#1c4a60", estrelas=1.1, aurora=1.2, amb="#5a80b8", nevoa="#1c4050", nevoa_dens=.006, noite=1.0, rim="#8affd0"),
    dentro=dict(sol=(.55, .6, .5), sol_cor="#fff0d8", sol_forca=1.5, zenite="#4f8ae0", horizonte="#cfe6f7", nuvens=.4, cumulos=.6, amb="#e4dcdc", amb_b="#c8b498", amb_forca=.95, nevoa_dens=0.0, sombra="#dccfd2"),
    dentro_noite=dict(sol=(.5, .6, .6), sol_cor="#8aa4e8", sol_forca=.45, zenite="#0a1230", horizonte="#22305e", estrelas=1.0, noite=1.0, amb="#7a78b0", amb_b="#6a5868", amb_forca=.6, nevoa_dens=0.0, brilho=.5, cheia="#ffe0bc", cheia_forca=.55))
def clima(nome, **k): c = dict(CLIMAS[nome]) if isinstance(nome, str) else dict(nome); c.update(k); return c
def mistura_clima(a, b, u):
    """Transição de um clima para outro (o dia vira noite, o céu escurece)."""
    o = {}
    for k in set(a) | set(b):
        x, y = a.get(k, b.get(k)), b.get(k, a.get(k))
        if isinstance(x, str) and x.startswith("#"): o[k] = tuple(mix(np.array(cor(x)), np.array(cor(y)), u))
        elif isinstance(x, (int, float)) and isinstance(y, (int, float)): x0 = a.get(k, 0.0 if k in ("estrelas", "vortice", "nebulosa", "aurora", "nuvens", "cumulos", "raios", "noite", "molhado") else x); y0 = b.get(k, 0.0 if k in ("estrelas", "vortice", "nebulosa", "aurora", "nuvens", "cumulos", "raios", "noite", "molhado") else y); o[k] = mix(x0, y0, u)
        elif isinstance(x, tuple) and len(x) == 3 and isinstance(x[0], (int, float)): o[k] = tuple(mix(np.array(x, float), np.array(y, float), u))
        else: o[k] = x if u < .5 else y
    return o
def fundo_predio(p, larg, fundo, andares, estilo="reboco", cor_="#c8b08a", sem=0, pe=3.0, aceso=True):
    """Prédio de fundo (não quebra, é leve)."""
    g = rng("fundo", sem); H = andares * pe; mt = dict(tijolo="tijolo", reboco="reboco", concreto="concreto", vidro="liso", futuro="liso")[estilo]; p = pos3(p); L = [caixa((larg, fundo, H), p + [0, 0, H / 2], c=cor_, mat=mt, aux=float(g.uniform(0, .5))), caixa((larg + .3, fundo + .3, .35), p + [0, 0, H + .1], c="#8a867e", mat="concreto")]; jw, jh = (1.35, 1.5) if estilo not in ("vidro", "futuro") else (2.5, 2.4); pas = jw + (1.2 if estilo not in ("vidro", "futuro") else .3)
    for ax, s_, l, d in ((0, 1, larg, fundo), (0, -1, larg, fundo), (1, 1, fundo, larg), (1, -1, fundo, larg)):
        n = max(1, int((l - .6) // pas))
        for k in range(andares):
            for i in range(n):
                a = (i - (n - 1) / 2) * pas; z = k * pe + pe * .52; q = (jw, .08, jh) if ax == 0 else (.08, jw, jh); c = (a, s_ * d / 2, z) if ax == 0 else (s_ * d / 2, a, z); L.append(caixa(q, p + c, c="#26313c", mat="janela"))
                if estilo not in ("vidro", "futuro"): L.append(caixa((jw + .2, .2, .08) if ax == 0 else (.2, jw + .2, .08), p + np.array(c) - [0, 0, jh / 2], c="#d8d2c4", mat="concreto"))
    if g.random() < .6: L.append(cilindro(1.1, 1.8, p + [larg * .2, fundo * .1, H + .6], 12, c="#4a6a8a", mat="liso"))
    L.append(caixa((1.6, 1.2, 1.2), p + [-larg * .25, 0, H + .7], c="#b8bcc0", mat="metal", aux=.8)); return junta(L)
def _h(x, y, e=.05, s=0, oit=4):
    """Relevo suave (ruído em numpy)."""
    o = np.zeros_like(x, float); a = 1.0
    for k in range(oit):
        X, Y = x * e * 2 ** k + s * 7.3 + k * 13.1, y * e * 2 ** k + s * 3.7 + k * 5.3; i, j = np.floor(X), np.floor(Y); f, g = X - i, Y - j; f, g = f * f * (3 - 2 * f), g * g * (3 - 2 * g); h = lambda a_, b_: np.modf(np.abs(np.sin(a_ * 127.1 + b_ * 311.7) * 43758.5453))[0]; o += a * ((h(i, j) * (1 - f) + h(i + 1, j) * f) * (1 - g) + (h(i, j + 1) * (1 - f) + h(i + 1, j + 1) * f) * g - .5); a *= .5
    return o
class Cenario:
    """Mistura usada pela Cena: cada método monta um pedaço do mundo."""
    def piso(s, mat="calcada", c="#9a9ca2", tam=240, aux=0.0): s.fixo(plano((tam, tam), c=c, mat=mat, aux=aux, g=-1)); s.mat_chao = mat; return s
    def relevo(s, mat="terra", c="#8a6a48", plano_=14, alto=9.0, ate=150, e=.035, mat2=None):
        """Chão liso no centro (raio plano_) e morros em volta."""
        s.mat_chao = mat; sem = s.sem; f = lambda x, y: np.clip((np.hypot(x, y) - plano_) / 40, 0, 1) ** 1.3 * (alto * (1.1 * _h(x, y, e, sem) + .55) + .0) * (1 - .0) + 0
        s.altura = lambda x, y: float(f(np.array([x], float), np.array([y], float))[0]); n = 110; m = plano((ate * 2, ate * 2), div=n, altura=f, c=c, mat=mat); r = np.hypot(m.v[m.f][:, :, 0], m.v[m.f][:, :, 1]).max(1); m.f = m.f[r > plano_ * .7]; s.fixo(m); k = plano_ * 1.05; s.fixo(plano((k * 2, k * 2), c=c, mat=mat, g=-1)); return s
    def espalha(s, n, faz, de=6, ate=40, sem=0):
        """Espalha n cópias: faz(i, g) devolve malha no zero. Fica entre os raios de e ate."""
        g = rng("esp", s.sem, sem, n); L = []
        for i in range(n): r = math.sqrt(g.uniform(de ** 2, ate ** 2)); a = g.uniform(0, 2 * PI); x, y = r * math.sin(a), r * math.cos(a); L.append(faz(i, g).move((x, y, s.altura(x, y) - .03), rz(g.uniform(0, 6.3)) )); 
        for i in range(0, len(L), 24): s.fixo(junta(L[i:i + 24]))
        return s
    def _atlas(s):
        """Folha de letreiros e cartazes desta cena (entra uma vez só)."""
        if getattr(s, "_at", None) is None: k = [s.imagem(x) for x in DE.atlas()]; s._at = k[0]
        return s._at
    def enfeite(s, m, p=(0, 0), g=0.0, solto=False, fica=False):
        """Coisa de cenário que sabe se comportar: some se ficar no caminho de alguém ou entre a câmera e quem está em cena. solto: voa quando leva pancada. fica=True: nunca some."""
        m = junta(m) if isinstance(m, list) else m; p = pos3(p) if len(p) == 3 else pos3((*p, s._alt_chao(*p))); s.enfeites.append(dict(m=m.move(p, rz(math.radians(g))) if not solto else m, p=p, g=g, solto=solto, fica=fica, r=float(np.abs(m.v[:, :2]).max()), h=float(m.v[:, 2].max()))); return s
    def _alt_chao(s, x, y): c = getattr(s, "_calc", None); return .125 if c and c[0] < abs(y) < c[1] else float(s.altura(x, y))
    def rua(s, larg=8.0, calcada=3.2, comp=170, faixa=True, c="#565962", travessia=14.0):
        """Rua reta ao longo de X, com meio-fio, sarjeta, bueiros, faixas gastas e travessia. Calçadas em y = ±(larg/2 .. larg/2+calcada)."""
        s.mat_chao = "asfalto"; s.fixo(plano((comp, larg), c=c, mat="asfalto", g=-1)); W = larg / 2 + calcada; s._calc = (larg / 2, W + .2); g = rng("rua", s.sem); M = DE.Montagem(); B = larg / 2
        for k in (1, -1):
            s.fixo(junta([plano((comp, calcada), (0, k * (B + calcada / 2), .12), c="#b9b5ae", mat="calcada"), caixa((comp, .22, .16), (0, k * (B + .05), .06), c="#a29f98", mat="concreto"), plano((comp, 90), (0, k * (W + 45), .0), c="#8a8a86", mat="concreto")]))
            M.cx((comp, .34, .006), (0, k * (B - .22), .004), "#8d8c88", "concreto"); M.cx((comp, .42, .012), (0, k * (B + .62), .122), "#c9a84e", "calcada")
            for x in np.arange(-comp / 2 + 6, comp / 2, 17.0): x = x + g.uniform(-3, 3); M.cx((.9, .30, .012), (x, k * (B - .22), .010), "#2c2f34", "metal", .9); [M.cx((.05, .30, .014), (x - .36 + i * .12, k * (B - .22), .014), "#6a6e74", "metal", .9) for i in range(7)]
        for x in np.arange(-comp / 2 + 11, comp / 2, 21.0): q = (x + g.uniform(-4, 4), g.uniform(-.28, .28) * larg); s.fixo(junta([cilindro(.40, .006, (*q, 0), 22, c="#3a3d42", mat="metal", aux=.9), cilindro(.33, .012, (*q, 0), 22, c="#565a60", mat="metal", aux=.9), *[caixa((.5, .03, .014), (q[0], q[1] + d, .008), c="#3a3d42", mat="metal", aux=.9) for d in (-.16, -.08, 0, .08, .16)]]))
        if faixa:
            t = travessia; [M.cx((2.4, .15, .004), (x, 0, .008), "#e8c84a") for x in np.arange(-comp / 2, comp / 2, 5) if not t - 2.4 < x < t + 5.8]; [M.cx((comp, .10, .004), (0, k * (B - .52), .007), "#dcdad2") for k in (1, -1)]
            n = int((larg - 1.2) / .95); [M.cx((3.2, .5, .004), (t + 1.6, (i - (n - 1) / 2) * .95, .009), "#e9e7e0") for i in range(n)]; M.cx((.38, B - .7, .004), (t - 1.3, -B / 2 - .1, .009), "#e9e7e0"); M.cx((.38, B - .7, .004), (t + 4.5, B / 2 + .1, .009), "#e9e7e0")
            for x, y, d in ((t - 9, -B / 2, 1), (t + 13, B / 2, -1), (t - 41, -B / 2, 1), (t - 30, B / 2, -1)): M.cx((1.7, .15, .004), (x - d * .5, y, .009), "#e9e7e0"); [M.cx((.75, .15, .004), (x + d * .52, y + e * .2, .009), "#e9e7e0", R=rz(-d * e * .62)) for e in (-1, 1)]
        s.fixo(M.malha()); return s
    def cidade(s, larg=8.0, calcada=3.2, vazio=(-16, 16), lados=(1, -1), sem=None, longe=True, estilos=None, vida=1.0, arvores="verde", carros=True, fiacao=True):
        """Rua viva: prédios com lojas, letreiros, varandas e telhado, calçada com árvores e coisas de gente, carros parados, fios. vazio = trecho de X sem prédio (onde você põe os que quebram com c.predio). vida: 0 = vazia, 1 = cheia. arvores: verde, cerejeira, outono, jacaranda ou None."""
        s.rua(larg, calcada); g = rng("cid", sem or s.sem); W = larg / 2 + calcada; es = estilos or ["tijolo", "reboco", "reboco", "concreto", "vidro"]; cs = DE.CORES; atl = s._atlas(); luz = 1.0 if s.clima.get("noite", 0) > .3 else 0.0; ult = None
        for k in (1, -1):
            x = -78.0
            while x < 78:
                w = float(g.uniform(9, 15))
                if not (k in lados and x + w > vazio[0] and x < vazio[1]):
                    e = es[int(g.integers(len(es)))]; e = es[int(g.integers(len(es)))] if e == ult else e; ult = e; d = float(g.uniform(9, 13)); na = int(g.integers(3, 8) if k > 0 else g.integers(2, 5)); m = x + w / 2; s.bloco((m, k * (W + d / 2 + .2)), w + .3, d, na * 3.0); R = rz(PI) if k > 0 else None
                    s.fixo(DE.predio_fundo(w - .35, d, na, e, cs[e][int(g.integers(len(cs[e])))], int(g.integers(1e6)), atl=atl, luz=luz, det=2 if abs(m) < 46 else 1).move((m, k * (W + d / 2 + .2), 0), R)); (s.luz((m, k * (W - .9), 2.5), ["#ffc88a", "#ffd9a8", "#ffb0a0", "#b8d8ff"][int(g.integers(4))], 7.0, 1.3) if luz > .5 else None)
                x += w
        if longe:
            for i in range(30): a = i / 30 * 2 * PI + g.uniform(-.07, .07); r = g.uniform(85, 135); s.fixo(DE.torre_longe(g.uniform(12, 20), g.uniform(12, 20), g.uniform(22, 62), g, ["#8f9fae", "#a39a98", "#7f93a8", "#b0a89c"][i % 4]).move((math.sin(a) * r, math.cos(a) * r, 0)))
            for i in range(26): a = i / 26 * 2 * PI + g.uniform(-.1, .1); r = g.uniform(190, 290); s.fixo(DE.torre_longe(g.uniform(18, 34), g.uniform(18, 34), g.uniform(50, 120), g, ["#9fb0c2", "#a8b4c0"][i % 2]).move((math.sin(a) * r, math.cos(a) * r, 0)))
        for i, x in enumerate(np.arange(-62, 63, 15.5)):
            if not vazio[0] - 2 < x < vazio[1] + 2: k = 1 if i % 2 else -1; s.poste((x, k * (larg / 2 + .5), .12), 0 if k < 0 else 180)
        if vida > 0: s._calcadas(g, larg, calcada, vazio, lados, atl, luz, vida, arvores, carros)
        if fiacao: s._fiacao(g, larg / 2 + .42, vazio)
        return s
    def _calcadas(s, g, larg, calcada, vazio, lados, atl, luz, vida, arvores, carros):
        B, W = larg / 2, larg / 2 + calcada; flor = {"cerejeira": "#ffd0e2", "outono": None}.get(arvores, "#ff8aa8"); postes = [(x, 1 if i % 2 else -1) for i, x in enumerate(np.arange(-62, 63, 15.5))]
        for k in (1, -1):
            x = -60.0; ar = 0
            while x < 60:   # beira da rua
                na_acao = vazio[0] - 1 < x < vazio[1] + 1; r = g.random(); y = k * (B + .62); gi = 0 if k < 0 else 180; livre = not any(k == q and abs(x - a) < 1.6 for a, q in postes) and not 12.5 < x < 18.5
                if livre and g.random() < vida:
                    if r < .34 and arvores and abs(x) > 2 and x - ar > 6 and not na_acao: s.enfeite(DE.arvore_rua(g, arvores, g.uniform(4.2, 5.8)), (x, y + k * .25)); ar = x
                    elif r < .44: s.enfeite(DE.lixeira(["#3f6a52", "#4a6a9a", "#c8742f"][int(g.integers(3))]), (x, y), gi, solto=na_acao)
                    elif r < .52: s.enfeite(DE.hidrante(["#d8402f", "#e8b53a"][int(g.integers(2))]), (x, y), gi, solto=na_acao)
                    elif r < .62: s.enfeite(DE.placa_rua(int(g.integers(3))), (x, y), 90 if g.random() < .5 else -90, solto=na_acao)
                    elif r < .71: s.enfeite(DE.bicicleta(["#3f8ac8", "#d8503a", "#e8b53a", "#58a068"][int(g.integers(4))]), (x, y + k * .1), g.uniform(-8, 8), solto=na_acao)
                    elif r < .79: s.enfeite(DE.canteiro(g, flor=flor), (x, y + k * .15), 0, solto=False)
                    elif r < .86: s.enfeite(DE.correio(), (x, y), gi, solto=na_acao)
                    elif r < .92: s.enfeite(DE.banco(), (x, y + k * .2), gi, solto=na_acao)
                x += float(g.uniform(2.6, 4.6))
            x = -58.0
            while x < 58:   # junto da parede
                if not (k in lados and vazio[0] < x < vazio[1]) and g.random() < .62 * vida:
                    r = g.random(); y = k * (W - .32); gi = 0 if k < 0 else 180
                    if r < .24: s.enfeite(DE.maquina(luz, ["#d8402f", "#3a62b0", "#e8e6e0"][int(g.integers(3))]), (x, y), gi)
                    elif r < .62: s.enfeite(DE.vaso(g, g.uniform(.2, .32), "verde", [None, "#ff8aa8", "#ffe07a"][int(g.integers(3))]), (x, y), 0)
                    elif r < .78: s.enfeite(DE.cavalete(atl, int(g.integers(4))), (x, y - k * .7), gi + g.uniform(-25, 25))
                    else: s.enfeite(DE.caixas_(g), (x, y), gi)
                x += float(g.uniform(2.4, 5.2))
        s.enfeite(DE.semaforo(0), (12.6, -(B + .5)), 0); s.enfeite(DE.semaforo(2), (18.6, B + .5), 180)
        if vida > .4: s.enfeite(DE.ponto_onibus(atl, luz), (-24, B + 1.2), 180); s.enfeite(DE.jornaleiro(atl, luz), (27, -(B + 1.35)), 0)
        if carros:
            co = ["#c8362c", "#e8e6e0", "#2f5a9a", "#3a3f46", "#d9a23a", "#5a9a8a", "#b8c4cc", "#8a3a5a"]
            for k in (1, -1):
                x = -56.0
                while x < 56:
                    if not vazio[0] - 3 < x < vazio[1] + 3 and not 9 < x < 24 and not (k > 0 and abs(x + 24) < 7) and g.random() < .55 * vida: s.enfeite([q[0] for q in DE.carro(co[int(g.integers(len(co)))], ("carro", "hatch", "carro", "furgao")[int(g.integers(4))])], (x, k * (B - 1.25), 0), -90 if k > 0 else 90)
                    x += float(g.uniform(6.2, 9.5))
    def _fiacao(s, g, y, vazio):
        """Postes de concreto com fios, do lado do sol. Não passa por cima do trecho da ação."""
        alt = 8.4; X = [x for x in np.arange(-66, 67, 20.0) if not vazio[0] - 3 < x < vazio[1] + 3]
        for i, x in enumerate(X): s.enfeite(DE.poste_fiacao(alt, i % 3 == 1), (x, -y), 0, fica=abs(x) > 24)
        for a, b in zip(X, X[1:]):
            if b - a > 24 or (a < vazio[1] and b > vazio[0] and vazio[1] - vazio[0] > 1): continue
            m = junta([DE.fios((a, -y + q, .12 + alt + z), (b, -y + q, .12 + alt + z), barriga=h) for q, z, h in ((-.85, -.2, .5), (.3, -.2, .55), (.85, -.2, .45), (-.3, -1.1, .7), (.85, -1.1, .75), (0, -2.0, .9))]); s.enfeites.append(dict(m=m, p=np.array([(a + b) / 2, -y, alt - .8]), fio=(np.array([a, -y, alt - .8]), np.array([b, -y, alt - .8])), fica=False, solto=False, r=1, h=1))
    def _relva(s, c, n=5200, ate=30, alt=.2, flor=0, cores=None, de=0.0, g=None):
        """Capim de verdade perto da ação (mais denso no centro), em fatias para a câmera desenhar só o que vê."""
        g = g or rng("relva", s.sem); b = np.array(cor(c)); P = NA.pontos(g, n, ate, de); P = P[np.abs(P[:, 1]) > s.trilha]; P[:, 2] = [s.altura(x, y) - .01 for x, y, _ in P]; a = np.arctan2(P[:, 1], P[:, 0]); c1, c2 = tuple(np.clip(b * .88, 0, 1)), tuple(np.clip(b * [1.34, 1.14, 1.0], 0, 1))
        for k in range(8):
            q = P[(a >= -PI + k * PI / 4) & (a < -PI + (k + 1) * PI / 4)]
            if len(q): s.fixo(NA.capim(q, g, alt, c1, c2, 5, .12))
        if flor:
            for k in range(6): o = NA.pontos(g, 1, ate * .8, 2)[0]; Q = o + np.c_[g.normal(0, 1.8, (flor // 6, 2)), np.zeros(flor // 6)]; Q = Q[np.abs(Q[:, 1]) > s.trilha]; Q[:, 2] = [s.altura(x, y) for x, y, _ in Q]; len(Q) and s.fixo(NA.flores(Q, g, cores or ("#ffffff", "#ffd23a", "#ff7a9a", "#b87aff")))
    def campo(s, arvores=26, c="#6ea552", flores=True, morros=True, tipo="verde"):
        """Campo aberto. tipo das árvores: verde, escura, cerejeira, outono, jacaranda."""
        s.natureza = True; g = rng("campo", s.sem)
        (s.relevo("grama", c, 26, 7.0) if morros else s.piso("grama", c)); s.espalha(arvores, lambda i, g: NA.arvore(i, g, g.uniform(4.5, 8), tipo), 15, 62); s.espalha(arvores * 2, lambda i, g: NA.arvore(i, g, g.uniform(5, 9), tipo, leve=.45), 62, 120, 1); s.espalha(arvores, lambda i, g: NA.arbusto(g, g.uniform(.4, 1.0), tipo if tipo in ("outono", "escura") else "verde", ["#ffffff", "#ffb0cc", None, None][i % 4]), 9, 40, 2); s.espalha(14, lambda i, g: pedra(g.uniform(.25, .9), i, c="#8a8c88"), 7, 34, 3); s._relva(c, flor=170 if flores else 0); return s
    def parque(s, tipo="verde"):
        """Praça com caminho de pedra, bancos, postes e canteiros."""
        s.trilha = 1.55; s.campo(22, "#6ea552", morros=True, tipo=tipo); s.fixo(junta([plano((70, 2.8), (0, 0, .02), c="#d8ccb4", mat="calcada"), *[caixa((70, .14, .1), (0, k * 1.47, .03), c="#b0a898", mat="concreto") for k in (-1, 1)]])); [s.enfeite(DE.banco(), (x, 2.2), 180) for x in (-7, 5)]; [s.enfeite(DE.lampiao(s.clima.get("noite", 0) > .3), (x, 2.05)) for x in (-10.5, -1, 9)]; s.enfeite(DE.lixeira(), (-5.4, 2.1)); return s
    def floresta(s, n=70, c="#4f7f3c", tipo="verde"):
        s.natureza = True; s.relevo("grama", c, 9, 6.0); s.espalha(n, lambda i, g: NA.arvore(i, g, g.uniform(7, 12), "escura" if tipo == "verde" and i % 3 == 0 else tipo, leve=.9), 7, 48); s.espalha(n, lambda i, g: NA.arvore(i, g, g.uniform(9, 14), tipo, leve=.4), 48, 85, 1); s.espalha(46, lambda i, g: NA.arbusto(g, g.uniform(.4, 1.1), "escura" if tipo == "verde" else tipo), 5, 34, 2); s.espalha(26, lambda i, g: pedra(g.uniform(.4, 1.4), i, c="#7a7c74"), 5, 30, 3); s._relva(c, 4200, 22, .24, 60, ("#ffffff", "#a8d8ff")); return s
    def praia(s):
        s.ambiente = [("mar", 1.0), ("passaros", .2)]
        s.mat_chao = "areia"; s.fixo(plano((240, 60), (0, -18, 0), c="#ecd6a0", mat="areia", g=-1)); s.fixo(plano((400, 300), (0, 160, -.06), c="#2a9ab8", mat="agua", aux=.55)); s.espalha(0, None) if 0 else None
        for x, y in ((-7, -4), (-9.5, -1), (8, -3), (11, -6), (15, -2), (-16, -5)): PR.arvore(s.fis, (x, y, 0), 6.0, "#3f9a48", int(x * 7 + y), "palmeira")
        s.fixo(junta([pedra(g_, i, c="#8a8074").move((x, y, .1)) for i, (x, y, g_) in enumerate(((19, 9, 3.0), (22, 7, 2.0), (-24, 9, 4.0), (-21, 6, 1.6)))])); return s
    def deserto(s): s.ambiente = [("vento", .9)]; s.relevo("areia", "#e0b878", 20, 11.0, e=.022); s.espalha(22, lambda i, g: pedra(g.uniform(.6, 3.2), i, c="#b8865a"), 9, 60); s.espalha(12, lambda i, g: cacto(g), 8, 40); return s
    def gelo(s): s.ambiente = [("vento", 1.0)]; s.relevo("neve", "#eef4fa", 20, 14.0, e=.03); s.espalha(20, lambda i, g: pedra(g.uniform(.6, 3.0), i, c="#a8c8e0", mat="cristal", aux=.0).pinta(aux=.05), 9, 55); s.espalha(26, lambda i, g: pinheiro(g, neve=True), 14, 60); return s
    def planeta(s, tipo="marte"):
        """marte, alien, lava, gelo, lua: chão, formações e objetos do outro mundo."""
        if tipo == "marte": s.relevo("terra", "#c0683e", 22, 13.0, e=.03); s.espalha(34, lambda i, g: pedra(g.uniform(.5, 4.0), i, c="#a85a3a"), 9, 60); s.espalha(7, lambda i, g: arco_pedra(g, "#a85a3a"), 26, 60)
        elif tipo == "lua": s.relevo("areia", "#a8a8b0", 24, 8.0, e=.03); s.espalha(30, lambda i, g: pedra(g.uniform(.4, 2.6), i, c="#8e8e98"), 8, 60); s.espalha(9, lambda i, g: borda_cratera(g, "#a0a0a8"), 16, 60)
        elif tipo == "alien": s.relevo("grama", "#3aa8a0", 20, 10.0); s.espalha(26, lambda i, g: cogumelo(g, i), 9, 50); s.espalha(20, lambda i, g: cristais(g, ["#ff6ad0", "#7a5aff", "#4affd8"][i % 3]), 7, 40); s.espalha(200, lambda i, g: tufo(g, "#2f8f98"), 2.5, 24); s.ilhas(7, 30, 70, alt=(6, 24), centro=0)
        elif tipo == "lava":
            s.relevo("rocha", "#3a3234", 18, 15.0, e=.04); s.fixo(plano((300, 300), (0, 0, -.35), c="#ff5a1a", mat="lava")); s.espalha(26, lambda i, g: pedra(g.uniform(.8, 4.5), i, c="#2c2628"), 9, 60)
            for i in range(9): a = i * .698 + .2; s.fixo(loft([(math.sin(a + .05 * math.sin(q)) * q, math.cos(a + .05 * math.sin(q)) * q, .02) for q in np.linspace(7, 60, 14)], [(.5 + 1.1 * abs(math.sin(k * 1.7 + i)), .03) for k in range(14)], 6, c="#ff5a1a", mat="lava"))
        elif tipo == "gelo": return s.gelo()
        return s
    def ilhas(s, n=9, de=14, ate=60, c="#6a5a7a", topo="#5a9a6a", alt=(-6, 18), centro=9.0):
        """Ilhas flutuantes que sobem e descem devagar. A do centro (raio `centro`) fica parada e é o chão da cena."""
        g = rng("ilha", s.sem)
        if centro:
            T = np.linspace(0, 2 * PI, 40, endpoint=False); B_ = centro * (1 + .07 * np.sin(T * 3 + 1) + .05 * np.sin(T * 7)); V = [(0, 0, 0)]; F_ = []
            for q, (rr, zz) in enumerate(((1, 0), (.97, -.5), (.8, -2.2), (.52, -4.6), (.22, -7.2), (.03, -9))): V += [(math.cos(a) * b * rr, math.sin(a) * b * rr, zz * centro / 9 - (0 if q < 2 else g.uniform(0, .9))) for a, b in zip(T, B_)]
            F_ += [(0, 1 + i, 1 + (i + 1) % 40) for i in range(40)]
            for q in range(5): F_ += [t for i in range(40) for a, b in (((1 + q * 40 + i), (1 + q * 40 + (i + 1) % 40)),) for t in ((a, a + 40, b + 40), (a, b + 40, b))]
            m = Malha(np.array(V, float), np.array(F_), duro=True, c=c, mat="rocha"); up = m.n[:, 2] > .6; m.c[up, :3] = cor(topo); m.m[up] = MAT["grama"]; s.fixo(m); s.mat_chao = "grama"; s.fixo(junta([tufo(g, topo).move((math.cos(a) * r, math.sin(a) * r, 0)) for a, r in zip(g.uniform(0, 6.3, 150), centro * .88 * np.sqrt(g.random(150)))]))
        for i in range(n):
            r, a, z, t = g.uniform(de, ate), g.uniform(0, 6.3), g.uniform(*alt), g.uniform(2, 7); m = pedra(1, i + 50, 3, .3, c=c); m.v[:, 2] = np.where(m.v[:, 2] > .12, .12 + (m.v[:, 2] - .12) * .15, m.v[:, 2] * 1.7); m = Malha(m.v * t, m.f, duro=True, c=c, mat="rocha"); up = m.n[:, 2] > .6; m.c[up, :3] = cor(topo); m.m[up] = MAT["grama"]; f = g.uniform(.2, .5); s.movel(m, lambda u, p=np.array([math.sin(a) * r, math.cos(a) * r, z]), f=f, i=i: (rz(u * .03 * (1 if i % 2 else -1)), p + [0, 0, .5 * math.sin(u * f + i)]))
        return s
    def dimensao(s, c="#4a3a6a", brilho="#b06aff"):
        """Plataforma no vazio, pedaços de mundo flutuando, cristais e runas."""
        s.mat_chao = "rocha"; m = pedra(1, 5, 3, .22, c=c); m = Malha(m.v * [34, 34, 14], m.f, duro=True, c=c, mat="rocha"); m.v[:, 2] = np.minimum(m.v[:, 2] - 3.2, -.05); s.fixo(Malha(m.v, m.f, duro=True, c=c, mat="rocha")); s.fixo(cilindro(13.5, .5, (0, 0, -.5), 40, c=c, mat="rocha")); s.fixo(plano((18, 18), (0, 0, .004), c=c, mat="rocha", g=-1)); s.ilhas(16, 18, 60, c, c, (-12, 26)); s.espalha(14, lambda i, g: cristais(g, brilho), 8, 12.5); g = rng("dim", s.sem)
        for i in range(46): r, a, z = g.uniform(9, 40), g.uniform(0, 6.3), g.uniform(-4, 20); k = rng("giro", i).normal(size=3); s.movel(pedra(float(g.uniform(.2, 1.3)), i, 1, c=c), lambda u, r=r, a=a, z=z, k=k, i=i: (eixo(k, u * .5 + i), np.array([math.sin(a + u * .03) * r, math.cos(a + u * .03) * r, z + .4 * math.sin(u * .7 + i)])))
        s.fixo(junta([anel_chao(r, .10, brilho) for r in (4.0, 6.4, 9.0)])); return s
    def espaco(s):
        """Solto no espaço: asteroides em volta."""
        g = rng("esp", s.sem); s.mat_chao = "rocha"
        for i in range(40): r, a, z = g.uniform(12, 70), g.uniform(0, 6.3), g.uniform(-25, 25); k = rng("giro", i).normal(size=3); s.movel(pedra(float(g.uniform(.6, 7)), i, 2, c="#6a625c"), lambda u, p=np.array([math.sin(a) * r, math.cos(a) * r, z]), k=k, i=i: (eixo(k, u * .15 + i), p))
        return s
    def arena(s, raio=16, c="#d8c09a"):
        s.piso("areia", "#dcc090"); n = 28; L = []
        for k in range(5): r = raio + 1.5 + k * 1.3; L.append(anel_parede(r, 1.3, 2.2 + k * .8, c))
        s.fixo(junta(L)); g = rng("arena"); [PR.torre(s.fis, (math.sin(a) * (raio - 1.2), math.cos(a) * (raio - 1.2), 0), .55, 6.5, "#d8cbb0", "rocha", "pedra", sem=i, seg=8, r2=.45) for i, a in enumerate(np.linspace(0, 2 * PI, 10, endpoint=False) + .3)]; return s
    def sala(s, tipo="quarto", larg=5.2, fundo=4.6, alt=2.8, cor_=None, aberta="-y", janela=True):
        """Cômodo mobiliado: quarto, sala, cozinha, aula, laboratorio. A parede 'aberta' não existe (é onde a câmera fica)."""
        p = cor_ or dict(quarto="#c9dbe8", sala="#efe0c4", cozinha="#e2ecd8", aula="#efe9d2", laboratorio="#dbe6ea")[tipo]; W, D = larg / 2, fundo / 2; md = tipo in ("quarto", "sala"); s.mat_chao = "madeira"; s.fixo(plano((larg, fundo), c="#b07c4e" if md else "#e2dfd4", mat="madeira" if md else "azulejo", aux=.5)); pr = dict(c=p, mat="liso"); L = []; g = rng("sala", s.sem, tipo); atl = s._atlas(); F = s.fis; M = DE.Montagem(); noite = s.clima.get("noite", 0) > .3; ob = lambda ms, q, a=0.0: PR.objeto(F, ms, q, a); mv = lambda ms, q, R=None: [m.move(q, R) for m in ms]
        if aberta != "teto": s.fixo(caixa((larg, fundo, .1), (0, 0, alt + .05), c="#f6f2ea", mat="liso")); s.fixo(junta([cilindro(.02, .18, (0, 0, alt - .18), 8, c="#e8e4da"), cilindro(.24, .12, (0, 0, alt - .30), 20, r2=.14, c="#fff2dc", mat="luz", aux=.05)])); s.luz((0, -D * .5, alt - .75), "#ffe2b8" if noite else "#fff2e0", max(larg, fundo) * 1.6, 1.5 if noite else .6)
        x0, x1 = larg * .32, larg * .72; jc = W - (x0 + x1) / 2; jl = x1 - x0; J = voronoi2((0, 0, larg, alt), [(larg / 2, alt / 2)], [(x0, .95, x1, 2.15)] if janela else [])
        if aberta != "+y":
            L += [prisma(c if area2(c) > 0 else c[::-1], .14, pr, pr, pr, (W, D, 0), np.stack([(-1, 0, 0), (0, 0, 1), (0, 1, 0)], 1).astype(float)) for c in J]; M.cx((larg, .03, .14), (0, D - .015, .07), "#f6f2e8")
            if janela:
                [M.cx((jl + .16, .12, .08), (jc, D, z), "#f6f2e8") for z in (.95, 2.15)]; [M.cx((.08, .12, 1.28), (jc + q, D, 1.55), "#f6f2e8") for q in (-jl / 2 - .04, 0, jl / 2 + .04)]; M.cx((jl, .06, .04), (jc, D, 1.75), "#f6f2e8"); M.cx((jl + .3, .22, .05), (jc, D - .1, .90), "#f6f2e8"); M.ad(tubo([(jc - jl / 2 - .5, D - .12, 2.36), (jc + jl / 2 + .5, D - .12, 2.36)], .018, 8, c="#8a6a44", mat="madeira")); cc = dict(quarto="#7aa0d0", sala="#e0a860", cozinha="#f2c0b0", aula="#f0ead8", laboratorio="#dfe6ea")[tipo]; h = 1.95 if md else 1.35; [M.ad(DE.cortina(.46, h, cc).move((jc + k * (jl / 2 + .22), D - .13, 2.34))) for k in (-1, 1)]
                for i in range(16): a = (i - 7.5) * .11; d = g.uniform(55, 110); s.fixo(DE.torre_longe(g.uniform(9, 16), 10, g.uniform(20, 48), g, ["#a8b8c8", "#c0b4b0", "#98aabc"][i % 3]).move((math.sin(a) * d, math.cos(a) * d + D, -22)))
        if aberta != "-y": L.append(caixa((larg, .14, alt), (0, -D - .07, alt / 2), **pr))
        for k, n in ((-1, "-x"), (1, "+x")):
            if aberta != n: L.append(caixa((.14, fundo, alt), (k * (W + .07), 0, alt / 2), **pr)); M.cx((.03, fundo, .14), (k * (W - .015), 0, .07), "#f6f2e8"); M.cx((.03, fundo, .07), (k * (W - .015), 0, alt - .035), "#f6f2e8")
        M.cx((larg, .03, .07), (0, D - .015, alt - .035), "#f6f2e8"); RE, RD, RF = rz(-PI / 2), rz(PI / 2), rz(PI)   # encostado na parede da esquerda, da direita, do fundo
        if tipo == "quarto":
            M.ad(DE.tapete(2.2, 1.5, "#4a6aa8", "#f2e6cc").move((.35, -.55, 0)), DE.cartaz(0, atl, .46).move((-W + .02, .1, 1.62), RE), DE.cartaz(1, atl, .46).move((-W + .02, -.62, 1.62), RE), DE.luzinhas((-W + .06, D - .1, 2.5), (-W + .06, -D + .4, 2.5), 16), DE.relogio((4, 20)).move((W - 1.25, D - .01, 2.12), RF))
            z = 1.62; M.cx((1.15, .22, .03), (W - .72, D - .12, z), "#b07c4e", "madeira"); M.ad(DE.livros(7, g).move((W - 1.26, D - .13, z + .015)), junta(DE.bichinho("#f2c0c8")).move((W - .62, D - .13, z + .015), RF, .62), DE.vaso(g, .075).move((W - .30, D - .13, z + .015)))
            ob([caixa((1.3, 2.0, .30), (0, 0, .2), .04, c="#9a6a42", mat="madeira"), caixa((1.26, 1.95, .24), (0, 0, .45), .09, c="#f6f4f8", mat="tecido"), caixa((1.34, 1.30, .13), (0, -.33, .57), .055, c="#4a7ac0", mat="tecido"), caixa((1.35, .34, .15), (0, .26, .58), .06, c="#e8eef6", mat="tecido"), *[caixa((.52, .36, .15), (x, .72, .65), .07, c=c, mat="tecido") for x, c in ((-.30, "#ffffff"), (.30, "#ffd98a"))], caixa((1.36, .07, .95), (0, 1.02, .47), .03, c="#8a5a36", mat="madeira"), *[caixa((.10, .08, 1.0), (x, 1.02, .5), .02, c="#8a5a36", mat="madeira") for x in (-.66, .66)], *mv(DE.bichinho(), (.34, .46, .66), rz(2.7))], (-W + .78, D - 1.12, 0))
            ob([caixa((.42, .38, .46), (0, 0, .24), .02, c="#b07c4e", mat="madeira"), caixa((.34, .02, .16), (0, -.195, .33), c="#9a6a42", mat="madeira"), DE.abajur(True).move((0, 0, .47))], (-W + 1.72, D - .27, 0)); s.luz((-W + 1.72, D - .35, .85), "#ffc88a", 2.6, .7)
            ob(mesa(1.25, .58, .74, "#b07c4e") + mv(monitor(), (-.05, .12, .765)) + [caixa((.40, .14, .02), (-.05, -.13, .78), .006, c="#e8eaee"), caixa((.06, .10, .025), (.24, -.13, .78), .01, c="#e8eaee"), DE.caneca().move((.46, -.10, .765)), DE.livros(4, g).move((-.58, .12, .765)), caixa((.22, .30, .008), (-.46, -.12, .77), c="#fdfbf4", ).move((0, 0, 0), rz(.0))], (W - .74, D - .42, 0)); ob(cadeira("#d8604a"), (W - .8, D - 1.12, 0), 20); ob(estante("#b07c4e"), (W - .22, -.55, 0), 90); ob(DE.mochila(), (W - .55, .55, 0), 130); s.fixo(DE.violao().move((-W + .18, -D + .55, 0), rz(-PI / 2 - .25) @ rx(.16)))
        elif tipo == "sala":
            M.ad(DE.tapete(2.9, 1.9, "#b8503c", "#f2e2c4").move((0, .25, 0)), DE.cartaz(0, atl, .5).move((-W + .02, .2, 1.6), RE), DE.cartaz(3, atl, .5).move((-W + .02, -.6, 1.6), RE), DE.relogio((3, 5)).move((-W * .72, D - .01, 2.1), RF))
            so = sofa("#5f8aa8"); ob(so + [caixa((.44, .16, .42), (x, -.10, .68), .07, c=c, mat="tecido").move((0, 0, 0), rz(0)) for x, c in ((-.66, "#f2c14e"), (.62, "#e07a5a"))] + [caixa((.6, .5, .03), (.5, .22, .47), .01, c="#f2e6d0", mat="tecido")], (0, D - .62, 0), 180); ob(mesa(1.15, .62, .42, "#a8703e") + [DE.livros(3, g, .2).move((-.35, .05, .55), ry(PI / 2)), DE.caneca("#4a8ab0").move((.1, -.1, .445)), DE.vaso(g, .07, "verde", "#ff8aa8").move((.36, .1, .445))], (0, .25, 0)); ob(estante("#a8703e"), (W - .22, -.1, 0), 90); ob([DE.vaso(g, .2, "escura")], (-W + .36, D - .36, 0)); ob([cilindro(.16, .03, seg=18, c="#3a3d44"), cilindro(.016, 1.45, (0, 0, .03), 8, c="#3a3d44"), cilindro(.21, .26, (0, 0, 1.42), 20, r2=.14, c="#ffe6bc", mat="luz", aux=.03)], (W - .42, D - .45, 0)); s.luz((W - .5, D - .6, 1.5), "#ffc88a", 3.4, .8)
        elif tipo == "cozinha":
            M.cx((larg - .1, .60, .86), (0, D - .32, .45), "#f2eee2"); n = int((larg - .1) / .56); [(M.cx((.50, .03, .70), (-W + .05 + (i + .5) * (larg - .1) / n, D - .63, .46), "#fbf8ee"), M.cx((.14, .03, .02), (-W + .05 + (i + .5) * (larg - .1) / n, D - .655, .74), "#9aa0a6", "metal", .3)) for i in range(n)]; M.cx((larg - .1, .66, .05), (0, D - .33, .91), "#5a5f68", "rocha"); s.fixo(caixa((larg - .1, .02, .34), (0, D - .012, 1.11), c="#bfe0dc", mat="azulejo", aux=.02)); xf = -W + .75; [M.cx((.9, .34, .72), (x, D - .18, 2.28), "#f2eee2") for x in (xf,)]; [M.cx((.42, .03, .66), (xf + q, D - .365, 2.28), "#fbf8ee") for q in (-.225, .225)]; M.cx((.62, .56, .02), (xf, D - .33, .945), "#22252b"); [M.ad(cilindro(.085, .012, (xf + a * .15, D - .33 + b * .13, .955), 14, c="#4a4e56", mat="metal", aux=.5)) for a in (-1, 1) for b in (-1, 1)]; M.ad(junta([cilindro(.12, .13, (xf + .15, D - .20, .965), 16, c="#d8503a"), cilindro(.125, .02, (xf + .15, D - .20, 1.095), 16, c="#b8bcc0", mat="metal"), esfera(.02, (xf + .15, D - .20, 1.13), 1, c="#22252b")])); M.ad(tubo([(jc, D - .12, .93), (jc, D - .12, 1.2), (jc, D - .22, 1.26), (jc, D - .32, 1.2)], .016, 8, c="#b8bcc0", mat="metal")); M.cx((.56, .36, .02), (jc, D - .34, .94), "#9aa0a6", "metal", .3); M.ad(DE.vaso(g, .08, "verde").move((jc + .5, D - .1, .93)))
            s.fixo(junta([caixa((.74, .68, 1.82), (W - .42, D - .36, .93), .05, c="#dfe9ea"), caixa((.70, .02, .02), (W - .42, D - .71, 1.28), c="#a8b4b6"), *[caixa((.03, .04, .3), (W - .70, D - .73, z), .01, c="#9aa0a6", mat="metal", aux=.3) for z in (1.0, 1.5)], *[caixa((.07, .012, .07), (W - .42 + x, D - .706, z), c=c) for x, z, c in ((.05, 1.6, "#e0503a"), (.18, 1.5, "#f2c14e"), (-.02, 1.42, "#4a8ab0"))], caixa((.16, .01, .2), (W - .3, D - .706, 1.05), c="#fdfbf4")]))
            M.ad(DE.tapete(1.9, 1.2, "#6a9a7a", "#f2ead0").move((0, -.1, 0))); ob(mesa(1.3, .8, .74, "#b8804c") + [cilindro(.15, .05, (0, 0, .765), 18, r2=.19, c="#f6f2e8"), *[esfera(.05, (a, b, .84), 1, c=c) for a, b, c in ((-.06, .03, "#e0503a"), (.06, .04, "#f2a03a"), (0, -.06, "#8ac04a"))], DE.caneca("#f2c14e").move((-.42, -.2, .765)), DE.caneca("#4a8ab0").move((.42, .2, .765))], (0, -.1, 0)); [ob(cadeira("#e0a84a"), (x, y, 0), a) for x, y, a in ((-.4, -.85, 180), (.4, .65, 0))]; s.luz((0, -.1, 1.9), "#ffd9a0", 4.0, .6)
        elif tipo == "aula":
            s.fixo(DE.quadro_negro(larg * .62).move((-.3, D, 0), RF)) if not janela else s.fixo(DE.quadro_negro(min(1.5, larg * .28)).move((-W + larg * .16, D, 0), RF)); M.ad(DE.relogio((10, 10)).move((W - .5, D - .01, 2.35), RF), DE.cartaz(3, atl, .5).move((W - .02, .4, 1.5), RD), DE.cartaz(0, atl, .5).move((W - .02, -.5, 1.5), RD)); ob(mesa(1.3, .6, .78, "#8a5c3a") + [DE.livros(5, g).move((-.5, .05, .805)), DE.caneca().move((.4, 0, .805))], (-W + 1.1, D - .9, 0)); [(ob(mesa(.66, .46, .72, "#c8955c") + ([caixa((.2, .28, .02), (.08, 0, .755), .004, c=["#fdfbf4", "#4a8ab0", "#e07a5a"][i % 3]), caixa((.13, .01, .01), (-.12, .05, .75), c="#f2b53a")] if i % 2 else []), (x, y, 0)), ob(cadeira("#4a7ac0"), (x, y - .52, 0), 180)) for i, (x, y) in enumerate((x, y) for x in np.arange(-W + .9, W - .5, 1.35) for y in (-1.3, .1) if y > -D + .7)]; [ob(DE.mochila(c), (x, -.1, 0), 90) for x, c in ((-W + 1.42, "#d8604a"),)]
        else:
            [ob(mesa(1.6, .7, .8, "#c8ccd2") + mv(monitor(), (-.3, .15, .825)) + [cilindro(.05, .2, (.25, 0, .825), 12, r2=.02, c="#4ae0c0", mat="cristal", aux=.2), cilindro(.03, .16, (.42, .1, .825), 10, c="#ff8ad0", mat="cristal", aux=.2), cilindro(.03, .13, (.55, .05, .825), 10, c="#ffd24a", mat="cristal", aux=.2)], (x, D - .55, 0)) for x in (-1.3, 1.0)]; s.fixo(junta([cilindro(.45, 2.2, (W - .7, -.3, 0), 20, c="#4ae0c0", mat="cristal", aux=.3), cilindro(.52, .2, (W - .7, -.3, 0), 20, c="#5a6068", mat="metal"), cilindro(.52, .2, (W - .7, -.3, 2.2), 20, c="#5a6068", mat="metal"), *[esfera(.05, (W - .7 + .2 * math.sin(i * 2), -.3 + .2 * math.cos(i * 2), .5 + i * .22), 1, c="#eafff8", mat="luz", aux=.05) for i in range(7)]])); s.luz((W - .9, -.4, 1.2), "#5affe0", 4.0, .9); [M.cx((.05, 1.3, .05), (-W + .05, 0, z), "#8d9298", "metal", .5) for z in (1.3, 1.7)]; [M.ad(cilindro(.045, .16, (-W + .14, y, z + .02), 10, c=c, mat="cristal", aux=.15)) for z in (1.3, 1.7) for y, c in ((-.45, "#ff8ad0"), (-.15, "#4ad8ff"), (.15, "#ffd24a"), (.45, "#8aff9a"))]; M.cx((.24, 1.3, .03), (-W + .14, 0, 1.31), "#d8dce2"); M.cx((.24, 1.3, .03), (-W + .14, 0, 1.71), "#d8dce2")
        s.fixo(junta(L)); s.fixo(M.malha()); return s
    def estacao(s, comp=30, larg=7):
        """Corredor de nave ou estação espacial, com janelas para o espaço."""
        s.mat_chao = "metal"; L = [plano((comp, larg), c="#7a808a", mat="azulejo", aux=.9), caixa((comp, larg, .2), (0, 0, 4.1), c="#5a606a", mat="metal", aux=.6)]
        for k in (1, -1):
            L.append(caixa((comp, .3, 1.0), (0, k * larg / 2, .5), c="#c8ccd4", mat="liso")); L.append(caixa((comp, .3, 1.0), (0, k * larg / 2, 3.5), c="#c8ccd4", mat="liso"))
            for x in np.arange(-comp / 2, comp / 2 + .1, 3.0): L += [caixa((.5, .5, 4.0), (x, k * (larg / 2 - .17), 2.0), .08, c="#9aa0aa", mat="liso"), caixa((.08, .05, 2.6), (x, k * (larg / 2 - .44), 2.0), c="#4ad8ff", mat="luz", aux=.25)]
            L.append(caixa((comp, .06, .06), (0, k * (larg / 2 - .18), 1.06), c="#ff9a3a", mat="luz", aux=.2))
        L += [caixa((1.6, .5, .05), (x, 0, 3.97), c="#f4f8ff", mat="luz", aux=.3) for x in np.arange(-comp / 2 + 1.5, comp / 2, 3)]; s.fixo(junta(L)); return s
# ---- peças soltas
def arvore_malha(i, g, alt): return NA.arvore(i, g, alt)
def pinheiro(g, neve=False): return NA.pinheiro(g, g.uniform(5, 10), neve)
def tufo(g, c): n = 5; a = g.uniform(0, 6.3, n); V, F = [], []; [(V.extend([(math.cos(x) * .05 - math.sin(x) * .012, math.sin(x) * .05 + math.cos(x) * .012, 0), (math.cos(x) * .05 + math.sin(x) * .012, math.sin(x) * .05 - math.cos(x) * .012, 0), (math.cos(x) * g.uniform(.08, .18), math.sin(x) * g.uniform(.08, .18), g.uniform(.12, .30))]), F.append((3 * i, 3 * i + 1, 3 * i + 2))) for i, x in enumerate(a)]; m = Malha(V, F, c=np.array(cor(c)) * g.uniform(.8, 1.2), mat="liso"); m.n[:] = (0, 0, 1); return m
def cacto(g): h = g.uniform(1.6, 3.4); k = dict(c="#4a8a4a", mat="liso"); return junta([tubo([(0, 0, 0), (0, 0, h * .9), (0, 0, h)], [.2, .2, .06], 10, **k), tubo([(0, 0, h * .4), (.5, 0, h * .45), (.55, 0, h * .8)], [.12, .13, .05], 8, **k), tubo([(0, 0, h * .55), (-.45, 0, h * .6), (-.5, 0, h * .85)], [.11, .12, .05], 8, **k)])
def cristais(g, c): n = int(g.integers(3, 7)); return junta([cilindro(r, h, seg=6, r2=r * .9, c=c, mat="cristal", aux=.35).move((0, 0, -.1), R) if 0 else junta([cilindro(r, h * .75, seg=6, c=c, mat="cristal", aux=.35), cilindro(r, h * .25, (0, 0, h * .75), 6, r2=.01, c=c, mat="cristal", aux=.5)]).move((g.uniform(-.4, .4), g.uniform(-.4, .4), -.15), R) for r, h, R in [(g.uniform(.08, .24), g.uniform(.6, 2.6), rx(g.uniform(-.5, .5)) @ ry(g.uniform(-.5, .5))) for _ in range(n)]])
def cogumelo(g, i): h = g.uniform(1.5, 6); r = h * g.uniform(.28, .42); c = ["#e85aa8", "#8a5aff", "#ff9a4a", "#4ad0ff"][i % 4]; return junta([tubo([(0, 0, 0), (.1, 0, h * .5), (0, 0, h)], [h * .07, h * .05, h * .06], 10, c="#e8dff0", mat="liso"), esfera((r, r, r * .55), (0, 0, h), 3, c=c, mat="liso")] + [esfera(r * .09, (math.cos(a) * r * .62, math.sin(a) * r * .62, h + r * .42), 1, c="#ffffff", mat="luz", aux=.12) for a in np.arange(0, 6.2, .9)])
def arco_pedra(g, c): R = g.uniform(3, 7); return junta([pedra(R * .55, k, c=c).move((math.cos(a) * R, 0, math.sin(a) * R)) for k, a in enumerate(np.linspace(0, PI, 11))])
def borda_cratera(g, c): R = g.uniform(1.5, 5); n = 22; return loft([(math.cos(a) * R, math.sin(a) * R, 0) for a in np.linspace(0, 2 * PI, n)], [(R * .28, R * .12)] * n, 8, c=c, mat="areia", fecha=False)
def anel_chao(r, e, c): n = 48; a = np.linspace(0, 2 * PI, n); V = np.r_[np.c_[np.cos(a) * r, np.sin(a) * r, np.full(n, .012)], np.c_[np.cos(a) * (r + e), np.sin(a) * (r + e), np.full(n, .012)]]; i = np.arange(n - 1); return Malha(V, np.r_[np.c_[i, i + n, i + n + 1], np.c_[i, i + n + 1, i + 1]], c=c, mat="luz", aux=.18)
def anel_parede(r, e, h, c): n = 40; a = np.linspace(0, 2 * PI, n); q = [(r, 0), (r + e, 0), (r + e, h), (r, h)]; V = np.concatenate([np.c_[np.cos(a) * x, np.sin(a) * x, np.full(n, z)] for x, z in q]); i = np.arange(n - 1); F = np.concatenate([np.r_[np.c_[i + b, i + b + 1, i + t + 1], np.c_[i + b, i + t + 1, i + t]] for b, t in ((3 * n, 0), (2 * n, 3 * n))]); return Malha(V, F, c=c, mat="rocha", duro=True)
def mesa(l=1.3, f=.65, h=.74, c="#8a5c3a"): return [caixa((l, f, .05), (0, 0, h), .01, c=c, mat="madeira"), *[caixa((.06, .06, h), (x * (l / 2 - .06), y * (f / 2 - .06), h / 2), c="#5a3a24", mat="madeira") for x in (-1, 1) for y in (-1, 1)]]
def cadeira(c="#c8503c"): return [caixa((.44, .44, .06), (0, 0, .46), .02, c=c), caixa((.44, .05, .48), (0, -.2, .74), .02, c=c), *[cilindro(.018, .45, (x * .18, y * .18, 0), 6, c="#33363c", mat="metal") for x in (-1, 1) for y in (-1, 1)]]
def sofa(c): return [caixa((2.0, .9, .42), (0, 0, .24), .09, c=c, mat="tecido"), caixa((2.0, .26, .55), (0, -.36, .66), .09, c=c, mat="tecido"), *[caixa((.22, .85, .6), (x * .98, 0, .32), .08, c=c, mat="tecido") for x in (-1, 1)]]
def estante(c="#7a5236"): return [caixa((1.1, .32, 1.9), (0, 0, .95), .01, c=c, mat="madeira"), *[caixa((.09, .22, .26 + .03 * (i % 3)), (-.45 + (i % 8) * .125, .08, .36 + (i // 8) * .46), c=["#c8503c", "#3f6ab0", "#d9a24a", "#4a8a5a", "#8a5a9a"][i * 7 % 5]) for i in range(24)]]
def monitor(): return [caixa((.58, .04, .34), (0, 0, .28), .01, c="#1d2026"), caixa((.53, .01, .29), (0, -.024, .28), c="#5ac8ff", mat="luz", aux=.06), caixa((.2, .14, .02), (0, 0, .01), c="#1d2026"), caixa((.04, .03, .12), (0, .01, .07), c="#1d2026")]
def vaso(): return [cilindro(.2, .36, r2=.26, c="#b0603c", mat="terra"), esfera((.36, .36, .46), (0, 0, .85), 2, c="#3f8a45", mat="folha"), cilindro(.03, .4, (0, 0, .34), 6, c="#5a4028", mat="madeira")]
def banco(): return junta([caixa((1.8, .42, .06), (0, 0, .45), .02, c="#8a5c3a", mat="madeira"), caixa((1.8, .06, .4), (0, .2, .75), .02, c="#8a5c3a", mat="madeira"), *[caixa((.08, .4, .45), (x, 0, .22), c="#33363c", mat="metal", aux=.6) for x in (-.7, .7)]])
