"""Banco de sons: efeitos criados na hora (golpes, destruição, poderes, ambientes) + gravações livres (CC0) da pasta sons/."""
import zlib
from scipy import signal as sg
from .base import *
SR = 48000; PASTA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "sons")
T = lambda d: np.arange(int(d * SR)) / SR
def g_(*s): return np.random.default_rng(zlib.crc32(repr(s).encode()))
def branco(d, *s): return g_("b", *s).standard_normal(int(d * SR))
def marrom(d, *s): x = sg.lfilter([1], [1, -.995], branco(d, "m", *s)); return x / (np.abs(x).max() + 1e-9)
def passa(x, lo=None, hi=None, o=2):
    if lo and hi: return sg.sosfilt(sg.butter(o, [lo, min(hi, 23000)], "band", fs=SR, output="sos"), x)
    return sg.sosfilt(sg.butter(o, lo or min(hi, 23000), "high" if lo else "low", fs=SR, output="sos"), x)
def seno(f): return np.sin(2 * PI * np.cumsum(np.broadcast_to(f, np.shape(f))) / SR)
def serra(f, k=1.0):
    p = np.cumsum(f) / SR; return 2 * (p % 1) - 1
def cai(d, q): return np.exp(-T(d) * q)
def ent(x, a=.003, s=.01): n, m = min(len(x), max(1, int(a * SR))), min(len(x), max(1, int(s * SR))); x = x.copy(); x[:n] *= np.linspace(0, 1, n); x[-m:] *= np.linspace(1, 0, m); return x
def soma(*xs):
    """Soma sons de tamanhos diferentes: (som, ganho, atraso)."""
    L = [(x if isinstance(x, tuple) else (x,)) + (1.0, 0.0)[len(x if isinstance(x, tuple) else (x,)) - 1:] for x in xs]; n = max(int(a * SR) + len(x) for x, _, a in L); o = np.zeros(n)
    for x, k, a in L: i = int(a * SR); o[i:i + len(x)] += x * k
    return o
def varre(d, fs, larg=.55, *s, curva=None):
    """Ruído que passeia pelas frequências fs = [(tempo 0-1, Hz), ...]: vento, subida, sopro."""
    x = branco(d, "v", *s); u = np.linspace(0, 1, len(x)); lf = np.interp(u, [a for a, _ in fs], [math.log2(b) for _, b in fs]); o = np.zeros(len(x))
    for c in np.arange(6, 14.2, .7): w = np.exp(-((lf - c) / larg) ** 2); o += passa(x, 2 ** c * .78, 2 ** c * 1.28) * w if w.max() > .01 else 0
    return o * (np.interp(u, *zip(*curva)) if curva else np.sin(PI * u) ** 1.3)
def graos(d, n, lo, hi, q, cai_=6.0, *s, dur=.03):
    """Chuva de estalos (entulho, vidro, cascalho)."""
    r = g_("g", *s); o = np.zeros(int((d + .2) * SR)); base = [passa(branco(dur, "gr", i, *s), lo * 2 ** r.uniform(-.3, .3), min(hi * 2 ** r.uniform(-.5, .3), 20000)) * cai(dur, q * r.uniform(.6, 1.6)) for i in range(10)]
    for t in np.minimum(r.exponential(1 / cai_, n), d * .98): i = int(t * SR); b = base[int(r.integers(10))] * r.uniform(.15, 1) * math.exp(-t * cai_ * .35); o[i:i + len(b)] += b
    return o
def sino(fs, d, q, amps=None): return sum((amps[i] if amps else 1 / (i + 1) ** .6) * np.sin(2 * PI * f * T(d) + i) * np.exp(-T(d) * q * (1 + i * .35)) for i, f in enumerate(fs))
def sala(x, d=1.1, brilho=3500, seco=1.0, molhado=.25, *s):
    """Eco de ambiente."""
    ir = passa(branco(d, "ir", *s), 180, brilho) * cai(d, 6.5 / d); ir /= np.sqrt((ir ** 2).sum()); y = sg.fftconvolve(np.r_[x, np.zeros(len(ir) - 1)], ir)[:len(x) + len(ir) - 1]; y[:len(x)] = y[:len(x)] * molhado + x * seco; y[len(x):] *= molhado; return y
def velocidade(x, k): return np.interp(np.arange(0, len(x) - 1, k), np.arange(len(x)), x)
_cru = {}
def gravado(n):
    if n not in _cru: from .voz import carregar; _cru[n] = carregar(os.path.join(PASTA, n + ".mp3"), SR); _cru[n] = _cru[n] / (np.abs(_cru[n]).max() + 1e-9)
    return _cru[n]
