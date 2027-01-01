"""Rosto de anime desenhado a cada quadro (Skia): olhos, pálpebras, sobrancelhas, boca que fala, rubor, suor, lágrima, machucado e brilho de poder."""
import skia
from .base import *
N = 768; M2P = N / .34   # o rosto cobre 34 cm
X = lambda x: N / 2 + x * M2P
Y = lambda z: N * .47 - z * M2P
# olho (abertura), sob (altura da sobrancelha), ang (+ = brava), sor (sorriso), ab (boca aberta), lar (largura da boca), ruga, rub, ex: extras
EXPR = dict(neutro=dict(), determinado=dict(olho=.86, ang=.55, sob=-.25, sor=-.05), serio=dict(olho=.72, ang=.3, sob=-.3, sor=-.15), raiva=dict(olho=.8, ang=1.0, sob=-.5, sor=-.55, ab=.12, lar=1.1, dentes=1), furia=dict(olho=1.0, ang=1.25, sob=-.35, sor=-.5, ab=.75, lar=1.25, dentes=1, iris=.72, veia=1),
    feliz=dict(olho=.95, sob=.25, sor=.9, ab=.18, lar=1.1, rub=.35), riso=dict(olho=.0, arco=1, sob=.4, sor=1.0, ab=.7, lar=1.2, rub=.5), sorriso=dict(olho=.9, sob=.1, sor=.75), deboche=dict(olho=.55, ang=.35, sob=.1, sor=.55, torto=1, lar=.9), triste=dict(olho=.68, ang=-.75, sob=.15, sor=-.7, brilhoagua=1), choro=dict(olho=.45, ang=-.9, sob=.2, sor=-.8, ab=.45, lagrima=1, brilhoagua=1),
    susto=dict(olho=1.22, sob=.75, ang=-.15, sor=-.15, ab=.55, lar=.7, iris=.68, suor=1), medo=dict(olho=1.15, sob=.45, ang=-.8, sor=-.5, ab=.25, lar=1.0, iris=.62, suor=1, treme=1, dentes=1), dor=dict(olho=.0, fecha=1, ang=.7, sob=-.35, sor=-.6, ab=.4, lar=1.15, dentes=1), cansado=dict(olho=.48, ang=-.25, sob=-.1, sor=-.2, suor=1), vazio=dict(olho=.7, sob=0, sor=0, iris=.9, semluz=1), sombrio=dict(olho=.62, ang=.6, sob=-.4, sor=.15, sombra=1),
    maldade=dict(olho=.78, ang=.8, sob=-.1, sor=.95, ab=.28, lar=1.35, dentes=1, sombra=.6, iris=.75), surpreso=dict(olho=1.1, sob=.6, ab=.3, lar=.55), pensando=dict(olho=.75, sob=.2, ang=.1, sor=-.1, torto=1, olhar=(.5, .5)), vergonha=dict(olho=.8, ang=-.45, sob=.2, sor=-.1, rub=1.0, ab=.08, lar=.6), sono=dict(olho=.22, sob=.05, ang=-.2, sor=-.05), grito=dict(olho=1.0, ang=.9, sob=-.1, ab=1.0, lar=1.15, dentes=1, iris=.8), poder=dict(olho=.95, ang=.85, sob=-.3, ab=.2, dentes=1, lar=1.1, brilha=1))
BASE = dict(olho=1.0, sob=0.0, ang=0.0, sor=0.0, ab=0.0, lar=1.0, iris=1.0, rub=0.0, dentes=0.0, sombra=0.0, suor=0.0, lagrima=0.0, arco=0.0, fecha=0.0, veia=0.0, brilha=0.0, semluz=0.0, brilhoagua=0.0, torto=0.0, treme=0.0, olhar=(0.0, 0.0), ferida=0.0, bico=0.0)
def expr(nome, **k): e = dict(BASE); e.update(EXPR[nome] if isinstance(nome, str) else nome); e.update(k); return e
def mistura(a, b, t): return {k: (tuple(mix(x, y, t) for x, y in zip(a[k], b[k])) if k == "olhar" else mix(a[k], b[k], t)) for k in BASE}
def _c(c, a=1.0, f=1.0): r = cor(c); return skia.Color4f(min(1, r[0] * f), min(1, r[1] * f), min(1, r[2] * f), a)
def _t(c, a=1.0, f=1.0, w=0, borra=0):
    p = skia.Paint(AntiAlias=True, Color4f=_c(c, a, f))
    if w: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w); p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    if borra: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, borra))
    return p
