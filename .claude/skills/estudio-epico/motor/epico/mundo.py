"""Lugares e climas. Tudo que é c.rua(), c.planeta(), c.dimensao()... Medidas em metros, centro da ação em (0, 0)."""
from .base import *
from .malha import *
from . import predio as PR
CLIMAS = dict(
    dia=dict(sol=(.62, -.24, .75), zenite="#2f6fd8", horizonte="#bfe2f7", nuvens=.45, cumulos=.8, raios=.35),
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
    dentro=dict(sol=(.55, .6, .5), sol_cor="#fff0d8", sol_forca=1.5, zenite="#4f8ae0", horizonte="#cfe6f7", nuvens=.4, cumulos=.6, amb="#d8d4e4", amb_b="#b8a890", amb_forca=.95, nevoa_dens=0.0),
    dentro_noite=dict(sol=(.5, .6, .6), sol_cor="#8aa4e8", sol_forca=.45, zenite="#0a1230", horizonte="#22305e", estrelas=1.0, noite=1.0, amb="#7a78b0", amb_b="#6a5868", amb_forca=.6, nevoa_dens=0.0, brilho=.5))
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
    def rua(s, larg=8.0, calcada=3.2, comp=160, faixa=True, c="#50535c"):
        """Rua reta ao longo de X. Calçadas em y = ±(larg/2 .. larg/2+calcada)."""
        s.mat_chao = "asfalto"; s.fixo(plano((comp, larg), c=c, mat="asfalto", g=-1)); W = larg / 2 + calcada
        for k in (1, -1): s.fixo(junta([plano((comp, calcada), (0, k * (larg / 2 + calcada / 2), .12), c="#a8a6a2", mat="calcada"), caixa((comp, .22, .16), (0, k * (larg / 2 + .05), .06), c="#8f8d88", mat="concreto"), plano((comp, 90), (0, k * (W + 45), .0), c="#8a8a86", mat="concreto")]))
        if faixa: s.fixo(junta([plano((2.2, .16), (x, 0, .012), c="#e8c84a", mat="liso") for x in np.arange(-comp / 2, comp / 2, 5)] + [plano((.5, larg * .86), (14 + i * .95, 0, .012), c="#e6e4de", mat="liso") for i in range(6)]))
        return s
    def cidade(s, larg=8.0, calcada=3.2, vazio=(-16, 16), lados=(1, -1), sem=None, longe=True, estilos=None):
        """Rua com prédios de fundo dos dois lados. vazio = trecho de X sem prédio (onde você põe os que quebram com c.predio)."""
        s.rua(larg, calcada); g = rng("cid", sem or s.sem); W = larg / 2 + calcada; es = estilos or ["tijolo", "reboco", "reboco", "concreto", "vidro"]; cs = dict(tijolo=["#a5543c", "#8a4634", "#b8705a"], reboco=["#d9b36a", "#c8d0c0", "#d88f78", "#8fb0b8", "#e6d8b8", "#b89ac0"], concreto=["#a9a8a4", "#8f9296"], vidro=["#5a6c80", "#6a7c88"])
        for k in (1, -1):
            x = -78.0
            while x < 78:
                w = float(g.uniform(9, 15)); 
                if not (k in lados and x + w > vazio[0] and x < vazio[1]): e = es[int(g.integers(len(es)))]; d = float(g.uniform(9, 13)); na = int(g.integers(3, 8) if k > 0 else g.integers(2, 5)); s.bloco((x + w / 2, k * (W + d / 2 + .2)), w + .3, d, na * 3.0); s.fixo(fundo_predio((x + w / 2, k * (W + d / 2 + .2), 0), w - .6, d, na, e, cs[e][int(g.integers(len(cs[e])))], int(g.integers(1e6))))
                x += w
        if longe:
            for i in range(34): a = i / 34 * 2 * PI + g.uniform(-.06, .06); r = g.uniform(95, 160); e = ["concreto", "vidro"][i % 2]; s.fixo(fundo_predio((math.sin(a) * r, math.cos(a) * r, 0), g.uniform(12, 20), g.uniform(12, 20), int(g.integers(7, 20)), e, cs[e][i % 2], i, 3.6))
        for i, x in enumerate(np.arange(-62, 63, 15.5)): 
            if not vazio[0] - 2 < x < vazio[1] + 2: k = 1 if i % 2 else -1; PR.poste(s.fis, (x, k * (larg / 2 + .5), .12), 0 if k < 0 else 180, acesa=s.clima.get("noite", 0) > .5)
        return s
    def campo(s, arvores=26, c="#6fae4a", flores=True, morros=True):
        s.natureza = True
        (s.relevo("grama", c, 26, 7.0) if morros else s.piso("grama", c)); s.espalha(arvores, lambda i, g: arvore_malha(i, g, g.uniform(4, 7)), 17, 70)
        if flores: s.espalha(160, lambda i, g: junta([cilindro(.008, .22, seg=5, c="#3f8a3a", mat="liso"), esfera(.045, (0, 0, .24), 1, c=["#ffd23a", "#ff7a9a", "#ffffff", "#b87aff"][i % 4], mat="liso")]), 3, 22)
        s.espalha(260, lambda i, g: tufo(g, "#5c9a3e"), 2.5, 26); return s
    def parque(s): s.campo(20, "#74b24e", morros=True); s.fixo(junta([plano((70, 2.6), (0, 0, .015), c="#d4c4a0", mat="terra")])); [s.fixo(banco().move((x, 2.2, 0))) for x in (-7, 5)]; return s
    def floresta(s, n=70, c="#4f7f3c"): s.natureza = True; s.relevo("grama", c, 9, 6.0); s.espalha(n, lambda i, g: arvore_malha(i, g, g.uniform(6, 11)), 7, 60); s.espalha(200, lambda i, g: tufo(g, "#3f7a34"), 1.8, 18); s.espalha(26, lambda i, g: pedra(g.uniform(.4, 1.4), i, c="#7a7c74"), 5, 30); return s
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
    def sala(s, tipo="quarto", larg=5.2, fundo=4.6, alt=2.8, cor_=None, aberta="-y"):
        """Cômodo por dentro: quarto, sala, cozinha, aula, laboratorio. A parede 'aberta' não existe (é onde a câmera fica)."""
        p = cor_ or dict(quarto="#c8d4e6", sala="#e6d8c0", cozinha="#dfe8dc", aula="#e4e0cc", laboratorio="#d4dce2")[tipo]; W, D = larg / 2, fundo / 2; md = tipo in ("quarto", "sala"); s.mat_chao = "madeira"; s.fixo(plano((larg, fundo), c="#a06c42" if md else "#dcd8cc", mat="madeira" if md else "azulejo", aux=.5)); pr = dict(c=p, mat="liso"); L = []
        if aberta != "teto": s.fixo(caixa((larg, fundo, .1), (0, 0, alt + .05), c="#f0ece2", mat="liso"))
        J = voronoi2((0, 0, larg, alt), [(larg / 2, alt / 2)], [(larg * .32, .95, larg * .72, 2.15)])
        if aberta != "+y": L += [prisma(c if area2(c) > 0 else c[::-1], .14, pr, pr, pr, (W, D, 0), np.stack([(-1, 0, 0), (0, 0, 1), (0, 1, 0)], 1).astype(float)) for c in J] + [caixa((larg * .4 + .1, .08, .07), (W - larg * .52, D, .95), c="#f4f0e6"), caixa((larg * .4 + .1, .08, .07), (W - larg * .52, D, 2.15), c="#f4f0e6"), caixa((.06, .06, 1.2), (W - larg * .52, D, 1.55), c="#f4f0e6")]
        if aberta != "-y": L.append(caixa((larg, .14, alt), (0, -D - .07, alt / 2), **pr))
        for k, n in ((-1, "-x"), (1, "+x")):
            if aberta != n: L.append(caixa((.14, fundo, alt), (k * (W + .07), 0, alt / 2), **pr)); L.append(caixa((.03, fundo, .12), (k * (W - .015), 0, .06), c="#f4f0e6"))
        s.fixo(junta(L)); F = s.fis
        if tipo == "quarto": PR.objeto(F, [caixa((1.3, 2.0, .34), (0, 0, .2), .04, c="#7a5236", mat="madeira"), caixa((1.26, 1.95, .24), (0, 0, .47), .09, c="#f0eef4", mat="tecido"), caixa((1.3, 1.25, .12), (0, -.35, .58), .05, c="#3f6ab0", mat="tecido"), caixa((.8, .4, .16), (0, .72, .64), .07, c="#ffffff", mat="tecido"), caixa((1.34, .07, .9), (0, 1.02, .45), .02, c="#6a4630", mat="madeira")], (-W + .8, D - 1.15, 0)); PR.objeto(F, mesa(1.2, .55), (W - .8, D - .45, 0)); PR.objeto(F, monitor(), (W - .8, D - .35, .76)); PR.objeto(F, cadeira("#c8503c"), (W - .8, D - 1.1, 0), 0); PR.objeto(F, estante(), (W - .25, -.4, 0), 90)
        elif tipo == "sala": PR.objeto(F, sofa("#5a7a9a"), (0, D - .6, 0), 180); PR.objeto(F, mesa(1.1, .6, .42), (0, .35, 0)); PR.objeto(F, estante(), (W - .25, 0, 0), 90); PR.objeto(F, vaso(), (-W + .4, D - .4, 0))
        elif tipo == "cozinha": s.fixo(junta([caixa((larg - .1, .62, .9), (0, D - .32, .45), .01, c="#e8e4da"), caixa((larg - .1, .66, .05), (0, D - .32, .92), c="#4a4e56", mat="rocha"), caixa((1.0, .35, .7), (-W + .6, D - .18, 2.3), c="#e8e4da"), caixa((.75, .7, 1.85), (W - .42, D - .36, .93), .04, c="#dfe3e6", mat="metal", aux=.8)])); PR.objeto(F, mesa(1.3, .8), (0, 0, 0)); [PR.objeto(F, cadeira("#d9a24a"), (x, y, 0), a) for x, y, a in ((-.4, -.75, 180), (.4, .75, 0))]
        elif tipo == "aula": s.fixo(junta([caixa((larg * .7, .05, 1.2), (0, D - .03, 1.55), c="#2f5a48"), caixa((larg * .72, .07, .06), (0, D - .04, .93), c="#8a5c3a", mat="madeira")])); [(PR.objeto(F, mesa(.65, .45), (x, y, 0)), PR.objeto(F, cadeira("#3f6ab0"), (x, y - .5, 0), 180)) for x in (-1.6, 0, 1.6) for y in (-1.2, .3)]
        else: [PR.objeto(F, mesa(1.6, .7), (x, D - .5, 0)) for x in (-1.3, 1.3)]; PR.objeto(F, monitor(), (-1.3, D - .4, .76)); s.fixo(junta([cilindro(.45, 2.2, (W - .7, 0, 0), 20, c="#4ae0c0", mat="cristal", aux=.3), cilindro(.52, .2, (W - .7, 0, 0), 20, c="#5a6068", mat="metal"), cilindro(.52, .2, (W - .7, 0, 2.2), 20, c="#5a6068", mat="metal")]))
        return s
    def estacao(s, comp=30, larg=7):
        """Corredor de nave ou estação espacial, com janelas para o espaço."""
        s.mat_chao = "metal"; L = [plano((comp, larg), c="#7a808a", mat="azulejo", aux=.9), caixa((comp, larg, .2), (0, 0, 4.1), c="#5a606a", mat="metal", aux=.6)]
        for k in (1, -1):
            L.append(caixa((comp, .3, 1.0), (0, k * larg / 2, .5), c="#c8ccd4", mat="liso")); L.append(caixa((comp, .3, 1.0), (0, k * larg / 2, 3.5), c="#c8ccd4", mat="liso"))
            for x in np.arange(-comp / 2, comp / 2 + .1, 3.0): L += [caixa((.5, .5, 4.0), (x, k * (larg / 2 - .17), 2.0), .08, c="#9aa0aa", mat="liso"), caixa((.08, .05, 2.6), (x, k * (larg / 2 - .44), 2.0), c="#4ad8ff", mat="luz", aux=.25)]
            L.append(caixa((comp, .06, .06), (0, k * (larg / 2 - .18), 1.06), c="#ff9a3a", mat="luz", aux=.2))
        L += [caixa((1.6, .5, .05), (x, 0, 3.97), c="#f4f8ff", mat="luz", aux=.3) for x in np.arange(-comp / 2 + 1.5, comp / 2, 3)]; s.fixo(junta(L)); return s
