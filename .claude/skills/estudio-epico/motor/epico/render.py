"""Do filme ao MP4: legendas, letreiros, folha de quadros, render em pedaços (continua de onde parou e só refaz o que mudou) e junção com o som."""
import json, multiprocessing as mp, runpy, shutil, subprocess, sys, time
import skia
from .base import *
from . import rosto as RO
from .rosto import _c, _t, fonte
from .pose import pose
ALTURA = dict(rascunho=480, previa=640, media=1280, final=1920, deitado=1080)
def abre(pasta):
    """Lê o filme.py da pasta e devolve o Filme montado (a variável f)."""
    a = pasta if pasta.endswith(".py") else os.path.join(pasta, "filme.py")
    if not os.path.exists(a): raise SystemExit(f"Não achei {a}.")
    sys.argv[0] = os.path.abspath(a); sys.path.insert(0, os.path.dirname(os.path.abspath(a))); from . import boneco; boneco.LUGARES.insert(0, os.path.join(os.path.dirname(os.path.abspath(a)), "moldes")); g = runpy.run_path(a); f = g.get("f")
    if f is None: raise SystemExit("O filme.py precisa criar o filme na variável f: f = Filme(...)")
    f.fonte_py = os.path.abspath(a); return f
# ---- letras na tela
def _grupos(v):
    """Legenda em pedacinhos de 1 a 4 palavras, cortando na pontuação."""
    G, g = [], []
    for w in v.palavras:
        if g and (len(g) >= 4 or sum(len(x[0]) + 1 for x in g) + len(w[0]) > 17 or g[-1][0][-1] in ".!?…,;:"): G.append(g); g = []
        g.append(w)
    return G + ([g] if g else [])
