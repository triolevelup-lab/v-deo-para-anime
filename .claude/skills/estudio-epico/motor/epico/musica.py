"""Trilha composta na hora, com começo, subida e explosão (drop) caindo no instante certo do filme. Também encaixa uma música que a pessoa mandou."""
from .timbre import *
from .timbre import g_
NOTA = lambda m: 440 * 2 ** ((m - 69) / 12)
def _adsr(d, a, s, r): t = T(d); return np.minimum(1, t / a) * np.minimum(1, np.maximum(0, (d - t) / r)) * (s + (1 - s) * np.exp(-t * 6))
# ---- instrumentos (nota midi, duração) -> som
def cordas(m, d): f = NOTA(m); t = T(d); v = 1 + .004 * np.sin(2 * PI * 5.3 * t + m) * np.minimum(1, t / .4); x = sum(serra(f * k * v) for k in (.9965, .9989, 1.0011, 1.0037)) / 4; return passa(x, 90, min(5200, f * 7)) * _adsr(d, min(.13, d * .3), .85, min(.3, d * .3)) * .62
def cordas_curtas(m, d): f = NOTA(m); d = min(d, .22); x = sum(serra(np.full(int(d * SR), f * k)) for k in (.997, 1.0, 1.0035)) / 3; return passa(x, 110, min(6500, f * 9)) * cai(d, 15) * np.minimum(1, T(d) / .006)
def metais(m, d): f = NOTA(m); t = T(d); x = sum(serra(np.full(len(t), f * k)) for k in (.9975, 1, 1.0025)) / 3; lo, hi = passa(x, None, f * 3.0), passa(x, None, min(f * 9, 9000)); w = np.minimum(1, t / .07) * np.exp(-t * 1.2); return np.tanh(1.7 * (lo * (1 - w) + hi * w)) * _adsr(d, .025, .8, min(.18, d * .3)) * .7
def coro(m, d): f = NOTA(m); t = T(d); v = 1 + .006 * np.sin(2 * PI * 4.7 * t + m * 2); x = sum(serra(f * k * v) for k in (.996, 1.0, 1.0045)) / 3; return (passa(x, 480, 900) + .7 * passa(x, 980, 1500) + .25 * passa(x, 2400, 3200) + .3 * passa(x, 80, 300)) * _adsr(d, min(.25, d * .35), .9, min(.4, d * .35)) * 1.1
def piano(m, d): f = NOTA(m); d = max(d, 1.1); t = T(d); return ent(sum(np.sin(2 * PI * f * k * (1 + .0003 * k * k) * t) * np.exp(-t * (1.5 + .85 * k + f / 900)) / k ** 1.15 for k in range(1, 9)) * np.minimum(1, t / .003) * .55 + passa(branco(d, m), 800, 3000) * np.exp(-t * 180) * .05, .001, .08)
def dedilhado(m, d): f = NOTA(m); d = max(d, .5); t = T(d); return ent(sum(np.sin(2 * PI * f * k * t) * np.exp(-t * (3 + 2.2 * k)) * .55 ** (k - 1) for k in range(1, 7)) * .7, .002, .05)
def marimba(m, d): f = NOTA(m); t = T(.5); return (np.sin(2 * PI * f * t) * np.exp(-t * 8) + .35 * np.sin(2 * PI * f * 3.93 * t) * np.exp(-t * 24)) * np.minimum(1, t / .002)
def sininho(m, d): f = NOTA(m); return sino([f, f * 2.76, f * 5.4], 1.4, 3.6, [1, .35, .12]) * .6
def sinte(m, d): f = NOTA(m); t = T(d); x = sum(np.sign(np.sin(2 * PI * f * k * t)) * .5 + serra(np.full(len(t), f * k)) * .5 for k in (.995, 1.006)) / 2; return passa(x, 120, 4800) * _adsr(d, .006, .65, min(.06, d * .3)) * .5
def sino_phonk(m, d): f = NOTA(m); d = min(max(d, .22), .42); t = T(d); x = np.sign(np.sin(2 * PI * f * t)) + .8 * np.sign(np.sin(2 * PI * f * 1.483 * t)); return np.tanh(1.3 * passa(x, max(300, f * .9), 7500)) * np.exp(-t * 9) * np.minimum(1, t / .001) * .62
def grave808(m, d, para=None): f = NOTA(m); t = T(d); q = f * (1 + 1.6 * np.exp(-t * 42)); q = q * 2 ** ((para - m) / 12 * np.clip((t / d - .45) / .35, 0, 1) ** 2) if para is not None else q; return np.tanh(2.8 * seno(q) * np.exp(-t * 1.3)) * _adsr(d, .002, 1, min(.06, d * .3)) * .85
def baixo(m, d): f = NOTA(m); t = T(d); return np.tanh(1.8 * (np.sin(2 * PI * f * t) + .45 * passa(serra(np.full(len(t), f)), None, f * 5))) * _adsr(d, .006, .8, min(.05, d * .3)) * .6
INST = dict(cordas=cordas, curtas=cordas_curtas, metais=metais, coro=coro, piano=piano, dedilhado=dedilhado, marimba=marimba, sininho=sininho, sinte=sinte, cowbell=sino_phonk, g808=grave808, baixo=baixo)
# ---- bateria
def _bum(f=1.0): return np.tanh(2.0 * soma((seno(47 + 150 * cai(.34, 48)) * cai(.34, 9.5), 1), (passa(branco(.01, 1), 2500) * cai(.01, 300), .5)) * f)
def _taiko(s=0): return np.tanh(1.6 * sala(soma((seno(62 * 2 ** (s / 12) + 70 * cai(.8, 26)) * cai(.8, 6.5), 1), (passa(branco(.09, s), 180, 1400) * cai(.09, 48), .6)), 1.0, 1600, 1, .3))
def _caixa(): return soma((passa(branco(.22, 3), 1100, 9500) * cai(.22, 20), .8), (seno(185 + 90 * cai(.12, 50)) * cai(.12, 28), .8))
def _palma(): return soma(*[(passa(branco(.15, i), 900, 6500) * cai(.15, 34), .6, i * .011) for i in range(3)])
def _chim(a=0): d = .24 if a else .045; return passa(branco(d, a), 7500) * cai(d, 14 if a else 95)
def _prato(): return passa(branco(2.2, 9), 3800, 16000) * cai(2.2, 2.3)
def _rim(): return soma((sino([1720, 2480], .04, 90), 1), (passa(branco(.02, 2), 1500) * cai(.02, 200), .4))
BAT = dict(k=_bum, t=_taiko, s=_caixa, p=_palma, h=_chim, o=lambda: _chim(1), r=_rim, T=lambda: _taiko(-5))
# ---- estilos: bpm, tônica, acordes (semitons), linha do tema (passo de semicolcheia, nota, duração em semicolcheias)
M_, m_ = (0, 4, 7), (0, 3, 7); _a = lambda r, t: tuple(r + x for x in t)
ESTILOS = {
 "batalha": dict(bpm=150, ton=50, ac=[_a(0, m_), _a(-4, M_), _a(3, M_), _a(-2, M_)], tema=[(0, 12, 3), (3, 15, 3), (6, 19, 2), (8, 17, 3), (11, 15, 3), (14, 14, 2), (16, 12, 3), (19, 15, 3), (22, 20, 2), (24, 19, 8)], voz="metais", dobra="coro", base="cordas", ost="curtas", pad=[0, 0, 7, 0, 0, 3, 0, 7] * 2, gr="baixo", bat=dict(t="x..x..x.x..x..xx", k="x.......x.......", s="....x.......x...", h="x.x.x.x.x.x.x.x.")),
 "epica": dict(bpm=92, ton=50, ac=[_a(0, m_), _a(-4, M_), _a(3, M_), _a(-2, M_)], tema=[(0, 12, 6), (6, 14, 2), (8, 15, 8), (16, 19, 6), (22, 17, 2), (24, 15, 4), (28, 14, 4)], voz="metais", dobra="coro", base="cordas", ost="curtas", pad=[0, 7, 12, 7, 3, 7, 12, 7] * 2, gr="baixo", bat=dict(t="x.....x.x..x..x.", T="x.......x.......", s="........x.......", h="")),
 "phonk": dict(bpm=132, ton=41, ac=[_a(0, m_), _a(0, m_), _a(-2, M_), _a(1, M_)], tema=[(0, 36, 2), (3, 36, 2), (6, 39, 2), (8, 36, 2), (10, 34, 2), (12, 36, 2), (14, 43, 2), (16, 36, 2), (19, 36, 2), (22, 41, 2), (24, 39, 2), (26, 36, 2), (28, 34, 2), (30, 31, 2)], voz="cowbell", dobra=None, base="coro", ost=None, pad=None, gr="g808", bat=dict(k="x..x..x...x..x..", p="....x.......x...", h="x.xxx.xxx.xxx.xx", o="..............x.")),
 "eletronica": dict(bpm=128, ton=45, ac=[_a(0, m_), _a(-4, M_), _a(3, M_), _a(-2, M_)], tema=[(0, 24, 3), (3, 27, 3), (6, 31, 2), (8, 29, 3), (11, 27, 3), (14, 26, 2), (16, 24, 3), (19, 31, 3), (22, 34, 2), (24, 31, 8)], voz="sinte", dobra=None, base="cordas", ost="sinte", pad=[0, 12, 7, 12, 3, 12, 7, 15] * 2, gr="baixo", bat=dict(k="x...x...x...x...", p="....x.......x...", h="..x...x...x...x.", o="..x...x...x...x.")),
 "aventura": dict(bpm=124, ton=55, ac=[_a(0, M_), _a(-5, M_), _a(-3, m_), _a(5, M_)], tema=[(0, 12, 4), (4, 16, 2), (6, 19, 6), (12, 21, 2), (14, 19, 2), (16, 23, 4), (20, 21, 2), (22, 19, 6), (28, 16, 2), (30, 14, 2)], voz="metais", dobra="cordas", base="cordas", ost="dedilhado", pad=[0, 7, 12, 7, 4, 7, 12, 7] * 2, gr="baixo", bat=dict(k="x.....x.x.....x.", s="....x.......x...", h="x.x.x.x.x.x.x.x.")),
 "alegre": dict(bpm=116, ton=60, ac=[_a(0, M_), _a(-5, M_), _a(-3, m_), _a(-7, M_)], tema=[(0, 12, 2), (3, 16, 2), (6, 19, 2), (8, 16, 2), (11, 14, 2), (14, 12, 2), (16, 11, 2), (19, 14, 2), (22, 19, 2), (24, 16, 4), (28, 14, 2), (30, 12, 2)], voz="marimba", dobra=None, base="piano", ost="dedilhado", pad=[0, 7, 4, 7, 12, 7, 4, 7] * 2, gr="baixo", bat=dict(k="x.....x.x.......", p="....x.......x...", h="x.x.x.x.x.x.x.x.")),
 "passeio": dict(bpm=88, ton=60, ac=[_a(0, (0, 4, 7, 11)), _a(-3, (0, 3, 7, 10)), _a(2, (0, 3, 7, 10)), _a(-5, (0, 4, 7, 10))], tema=[(0, 16, 3), (4, 19, 3), (8, 23, 6), (16, 21, 3), (20, 19, 3), (24, 16, 6)], voz="piano", dobra=None, base="piano", ost="dedilhado", pad=[0, None, 7, None, 11, None, 7, None] * 2, gr="baixo", bat=dict(k="x......xx.......", r="....x.......x...", h="x.x.x.x.x.x.x.x.")),
 "triste": dict(bpm=68, ton=57, ac=[_a(0, m_), _a(-4, M_), _a(-9, M_), _a(-2, M_)], tema=[(0, 12, 6), (6, 10, 2), (8, 7, 8), (16, 8, 6), (22, 10, 2), (24, 12, 8)], voz="piano", dobra="cordas", base="cordas", ost="piano", pad=[0, None, 7, None, 12, None, 7, None] * 2, gr=None, bat={}),
 "emocao": dict(bpm=74, ton=53, ac=[_a(0, M_), _a(7, M_), _a(-3, m_), _a(5, M_)], tema=[(0, 16, 6), (6, 14, 2), (8, 19, 8), (16, 21, 6), (22, 19, 2), (24, 24, 8)], voz="cordas", dobra="coro", base="cordas", ost="piano", pad=[0, 7, 12, 16, 12, 7, 12, 7] * 2, gr="baixo", bat=dict(T="x...............", o="........x.......")),
 "misterio": dict(bpm=82, ton=52, ac=[_a(0, m_), _a(0, (0, 3, 8)), _a(1, M_), _a(0, m_)], tema=[(0, 24, 4), (6, 27, 4), (12, 26, 4), (20, 20, 6), (28, 19, 4)], voz="sininho", dobra=None, base="coro", ost="dedilhado", pad=[0, None, None, 7, None, None, 8, None] * 2, gr="baixo", bat=dict(k="x...............", r="......x.......x.")),
 "terror": dict(bpm=60, ton=45, ac=[_a(0, (0, 1, 7)), _a(0, (0, 3, 6)), _a(1, (0, 1, 6)), _a(0, (0, 1, 7))], tema=[(4, 24, 8), (20, 25, 10)], voz="sininho", dobra=None, base="cordas", ost=None, pad=None, gr="baixo", bat=dict(T="x.......x.......")),
 "tensao": dict(bpm=110, ton=50, ac=[_a(0, m_), _a(1, M_), _a(0, m_), _a(-1, (0, 3, 6))], tema=[(0, 12, 2), (16, 13, 2)], voz="cordas", dobra=None, base="cordas", ost="curtas", pad=[0, 0, 0, 1, 0, 0, 3, 1] * 2, gr="baixo", bat=dict(t="x.....x.........", k="x...x...x...x...", h="x.xxx.xxx.xxx.xx")),
 "espacial": dict(bpm=84, ton=48, ac=[_a(0, (0, 7, 14)), _a(-4, (0, 7, 11)), _a(3, (0, 7, 14)), _a(5, (0, 7, 9))], tema=[(0, 24, 8), (8, 31, 8), (16, 28, 8), (24, 26, 8)], voz="sininho", dobra="coro", base="cordas", ost="sinte", pad=[0, 7, 14, 19, 14, 7, 12, 7] * 2, gr="baixo", bat=dict(T="x.........x.....", o="............x...")),
 "vitoria": dict(bpm=108, ton=55, ac=[_a(0, M_), _a(5, M_), _a(7, M_), _a(0, M_)], tema=[(0, 12, 2), (2, 12, 1), (3, 12, 1), (4, 16, 4), (8, 19, 4), (12, 16, 4), (16, 21, 4), (20, 19, 4), (24, 24, 8)], voz="metais", dobra="coro", base="cordas", ost="dedilhado", pad=[0, 7, 12, 7, 4, 7, 12, 7] * 2, gr="baixo", bat=dict(t="x..x..x.x..x..x.", s="....x.......x...", o="x...............")),
 "comica": dict(bpm=130, ton=60, ac=[_a(0, M_), _a(0, M_), _a(2, (0, 3, 7)), _a(-5, M_)], tema=[(0, 12, 1), (2, 7, 1), (4, 4, 1), (6, 7, 1), (7, 8, 1), (8, 9, 1), (10, 7, 1), (16, 14, 1), (18, 9, 1), (20, 5, 1), (22, 9, 1), (23, 10, 1), (24, 11, 1), (26, 7, 1), (28, 12, 2)], voz="marimba", dobra=None, base="dedilhado", ost=None, pad=None, gr="baixo", bat=dict(k="x.......x.......", r="....x.......x...", h="..x...x...x...x.")),
}
def compoe(nome, dur, drops=(), sem=0, final=True):
    """(2, n) em estéreo. drops = instantes (s) em que a música explode; antes vem subida e um respiro de silêncio."""
    e = ESTILOS[nome]; n = int((dur + .1) * SR); X = np.zeros((2, n + 4 * SR)); drops = sorted(d for d in drops if 0 <= d < dur - .5); C = {}; viol = {}
    def poe(ch, x, t, v, pan=0.0, eco=True):
        i = int(t * SR)
        if i < 0 or i >= n: return
        x = x[:X.shape[1] - i]; X[0, i:i + len(x)] += x * v * min(1, 1 - pan); X[1, i:i + len(x)] += x * v * min(1, 1 + pan)
    def nota(inst, m, d, **k):
        q = (inst, m, round(d, 2), tuple(k.items()))
        if q not in C: C[q] = INST[inst](m, d, **k).astype(np.float32)
        return C[q]
    def tamb(k):
        if k not in C: C[k] = BAT[k]().astype(np.float32); C[k] /= np.abs(C[k]).max()
        return C[k]
    # partes entre as explosões; o compasso estica um pouquinho para encaixar
    comp0 = 60 / e["bpm"] * 4; pts = [0.0] + [d for d in drops if d > .3] + [dur]; B = []; cheio = bool(drops and drops[0] <= .3)
    for z, (a, b) in enumerate(zip(pts, pts[1:])):
        k = max(1, round((b - a) / comp0)) if z < len(pts) - 2 else None; c = (b - a) / k if k else comp0; c = comp0 if (not k or not .8 < c / comp0 < 1.25) else c; k = k if k and c != comp0 else int(math.ceil((b - a) / c)); off = (b - a) - k * c if z < len(pts) - 2 else 0.0
        for i in range(k):
            f = k - i if z < len(pts) - 2 else 99; nivel = (3 if z or cheio else 0 if i < (2 if k > 6 else 1) and k > 2 else 1); nivel = 1 if nivel == 3 and i >= 12 and (i // 4) % 4 == 3 else nivel
            if f <= (2 if k > 3 else 1): nivel = 2
            if a + off + i * c < b - .01: B.append((a + off + i * c, c, nivel, f, i, z))
    for j, (t0, c, nv, f, i, z) in enumerate(B):
        p = c / 16; ac = e["ac"][i % 4]; ton = e["ton"]; forte = nv == 3; pausa = f == 1 and nv == 2; lim_ = 13 if pausa else 16
        for q, m in enumerate(ac): poe(0, nota(e["base"], ton + 12 + m if ton < 55 else ton + m, c * (lim_ / 16) * 1.02), t0, {0: .17, 1: .13, 2: .15, 3: .17}[nv], (q - 1) * .35)
        if forte and e["base"] != "piano": [poe(0, nota("cordas", ton + 24 + m if ton < 50 else ton + 12 + m, c), t0, .07, (1 - q) * .5) for q, m in enumerate(ac)]
        if e["gr"] and nv:
            r = ton + ac[0] - (12 if ton + ac[0] > 46 else 0); r -= 12 if r > 50 else 0
            if e["gr"] == "g808": [poe(0, nota("g808", r, p * L, **({"para": r + 12} if s == 10 and i % 4 == 3 else {})), t0 + s * p, .42 if forte else .22) for s, L in ((0, 5), (6, 3.5), (10, 5)) if s < lim_]
            else: [poe(0, nota("baixo", r + (12 if s % 8 == 6 and forte else 0), p * 1.8), t0 + s * p, .30 if forte else .18) for s in (range(0, lim_, 2) if forte or nv == 2 else (0, 6, 8))]
        if e["ost"] and e["pad"] and (nv or i):
            for s in range(0, lim_, 1 if nv == 2 and e["ost"] in ("curtas", "sinte") else 2):
                x = e["pad"][(s // (1 if nv == 2 and e["ost"] in ("curtas", "sinte") else 2)) % 16]
                if x is not None: m = ton + ac[0] + 12 + x; m += 12 if m < 55 else 0; poe(0, nota(e["ost"], m, p * 2.2), t0 + s * p, (.20 if forte else .15) * (1.25 if s % 4 == 0 else .85) * (1 if nv != 2 else .7 + .5 * (1 - f / 3)), .4 if (s // 2) % 2 else -.4)
        if forte or nv == 1 and i >= 1 and e["voz"] not in ("metais",) or (nv == 0 and nome in ("triste", "emocao", "passeio", "espacial", "misterio")):
            for s, m, L in e["tema"]:
                if s // 16 == i % 2 and s % 16 < lim_:
                    u = t0 + (s % 16) * p; m2 = ton + m; m2 += {0: 0, 1: 0, 2: 0, 3: 0}[i % 4]; poe(0, nota(e["voz"], m2, p * L * .96), u, {"metais": .27, "cowbell": .30, "sininho": .20, "piano": .34, "cordas": .22, "marimba": .30, "sinte": .22}.get(e["voz"], .24) * (1 if forte else .62), .08)
                    if forte and e["dobra"]: poe(0, nota(e["dobra"], m2 + (12 if m2 < 62 else 0), p * L * .98), u, .13, -.2)
        for k, pad in e["bat"].items():
            if not pad: continue
            for s in range(lim_):
                if pad[s] == "x" and (forte or nv == 1 and (k in "hr" or k in "kT" and s % 8 == 0 and i >= 1)): poe(0, tamb(k), t0 + s * p + (0 if k in "kt" else .002), {"k": .62, "t": .55, "T": .55, "s": .34, "p": .34, "h": .085, "o": .09, "r": .16}[k] * (1 if s % 4 == 0 or k not in "ht" else .72) * (1 if forte else .55), {"h": .3, "o": -.3, "t": -.12, "r": -.25}.get(k, 0))
        if nv == 2:   # subida: rufo que acelera + vento + silêncio antes da explosão
            for s in np.arange(0, lim_, 2 if f == 2 else 1): poe(0, tamb("s" if nome not in ("epica", "emocao", "espacial") else "t"), t0 + s * p, (.06 + .20 * ((2 - f) * 16 + s) / 32) if f <= 2 else .05)
            if f == (2 if i and B[j - 1][2] != 2 or i == 0 and f == 2 else 1) or (f == 1 and (j == 0 or B[j - 1][2] != 2)): L = f * c - 3 * p; poe(0, subida(max(.4, L)), t0, .20)
            if pausa: poe(0, suga(3 * p + .02), t0 + 13 * p, .16)
        if forte and i == 0: poe(0, _prato(), t0, .17, .2); poe(0, grave(1.5), t0, .42); poe(0, tamb("T"), t0, .5)
        elif forte and i % 8 == 0: poe(0, _prato(), t0, .10, -.2)
    fim = int(dur * SR)
    if final and B:   # último golpe, com a cauda soando
        q = e["ton"] + e["ac"][0][0]; u = max(0.0, dur - 1.9); i = int(u * SR); rampa = int(.12 * SR); X[:, max(0, i - rampa):i] *= np.linspace(1, 0, min(rampa, i)); X[:, i:] = 0; [poe(0, INST[e["voz"] if e["voz"] in ("metais", "piano", "cordas", "sininho") else "cordas"](q + 12 + m, 1.8), u, .2) for m in e["ac"][0]]; (poe(0, batida(), u, .5) if nome in ("batalha", "epica", "phonk", "eletronica", "aventura", "vitoria", "tensao", "terror") else None); poe(0, INST["baixo"](q - (12 if q > 46 else 0), 1.6), u, .3)
    X = X[:, :fim]; ir = [passa(branco(1.5, "sala", k), 250, 5200) * cai(1.5, 4.2) for k in (0, 1)]; ir = [x / np.sqrt((x ** 2).sum()) for x in ir]; W = np.stack([sg.fftconvolve(passa(X[k], 220), ir[k])[:fim] for k in (0, 1)]); X = X + W * .17
    return np.tanh(X * 1.25) / 1.25
def explosoes(x, quantas=3, sr=SR):
    """Acha onde uma música pronta 'explode': maior salto de energia, comparando os segundos antes e depois."""
    m = x.mean(0) if x.ndim == 2 else x; h = int(.05 * sr); e = np.sqrt(np.add.reduceat(passa(m, None, 180) ** 2, np.arange(0, len(m), h)) / h); e2 = np.sqrt(np.add.reduceat(m ** 2, np.arange(0, len(m), h)) / h); q = np.maximum(e, 1e-4); k = int(2.5 / .05); c, c2 = np.cumsum(np.r_[0, q]), np.cumsum(np.r_[0, e2]); L = []
    for i in range(6, len(q) - 20): a, b = max(0, i - k), min(len(q), i + k); ant, dep = (c[i] - c[a]) / (i - a), (c[b] - c[i]) / (b - i); ant2, dep2 = (c2[i] - c2[a]) / (i - a), (c2[b] - c2[i]) / (b - i); L.append(((dep - ant) / (q.max() + 1e-9) + .6 * (dep2 - ant2) / (e2.max() + 1e-9) + .15 * (q[i:i + 3].max() - q[max(0, i - 4):i].mean()) / q.max(), i))
    L.sort(reverse=True); R = []
    for s, i in L:
        if all(abs(i - j) > 80 for j in R): R.append(i)
        if len(R) >= quantas: break
    fino = []
    for i in R: a = max(0, int((i * .05 - .12) * sr)); y = np.abs(passa(m[a:a + int(.3 * sr)], None, 250)); y = np.convolve(y, np.ones(240) / 240, "same"); fino.append(round((a + int(np.argmax(np.diff(y, prepend=y[0])))) / sr, 3))
    return fino
def encaixa(x, dur, drop=None, no=None):
    """Música da pessoa: o instante `no` dela (ou a explosão mais forte) cai em `drop` segundos do filme."""
    n = int(dur * SR); d = drop if drop is not None else 0.0; a = no if no is not None else (explosoes(x, 1)[0] if drop is not None else 0.0); ini = int((a - d) * SR); o = np.zeros((2, n)); s0 = max(0, ini); d0 = max(0, -ini); y = x[:, s0:s0 + n - d0]; o[:, d0:d0 + y.shape[1]] = y
    f = int(.02 * SR); o[:, d0:d0 + f] *= np.linspace(0, 1, f); g = min(n // 3, int(.9 * SR)); q = min(n, d0 + y.shape[1]); o[:, q - g:q] *= np.linspace(1, 0, g) ** 1.4; return o
