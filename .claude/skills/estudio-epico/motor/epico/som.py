"""Mixagem: olha o que aconteceu na cena (golpes, passos, física, poderes), cria os sons no tempo certo do filme e mistura com falas, ambiente e música."""
from .timbre import *
from .timbre import g_
from . import musica as MU
from .voz import carregar, salvar
CANAIS = ("voz", "efeitos", "ambiente", "musica")
AMB_DE = dict(dia=[("cidade", .5), ("passaros", .35)], manha=[("passaros", .6), ("cidade", .3)], tarde=[("cidade", .5), ("vento", .25)], anoitecer=[("cidade", .45), ("vento", .25)], noite=[("noite", .5), ("cidade", .3)], chuva=[("chuva", 1.0)], tempestade=[("chuva_forte", 1.0), ("vento", .4)], apocalipse=[("vento", .6), ("fogo", .5)], neve=[("vento", .8)], espaco=[("espaco", .8)], marte=[("vento", .8)], alien=[("espaco", .5), ("vento", .3)], lava=[("lava", 1.0)], dimensao=[("dimensao", 1.0)], dimensao_luz=[("dimensao", .5), ("vento", .25)], sombras=[("dimensao", .7), ("vento", .5)], aurora=[("vento", .6)], dentro=[("cidade", .16)], dentro_noite=[("noite", .16)])
class Mesa:
    def __init__(s, dur): s.n = int(dur * SR) + 1; s.dur = dur; s.t = {c: np.zeros((2, s.n + 4 * SR)) for c in CANAIS}; s.lista = []
    def poe(s, canal, x, t, v=1.0, pan=0.0, nome=""):
        i = int(round(t * SR)); x = np.asarray(x, float)
        if i < 0: x = x[-i:] if x.ndim == 1 else x[:, -i:]; i = 0
        m = s.t[canal].shape[1] - i
        if m <= 0: return
        if x.ndim == 1: x = x[:m]; a = (lim(pan, -1, 1) + 1) * PI / 4; s.t[canal][0, i:i + len(x)] += x * v * math.cos(a) * 1.3; s.t[canal][1, i:i + len(x)] += x * v * math.sin(a) * 1.3
        else: x = x[:, :m]; s.t[canal][:, i:i + x.shape[1]] += x * v
        if nome: s.lista.append((round(t, 3), canal, nome, round(float(v), 2)))
def _onde(c, w, p):
    """(tempo do filme, lado, força, abafado) de um som no ponto p no tempo w do mundo; None se nenhum plano mostra esse instante."""
    for pl in c.planos:
        if pl.w0 - .03 <= w <= pl.w1 + .02:
            tl = lim(pl.filme(w), 0, pl.dur); C = c.camera(pl, tl); q = np.asarray(p, float) - C.p; d = np.linalg.norm(q); x = float(q @ C.R[:, 0]) / max(d, .5); return pl.f0 + pl.filme(w) + c.ini, lim(x * .8, -.8, .8), 1 / (1 + max(0, d - 4) / 11), d
    return None