def _curva(ps):
    """Caminho suave pelos pontos (Catmull-Rom)."""
    p = skia.Path(); p.moveTo(*ps[0]); q = [ps[0], *ps, ps[-1]]
    for i in range(1, len(q) - 2): a, b, c, d = q[i - 1], q[i], q[i + 1], q[i + 2]; p.cubicTo(b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6, c[0] - (d[0] - b[0]) / 6, c[1] - (d[1] - b[1]) / 6, c[0], c[1])
    return p
def _pincel(c, ps, ws, pt):
    """Traço com espessura que varia."""
    P = np.array(ps, float); t = np.linspace(0, len(P) - 1, 26); Q = np.array([spline(u, [(i, p) for i, p in enumerate(P)]) for u in t]); W = np.interp(t, np.linspace(0, len(P) - 1, len(ws)), ws); T = np.gradient(Q, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-6); n = np.stack([-T[:, 1], T[:, 0]], 1) * W[:, None] / 2; p = skia.Path(); V = np.concatenate([Q + n, (Q - n)[::-1]]); p.addPoly([skia.Point(*map(float, v)) for v in V], True); c.drawPath(p, pt)
# tipos de olho: (largura, altura de cima, altura de baixo, inclinação, quina externa, cílio, tamanho da íris)
OLHOS = dict(heroi=(.078, .040, .024, .006, .25, 1.0, 1.0), doce=(.080, .050, .033, .001, .55, 1.15, 1.16), severo=(.080, .027, .016, .011, .1, .95, .82), calmo=(.078, .034, .021, .0, .3, .9, .96), crianca=(.084, .054, .037, -.002, .65, .85, 1.24), felino=(.084, .039, .020, .017, .05, 1.25, .95), cansado=(.078, .029, .022, -.006, .3, 1.1, .92))
def rosto(F, e, t=0.0):
    """F: ficha do rosto; e: estado (expr). Devolve (cor RGBA, brilho RGBA ou None)."""
    S = skia.Surface(N, N); c = S.getCanvas(); c.clear(0); G = skia.Surface(N, N) if (e["brilha"] > .02 or F.get("brilha")) else None; tipo = F.get("olho", "heroi"); co = F.get("cor_olho", "#2f7fd6"); pele = cor(F.get("pele", "pele2")); sob = F.get("cor_sob") or F.get("cor_cabelo") or "#22202a"; esc = tuple(x * .42 for x in pele); tr = tuple(x * .25 + y for x, y in zip(pele, (.03, .01, .03)))
    L, Hc, Hb, inc, qe, cil, ir = OLHOS.get(tipo, OLHOS["heroi"]); k = F.get("tam_olho", 1.0); L, Hc, Hb = L * k, Hc * k, Hb * k; dx = F.get("dist_olho", .067); z0 = F.get("alt_olho", -.022); tre = math.sin(t * 61) * .0012 * e["treme"]
    if e["rub"] > .02 or F.get("rubor"):
        r = max(e["rub"], F.get("rubor", 0))
        for s in (-1, 1): c.drawOval(skia.Rect.MakeXYWH(X(s * .092) - 68, Y(-.078) - 30, 136, 62), _t("#ff5a6a", .42 * r, borra=20)); [c.drawLine(X(s * .092) + i * 20 - 6, Y(-.074) + 9, X(s * .092) + i * 20 + 6, Y(-.074) - 11, _t("#e0394f", .5 * r, w=4)) for i in (-1, 0, 1)]
    if F.get("sardas"): [c.drawCircle(X(s * (.075 + .012 * i)) + (j % 2) * 9, Y(-.07 - .009 * j), 3.6, _t(esc, .5)) for s in (-1, 1) for i in range(3) for j in range(2)]
    # nariz
    nz = Y(-.072); c.drawPath(_curva([(X(.004), nz - 16), (X(.008), nz - 3), (X(-.001), nz + 2)]), _t(esc, .75, w=4.5)); 
    for s, lado in ((-1, 0), (1, 1)):
        c.save(); ox, oy = X(s * dx + tre), Y(z0); ab = e["olho"] if not isinstance(e["olho"], tuple) else e["olho"][lado]; W = L * M2P / 2; top = Hc * M2P * min(ab, 1.3); bot = Hb * M2P * (.55 + .45 * min(1, ab + .2)); ic = inc * M2P; d = lambda u: s * u * W   # u: -1 canto de dentro, 1 canto de fora
        if ab < .1 or e["arco"] > .5:   # fechado
            arc = e["arco"]; y = lambda u: oy + (-18 * arc + 17 * (1 - arc)) * (1 - u * u) + (10 * arc) - ic * u * .6
            if e["fecha"] > .5: _pincel(c, [(ox + d(-.9), oy - 8), (ox + d(.55), oy + 9), (ox + d(1.0), oy + 3)], [5, 15, 3], _t(tr)); _pincel(c, [(ox + d(-.9), oy + 24), (ox + d(.4), oy + 11)], [4, 9, 3], _t(tr, .9))
            else: _pincel(c, [(ox + d(u), y(u)) for u in (-1, -.5, 0, .5, 1.08)], [5, 13, 16, 14, 5], _t(tr)); 
            if cil > 1 and e["fecha"] < .5: [_pincel(c, [(ox + d(.72 + .18 * i), y(.72 + .18 * i)), (ox + d(.98 + .22 * i), y(.9) + 15 - 7 * i)], [7, 2], _t(tr)) for i in range(2)]
        else:
            ang = e["ang"]; corta = max(0, ang) * top * .42   # sobrancelha brava corta a pálpebra por dentro
            C = [(-1.0, oy + 9 - ic * -.7), (-.72, oy - top * .66 + corta), (-.15, oy - top * 1.02 + corta * .55), (.45, oy - top * .96 - ic * .5), (.86, oy - top * .52 - ic * .9), (1.06, oy - 3 - ic * 1.1)]; B = [(1.06, oy - 3 - ic * 1.1), (.74, oy + bot * (.55 + .2 * qe) - ic * .4), (.1, oy + bot), (-.6, oy + bot * .74), (-1.0, oy + 9 + ic * .7)]
            if ang < -.2: C[3] = (C[3][0], C[3][1] + top * .16 * -ang); C[4] = (C[4][0], C[4][1] + top * .26 * -ang)
            cs, bs = [(ox + d(u), y) for u, y in C], [(ox + d(u), y) for u, y in B]; p = _curva(cs); p.addPath(_curva(bs), skia.Path.AddPathMode.kExtend_AddPathMode); p.close(); c.drawPath(p, _t(F.get("esclera", "#fbfaf7"))); c.save(); c.clipPath(p, skia.ClipOp.kIntersect, True)
            ri = .0245 * ir * k * e["iris"] * M2P; ry_ = ri * 1.22; gx, gy = e["olhar"]; ix, iy = ox + d(-.04) + gx * W * .5, oy - top * .14 - gy * 20
            c0 = cor(co if not isinstance(co, (list, tuple)) or len(co) == 3 else co[lado]); g = skia.GradientShader.MakeLinear([skia.Point(ix, iy - ry_), skia.Point(ix, iy + ry_)], [_c(c0, 1, .26).toColor(), _c(c0, 1, .85).toColor(), _c(tuple(min(1, x * 1.15 + .22) for x in c0)).toColor()], [0, .55, 1]); el = skia.Rect.MakeLTRB(ix - ri, iy - ry_, ix + ri, iy + ry_); pt = skia.Paint(AntiAlias=True, Shader=g); c.drawOval(el, pt)
            if F.get("pupila") == "fenda": c.drawOval(skia.Rect.MakeLTRB(ix - ri * .2, iy - ry_ * .8, ix + ri * .2, iy + ry_ * .8), _t("#08060c"))
            elif F.get("pupila") == "anel": c.drawOval(el.makeInset(ri * .42, ry_ * .42), _t(c0, 1, 1.7, w=5)); c.drawCircle(ix, iy, ri * .16, _t("#08060c"))
            else: c.drawOval(skia.Rect.MakeLTRB(ix - ri * .46, iy - ry_ * .5, ix + ri * .46, iy + ry_ * .46), _t(tuple(x * .12 for x in c0)))
            c.drawOval(el, _t(tuple(x * .18 for x in c0), 1, w=6)); c.drawPath(_curva([(x, y + top * .20 + 9) for x, y in cs]), _t("#2a2050", .30, w=top * .42))
            if e["semluz"] < .5:
                c.drawOval(skia.Rect.MakeXYWH(ix - ri * .72, iy - ry_ * .74, ri * .72, ry_ * .58), _t("#ffffff", .97)); c.drawCircle(ix + ri * .44, iy + ry_ * .42, ri * .17, _t("#ffffff", .9))
                if e["brilhoagua"] > .1: [c.drawCircle(ix + ri * a, iy + ry_ * b + math.sin(t * 9 + a * 9) * 3, ri * r, _t("#ffffff", .85)) for a, b, r in ((-.3, .62, .2), (.2, .74, .14), (.5, -.3, .12))]
            c.restore()
            if G is not None:
                q = max(e["brilha"], 1.0 if F.get("brilha") else 0); gc = G.getCanvas(); gc.save(); gc.clipPath(p, skia.ClipOp.kIntersect, True); gc.drawOval(el.makeOutset(3, 3), _t(c0, q)); gc.drawOval(el.makeInset(ri * .35, ry_ * .35), _t(tuple(min(1, x + .5) for x in c0), q)); gc.restore(); gc.drawPath(_curva([cs[-1], (ox + d(1.35), oy - 26 - ic), (ox + d(1.75), oy - 62 - ic)]), _t(c0, .55 * q, w=6, borra=5))
            _pincel(c, cs + [(ox + d(1.20), oy + 1 - ic * 1.5)], [6, 15 * cil, 18 * cil, 19 * cil, 20 * cil, 15, 3], _t(tr)); _pincel(c, bs[:4], [9, 5, 3.5, 2], _t(tr, .85))
            if cil > 1.0: [_pincel(c, [(ox + d(u), oy - top * v - ic), (ox + d(u + .2), oy - top * v - 17 - 5 * i - ic)], [10, 2], _t(tr)) for i, (u, v) in enumerate(((.98, .12), (.84, .5), (.62, .84)))]
            c.drawPath(_curva([(ox + d(-.55), oy - top * .92 - 19 + corta), (ox + d(.1), oy - top - 25 + corta * .3), (ox + d(.75), oy - top * .78 - 21 - ic)]), _t(esc, .55, w=3.5))
        # sobrancelha
        h = e["sob"]; a = e["ang"] + (.0 if not (e["torto"] and s > 0) else -.5); g_ = F.get("sob_g", 1.0); by = oy - Hc * M2P - 36 - h * 30 - (16 if e["torto"] and s > 0 else 0); _pincel(c, [(ox + d(-.98), by + a * 26 + 5), (ox + d(-.2), by - 9 + a * 5), (ox + d(.5), by - 10 - a * 7), (ox + d(1.14), by + 11 - a * 9)], [17 * g_, 19 * g_, 13 * g_, 3], _t(sob)); c.restore()
    # boca
    ms, ab, lw = e["sor"], e["ab"], e["lar"] * F.get("boca", 1.0) * .026 * M2P; mx, my = X(.004 * e["torto"]), Y(-.108); to = e["torto"] * 10
    if ab < .05: _pincel(c, [(mx - lw, my - ms * 13 + to * .6), (mx - lw * .4, my + ms * 4), (mx + lw * .4, my + ms * 4), (mx + lw, my - ms * 13 - to)], [3, 7, 7, 3.5], _t(tr)); c.drawLine(mx - 9, my + 24, mx + 9, my + 24, _t(esc, .35, w=4))
    else:
        bi = e["bico"]; lw2 = lw * (1 - .45 * bi); hh = ab * .047 * M2P * (1 + .15 * bi); cy = my - ms * 13; up = [(mx - lw2, cy + to * .4), (mx - lw2 * .5, my - hh * .26 - ms * 2), (mx, my - hh * .30), (mx + lw2 * .5, my - hh * .26 - ms * 2), (mx + lw2, cy - to * .5)]; dn = [(mx + lw2, cy - to * .5), (mx + lw2 * .66, my + hh * .66), (mx, my + hh), (mx - lw2 * .66, my + hh * .66), (mx - lw2, cy + to * .4)]; p = _curva(up); p.addPath(_curva(dn), skia.Path.AddPathMode.kExtend_AddPathMode); p.close(); c.drawPath(p, _t("#5a1420")); c.save(); c.clipPath(p, skia.ClipOp.kIntersect, True)
        c.drawOval(skia.Rect.MakeLTRB(mx - lw2 * .62, my + hh * .42, mx + lw2 * .62, my + hh * 1.5), _t("#e0606a"))
        if ab > .1 or e["dentes"]: h_ = max(7, hh * (.24 if not e["dentes"] else .34)); c.drawPath(_curva([(x, y + h_ * .3) for x, y in up]), _t("#fdfbf6", 1, w=h_ * 1.5))
        if e["dentes"] > .5: c.drawPath(_curva([(x, y - h_ * .25) for x, y in dn]), _t("#fdfbf6", 1, w=h_ * 1.2)); [c.drawLine(mx + i * lw2 * .3, my - hh, mx + i * lw2 * .3, my + hh * 1.2, _t("#b9a9a6", .55, w=2)) for i in range(-3, 4)] if ab < .5 else None
        if F.get("presas"): [c.drawPath(_curva([(mx + s * lw2 * .5 - 8, my - hh * .26), (mx + s * lw2 * .5, my + hh * .2 + 10), (mx + s * lw2 * .5 + 8, my - hh * .26)]), _t("#ffffff")) for s in (-1, 1)]
        c.restore(); c.drawPath(p, _t(tr, 1, w=5.5))
    if F.get("barba"): _barba(c, F, sob)
    if F.get("cicatriz"): x = X(.075 * (1 if F["cicatriz"] != "e" else -1)); _pincel(c, [(x + 16, Y(.045)), (x, Y(-.02)), (x - 13, Y(-.085))], [2, 9, 2], _t(tuple(min(1, a * .74 + .05) for a in pele))); 
    if F.get("marca"): [_pincel(c, [(X(s * .125), Y(-.055 - .017 * i)), (X(s * .078), Y(-.062 - .012 * i))], [3, 13, 2], _t(F["marca"])) for s in (-1, 1) for i in range(2)]; 
    if F.get("marca") and G is not None: [_pincel(G.getCanvas(), [(X(s * .125), Y(-.055 - .017 * i)), (X(s * .078), Y(-.062 - .012 * i))], [3, 13, 2], _t(F["marca"])) for s in (-1, 1) for i in range(2)]
    if e["ferida"] > .05: q = e["ferida"]; [c.drawLine(X(a), Y(b), X(a + .022), Y(b - .012 + .006 * i), _t("#b0202c", .85 * q, w=6)) for i, (a, b) in enumerate(((.072, -.058), (.082, -.07), (-.1, .06)))]; c.drawCircle(X(-.088), Y(-.085), 30, _t("#6a2a5a", .28 * q, borra=12)); _pincel(c, [(X(.026), Y(-.118)), (X(.029), Y(-.142))], [7, 3], _t("#a01824", q))
    if e["suor"] > .1: y = (t * .35) % 1; c.drawPath(_gota(X(.118), Y(.062 - y * .05), 15), _t("#bfe6ff", .9 * e["suor"])); c.drawPath(_gota(X(.118), Y(.062 - y * .05), 15), _t("#4a88b8", .8, w=3))
    if e["lagrima"] > .1:
        for s in (-1, 1): _pincel(c, [(X(s * dx), Y(z0 - .022)), (X(s * (dx + .01)), Y(-.09)), (X(s * (dx + .002)), Y(-.15))], [20, 25, 15], _t("#9fdcff", .75 * e["lagrima"])); y = (t * .9 + s * .2) % 1; c.drawPath(_gota(X(s * (dx + .005)), Y(-.05 - y * .1), 13), _t("#ffffff", .9))
    if e["veia"] > .5: x, y = X(.112), Y(.098); [c.drawPath(_curva([(x + a * 6, y + b * 24), (x + a * 9, y + b * 9), (x + a * 25, y + b * 6)]), _t("#c02030", .9, w=6)) for a in (-1, 1) for b in (-1, 1)]
    if e["sombra"] > .02:
        g = skia.GradientShader.MakeLinear([skia.Point(0, Y(.13)), skia.Point(0, Y(-.06))], [_c("#140a24", .92 * e["sombra"]).toColor(), _c("#140a24", .74 * e["sombra"]).toColor(), _c("#140a24", 0).toColor()], [0, .62, 1]); pt = skia.Paint(AntiAlias=True, Shader=g, BlendMode=skia.BlendMode.kSrcOver); c.drawRect(skia.Rect.MakeWH(N, N), pt); [c.drawLine(X(-.12 + .02 * i), Y(.03), X(-.12 + .02 * i), Y(-.045 - .02 * (i % 3)), _t("#140a24", .35 * e["sombra"], w=5)) for i in range(13)]
    return _px(S), (_px(G) if G is not None else None)