def tem(n): return os.path.exists(os.path.join(PASTA, n + ".mp3"))
# ---- golpes
def soco(f=5, s=0):
    k = lim(f / 6, .3, 1.6); d = .25 + .28 * k; x = soma((seno(42 + 120 * k ** .3 * cai(d, 34)) * cai(d, 13 / k ** .6), 1.0), (np.tanh(4 * passa(branco(.12, s, 1), 130, 1100)) * cai(.12, 42), .8), (passa(branco(.03, s, 2), 1800, 9000) * cai(.03, 130), .55), (seno(310 * 2 ** g_(s).uniform(-.3, .3) + 420 * cai(.07, 70)) * cai(.07, 55), .35))
    if f >= 6.5: x = soma((x, 1), (passa(marrom(1.1, s), None, 150) * cai(1.1, 4.5), 1.6, .01), (graos(.5, 40, 500, 4200, 90, 6, s), .22, .02)); x = sala(x, 1.4, 2600, 1, .28)
    return np.tanh(x * 1.7)
def sopro(f=5, s=0): k = lim(f / 6, .3, 1.6); d = .20 + .09 * k; return varre(d, [(0, 320), (.5, 1500 + 900 * k), (1, 500)], .6, s) + .3 * varre(d, [(0, 2500), (.6, 6500), (1, 3000)], .4, s, 1)
def lamina(s=0): return soma((varre(.24, [(0, 1200), (.5, 5200), (1, 2600)], .5, s), 1.0), (sino([3100, 4700, 6900, 9800], .5, 9), .10, .03))
def metal(f=5, s=0): r = g_("me", s).uniform(.85, 1.2); return soma((sino([v * r for v in (720, 1180, 1930, 2870, 4310, 6100)], .9, 5.5), .5), (passa(branco(.03, s), 2500) * cai(.03, 120), .8), (soco(f * .7, s), .5))
# ---- corpo
def passo(mat="concreto", s=0):
    r = g_("p", s, mat); z = r.uniform(.85, 1.15); b = seno(95 * z + 60 * cai(.09, 60)) * cai(.09, 48)
    if mat in ("grama", "folha", "floresta"): return soma((b, .35), (passa(branco(.13, s), 900, 7000) * np.sin(PI * np.linspace(0, 1, int(.13 * SR))) ** 2, .35))
    if mat in ("areia", "neve", "terra"): return soma((b, .5), (graos(.10, 50, 700 if mat == "terra" else 1500, 6000, 200, 22, s, dur=.012), .6), (passa(branco(.12, s), 300, 2500) * cai(.12, 30), .25))
    if mat in ("metal",): return soma((b, .5), (sino([410 * z, 930 * z, 1710 * z], .22, 26), .35), (passa(branco(.015, s), 2000) * cai(.015, 200), .4))
    if mat in ("madeira",): return soma((seno(150 * z + 80 * cai(.1, 50)) * cai(.1, 40), .8), (passa(branco(.03, s), 400, 2500) * cai(.03, 110), .4))
    return soma((b, .6), (passa(branco(.05, s), 500, 3800) * cai(.05, 90), .5), (passa(branco(.06, s, 1), 2500, 8000) * cai(.06, 60), .12, .02))
def pouso(f=1, s=0): return soma((seno(48 + 90 * cai(.35, 30)) * cai(.35, 11), 1.0), (passa(branco(.16, s), 120, 1500) * cai(.16, 26), .6), (graos(.3, 24, 600, 4000, 110, 9, s), .25, .03))
def tombo(f=1, s=0): return soma((pouso(f, s), 1.0), (passa(marrom(.6, s), None, 260) * cai(.6, 8), 1.1), (pouso(f, s + 1), .35, .16), (graos(.5, 50, 500, 5000, 110, 7, s + 2), .3, .05))
# ---- destruição
def quebra(mat="tijolo", f=1.0, s=0):
    f = lim(f, .2, 3)
    if mat == "vidro": r = g_("vi", s); return soma((passa(branco(.05, s), 3000, 14000) * cai(.05, 70), .8), *[(sino([r.uniform(2600, 7600), r.uniform(4000, 11000)], .28, 22), .10, float(r.exponential(.12))) for _ in range(int(8 + 8 * f))], (graos(.7, int(60 * f) + 20, 3500, 13000, 170, 5, s, dur=.02), .55, .01))
    if mat in ("madeira", "movel", "planta"): r = g_("ma", s); return soma(*[(np.tanh(3 * passa(branco(.06, s, i), 260 * r.uniform(.8, 1.6), 2400)) * cai(.06, 75), r.uniform(.4, 1), float(r.exponential(.07))) for i in range(5)], (seno(120 + 120 * cai(.16, 40)) * cai(.16, 24), .7), (graos(.4, 30, 500, 4500, 130, 8, s), .35))
    if mat in ("metal", "ferro"): return soma((metal(5, s), 1), (graos(.4, 14, 1200, 6000, 60, 7, s), .3))
    d = .5 + .3 * f; return np.tanh(1.5 * soma((seno(50 + 70 * cai(d, 22)) * cai(d, 9), .8), (np.tanh(3 * passa(branco(.14, s), 220, 1600)) * cai(.14, 30), .7), (graos(d + .4, int(70 * f) + 30, 320, 3200, 75, 4.5, s, dur=.045), .55), (passa(branco(.05, s, 3), 2500, 9000) * cai(.05, 90), .3)))