def _fim(c, w): return next((pl.f0 + pl.filme(w) + c.ini for pl in c.planos if pl.w0 <= w <= pl.w1), None)
def efeitos(f, M, avisa=None):
    for ci, c in enumerate(f.cenas):
        g = g_("fx", ci); solo = c.mat_chao; solo = {"asfalto": "concreto", "calcada": "concreto", "azulejo": "concreto", "rocha": "concreto"}.get(solo, solo); k = 0
        def toca(x, w, p, v, nome, canal="efeitos", seco=False, g=1.0):   # g: gigante se ouve de longe
            q = _onde(c, w, p)
            if q is None: return
            t, pan, di, d = q; d = d / g; di = 1 / (1 + max(0, d - 4) / 11); x = passa(x, None, max(1500, 15000 - 420 * (d - 12))) if d > 12 and not seco else x; M.poe(canal, x, t, v * di, pan, nome)
        for G_ in c.golpes:
            k += 1; fo = G_["forca"]; gg = 3.5 if G_["de"].esc > 2.5 else 1.0; lam = "corte" in G_["nome"] or "espada" in G_["nome"]; x = som("lamina", k % 3) if lam else som("sopro", round(fo), k % 4); toca(x, G_["t"] - len(x) / SR * .55, G_["p"], .16 + .016 * fo, "sopro", g=gg)
            if G_["fx"]: toca(som("soco", round(fo * 2) / 2, k % 5), G_["t"], G_["p"], .34 + .05 * fo, f"golpe {fo:g}", g=gg); (toca(som("metal", 5, k % 3), G_["t"], G_["p"], .60, "choque de metal", g=gg), toca(som("explosao", 1.6, k % 3), G_["t"], G_["p"], .60, "", g=gg)) if G_["de"].esc > 2.5 else None; (toca(som("metal", 5, k % 3), G_["t"], G_["p"], .25, "metal", g=gg) if lam else None)
            if G_["fx"] and fo >= 8: toca(som("grave", 1.6), G_["t"], G_["p"], .5, "grave", g=gg)
        for a in c.atores:
            pe = max(.4, min(2.0, a.esc ** 1.5)); gig = a.esc > 2.5; arr = -9
            for t, tipo, fo in a.marcas:
                k += 1; p = a.pos(t) if t >= 0 else a.pos(0); chao = p[2] - c.chao < .4; so = "madeira" if not chao and solo != "metal" and c.grv else solo
                if gig and tipo in ("passo", "pouso", "tombo"): fz = dict(passo=.30, pouso=.75, tombo=.70)[tipo]; toca(som("grave", 1.0 if tipo == "passo" else 1.8), t, p, fz, "passo de gigante" if tipo == "passo" else "gigante no chão", g=3.0); toca(som("metal", 5, k % 3), t, p, fz * .30, "", g=3.0); (toca(som("explosao", 1.6, k % 3), t, p, .5, "", g=3.0) if tipo != "passo" else None); continue
                if tipo == "passo": toca(som("passo", so if so in ("grama", "areia", "neve", "terra", "metal", "madeira") else "concreto", k % 6), t, p, (.13 + .05 * min(2, fo)) * pe, "")
                elif tipo == "pouso": toca(som("pouso", 1, k % 3), t, p, .30 + .14 * min(2, fo), "pouso")
                elif tipo == "tombo": toca(som("tombo", 1, k % 3), t, p, .55, "tombo")
                elif tipo == "salto": toca(som("sopro", 3, k % 3), t, p, .14, "salto")
                elif tipo == "arranque": toca(som("sopro", 8, k % 3), t, p, .22, "arranque"); toca(som("pouso", 1, k % 3), t, p, .18, "")
                elif tipo in ("voo",): toca(som("sopro", 9, k % 3), t, p, .30, "voo")
                elif tipo == "arrasta" and t - arr > .3: arr = t; toca(passa(branco(.45, k), 300, 3000) * np.sin(PI * np.linspace(0, 1, int(.45 * SR))) * .3, t, p, .3, "")
        for t, nome, p, x in c.fx.sons:
            k += 1; e = (_fim(c, t + x) or 1e9) - (_fim(c, t) or 0) if nome in ("aura", "feixe", "portal", "raio") else 0; e = e if 0 < e < 60 else x
            if nome == "explosao": toca(som("explosao", round(x, 1), k % 3), t, p, lim(.30 + .27 * x, .35, 1.25), "explosão", g=max(1.0, x / 2))   # pequena soa pequena, enorme se ouve de longe
            elif nome == "trovao": toca(som("trovao", k % 3), t, p, .8, "trovão")
            elif nome in ("aura", "feixe", "portal"): toca(SONS[nome](max(.3, e), k) / 1.6, t, p, dict(aura=.34, feixe=.62, portal=.42)[nome], nome)
            elif nome in SONS: toca(som(nome), t, p, .5, nome)
            else: toca(som(nome), t, p, .5, nome)
        for t0, p, r, b in c.fx.crat: toca(som("explosao", 1.6), t0, p, .55, "cratera")
        for t, nome, v, kw in c.sons: p = kw.get("p"); q = _fim(c, t); (toca(som(nome, *kw.get("a", ())), t, p, v, nome) if p is not None else M.poe("efeitos", som(nome, *kw.get("a", ())), q, v, 0, nome) if q is not None else None)
        # física: cada pedaço que quebra ou bate
        G = c.grv
        if G is not None and (len(G.quebras) or len(G.batidas)):
            from .fisica import TIPOS
            nm = list(TIPOS); cam = {}; jan = {}
            for R, peso, e_ in ((G.quebras, 1.0, 4), (G.batidas, .0, 4)):
                for r in R: q = (round(r[0] / .07), nm[int(r[5])]); v = r[4] * (14 if peso else 0) + (0 if peso else (r[4] / 2600) ** .55 * .5); a = jan.setdefault(q, [0.0, r[0], np.zeros(3)]); a[0] += v; a[2] += r[1:4] * v
            L = sorted(jan.items(), key=lambda q: -q[1][0])[:260]
            for (b, mt), (v, t, p) in L:
                if v < .05: continue
                k += 1; m2 = mt if mt in ("vidro", "madeira", "metal", "ferro", "movel", "planta") else "tijolo"; fo = lim(v ** .5, .25, 3); toca(som("quebra", m2, round(fo * 2) / 2, k % 4), t, p / max(v, 1e-9), .12 + .17 * fo, f"quebra {mt}" if fo > 1 else "")
            # estrondo contínuo que acompanha a energia
            for pl in c.planos:
                n = int(pl.dur * 100) + 1; w = np.interp(np.arange(n) / 100, pl.T, pl.W); E = np.zeros(n)
                for R, q in ((G.quebras, 1.0), (G.batidas, .00012)):
                    if len(R): h, _ = np.histogram(R[:, 0], bins=np.r_[w, w[-1] + .01], weights=R[:, 4] * q) if np.all(np.diff(w) >= 0) else (np.zeros(n), 0); E += h
                E = sg.lfilter([1], [1, -.955], E); E = np.clip(E / 26, 0, 1.3) ** .6
                if E.max() > .06: d = pl.dur; x = passa(marrom(d, ci, "e"), 24, 210) * 1.6 + passa(branco(d, ci, "e2"), 180, 1900) * .10; M.poe("efeitos", x * np.interp(np.arange(len(x)) / SR, np.arange(n) / 100, E) * .55, pl.f0 + c.ini, 1.0, 0, "estrondo")
        for v in c.veiculos:
            if not v.k.get("som"): continue
            from .veiculo import ronco
            for pl in c.planos:
                n = int(pl.dur * SR); u = np.arange(0, pl.dur + .02, .02); W_ = np.interp(u, pl.T, pl.W); q = [(lambda C, p: (np.linalg.norm(p - C.p), float((p - C.p) @ C.R[:, 0])))(c.camera(pl, min(a, pl.dur)), v.quadro(b)[1]) for a, b in zip(u, W_)]; d = np.array([a for a, _ in q]); la = np.array([b for _, b in q]) / np.maximum(d, .5); t = np.arange(n) / SR; w = np.interp(t, u, W_); on = ((w >= v.t0) & (w < v.t1)).astype(float)
                if not on.any(): continue
                dw = np.gradient(np.convolve(np.pad(d, 2, "edge"), np.ones(5) / 5, "valid"), .02); w2 = w[0] + np.cumsum(np.gradient(w) * (1 - np.interp(t, u, np.clip(dw, -40, 40)) / 340)); x = ronco(v, w2, SR) * on * np.interp(t, u, 1 / (1 + np.maximum(0, d - 3) / 9)); f_ = min(len(x) // 2, int(.02 * SR)); x[:f_] *= np.linspace(0, 1, f_); x[-f_:] *= np.linspace(1, 0, f_); pn = (np.clip(np.interp(t, u, la) * .8, -.8, .8) + 1) * PI / 4; M.poe("efeitos", np.stack([x * np.cos(pn), x * np.sin(pn)]) * 1.3, pl.f0 + c.ini, .075 if v.k["som"] == "moto" else .05, 0, v.nome)
        # câmera lenta: o som mergulha e volta
        for pl in c.planos:
            for a, b, q in pl.lento:
                if q < .5 and a >= pl.w0 - .01: t = c.ini + pl.f0 + pl.filme(a); M.poe("efeitos", som("lento"), t - .1, .30, 0, "câmera lenta")
        # ambiente
        nome = c.clima_nome if isinstance(c.clima_nome, str) else "dia"; L = c.ambiente if c.ambiente is not None else AMB_DE.get(nome, []); L = [x for x in L if not (c.natureza and x[0] == "cidade")] + ([("passaros", .4)] if c.natureza and nome in ("dia", "tarde") and not any(x[0] == "passaros" for x in L) else [])
        for n_, v in L: x = som(n_, round(c.dur + .5, 2)).astype(float); q = min(len(x) // 3, int(.35 * SR)); x[:q] *= np.linspace(0, 1, q); x[-q:] *= np.linspace(1, 0, q); r = np.sqrt(np.mean(x ** 2)) + 1e-9; M.poe("ambiente", np.stack([x, np.roll(x, SR // 3)]), c.ini - (.2 if c.ini > .2 else 0), .035 * v / r, 0, n_)
    for t, nome, v, kw in f.sons: M.poe("efeitos", som(nome, *kw.get("a", ())), t, v, kw.get("pan", 0), nome)
def vozes(f, M):
    for c in f.cenas:
        dentro = isinstance(c.clima_nome, str) and c.clima_nome.startswith("dentro")
        for a, v, w, r in c.falas:
            if r is None or not v.arquivo: continue
            x = carregar(v.arquivo); q = _onde(c, w + v.dur * .3, a.cabeca(w)) if a is not None else None; x = sala(x, .5, 4200, 1, .10, 1) if dentro else sala(x, .9, 3000, 1, .05, 2); M.poe("voz", x, c.ini + r, 1.0, q[1] * .35 if q else 0, f"fala {v.i + 1}")
    for v, t in f.narra:
        if v.arquivo: M.poe("voz", carregar(v.arquivo), t, 1.0, 0, f"narração {v.i + 1}")
def musicas(f, M, pasta):
    for m in f.musicas:
        t, a = m["t"], m["ate"] if m["ate"] is not None else f.dur; d = a - t; dr = m.get("drop"); dr = [] if dr is None else [x - t for x in (dr if isinstance(dr, (list, tuple)) else [dr])]; e = m["estilo"]
        if e in MU.ESTILOS: x = MU.compoe(e, d, dr, final=m.get("final", a >= f.dur - .05))
        else:
            p = e if os.path.isabs(e) else os.path.join(pasta, e)
            if not os.path.exists(p): raise SystemExit(f'Não achei a música "{e}". Estilos que eu componho: {", ".join(MU.ESTILOS)}. Ou ponha o arquivo na pasta do filme.')
            x = carregar(p, SR, 2).T; x = x / (np.abs(x).max() + 1e-9); x = MU.encaixa(x, d, dr[0] if dr else None, m.get("no"))
        q = min(x.shape[1] // 4, int((.02 if t < .05 else .5) * SR)); x[:, :q] *= np.linspace(0, 1, q)
        if a < f.dur - .1: q = int(.7 * SR); x[:, -q:] *= np.linspace(1, 0, q)
        r = np.sqrt(np.percentile(np.convolve((x.mean(0) ** 2)[::48], np.ones(400) / 400, "same"), 90)) + 1e-6; M.poe("musica", x, t, .15 / r * m.get("vol", 1.0), 0, f"música: {os.path.basename(str(e))}")
def sonoridade(x):
    """LUFS (ITU BS.1770)."""
    b1, a1 = [1.53512485958697, -2.69169618940638, 1.19839281085285], [1.0, -1.69065929318241, .73248077421585]; b2, a2 = [1.0, -2.0, 1.0], [1.0, -1.99004745483398, .99007225036621]; y = sg.lfilter(b2, a2, sg.lfilter(b1, a1, x)); h = int(.1 * SR); c = np.cumsum(np.c_[np.zeros(2), y ** 2], 1); i = np.arange(0, max(1, y.shape[1] - 4 * h), h); P = (c[:, np.minimum(i + 4 * h, y.shape[1])] - c[:, i]).sum(0) / (4 * h); L = -.691 + 10 * np.log10(P + 1e-12); g = P[L > -70]
    if not len(g): return -70.0
    l = -.691 + 10 * np.log10(g.mean()) - 10; g = P[(L > -70) & (L > l)]; return float(-.691 + 10 * np.log10(g.mean()))
def limita(x, teto=.75):
    """Limitador com antecipação que mede o pico real (entre as amostras): nada estoura nem depois de virar AAC no celular."""
    p = np.abs(sg.resample_poly(x, 4, 1, axis=1)).max(0)[: 4 * x.shape[1]].reshape(-1, 4).max(1) if x.shape[1] else np.zeros(0); n = int(.004 * SR); from scipy.ndimage import maximum_filter1d, uniform_filter1d
    g = np.minimum(1, teto / np.maximum(maximum_filter1d(p, 2 * n + 1), 1e-9)); g = uniform_filter1d(np.minimum(g, sg.lfilter([1 - .9995], [1, -.9995], g[::1], zi=[g[0] * .9995])[0]), n); return np.clip(x * g, -teto, teto)
def mistura(f, pasta=None, volumes=None, avisa=None, alvo=-14.0):
    """Devolve (master estéreo, canais separados, lista de sons). Falas mandam: música e ambiente abaixam sozinhos."""
    f.prepara(avisa); pasta = pasta or f.pasta; V = {c: 1.0 for c in CANAIS}; V.update({k: v / 100 for k, v in (volumes or {}).items()}); M = Mesa(f.dur); efeitos(f, M, avisa); vozes(f, M); musicas(f, M, pasta); n = int(f.dur * SR); E = {c: M.t[c][:, :n] for c in CANAIS}
    fala = np.abs(E["voz"]).max(0); env = np.sqrt(np.maximum(0, sg.fftconvolve(fala ** 2, np.ones(int(.28 * SR)) / int(.28 * SR), "same"))); ab = np.clip(env / .035, 0, 1); ab = np.maximum(ab, np.r_[ab[int(.12 * SR):], np.zeros(min(n, int(.12 * SR)))][:n]); ab = sg.lfilter([1 - .99985], [1, -.99985], ab) if ab.max() > 0 else ab
    hit = np.sqrt(np.maximum(0, sg.fftconvolve(np.abs(E["efeitos"]).max(0) ** 2, np.ones(int(.06 * SR)) / int(.06 * SR), "same"))); ho = np.clip((hit - .25) / .5, 0, 1)
    E["musica"] = E["musica"] * (1 - .62 * ab) * (1 - .35 * ho); E["ambiente"] = E["ambiente"] * (1 - .4 * ab); E["efeitos"] = np.tanh(E["efeitos"] * (1 - .25 * ab) * 1.1) / 1.1
    # câmera lenta abafa a música
    for c in f.cenas:
        for pl in c.planos:
            for a, b, q in pl.lento:
                if q < .5: i, j = int((c.ini + pl.f0 + pl.filme(a)) * SR), int((c.ini + pl.f0 + pl.filme(min(b, pl.w1))) * SR); w = np.zeros(n); w[i:j] = 1; w = sg.fftconvolve(w, np.hanning(int(.12 * SR)) / np.hanning(int(.12 * SR)).sum(), "same"); E["musica"] = E["musica"] * (1 - w) + passa(E["musica"], None, 420) * w * 1.15
    X = sum(E[c] * V[c] for c in CANAIS); l = sonoridade(X) if np.abs(X).max() > 1e-4 else alvo; g = 10 ** ((alvo - l) / 20); g = min(g, 6.0); Y = limita(X * g); l2 = sonoridade(Y); Y = limita(Y * 10 ** (lim(alvo - l2, -3, 3) / 20)); q = min(n, int(.02 * SR)); Y[:, -q:] *= np.linspace(1, 0, q); return Y, {c: E[c] * g for c in CANAIS}, sorted(M.lista)