def _px(S): b = np.empty((N, N, 4), 'u1'); S.readPixels(skia.ImageInfo.Make(N, N, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), b); return b
def _gota(x, y, r): p = skia.Path(); p.moveTo(x, y - r * 1.9); p.cubicTo(x + r * .4, y - r, x + r, y - r * .3, x + r, y + r * .2); p.arcTo(skia.Rect.MakeLTRB(x - r, y - r * .8, x + r, y + r * 1.2), 0, 180, False); p.cubicTo(x - r, y - r * .3, x - r * .4, y - r, x, y - r * 1.9); return p
def _barba(c, F, co):
    b = F["barba"]; my = Y(-.108)
    if b in ("bigode", "cheia"): [_pincel(c, [(X(0), my - 21), (X(s * .025), my - 25), (X(s * .05), my - 5)], [13, 17, 3], _t(co)) for s in (-1, 1)]
    if b in ("rala", "cheia"): a = .35 if b == "rala" else .92; p = _curva([(X(-.135), Y(-.04)), (X(-.10), Y(-.12)), (X(0), Y(-.175)), (X(.10), Y(-.12)), (X(.135), Y(-.04)), (X(.088), Y(-.088)), (X(.045), Y(-.128)), (X(0), Y(-.133)), (X(-.045), Y(-.128)), (X(-.088), Y(-.088)), (X(-.135), Y(-.04))]); c.drawPath(p, _t(co, a, borra=5))
    if b == "cavanhaque": _pincel(c, [(X(0), my + 27), (X(0), Y(-.165))], [30, 44, 12], _t(co))