# ---- peças soltas
def arvore_malha(i, g, alt): h = alt * .48; c = np.array(cor(["#3f8a3a", "#5a9a3a", "#2f7a44", "#7aa83a"][i % 4])); L = [loft([(0, 0, 0), (.02, 0, .15), (.05, .02, h * .5), (0, 0, h), (.04, 0, h * 1.5)], [.24, .15, .12, .10, .05], 7, c="#6a4a30", mat="madeira", aux=.9)]; L += [esfera((r, r, r * .82), (math.cos(a) * q, math.sin(a) * q, z), 2, c=c * g.uniform(.85, 1.15), mat="folha", aux=.15) for k in range(5) for a, r, q, z in [(k * 1.26 + g.uniform(-.3, .3), alt * g.uniform(.17, .24), 0 if k == 0 else alt * .18, h * 1.35 + (alt * .22 if k == 0 else g.uniform(-.25, .35)))]]; return junta(L)
def pinheiro(g, neve=False): h = g.uniform(5, 10); return junta([cilindro(.18, h * .3, seg=7, c="#5a4030", mat="madeira")] + [cilindro(h * (.24 - .05 * k), h * .34, (0, 0, h * (.16 + .2 * k)), 10, r2=.03, c="#dfeaf2" if neve and k > 0 else "#2f5f44", mat="folha", aux=.0) for k in range(4)])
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