def explosao(f=2.5, s=0):
    k = lim(f / 2.5, .5, 2.2); d = 2.2 + .9 * k; x = soma((seno(27 + 75 * cai(d, 9)) * cai(d, 2.6 / k ** .4), 1.3), (np.tanh(5 * passa(marrom(d, s), 25, 420)) * cai(d, 2.7), 1.0), (np.tanh(3 * passa(branco(.5, s), 300, 5000)) * cai(.5, 11), .7), (graos(d, 170, 300, 3800, 70, 2.0, s, dur=.05), .3, .12))
    if tem("trovao"): v = velocidade(gravado("trovao"), .62); x = soma((x, 1), (v[:int(d * SR)], .8, .02))
    return np.tanh(1.5 * sala(x, 2.4, 1800, 1, .35))
def tremor(d=2.0, s=0): x = passa(marrom(d, s), 22, 120) * (1 + .4 * seno(np.full(int(d * SR), 7.0))); return ent(x, .15, d * .4)
# ---- poderes
def carga(d=1.5, s=0): u = np.linspace(0, 1, int(d * SR)); f = 70 * 2 ** (u * 2.6); return ent(soma((varre(d, [(0, 200), (1, 5200)], .7, s, curva=[(0, .05), (.9, 1), (1, .9)]), .9), (np.tanh(2 * serra(f) * u ** 1.3) * (.6 + .4 * seno(8 + 22 * u)), .28), (seno(f * 4) * u ** 2, .14)), .05, .03)
def aura(d=3.0, s=0):
    u = T(d); am = .62 + .38 * np.sin(2 * PI * 11 * u + 2 * np.sin(2 * PI * 1.7 * u)); x = soma((varre(.55, [(0, 160), (.3, 2400), (1, 600)], .9, s), 1.5), (seno(46 + 110 * cai(.6, 12)) * cai(.6, 7), 1.0), (passa(branco(d, s), 260, 1500) * am, .32), (passa(branco(d, s, 1), 3000, 9000) * am ** 2, .09), (np.tanh(2 * (serra(np.full(len(u), 55.0)) + serra(np.full(len(u), 55.7)))) * .5 * am, .13)); return ent(x[:len(u)], .004, min(.35, d * .3))