# ---- figuras chapadas: emblema, placa, cartaz
def emblema(nome, co="#ffffff", fundo=None):
    S = skia.Surface(N, N); c = S.getCanvas(); c.clear(0); m = N / 2
    if fundo: c.drawRect(skia.Rect.MakeWH(N, N), _t(fundo))
    p = skia.Path()
    def pol(ps): p.addPoly([skia.Point(m + x * m * .8, m - y * m * .8) for x, y in ps], True)
    if nome == "raio": pol([(.2, 1), (-.55, -.05), (-.05, -.05), (-.25, -1), (.55, .2), (.05, .2)])
    elif nome == "estrela": pol([(math.sin(i * PI / 5) * (1 if i % 2 == 0 else .42), math.cos(i * PI / 5) * (1 if i % 2 == 0 else .42)) for i in range(10)])
    elif nome == "chama": p = _curva([(m, m * .15), (m * 1.5, m * .9), (m * 1.55, m * 1.5), (m, m * 1.85), (m * .45, m * 1.5), (m * .55, m), (m * .8, m * 1.15), (m, m * .15)])
    elif nome == "lua": p.addCircle(m, m, m * .75); q = skia.Path(); q.addCircle(m * 1.35, m * .8, m * .62); p = skia.Op(p, q, skia.PathOp.kDifference_PathOp)
    elif nome == "circulo": p.addCircle(m, m, m * .75); p.addCircle(m, m, m * .5); p.setFillType(skia.PathFillType.kEvenOdd)
    elif nome == "garra": [pol([(-.7 + .5 * i, .9), (-.5 + .5 * i, .9), (-.1 + .5 * i - .35, -.9)]) for i in range(3)]
    elif nome == "coracao": p = _curva([(m, m * 1.7), (m * .25, m * .95), (m * .55, m * .4), (m, m * .75), (m * 1.45, m * .4), (m * 1.75, m * .95), (m, m * 1.7)])
    elif nome == "caveira": p.addOval(skia.Rect.MakeLTRB(m * .4, m * .25, m * 1.6, m * 1.35)); p.addRect(skia.Rect.MakeLTRB(m * .7, m * 1.2, m * 1.3, m * 1.65)); q = skia.Path(); [q.addCircle(m * x, m * .85, m * .2) for x in (.75, 1.25)]; p = skia.Op(p, q, skia.PathOp.kDifference_PathOp)
    else: return texto(nome, co, fundo)
    c.drawPath(p, _t(co)); return _px(S)