class Letras:
    def __init__(s, f, W, H): s.f, s.W, s.H = f, W, H; s.u = min(W, H) / 1080; s.S = skia.Surface(W, H); s.cache = {}; s.gr = {}
    def fo(s, n, t): k = (n, round(t, 1)); s.cache[k] = s.cache.get(k) or fonte(n, t); return s.cache[k]
    def _txt(s, c, x, y, tx, fo, co, borda="#0b0a14", lb=.17, sombra=.05):
        t = fo.getSize(); c.drawString(tx, x + t * sombra, y + t * sombra * 1.3, fo, _t("#05040a", .55, w=t * lb)); c.drawString(tx, x, y, fo, _t(borda, 1, w=t * lb)); c.drawString(tx, x, y, fo, _t(co))
    def legenda(s, c, v, t, cor_):
        G = s.gr.setdefault(id(v), _grupos(v)); k = next((i for i, g in enumerate(G) if t < (G[i + 1][0][1] - .03 if i + 1 < len(G) else v.dur + .25)), None)
        if k is None or t < G[0][0][1] - .08: return
        g = G[k]; pal = [w[0].upper() for w in g]; gr = "grit" in v.jeito or "furi" in v.jeito; su = "suss" in v.jeito; T_ = 86 * s.u * (1.22 if gr else .86 if su else 1); fo = s.fo(s.f.fonte, T_); es = T_ * .24; ws = [fo.measureText(p) for p in pal]; lt = sum(ws) + es * (len(ws) - 1); mx = s.W * .88
        if lt > mx: T_ *= mx / lt; fo = s.fo(s.f.fonte, T_); es = T_ * .24; ws = [fo.measureText(p) for p in pal]; lt = sum(ws) + es * (len(ws) - 1)
        u = lim((t - g[0][1] + .06) / .10); z = mix(.72, 1, FACIL["volta"](u)); cx, cy = s.W / 2, s.H * (.745 if s.H > s.W else .88); c.save(); c.translate(cx, cy); c.scale(z, z)
        if gr: q = int(t * 24); c.translate(3 * s.u * math.sin(q * 2.1), 3 * s.u * math.cos(q * 3.3)); c.rotate(-1.5)
        x = -lt / 2
        for (p, a, b), tx, w in zip(g, pal, ws): on = a - .03 <= t; agora = on and t < max(b, a + .12) + .02; s._txt(c, x, (T_ * .36) - (T_ * .05 if agora else 0), tx, fo, cor_ if agora else "#ffffff"); x += w + es
        c.restore()
    def texto(s, c, t, d, txt, est, co, y_=None):
        u = lim(t / .22); sai = lim((d - t) / .22); W, H, k = s.W, s.H, s.u; a = min(1, u * 2, sai)
        if est == "titulo":
            L = txt.upper().split("\n"); z = mix(2.4, 1, FACIL["sai"](u)) * (1 + .03 * t / d); T_ = 190 * k; fo = s.fo("Anton", T_); mw = max(fo.measureText(l) for l in L); T_ *= min(1, W * .88 / mw); fo = s.fo("Anton", T_); c.saveLayerAlpha(None, int(255 * a)); c.translate(W / 2, H * (y_ or .44)); c.scale(z, z)
            for i, l in enumerate(L): s._txt(c, -fo.measureText(l) / 2, (i - (len(L) - 1) / 2) * T_ * 1.12 + T_ * .36, l, fo, co, lb=.13)
            c.restore()
        elif est == "lugar":
            fo, f2 = s.fo("Anton", 64 * k), s.fo("Poppins", 34 * k); q = (txt + "\n").split("\n"); n = int(lim(t / .6) * len(q[0]) + .99); x, y = W * .08, H * (.70 if H > W else .80); c.saveLayerAlpha(None, int(255 * min(1, sai * 1.0))); c.drawRect(skia.Rect.MakeXYWH(x, y - 62 * k, 9 * k, (62 + (52 if q[1] else 12)) * k * FACIL["sai"](u)), _t(co)); s._txt(c, x + 28 * k, y, q[0][:n].upper(), fo, "#ffffff", lb=.10); (s._txt(c, x + 28 * k, y + 46 * k, q[1], f2, co, lb=.16) if q[1] and t > .35 else None); c.restore()
        elif est == "nome":   # apresentação do personagem
            q = (txt + "\n").split("\n"); fo = s.fo("Anton", 150 * k); e = FACIL["sai"](u); y = H * (.66 if H > W else .72); c.save(); c.translate((1 - e) * -W + (1 - FACIL["sai"](sai)) * W, 0); c.rotate(-4); p = skia.Path(); p.addPoly([skia.Point(-W, y - 120 * k), skia.Point(W * 2, y - 120 * k), skia.Point(W * 2, y + 62 * k), skia.Point(-W, y + 62 * k)], True); c.drawPath(p, _t("#0b0a14", .9)); c.drawRect(skia.Rect.MakeXYWH(-W, y + 62 * k, W * 3, 12 * k), _t(co)); c.drawRect(skia.Rect.MakeXYWH(-W, y - 132 * k, W * 3, 12 * k), _t(co)); w = fo.measureText(q[0].upper()); z = min(1, W * .8 / w); fo = s.fo("Anton", 150 * k * z); c.drawString(q[0].upper(), W * .1, y + 22 * k, fo, _t("#ffffff")); (c.drawString(q[1], W * .1 + 6 * k, y - 142 * k, s.fo("Poppins", 40 * k), _t("#ffffff")) if 0 else s._txt(c, W * .1, y + 122 * k, q[1], s.fo("Poppins", 42 * k), co, lb=.16) if q[1] else None); c.restore()
        elif est == "estrondo":   # onomatopeia de mangá
            fo = s.fo("Bangers", 250 * k); w = fo.measureText(txt); fo = s.fo("Bangers", 250 * k * min(1, W * .85 / w)); w = fo.measureText(txt); z = mix(.3, 1, FACIL["mola"](lim(t / .35))) * (1 + .08 * t / d); j = int(t * 24); c.saveLayerAlpha(None, int(255 * a)); c.translate(W / 2 + 5 * k * math.sin(j * 2.3), H * .30 + 5 * k * math.cos(j * 3.1)); c.rotate(-9); c.scale(z, z); c.skew(-.12, 0); s._txt(c, -w / 2, 80 * k, txt, fo, co, lb=.20, sombra=.07); c.restore()
        else: fo = s.fo("Poppins", 46 * k); c.saveLayerAlpha(None, int(255 * a)); [s._txt(c, W / 2 - fo.measureText(l) / 2, H * (y_ or .14) + i * 60 * k, l, fo, co) for i, l in enumerate(txt.split("\n"))]; c.restore()
    def por(s, im, tf):
        """Desenha legendas e letreiros do instante tf (s) em cima do quadro."""
        f = s.f; J = []
        for c in f.cenas:
            if c.ini - .1 <= tf < c.ini + c.dur and c.leg:
                for a, v, w, r in c.falas:
                    if r is not None and -.1 <= tf - c.ini - r < v.dur + .25: J.append(lambda K, v=v, t=tf - c.ini - r, a=a: s.legenda(K, v, t, f.cores.get(v.quem) or a.f.get("cor_fala") or _vivo(a.f.get("energia")) or "#ffd23a"))
        if f.leg: J += [lambda K, v=v, t=tf - t0: s.legenda(K, v, t, f.cores.get(v.quem, "#ffd23a")) for v, t0 in f.narra if -.1 <= tf - t0 < v.dur + .25]
        J += [lambda K, x=x: s.texto(K, tf - x[0], *x[1:]) for x in f.textos if x[0] <= tf < x[0] + x[1]]
        if not J: return im
        K = s.S.getCanvas(); K.clear(0); [j(K) for j in J]; b = np.empty((s.H, s.W, 4), "u1"); s.S.readPixels(skia.ImageInfo.Make(s.W, s.H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), b); y = np.where(b[:, :, 3].any(1))[0]
        if len(y): a, z = y[0], y[-1] + 1; im = im.copy(); q = im[a:z].astype("u2"); im[a:z] = np.minimum(255, b[a:z, :, :3] + (q * (255 - b[a:z, :, 3:4].astype("u2")) + 127) // 255).astype("u1")
        return im
def _vivo(c):
    if not c: return None
    r = np.array(cor(c)); m = r.max(); r = r / max(m, 1e-3); return tuple(np.clip(r * .82 + .18, 0, 1))
# ---- pintar
class Pintor:
    def __init__(s, f, altura=1920, sub=4, letras=True):
        from .tela import Tela
        h = altura if f.H >= f.W else int(altura); s.H = int(h / 2) * 2; s.W = int(s.H * f.W / f.H / 2) * 2; s.f = f; f.prepara(); s.T = Tela(s.W, s.H, sub=sub); s.c = None; s.L = Letras(f, s.W, s.H) if letras else None
    def __call__(s, tf, q=None, sub=None, limpo=False):
        c, t = s.f.onde(tf)
        if c is not s.c: c.carrega(s.T); s.c = c
        im = c.desenha(s.T, t, int(tf * s.f.fps) if q is None else q, sub, limpo)[:, :, :3]; return s.L.por(im, tf) if s.L and not limpo else im
def _png(im, arq, q=92): from PIL import Image; Image.fromarray(im).save(arq, quality=q)
def folha(f, arq, n=None, tempos=None, altura=None, cols=None, por_plano=2, avisa=None):
    """Folha de quadros (storyboard): cada plano com número, tempo e fala."""
    from PIL import Image
    f.prepara(avisa); K = []
    if tempos is not None: K = [(t, "") for t in tempos]
    elif n: K = [(t, "") for t in np.linspace(.04, f.dur - .05, n)]
    else:
        i = 0
        for c in f.cenas:
            for p in c.planos: i += 1; K += [(c.ini + p.f0 + p.dur * u, f"{i}" if j == 0 else "") for j, u in enumerate(np.linspace(.18, .85, por_plano) if p.dur > .7 and por_plano > 1 else [.5])]
    vert = f.H > f.W; altura = altura or (460 if vert else 300); P = Pintor(f, altura, 2); cols = cols or (8 if vert else 5); mg = int(altura * .11) + 14; r = -(-len(K) // cols); S = skia.Surface(cols * (P.W + 8) + 8, r * (P.H + mg) + 8); c = S.getCanvas(); c.clear(_c("#14131c").toColor()); f1, f2 = fonte("Anton", mg * .46), fonte("Poppins", mg * .27)
    for k, (t, tag) in enumerate(K):
        im = P(t, limpo=f.partes)
        if f.partes: im = com_caixas(f, im, t, P.W, P.H, P.T.grupos())
        x, y = 8 + (k % cols) * (P.W + 8), 8 + (k // cols) * (P.H + mg); c.drawImage(skia.Image.fromarray(np.dstack([im, np.full(im.shape[:2], 255, "u1")]), colorType=skia.kRGBA_8888_ColorType), x, y); w = 0
        if tag: c.drawString(tag, x + 2, y + P.H + mg * .46, f1, _t("#ffd23a")); w = f1.measureText(tag) + 8
        c.drawString(f"{t:.1f}s", x + 2 + w, y + P.H + mg * .42, f2, _t("#a9a6bd")); fa = next((v for cc in f.cenas for a, v, _, r0 in cc.falas if r0 is not None and cc.ini + r0 <= t < cc.ini + r0 + v.dur), None)
        if fa: s_ = f"{fa.quem}: {fa.texto}"; m = next((m for m in range(len(s_), 0, -1) if f2.measureText(s_[:m]) < P.W - 6), 1); c.drawString(s_[:m], x + 2, y + P.H + mg * .80, f2, _t("#ffffff"))
    b = np.empty((S.height(), S.width(), 4), "u1"); S.readPixels(skia.ImageInfo.Make(S.width(), S.height(), skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), b); _png(b[:, :, :3], arq); return arq
def elenco(f, arq, altura=620):
    """Ficha de cada personagem: frente, lado, costas e expressões."""
    from .filme import Filme; V = {}
    for c in f.cenas:
        for a in c.atores: V.setdefault(a.nome, a.f)
    F2 = Filme("elenco", "vertical", legenda=False); F2.W, F2.H = 620, 1000; L = []
    for n, fi in V.items():
        c = F2.cena(n, "dia", peso=False, ar=None); c.piso("calcada", "#b4bccb"); a = c.ator(fi, (0, 0), olha=(0, 5), base="parado"); a.sem_piscar = 1; h = a.h
        for g, e in ((-25, "sorriso"), (-90, "neutro"), (-180, "neutro")): c.plano(c.cam.corpo(a, g, 2, 24, fixo=False), dur=.3)
        for j, e in enumerate(("determinado", "raiva", "feliz", "susto", "triste", "maldade")): a.rosto(e, .9 + j * .3, .01); c.plano(c.cam.rosto(a, 22 if j % 2 else -22), dur=.3)
        L.append(n)
    F2.prepara(); P = Pintor(F2, altura, 3, letras=False); linhas = []
    for c in F2.cenas: linhas.append(np.concatenate([P(c.ini + i * .3 + .2) for i in range(9)], 1))
    im = np.concatenate(linhas, 0); S = skia.Surface(im.shape[1], im.shape[0]); k = S.getCanvas(); k.drawImage(skia.Image.fromarray(np.dstack([im, np.full(im.shape[:2], 255, "u1")]), colorType=skia.kRGBA_8888_ColorType), 0, 0); [(k.drawString(n.upper(), 18, i * P.H + 62, fonte("Anton", 54), _t("#0b0a14", 1, w=10)), k.drawString(n.upper(), 18, i * P.H + 62, fonte("Anton", 54), _t("#ffffff"))) for i, n in enumerate(L)]
    b = np.empty((S.height(), S.width(), 4), "u1"); S.readPixels(skia.ImageInfo.Make(S.width(), S.height(), skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), b); _png(b[:, :, :3], arq); return arq
# ---- corpo colorido por partes
def _caixas3(k, C, cx, W, H, cor_=None, larg=1.5, rot=False):
    """Desenha as hitbox como armação de arame por cima do quadro."""
    from .hitbox import CORES_PARTES, NOMES_PARTES
    for n, c, R, h in cx:
        V = [c + R @ (h * np.array(q)) for q in np.ndindex(2, 2, 2) for q in [np.array(q) * 2 - 1]]; X = [C.tela(v) for v in V]
        if min(x[2] for x in X) < .05: continue
        q = _t(cor_ or CORES_PARTES[n], .95, w=larg); [k.drawLine(X[i][0] * W, X[i][1] * H, X[j][0] * W, X[j][1] * H, q) for i in range(8) for j in range(i + 1, 8) if bin(i ^ j).count("1") == 1]
def com_caixas(f, im, t, W, H, G=None):
    """Quadro com as hitbox por cima e uma estrela vermelha onde o golpe encosta."""
    if G is not None: q = (G < 10) | (G >= 10 + 80 * len(f.onde(t)[0].atores)); im = im.copy(); im[q] = (im[q] @ (.3, .59, .11) * .28 + 168).astype('u1')[:, None]   # mundo apagado, corpo em destaque
    S = skia.Surface(W, H); k = S.getCanvas(); k.drawImage(skia.Image.fromarray(np.dstack([im, np.full(im.shape[:2], 255, "u1")]), colorType=skia.kRGBA_8888_ColorType), 0, 0); c, u = f.onde(t); p = c._p(u); tl = lim(u - p.f0, 0, p.dur); w = p.mundo(tl); C = c.camera(p, tl); C.asp = W / H
    for a in c.atores:
        if a.visivel(w): _caixas3(k, C, a.hitbox(w), W, H, "#ffffff", max(.8, H / 700))
    for g in c.golpes:
        if abs(g["t"] - w) < .07: x = C.tela(g["p"]); k.drawCircle(x[0] * W, x[1] * H, H * .016, _t("#ff1030", 1, w=H * .006)); k.drawCircle(x[0] * W, x[1] * H, H * .004, _t("#ff1030"))
    b = np.empty((H, W, 4), "u1"); S.readPixels(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), b); return b[:, :, :3].copy()
def partes(f, arq, altura=1150, nomes=None):
    """Ficha de montagem: cada parte do corpo de uma cor, com nome e seta, e as caixas de acerto (hitbox). Frente, lado, costas."""
    from .filme import Filme; from .hitbox import CORES_PARTES, NOMES_PARTES; V = {}; A = {}
    for c in f.cenas:
        for a in c.atores: V.setdefault(a.nome, a.f)
    V = {n: q for n, q in V.items() if not nomes or n in nomes}; F2 = Filme("partes", "vertical", legenda=False); F2.partes = True; F2.W, F2.H = 720, 1000
    for n, fi in V.items():
        c = F2.cena(n, "dia", peso=False, ar=None); c.piso("liso", "#c9ccd4"); a = A[n] = c.ator(fi, (0, 0), olha=(0, 5), base="parado"); a.sem_piscar = 1; X = pose("neutro", me=(-.34, .02, -.46), md=(.34, .02, -.46), fe=(-.05, 0, 0), fd=(.05, 0, 0)); a.acao(-9, 99, lambda u, X=X: X, 0, 0)
        for g in (0, -90, 180): c.plano(c.cam.corpo(a, g, 1.5, 24, fixo=True), dur=.3)
    F2.prepara(); P = Pintor(F2, altura, 4, letras=False); mg = int(altura * .16); W3 = P.W; S = skia.Surface(W3 * 4 - mg // 2, (P.H + 20) * len(V)); k = S.getCanvas(); k.clear(_c("#f2f2f4").toColor()); ft, fn = fonte("Anton", altura * .021), fonte("Anton", altura * .05)
    for z, c in enumerate(F2.cenas):
        a = A[list(V)[z]]; y0 = z * (P.H + 20)
        for j, x0 in enumerate((0, W3, 2 * W3 - mg // 3, 3 * W3 - mg)):
            im = P(c.ini + min(j, 2) * .3 + .2) if j < 3 else P(c.ini + .2); p_ = c.planos[j if j < 3 else 0]; C = c.camera(p_, .2); C.asp = P.W / P.H; G = P.T.grupos(); im = im.copy(); q = (G < 10) | (G >= 90); im[q] = (242, 242, 244); k.save(); k.translate(x0 + (mg // 3 if j else 0), y0); k.drawImage(skia.Image.fromarray(np.dstack([im, np.where(q, 0, 255).astype("u1")]), colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType), 0, 0); cx = a.hitbox(c.planos[j if j < 3 else 0].mundo(.2))
            if j == 3: _caixas3(k, C, cx, P.W, P.H, "#16141f", 1.6)
            if j in (0, 2):
                E = {-1: [], 1: []}
                for n, ce, R, h in cx:
                    x, y, _ = C.tela(ce)
                    if n in ("cabeca", "pescoco", "peito", "barriga", "quadril"):
                        if j == 0: E[1 if n in ("cabeca", "peito", "quadril") else -1].append((y * P.H, x * P.W, n))
                    else: E[-1 if x < .5 else 1].append((y * P.H, x * P.W, n))
                for l, L in E.items():
                    L.sort(); ys = [q[0] for q in L]; al = altura * .034
                    for i in range(1, len(ys)): ys[i] = max(ys[i], ys[i - 1] + al)
                    for (y, x, n), yy in zip(L, ys):
                        b = n.rstrip("DE"); s_ = NOMES_PARTES[b] + (" DIR." if n.endswith("D") else " ESQ." if n.endswith("E") and n != b else ""); s_ = NOMES_PARTES[n] if n in NOMES_PARTES else s_; w = ft.measureText(s_); bx = 8 if l < 0 else P.W - w - 20; k.drawLine(bx + (w + 12 if l < 0 else 0), yy, x, y, _t("#16141f", .9, w=1.4)); k.drawCircle(x, y, 4, _t("#16141f")); k.drawCircle(x, y, 2.4, _t("#ffffff")); k.drawRoundRect(skia.Rect.MakeXYWH(bx, yy - al * .44, w + 12, al * .88), 5, 5, _t(CORES_PARTES[n])); lu = np.dot(cor(CORES_PARTES[n])[:3], (.3, .59, .11)); k.drawString(s_, bx + 6, yy + altura * .0085, ft, _t("#16141f" if lu > .30 else "#ffffff"))
            k.restore()
        k.drawString(c.nome.upper(), 16, y0 + altura * .06, fn, _t("#16141f"))
    b = np.empty((S.height(), S.width(), 4), "u1"); S.readPixels(skia.ImageInfo.Make(S.width(), S.height(), skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), b); _png(b[:, :, :3], arq); return arq
# ---- MP4
def _assina(f, i0, i1, fps, *mais):
    """Impressão digital de um trecho: muda só se algo que aparece nele mudou."""
    import hashlib
    h = hashlib.sha1(repr(mais).encode())
    for i in sorted({i0, i1 - 1, *range(i0, i1, 5)}):
        t = i / fps; c, u = f.onde(t); p = c._p(u); w = p.mundo(lim(u - p.f0, 0, p.dur)); C = c.camera(p, lim(u - p.f0, 0, p.dur)); h.update(np.round(np.r_[C.p, C.alvo, C.fov], 4).tobytes()); h.update(np.round(c.ossos(w), 3).tobytes()); h.update(np.round(c.fx.em(w), 2).tobytes()); h.update(repr(c.clima_em(w)).encode()); h.update(repr([(x[0], x[1], x[2]) for x in f.textos if x[0] <= t < x[0] + x[1]]).encode()); [h.update(repr([(k, np.round(v, 2)) for k, v in a.expressao(w).items()]).encode()) for a in c.atores]; [h.update(f"{v.texto}{r}{v.dur}{np.round(v.tab[::9], 1).tolist()}".encode()) for a, v, _, r in c.falas if r is not None and r - .2 <= u < r + v.dur + .4]
        if not hasattr(c, "_sig"): q = hashlib.sha1(); [(q.update(m.v[::7].tobytes()), q.update(m.c[::11].tobytes()), q.update(m.m[::13].tobytes())) for m, _ in c.malhas]; [q.update(json.dumps(a.f, sort_keys=True, default=str).encode()) for a in c.atores]; c._sig = q.digest()
        h.update(c._sig); h.update(repr((sorted((k, v if isinstance(v, (int, float, str, bool, tuple, type(None))) else type(v).__name__) for k, v in p.k.items()), c.luz_fixa, np.asarray(getattr(p, 'oc', ())).tolist(), sorted(c.fx.escreve_tela(w).items(), key=lambda q: q[0]), [x for x in c.fx.ondas if x[0] <= w < x[0] + x[1]])).encode())
    return h.hexdigest()[:16]
def _motor():
    d = os.path.dirname(os.path.abspath(__file__)); import hashlib; h = hashlib.sha1(); [h.update(open(os.path.join(r, a), "rb").read()) for r, _, A in sorted(os.walk(d)) for a in sorted(A) if a.endswith((".frag", ".vert", ".glsl", ".py")) and a not in ("conferir.py", "pagina.py", "som.py", "blender.py", "timbre.py", "musica.py", "voz.py", "vitrine.py")]; return h.hexdigest()[:8]
def _ffcod(W, H, fps, saida, crf, rapido): return ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "veryfast" if rapido else "medium", "-crf", str(crf), "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-g", str(int(fps * 2)), "-bf", "2", saida]
def _obreiro(arq, fila, prontos, altura, sub, fps, crf, rapido, nucleos):
    os.environ["LP_NUM_THREADS"] = str(nucleos); os.environ["OMP_NUM_THREADS"] = os.environ["NUMBA_NUM_THREADS"] = str(nucleos)
    try:
        f = abre(arq); P = Pintor(f, altura, sub)
        while True:
            q = fila.get()
            if q is None: break
            k, i0, i1, sai = q; t0 = time.time(); pr = subprocess.Popen(_ffcod(P.W, P.H, fps, sai + ".tmp.mp4", crf, rapido), stdin=subprocess.PIPE)
            for i in range(i0, i1): pr.stdin.write(np.ascontiguousarray(P(i / fps, i)).tobytes())
            pr.stdin.close()
            if pr.wait(): raise RuntimeError("ffmpeg falhou")
            os.replace(sai + ".tmp.mp4", sai); prontos.put((k, i1 - i0, time.time() - t0))
    except BaseException as e:
        import traceback; prontos.put(("erro", "".join(traceback.format_exception(e))[-1800:], 0))
def mp4(pasta, saida, qualidade="final", fps=None, sub=None, obreiros=None, tempo_max=None, avisa=print, volumes=None, de=None, ate=None):
    """Renderiza em trechos. Se o tempo acabar (tempo_max em s), devolve False e, chamando de novo, continua."""
    t0 = time.time(); f = abre(pasta); f.prepara(avisa); d = f.pasta; fps = fps or (f.fps if qualidade not in ("rascunho",) else 12); altura = ALTURA[qualidade] if f.H >= f.W else {480: 300, 640: 360, 1280: 720, 1920: 1080}[ALTURA[qualidade]]; altura = altura if f.H != f.W else int(altura * .5625); sub = sub or dict(rascunho=2, previa=2, media=3, final=4)[qualidade]; rap = qualidade != "final"; crf = dict(rascunho=25, previa=22, media=20, final=19)[qualidade]
    n = int(math.ceil(f.dur * fps)); a0, a1 = int((de or 0) * fps), min(n, int(math.ceil((ate or f.dur) * fps))); td = os.path.join(d, ".trechos"); os.makedirs(td, exist_ok=True); mot = _motor(); cortes = sorted({a0, a1, *[c for c in (int(math.ceil(x.ini * fps)) for x in f.cenas) if a0 < c < a1]}); Q = []
    for a, b in zip(cortes, cortes[1:]): m = max(1, round((b - a) / (fps * 2))); e = np.linspace(a, b, m + 1).astype(int); Q += list(zip(e[:-1], e[1:]))
    T = []
    for k, (a, b) in enumerate(Q): T.append((k, int(a), int(b), os.path.join(td, f"{_assina(f, int(a), int(b), fps, mot, altura, sub, fps, crf, f.formato, f.leg, f.fonte, f.cores)}.mp4")))
    falta = [q for q in T if not os.path.exists(q[3])]; tot = sum(q[2] - q[1] for q in falta); avisa(f"  {n} quadros, {len(T)} trechos; já prontos {len(T) - len(falta)}, falta fazer {tot} quadros em {f.W * altura // f.H}x{altura}")
    if falta:
        nu = os.cpu_count() or 2; gb = os.sysconf('SC_PHYS_PAGES') * os.sysconf('SC_PAGE_SIZE') / 2 ** 30 if hasattr(os, 'sysconf') else 8; obreiros = min(obreiros or max(1, min(nu, int(gb / 2.2), 12)), len(falta)); cx = mp.get_context("spawn"); fila, pr = cx.Queue(), cx.Queue(); ps = [cx.Process(target=_obreiro, args=(f.fonte_py, fila, pr, altura, sub, fps, crf, rap, max(1, nu // obreiros)), daemon=True) for _ in range(obreiros)]; [p.start() for p in ps]; [fila.put(q) for q in falta]; [fila.put(None) for _ in ps]; fe, qd, tp, ult = 0, 0, time.time(), 0
        while fe < len(falta):
            try: r = pr.get(timeout=2)
            except Exception:
                if tempo_max and time.time() - t0 > tempo_max: [p.terminate() for p in ps]; avisa(f"  tempo esgotado: {fe} de {len(falta)} trechos novos guardados. Rode o mesmo comando de novo para continuar."); return False
                if not any(p.is_alive() for p in ps): raise SystemExit("O render parou sozinho (faltou memória?). Rode de novo: ele continua de onde parou.")
                continue
            if r[0] == "erro": [p.terminate() for p in ps]; raise SystemExit("Erro ao desenhar:\n" + r[1])
            fe += 1; qd += r[1]
            if time.time() - ult > 12 or fe == len(falta): ult = time.time(); g = (ult - tp) / max(qd, 1); avisa(f"  {qd}/{tot} quadros  ({1 / g:.1f} por segundo, faltam ~{(tot - qd) * g / 60:.1f} min)")
            if tempo_max and time.time() - t0 > tempo_max and fe < len(falta): [p.terminate() for p in ps]; avisa(f"  parei no tempo combinado: {fe} de {len(falta)} trechos novos guardados. Rode de novo para continuar."); return False
        [p.join(timeout=5) for p in ps]
    lst = os.path.join(td, "lista.txt"); open(lst, "w").write("".join(f"file '{q[3]}'\n" for q in T)); mudo = os.path.join(td, "mudo.mp4"); subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", mudo], check=True)
    from .som import mistura; from .voz import salvar
    vj = os.path.join(d, "volumes.json"); volumes = volumes or (json.load(open(vj)) if os.path.exists(vj) else None); Y, E, L = mistura(f, d, volumes, avisa); w = os.path.join(td, "som.wav"); salvar(w, Y[:, int(a0 / fps * 48000):int(a1 / fps * 48000)].T); subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mudo, "-i", w, "-c:v", "copy", "-c:a", "aac", "-aac_coder", "fast", "-b:a", "256k", "-shortest", "-movflags", "+faststart", "-metadata", f"title={f.nome}", saida], check=True)
    usados = {os.path.basename(q[3]) for q in T}; velhos = sorted((os.path.getmtime(os.path.join(td, a)), a) for a in os.listdir(td) if a.endswith(".mp4") and a not in usados and a != "mudo.mp4"); [os.remove(os.path.join(td, a)) for _, a in velhos[:-400]]
    if qualidade == "final" and a0 == 0 and a1 == n:   # cópia pequena para mandar no celular
        le = saida[:-4] + "-leve.mp4"; kb = int(lim(14.5 * 8192 / max(f.dur, 1) - 112, 500, 3500)); subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", saida, "-vf", "scale='if(gt(iw,ih),1280,720)':-2:flags=lanczos,hqdn3d=1.2:1:3:3", "-c:v", "libx264", "-preset", "medium", "-b:v", f"{kb}k", "-maxrate", f"{int(kb * 1.8)}k", "-bufsize", f"{kb * 3}k", "-pix_fmt", "yuv420p", "-c:a", "aac", "-aac_coder", "fast", "-b:a", "128k", "-movflags", "+faststart", le], check=True); avisa(f"  versão leve: {le} ({os.path.getsize(le) / 2 ** 20:.0f} MB)")
    return saida