def feixe(d=1.5, s=0): u = T(d); v = 1 + .03 * np.sin(2 * PI * 9 * u); x = soma((explosao(1.4, s)[:int(1.2 * SR)], .65), (np.tanh(3 * (serra(62 * v) + serra(93.4 * v) + .7 * serra(124.9 * v))) * (.8 + .2 * np.sin(2 * PI * 31 * u)), .22), (np.tanh(2 * passa(branco(d, s), 350, 2600)), .38), (passa(branco(d, s, 1), 5000, 13000), .10), (seno(1250 * v + 300 * np.sin(2 * PI * 13 * u)), .035)); return ent(x[:max(len(u), 1)], .002, min(.25, d * .3))
def choque(d=.4, s=0): x = passa(branco(d, s), 1800, 11000); r = g_("zap", s); a = np.repeat(r.random(int(d * 90) + 2) ** 2.2, SR // 90)[:len(x)]; return ent(soma((x * np.r_[a, np.zeros(len(x) - len(a))], 1), (serra(np.full(len(x), 110.0)) * np.r_[a, np.zeros(len(x) - len(a))], .35)) * cai(d, 3 / d), .001, .05)
def trovao(s=0): return soma((velocidade(gravado("trovao"), .9), 1.0), (choque(.3, s), .5), (seno(30 + 60 * cai(1.4, 6)) * cai(1.4, 3.5), .9)) if tem("trovao") else explosao(2, s)
def portal(d=2.5, s=0): u = T(d); return ent(soma((varre(.9, [(0, 150), (.8, 2600), (1, 900)], .8, s, curva=[(0, 0), (.8, 1), (1, 0)]), 1.1), (seno(40 + 50 * cai(.9, 5)) * cai(.9, 4), 1.0, .5), (sum(np.sin(2 * PI * f * u * (1 + .004 * np.sin(2 * PI * .7 * u + i))) for i, f in enumerate((110, 164.8, 220.7, 331, 441.5))) * (.6 + .4 * np.sin(2 * PI * 3.1 * u)), .09), (passa(branco(d, s), 900, 4200) * (.5 + .5 * np.sin(2 * PI * 5.5 * u)) ** 2, .2)), .02, d * .3)
def teleporte(s=0): return soma((varre(.22, [(0, 400), (1, 9000)], .5, s, curva=[(0, 0), (.85, 1), (1, 0)]), 1.0), (seno(300 + 2200 * np.linspace(0, 1, int(.14 * SR)) ** 2) * np.linspace(0, 1, int(.14 * SR)), .3), (soco(3, s), .5, .14))
# ---- cinema
def subida(d=2.0, s=0): u = np.linspace(0, 1, int(d * SR)); return ent(soma((varre(d, [(0, 300), (1, 9000)], .8, s, curva=[(0, 0), (.6, .3), (1, 1)]), 1), (np.tanh(1.5 * (serra(110 * 2 ** (u * 2)) + serra(110.8 * 2 ** (u * 2)))) * u ** 2, .16)), .02, .008)
def suga(d=.7, s=0): return ent(varre(d, [(0, 500), (1, 6000)], .9, s, curva=[(0, 0), (.5, .15), (1, 1)]) + .5 * (marrom(d, s) * np.linspace(0, 1, int(d * SR)) ** 3), .01, .004)
def grave(d=1.6, s=0): return np.tanh(1.6 * seno(30 + 70 * cai(d, 4)) * cai(d, 2.4))
def lento(d=.8, s=0): u = np.linspace(0, 1, int(d * SR)); return ent(soma((seno(210 * 2 ** (-2.2 * u)) * (1 - u), .6), (varre(d, [(0, 3000), (1, 160)], .7, s, curva=[(0, 1), (1, 0)]), .8)), .01, .1)
def coracao(s=0): b = lambda f: seno(44 + 40 * cai(.18, 40)) * cai(.18, 20); return soma((b(1), 1), (b(1), .7, .24))
def batida(s=0): return soma((explosao(1.6, s)[:int(2.2 * SR)], .8), (sino([55, 110.4, 165, 221], 2.2, 1.6), .35), (sopro(7, s), .2))
def pop(s=0): return seno(420 + 620 * np.linspace(0, 1, int(.07 * SR))) * cai(.07, 45)
def clique(s=0): return passa(branco(.02, s), 1500, 9000) * cai(.02, 260)
def porta(s=0): u = T(.42); return soma((clique(s), .7), (passa(np.sin(2 * PI * np.cumsum(170 + 60 * np.sin(2 * PI * 2.1 * u) + 25 * np.sin(2 * PI * 31 * u)) / SR) ** 7, 300, 3200) * np.sin(PI * u / .42) ** 2, .28, .05), (soco(1, s), .25, .01))
def bate_porta(s=0): return soma((passa(soco(3, s), 50, 1400), 1.0), (clique(s + 1), .5, .03))
def brilho(s=0): return sum((sino([f, f * 2.01], 1.1, 5) for f in (1568, 2093, 2637)), 0) * .3 + .0
def moeda(s=0): return soma((sino([1976, 3952], .12, 14), .6), (sino([2637, 5274], .7, 6), .7, .07))
def sirene(d=4.0, s=0): u = T(d); return ent(np.tanh(1.4 * seno(620 + 320 * np.sin(2 * PI * .45 * u))) * .6, .3, .5)
# ---- ambientes (contínuos)
def amb_vento(d, s=0): u = T(d); return varre(d, [(k / 8, 260 + 320 * (.5 + .5 * math.sin(k * 2.4))) for k in range(9)], .8, s, curva=[(k / 8, .5 + .5 * abs(math.sin(k * 1.7))) for k in range(9)])
def amb_cidade(d, s=0): u = T(d); r = g_("ci", s); x = passa(marrom(d, s), 40, 420) * .8; return soma((x, 1), *[(varre(3.2, [(0, 260), (.5, 620), (1, 230)], .5, s, i), float(r.uniform(.05, .16)), float(r.uniform(0, max(.1, d - 3.3)))) for i in range(int(d / 4))])[:len(u)]
def amb_passaros(d, s=0):
    r = g_("pa", s); o = passa(branco(d, s), 600, 2400) * .035
    for _ in range(int(d * 1.1)):
        t = r.uniform(0, max(.1, d - .8)); b = r.uniform(2400, 5200)
        for j in range(int(r.integers(2, 6))): L = r.uniform(.05, .12); u = np.linspace(0, 1, int(L * SR)); c = seno(b * (1 + .22 * np.sin(u * PI * r.uniform(.8, 2.4)))) * np.sin(PI * u) * r.uniform(.05, .2); i = int((t + j * .13) * SR); c = c[:max(0, len(o) - i)]; o[i:i + len(c)] += c
    return o
def amb_noite(d, s=0): u = T(d); return .16 * seno(np.full(len(u), 4300.0)) * np.clip(np.sin(2 * PI * 17 * u), 0, 1) * (np.sin(2 * PI * .9 * u) > -.2) * .5 + passa(marrom(d, s), 60, 500) * .4
def amb_mar(d, s=0): u = T(d); return passa(branco(d, s), 200, 3200) * (.25 + .75 * (.5 + .5 * np.sin(2 * PI * .13 * u + 1)) ** 2) * .5
def amb_espaco(d, s=0): u = T(d); return sum(np.sin(2 * PI * f * u + 2 * np.sin(2 * PI * .05 * (i + 1) * u)) for i, f in enumerate((41.2, 61.9, 82.9, 123.4))) * .18 + passa(marrom(d, s), 30, 160) * .5
def amb_dimensao(d, s=0): u = T(d); return amb_espaco(d, s) * .8 + sum(np.sin(2 * PI * f * u) * (.5 + .5 * np.sin(2 * PI * (.11 + .07 * i) * u + i)) for i, f in enumerate((233, 311, 466, 622))) * .035 + amb_vento(d, s) * .15
def amb_lava(d, s=0): r = g_("la", s); return soma((passa(marrom(d, s), 25, 260), 1.0), *[(seno(70 + 110 * np.linspace(0, 1, int(.16 * SR))) * np.sin(PI * np.linspace(0, 1, int(.16 * SR))), float(r.uniform(.1, .35)), float(r.uniform(0, max(.1, d - .3)))) for _ in range(int(d * 3))])[:len(T(d))]
def _volta(n): return lambda d, s=0: np.resize(np.roll(gravado(n), -g_("vo", s).integers(SR)), int(d * SR)) if tem(n) else passa(branco(d, s), 500, 6000) * .4
SONS = dict(soco=soco, porta=porta, bate_porta=bate_porta, sopro=sopro, lamina=lamina, metal=metal, passo=passo, pouso=pouso, tombo=tombo, quebra=quebra, explosao=explosao, tremor=tremor, carga=carga, aura=aura, feixe=feixe, choque=choque, trovao=trovao, portal=portal, teleporte=teleporte, subida=subida, suga=suga, grave=grave, lento=lento, coracao=coracao, batida=batida, pop=pop, clique=clique, brilho=brilho, moeda=moeda, sirene=sirene)
AMB = dict(vento=amb_vento, cidade=amb_cidade, passaros=amb_passaros, noite=amb_noite, mar=amb_mar, espaco=amb_espaco, dimensao=amb_dimensao, lava=amb_lava, chuva=_volta("chuva"), chuva_forte=_volta("chuva_forte"), fogo=_volta("fogo"), panico=_volta("panico"), torcida=_volta("torcida"))
_g = {}
def som(nome, *a, **k):
    """Som pronto, com pico em 1."""
    q = (nome, a, tuple(sorted(k.items())))
    if q not in _g:
        x = SONS[nome](*a, **k) if nome in SONS else AMB[nome](*a, **k) if nome in AMB and a else gravado(nome) if tem(nome) else None
        if x is None: existe(nome)
        _g[q] = (x / (np.abs(x).max() + 1e-9)).astype(np.float32)
    return _g[q]
def existe(nome):
    """Para com uma mensagem clara quando o nome do som não existe (o filme chama ao ler o roteiro, não só no fim do render)."""
    T = {*SONS, *(f[:-4] for f in os.listdir(PASTA) if f.endswith(".mp3"))}
    if nome not in T: raise SystemExit(f'Não conheço o som "{nome}". Existem: {", ".join(sorted(T))}')
    return nome