def fonte(nome="Anton", t=100):
    d = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "fontes"); a = [f for f in sorted(os.listdir(d)) if f.lower().startswith(nome.lower()) and f.endswith((".ttf", ".otf"))] if os.path.isdir(d) else []
    return skia.Font(skia.Typeface.MakeFromFile(os.path.join(d, a[0])) if a else skia.Typeface(""), t)
def texto(s, co="#ffffff", fundo=None, nome="Anton", borda=None, prop=1.0):
    """Placa ou letreiro: o texto preenche o quadro. prop = largura/altura de onde vai ser colado."""
    S = skia.Surface(N, N); c = S.getCanvas(); c.clear(_c(fundo).toColor() if fundo else 0); ls = s.split("\n"); f = fonte(nome, 100); w = max(f.measureText(l) for l in ls); k = min(N * .86 * prop / w, N * .8 / (len(ls) * 105)) if w else 1; c.scale(1 / prop, 1)
    for i, l in enumerate(ls):
        f.setSize(100 * k); x = N * prop / 2 - f.measureText(l) / 2; y = N / 2 + (i - (len(ls) - 1) / 2) * 112 * k + 37 * k
        if borda: c.drawString(l, x, y, f, _t(borda, 1, w=16 * k))
        c.drawString(l, x, y, f, _t(co))
    return _px(S)
