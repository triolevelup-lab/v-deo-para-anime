"""Acessórios e pintura dos bonecos: cada peça é medida no corpo de verdade (com roupa e cabelo), então serve em qualquer molde e tamanho."""
import math, numpy as np
from .base import *
from .malha import *
from .corpo import O, OS, espada, _rosca, Personagem
from . import sculta as SC
TIPOS = ("cinto", "faixa", "capa", "cachecol", "ombreira", "bandana", "oculos", "tapa_olho", "visor", "mascara", "bone", "chapeu", "coroa", "fones", "orelhas", "capacete", "mochila", "espada_costas", "asas", "rabo_animal", "brinco")
# meia-largura de cada parte do herói antigo, para quem as armaduras foram modeladas
REF = dict(peito=(.203, .111), barriga=(.140, .108), quadril=(.157, .105), pescoco=(.078, .062), braco=(.061, .056), antebraco=(.046, .044), coxa=(.082, .087), canela=(.059, .070), pe=(.049, .073), ponta=(.049, .073), mao=(.087, .040))
def _vs(P, cabelo=False, so=None):
    """Vértices em pose T, sem braços: corpo com roupa (ou só cabeça com cabelo)."""
    L = [P.m.v[a:b] for t, (a, b) in P.fx.items() if (t in so if so else ((t.startswith("cabelo") or t == "face") if cabelo else t in ("pele", "cima", "baixo", "acess")))]; return np.concatenate(L) if L else np.zeros((0, 3))
def anel(P, z, n=28, folga=.006, cabelo=False, alt=.022, xm=None, so=None, pct=97):
    """Contorno fechado do corpo na altura z: (n,3)."""
    V = _vs(P, cabelo, so); V = V[np.abs(V[:, 2] - z) < alt]; V = V[np.abs(V[:, 0]) < (xm or P.md.x_ombro * 1.02)] if not cabelo else V
    if len(V) < 12: raise SystemExit(f"{P.nome}: não achei corpo na altura {z:.2f} para prender o acessório")
    c = np.array([0, (np.percentile(V[:, 1], 98) + np.percentile(V[:, 1], 2)) / 2]); q = V[:, :2] - c; an, r = np.arctan2(q[:, 1], q[:, 0]), np.hypot(q[:, 0], q[:, 1]); A = np.linspace(-PI, PI, n + 1)[:-1]; R = np.zeros(n)
    for i, a in enumerate(A): d = np.abs((an - a + PI) % (2 * PI) - PI); k = d < .24; R[i] = np.percentile(r[k], pct) if k.sum() > 2 else np.nan
    if np.isnan(R).any(): k = ~np.isnan(R); R = np.interp(np.arange(n), np.arange(n)[k], R[k], period=n)
    for _ in range(2): R = np.maximum(R, (np.roll(R, 1) + np.roll(R, -1)) / 2) * .5 + (np.roll(R, 1) + R + np.roll(R, -1)) / 6
    R = (R + R[(n // 2 - np.arange(n)) % n]) / 2 + folga; return np.stack([c[0] + np.cos(A) * R, c[1] + np.sin(A) * R, np.full(n, z)], 1)   # igual dos dois lados
def em(C, x=None, ang=None):
    """Ponto do contorno na direção ang (graus; 90 = frente, -90 = costas)."""
    A = np.arctan2(C[:, 1] - C[:, 1].mean(), C[:, 0]); d = np.abs((A - math.radians(ang) + PI) % (2 * PI) - PI); i = np.argsort(d)[:2]; w = d[i][::-1] + 1e-6; return (C[i] * (w / w.sum())[:, None]).sum(0)
def topo(P, x, y, r=.022): V = _vs(P, True); k = np.hypot(V[:, 0] - x, V[:, 1] - y) < r; return float(V[k, 2].max()) if k.any() else P.md.z_cab + .1
def _aperta(P, z, C, teto):
    """Cabelo que furaria o chapéu entra para dentro dele."""
    c = C[:, :2].mean(0); A = np.arctan2(C[:, 1] - c[1], C[:, 0] - c[0]); o = np.argsort(A); R = np.hypot(C[:, 0] - c[0], C[:, 1] - c[1]) * .93
    for t, (a, b) in P.fx.items():
        if not t.startswith("cabelo") and t != "costas": continue
        v = P.m.v[a:b]; k = v[:, 2] > z - .01; q = v[k, :2] - c; r = np.hypot(q[:, 0], q[:, 1]); h = np.clip((v[k, 2] - z) / max(teto - z, .01), 0, 1); lm = np.interp(np.arctan2(q[:, 1], q[:, 0]), A[o], R[o], period=2 * PI) * np.sqrt(np.clip(1 - h ** 2.4, .02, 1)); e = np.minimum(1, lm / np.maximum(r, 1e-6)); v[k, :2] = c + q * e[:, None]; v[k, 2] = np.minimum(v[k, 2], teto - .012); P.m.v[a:b] = v
def extra(P, e):
    e = dict(tipo=e) if isinstance(e, str) else dict(e); t, c, c2 = e["tipo"], e.get("cor", "vermelho"), e.get("cor2"); md, k = P.md, P.md.k; z, zp, cb = md.z_coxa, md.z_pesc, md.k["cabeca"]; cab, H = O["cabeca"], md.P[O["cabeca"]]
    if t not in TIPOS: raise SystemExit(f'{P.nome}: não existe o acessório "{t}". Use: {", ".join(TIPOS)}')
    por = P.por; rosca = lambda C, r, alt, cc, mat, g, osso, aux=0.0, **q: por(_rosca(C, r, alt, c=cc, mat=mat, aux=aux, osso=osso, **q), g); ol = P.olho0; ye = lambda x: float(max((v[1] for v in P.m.v[P.fx["face"][0]:P.fx["face"][1]] if abs(v[0] - x) < .012 and abs(v[2] - ol["D"][2]) < .03), default=.08))
    if t in ("cinto", "faixa"):
        zz = z + e.get("z", .085); C = anel(P, zz, folga=.008); rosca(C, .008 if t == "cinto" else .010, .020 if t == "cinto" else .030, c, "couro" if t == "cinto" else "tecido", 43, O["quadril"]); f = em(C, ang=90)
        if t == "cinto": por(caixa((.048, .014, .042), f + [0, .010, 0], .006, c=c2 or "dourado", mat="metal", aux=.2, osso=O["quadril"]), 44)
        else: q = em(C, ang=40); P._painel("faixa", [q + [-.022, .012, 0], q + [.026, .008, 0]], .34, 5, c, 44, "quadril")
    elif t == "capa":
        zz = md.z_ombro + .012; C = anel(P, zz, folga=.016, xm=md.x_ombro * 1.15); A = e.get("abertura", 42); T = np.array([em(C, ang=a) for a in np.linspace(A, -180 - A, 9)]); a_ = np.linspace(-1, 1, 9); T[:, 2] = zz - .004 + .034 * np.cos(a_ * 1.2); P._painel("capa", T, e.get("comprimento", .90), 8, c, 45, "peito", abre=e.get("abre", .16), c2=c2, couro=e.get("couro")); N = anel(P, zp + .012, folga=.010, xm=.12); N[:, 2] -= .012 * np.sin(np.linspace(-PI, PI, len(N) + 1)[:-1]); (rosca(N, .012, .022, c, "tecido", 46, O["peito"]) if np.abs(N[:, 0]).max() < .085 else None); [por(esfera(.017, q + norm(q * [1, 1, 0] + [0, .02, 0]) * .012, 2, c=e.get("cor3", "dourado"), mat="metal", aux=.15, osso=O["peito"]).move(), 44) for q in (T[0], T[-1])]
    elif t == "cachecol":
        N = anel(P, zp + .030, folga=.016, xm=.11); N[:, 2] -= .016 * np.sin(np.linspace(-PI, PI, len(N) + 1)[:-1]); rosca(N, .022, .030, c, "tecido", 46, O["pescoco"]); M = N + [0, 0, -.034]; M[:, :2] = M[:, :2].mean(0) + (M[:, :2] - M[:, :2].mean(0)) * 1.10; rosca(M, .020, .024, c, "tecido", 46, O["peito"]); b = em(M, ang=-90)
        for i, x in enumerate((-.045, .050)): P._painel(f"cachecol{i}", [b + [x - .038, -.012, .02], b + [x + .038, -.016, .02]], e.get("comprimento", .66) * (1 - .18 * i), 7, c, 47 + i, "peito", c2=c2, eixo=(x * .5, -.4, -1))
    elif t == "ombreira":
        q = ext(P)["braco"]; rr = min(max(q) * .98 + .010, md.x_ombro * .58 + .012)
        for l, x in (("E", -1), ("D", 1)):
            if e.get("lado") and e["lado"].upper() != l: continue
            o = md.P[O["braco" + l]]; por(SDF(.02).elipse((o[0] + x * .020, o[1], o[2] + .012), (rr * 1.10, rr * 1.06, rr * .92)).bloco((o[0] + x * .02, o[1], o[2] - rr * .98), (.4, .4, rr * 1.2), .003, tipo="-", k=.005).malha(.010, c=c, mat="metal", aux=.3, osso=O["braco" + l]), 48)
            por(SDF(.02).elipse((o[0] + x * .052, o[1], o[2] - .006), (rr * 1.02, rr * 1.0, rr * .86)).bloco((o[0] + x * .05, o[1], o[2] - rr * .92), (.4, .4, rr * 1.2), .003, tipo="-", k=.005).malha(.010, c=c2 or c, mat="metal", aux=.3, osso=O["braco" + l]), 49)
    elif t == "bandana":
        C = anel(P, H[2] + .118 * cb, cabelo=True, folga=.004, pct=80); rosca(C, .006, .018 * cb, c, "tecido", 49, cab); b = em(C, ang=-90); P._painel("bandana", [b + [-.024, -.008, 0], b + [.028, -.008, 0]], e.get("comprimento", .36), 6, c, 50, "cabeca", eixo=(.22, -.8, -.6), c2=c2)
        if c2 and e.get("placa"): f = em(C, ang=90); por(caixa((.085 * cb, .008, .030 * cb), f + [0, .006, 0], .005, c=c2, mat="metal", aux=.2, osso=cab), 51)
    elif t == "oculos":
        y = max(ye(ol["D"][0]), ye(0) - .016) + .008
        for l, x in (("E", -1), ("D", 1)):
            o = ol[l]; a = np.linspace(0, 2 * PI, 25)[:-1]; C = np.stack([o[0] + np.cos(a) * .026 * cb, np.full(24, y) - .10 * np.abs(np.cos(a) * .026 * cb + o[0] - o[0]), o[2] + np.sin(a) * (.026 if e.get("redondo") else .020) * cb], 1); rosca(C, .0022, .0022, c, "liso", 51, cab, n=(0, 1, 0)); por(tubo(np.array([(o[0] + x * .026 * cb, y, o[2] + .004), (o[0] + x * .044 * cb, y - .035, o[2] + .004), (o[0] + x * .050 * cb, y - .10, o[2])]), .002, 6, c=c, osso=cab), 51)
            if e.get("lente"): por(cilindro(.0245 * cb, .002, seg=22, c=e["lente"], mat=e.get("vidro", "liso")).move((o[0], y, o[2]), rx(-PI / 2) @ np.diag([1, 1 if e.get("redondo") else .78, 1])).pinta(osso=cab), 52)
        por(tubo(np.array([(ol["E"][0] + .024 * cb, y, ol["E"][2] + .003), (0, y + .004, ol["E"][2] + .007), (ol["D"][0] - .024 * cb, y, ol["D"][2] + .003)]), .002, 6, c=c, osso=cab), 51)
    elif t == "tapa_olho":
        l = e.get("lado", "E").upper(); x = -1 if l == "E" else 1; o = ol[l]; y = ye(o[0]) + .006; por(SDF(.01).elipse((o[0], y, o[2]), (.027 * cb, .006, .021 * cb)).malha(.0035, c=c, mat="couro", osso=cab), 51); C = anel(P, H[2] + .09 * cb, folga=.003, so=("face",), pct=97, xm=.2); C[:, 2] = o[2] + .006 - x * .36 * (C[:, 0] - o[0]); por(tubo(np.concatenate([C, C[:1]]), .0028, 6, c=c, mat="couro", osso=cab), 52)
    elif t == "visor":
        C = anel(P, ol["D"][2], folga=.010, so=("face",), xm=.2); A = np.arctan2(C[:, 1] - C[:, 1].mean(), C[:, 0]); q = np.array([em(C, ang=a) for a in np.linspace(168, 12, 17)]); por(loft(q, [(.021 * cb, .004)] * 17, 8, 3.5, R=[base_z(norm(np.gradient(q, axis=0)[i]), (0, 0, 1)) @ rz(PI / 2) for i in range(17)], c=c, mat="luz", aux=e.get("luz", .25), osso=cab), 51)
    elif t == "mascara":
        a, b = P.fx["face"]; v, n = P.m.v[a:b].copy(), P.m.n[a:b]; F = P.m.f[(P.m.f[:, 0] >= a) & (P.m.f[:, 0] < b)] - a; lim_ = ol["D"][2] - .030 * cb; cz = v[F].mean(1); teto = lambda q: lim_ + .016 * np.exp(-(q[:, 0] / .012) ** 2) - .10 * np.clip(.045 - q[:, 1], 0, .2); F = F[(v[F][:, :, 2].min(1) < teto(cz) - .002) & (cz[:, 1] > -.03)]; fora = np.unique(F); w_ = v[fora]; w_[:, 2] = np.minimum(w_[:, 2], teto(w_)); v[fora] = w_
        us, iv = np.unique(F, return_inverse=True); w = v[us]; c0 = np.array([0, .0, H[2] + .05]); d = w - c0; d[:, 2] *= .6; d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6); m = Malha(w + d * .0065, iv.reshape(-1, 3), c=c, mat="tecido", osso=cab); ok = (m.n * d).sum() > 0; m.f = m.f if ok else m.f[:, ::-1].copy(); m.n = (d * 1.0).astype("f4"); por(m, 52)
    elif t in ("bone", "chapeu"):
        zb = H[2] + (.142 if t == "bone" else .134) * cb; C = anel(P, zb, cabelo=True, folga=.002, pct=72); te = zb + (.098 if t == "bone" else .125) * cb; _aperta(P, zb, C, te); cen = C.mean(0); rx_, ry_ = np.abs(C[:, 0]).max(), np.ptp(C[:, 1]) / 2
        if t == "bone":
            por(SDF(.02).elipse((0, cen[1], zb), (rx_ * 1.01, ry_ * 1.01, .100 * cb)).malha(.008, extra=lambda V, d: np.maximum(d, zb - .004 - V[:, 2]), c=c, mat="tecido", osso=cab), 53); rosca(C, .004, .010, c2 or c, "tecido", 54, cab); s_ = -1 if e.get("tras") else 1; a = np.linspace(-1.05, 1.05, 13); ab = np.stack([np.sin(a) * rx_ * .98, cen[1] + s_ * np.cos(a) * ry_, np.full(13, zb + .002)], 1); af = np.stack([np.sin(a) * rx_ * 1.02, cen[1] + s_ * (np.cos(a) * ry_ + .078 * np.cos(a * 1.35)), zb + .004 - .006 * np.cos(a)], 1); V = np.concatenate([ab, af, ab - [0, 0, .005], af - [0, 0, .005]]); F = []
            for i in range(12): F += [(i, i + 1, i + 14), (i, i + 14, i + 13), (26 + i, 26 + i + 14, 26 + i + 1), (26 + i, 26 + i + 13, 26 + i + 14), (13 + i, 14 + i, 40 + i), (13 + i, 40 + i, 39 + i)]
            F = np.array(F); F = F if s_ < 0 else F[:, ::-1]; m = Malha(V, F, c=c2 or c, mat="tecido", osso=cab); m.n[:13 + 13] = (0, 0, 1); m.n[26:] = (0, 0, -1); por(m, 55)
        else:
            e1 = np.diag([rx_ * 1.0, ry_ * 1.0, 1]); por(cilindro(1.72, .008, seg=36, chanfro=.003, c=c, mat="couro").move((0, cen[1], zb), e1).pinta(osso=cab), 53); por(cilindro(1.0, .125 * cb, r2=.86, seg=32, chanfro=.02, c=c, mat="couro").move((0, cen[1], zb + .004), e1).pinta(osso=cab), 54); por(cilindro(1.025, .024 * cb, r2=1.0, seg=32, c=c2 or "preto", mat="tecido").move((0, cen[1], zb + .006), e1).pinta(osso=cab), 55)
    elif t == "coroa":
        zb = H[2] + .165 * cb; C = anel(P, zb, cabelo=True, folga=.002, pct=75); cc = c if "cor" in e else "dourado"; rosca(C, .005, .013 * cb, cc, "metal", 53, cab, .18); me = C[:, :2].mean(0)
        for a in np.linspace(0, 360, 9)[:-1]: q = em(C, ang=a + 90); f = np.r_[(q[:2] - me) * .07, 0]; por(tubo([q + [0, 0, .008], q + f + [0, 0, .052 * cb]], [(.015 * cb), .0015], 6, c=cc, mat="metal", aux=.18, osso=cab), 54)
        f = em(C, ang=90); por(esfera(.010, f + [0, .007, 0], 2, c=c2 or "#e0304a", mat="liso", osso=cab), 55)
    elif t == "fones":
        zo = H[2] + .068 * cb; V = _vs(P, True); k = np.abs(V[:, 2] - zo) < .03; xo = float(np.percentile(np.abs(V[k, 0]), 88)) + .006; zt = topo(P, 0, .0) + .006; q = [np.array([math.cos(a) * xo, .005, zo + math.sin(a) * (zt - zo)]) for a in np.linspace(.05, PI - .05, 17)]; por(tubo(q, .0075, 8, c=c, osso=cab), 53); [por(cilindro(.034 * cb, .024, seg=22, chanfro=.007, c=c2 or c).move(np.array([x * (xo - .012), .005, zo]), ry(x * PI / 2)).pinta(osso=cab), 54) for x in (-1, 1)]
    elif t == "orelhas":
        for x in (-1, 1): zt = topo(P, x * .055, .0) - .012; o = np.array([x * .055, .0, zt]); por(tubo([o, o + cb * np.array([x * .012, .004, .035]), o + cb * np.array([x * .020, .002, .076])], [(.034 * cb, .012), (.024 * cb, .010), (.0015, .0015)], 10, c=c, mat="tecido", osso=cab), 53); por(tubo([o + [0, .008, .006], o + cb * np.array([x * .012, .012, .034]), o + cb * np.array([x * .018, .007, .060])], [(.020 * cb, .004), (.014 * cb, .004), (.001, .001)], 8, c=c2 or "#f2b8c0", mat="tecido", osso=cab), 54)
    elif t == "capacete": V = _vs(P, True); V = V[V[:, 2] > H[2]]; c_ = np.array([0, V[:, 1].mean(), H[2] + .10 * cb]); rr = float(np.percentile(np.linalg.norm(V - c_, axis=1), 97)) * 1.06; por(esfera(rr, det=3, c=c2 or "#9fd8ff", mat="vidro").move(c_).pinta(osso=cab), 56); rosca(anel(P, zp + .012, folga=.022, xm=.12), .018, .024, c, "metal", 57, O["peito"], .3)
    elif t == "mochila":
        b = em(anel(P, md.z_peito + .05, folga=0), ang=-90); por(SDF(.02).bloco(b + [0, -.055, 0], (.20, .095, .26), .03).malha(.011, c=c, mat="tecido", osso=O["peito"]), 58); por(SDF(.02).bloco(b + [0, -.108, -.045], (.14, .035, .11), .02).malha(.010, c=c2 or c, mat="tecido", osso=O["peito"]), 59)
        for x in (-1, 1): C = anel(P, md.z_peito + .07, folga=.006); q = [b + [x * .065, -.01, .12], np.array([x * .070, 0, md.z_ombro + .055]), np.array([x * .072, em(C, ang=75)[1] + .004, md.z_peito + .09]), np.array([x * .100, em(C, ang=35)[1], md.z_peito - .01]), b + [x * .085, .0, -.10]]; por(tubo(np.array([spline(u, [(i / 4, w) for i, w in enumerate(q)]) for u in np.linspace(0, 1, 14)]), [(.014, .005)] * 14, 8, c=c2 or c, mat="tecido", osso=O["peito"]), 57)
    elif t == "espada_costas": b = em(anel(P, md.z_peito + .05, folga=0), ang=-90); q = junta(SC_ou(e, c, c2)); por(q.move(b + [.11, -.035, .24], ry(.75) @ rx(PI)).pinta(osso=O["peito"]), 58)
    elif t == "asas":
        b = em(anel(P, md.z_peito + .08, folga=0), ang=-90)
        for x in (-1, 1): _asa(P, x, b, c, c2)
    elif t == "rabo_animal": b = em(anel(P, z + .03, folga=0), ang=-90); P._painel("rabo", [b + [-.022, -.004, 0], b + [.022, -.004, 0]], .62, 6, c, 61, "quadril", eixo=(0, -1, -.25), c2=c2)
    elif t == "brinco": V = _vs(P, so=("face",)); k = np.abs(V[:, 2] - H[2] - .045 * cb) < .012; xo = float(np.abs(V[k, 0]).max()); [por(esfera(.007, (x * xo, float(V[k][np.argmax(np.abs(V[k, 0]))][1]), H[2] + .030 * cb), 2, c=c, mat="metal", aux=.1, osso=cab), 62) for x in (-1, 1)]
def _asa(P, x, b, c, c2, fil=4):
    """Asa de penas: um braço arqueado, três fileiras de penas em leque e uma corrente para balançar."""
    arco = lambda u: b + spline(u, [(0, np.array([x * .035, -.020, -.02])), (.30, np.array([x * .170, -.085, .17])), (.64, np.array([x * .380, -.130, .25])), (1, np.array([x * .560, -.150, .15]))])
    def rumo(u): a = .10 + 1.02 * u ** 1.5; return norm(np.array([x * math.sin(a), -.10, -math.cos(a)]))
    comp = lambda u: .30 + .40 * u ** 1.1; cl = np.asarray(cor(c), float); pt = np.asarray(cor(c2 or c), float); nc = 4; Q = np.stack([[arco(a / (nc - 1)) + rumo(a / (nc - 1)) * comp(a / (nc - 1)) * f / fil for a in range(nc)] for f in range(fil + 1)]); i0 = P.nos; P.nos += nc * (fil + 1); P.correntes.append(dict(nome=f"asa{x}", P=Q.copy(), pai=O["peito"], i0=i0, fechado=False)); L = []
    def prende(m, u, t):
        a = np.clip(u, 0, 1) * (nc - 1); i = np.minimum(a.astype(int), nc - 2); fa = a - i; q = np.clip(t, 0, 1) * fil; j = np.minimum(q.astype(int), fil - 1); fq = q - j; m.b = np.stack([i0 + j * nc + i, i0 + j * nc + i + 1, i0 + (j + 1) * nc + i, i0 + (j + 1) * nc + i + 1], 1).astype(m.b.dtype); m.w = np.stack([(1 - fa) * (1 - fq), fa * (1 - fq), (1 - fa) * fq, fa * fq], 1).astype("f4"); P.por(m, 60)
    perfil = ((0, .30), (.12, .72), (.34, 1.0), (.62, 1.0), (.82, .80), (.94, .46), (1, .10))
    for n, k, larg, fora, clar in ((15, 1.0, .036, .0, 0), (13, .56, .032, .011, 1), (11, .30, .028, .020, 2)):
        for i in range(n):
            u = .05 + .95 * i / (n - 1); d = rumo(u); nr = np.array([x * .22, 1.0, 0]); nr = norm(nr - d * (nr @ d)); la = np.cross(nr, d); l = comp(u) * k * (1 - .05 * (i % 2)); o = arco(u) - nr * (fora + .0035 * (i % 2)); R = np.stack([la, nr, d], 1)
            C = np.array([o + d * l * q - nr * .05 * l * q * q for q, _ in perfil]); m = loft(C, np.array([(larg * (.8 + .5 * u) * w, .0035) for _, w in perfil]), 6, R=[R] * len(perfil), c=c, mat="tecido"); t = np.clip((m.v - o) @ d / l, 0, 1); mi = (np.clip((t - .42) / .30, 0, 1) if clar == 0 else np.clip((t - .70) / .2, 0, 1) * .5)[:, None]; m.c[:, :3] = (cl * (1 - mi) + pt * mi) * (1 - .05 * (i % 2)); prende(m, np.full(len(m.v), u), t * l / comp(u))
    U = np.linspace(0, 1, 12); m = tubo([arco(u) for u in U], [(.021 - .012 * u, .017 - .009 * u) for u in U], 8, c=c, mat="tecido"); D = np.array([arco(u) for u in U]); prende(m, U[np.argmin(np.linalg.norm(m.v[:, None] - D[None], axis=2), 1)], np.zeros(len(m.v)))
def SC_ou(e, c, c2): return [SC.modelo(e["modelo"])] if e.get("modelo") else espada(c=c if "cor" in e else "#cfd6e4", c2=c2)
def ext(P):
    """Meia-largura (x, y) de cada parte do corpo, com a roupa: é o que a armadura precisa cobrir."""
    from .boneco import OX
    if hasattr(P, "_ext"): return P._ext
    m, r = P.m, {}; n = max(b for t, (a, b) in P.fx.items() if not t.startswith("cabelo")); ok = np.zeros(len(m.v), bool); [ok.__setitem__(slice(a, b), True) for t, (a, b) in P.fx.items() if t in ("pele", "cima", "baixo", "pes")]
    for o in REF:
        l = "D" if o in SC.OSSOS_LADO else ""; ix = [O[o + l]] + ([OX["delt" + l]] if o == "braco" else [OX["cotov" + l], OX["pulso" + l]] if o == "antebraco" else []); k = ok[:len(m.v)] & ((np.isin(m.b, ix) * m.w).sum(1) > .55); q = m.v[k] - P.md.P[O[o + l]]
        if len(q) < 8: r[o] = REF[o]; continue
        q = np.abs(q) if o not in ("pe", "ponta", "mao") else q; a, b = (1, 2) if o in ("braco", "antebraco") else (0, 1); r[o] = tuple(float(np.percentile(np.abs(q[:, i]), 90)) for i in (a, b))
    P._ext = r; return r
def armadura(P, q):
    """Armadura do Sculta vestida no boneco: cada placa estica até cobrir a parte do corpo dela, e a roupa por baixo encolhe."""
    _justa(P); md = P.md; c = {k: q[v] for k, v in (("c1", "cor"), ("c2", "cor2"), ("c3", "cor3"), ("luz", "luz")) if q.get(v)}; E = ext(P); L = []; g = 70; alt = lambda a, b: lim(a / b, .55, 1.5); from_ = Personagem_ref()
    sem = tuple(q.get("sem", ())) + (() if q.get("capacete") else ("cabeca",))
    for n, p in SC.pecas(q["modelo"]).items():
        o = n.split("_")[0]; g += 1
        if o in sem or n in sem: continue
        if o == "cabeca": e = [1.02 * md.cb / .97] * 3
        elif o in ("braco", "antebraco"): r = [lim(a / b, .62, 1.35) for a, b in zip(E[o], REF[o])]; e = [(md.bra if o == "braco" else md.ante) / from_[o], *r]
        elif o in ("coxa", "canela"): r = [lim(a / b, .62, 1.35) for a, b in zip(E[o], REF[o])]; e = [*r, (md.coxa if o == "coxa" else md.canela) / from_[o]]
        elif o in ("peito", "barriga", "quadril"): r = [lim(a / b * 1.02, .62, 1.35) for a, b in zip(E[o], REF[o])]; e = [*r, lim((md.z_ombro - md.z_coxa) / .435, .6, 1.3)]; e[0] = lim((md.x_ombro + .01) / .182, .6, 1.3) if o == "peito" else e[0]
        else: r = alt(sum(E.get(o, REF["pe"])), sum(REF.get(o, REF["pe"]))); e = [r] * 3
        m = SC.malha(p, c, g).move(e=e)
        for l in ("D", "E") if o in SC.OSSOS_LADO else ("",): w = m if l != "E" else m.move(e=(-1, 1, 1)); L.append((w.move(md.P[O[o + l]]).pinta(osso=O[o + l], g=g + (40 if l == "E" else 0)), o + l))
    corpo = []
    for t in ("pele", "cima", "baixo", "pes", "acess"):
        if t in P.fx: a, b = P.fx[t]; w = P.m.copia(); w.v = P.m.v[a:b]; w.m = P.m.m[a:b]; corpo.append((w, a, b))
    SC.acomoda([w for w, _, _ in corpo], L, md)
    for w, a, b in corpo: P.m.v[a:b] = w.v
    P.partes += [m for m, _ in L]
def veste(P):
    """Roupa de um molde no corpo de outro: o que furaria o pano entra para baixo dele, e o que o pano tapa por inteiro nem é desenhado."""
    from scipy.spatial import cKDTree
    nb = len(P.P0) - len(P.js)
    for alvo, panos in (("baixo", ("cima",)), ("pele", ("cima", "baixo", "pes"))):
        if alvo not in P.fx: continue
        a, b = P.fx[alvo]; A = cKDTree(P.m.v[a:b]); V, N, S = [], [], []
        for t in panos:
            if t not in P.fx or P.fonte[t] is P.fonte[alvo]: continue
            c, d = P.fx[t]; F = P.m.f[(P.m.f[:, 0] >= c) & (P.m.f[:, 0] < d)]; im = P.fonte[t].img(t); h, w = im.shape[:2]; uv = np.mod(P.m.r[F][..., :2].mean(1), 1.0); op = im[np.minimum((uv[:, 1] * h).astype(int), h - 1), np.minimum((uv[:, 0] * w).astype(int), w - 1), 3] > 128   # furo desenhado no pano não conta
            T = P.m.v[F].astype(float); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ar = np.linalg.norm(n, axis=1); ok = (ar > 1e-9) & op; n[ok] /= ar[ok, None]; D, i = A.query(T.mean(1), distance_upper_bound=.10); ok &= np.isfinite(D); ok[ok] &= (n[ok] * P.m.n[a:b][i[ok]]).sum(1) > .2; q, k = SC.pontos(T[ok], n[ok], ar[ok]); V += q; N += k   # só a face de fora do pano
            preso = np.where(P.m.b[F] >= nb, P.m.w[F], 0).sum((1, 2)) < .6; S += [np.full(len(x), y) for x, y in zip(q, preso[ok])]
        if not V: continue
        V, N, S = (np.concatenate(x) for x in (V, N, S)); nv = P.m.n[a:b]; P.m.v[a:b] = v = SC.entra(P.m.v[a:b], V, N, .004, nv, .085)
        if not S.any(): continue
        V, N = V[S], N[S]; D, I = cKDTree(V).query(v, k=40, distance_upper_bound=.05); bom = np.isfinite(D); I = np.minimum(I, len(V) - 1); bom &= (N[I] * nv[:, None]).sum(2) > .2; r = np.arange(len(v)); i = I[r, bom.argmax(1)]; w = v - V[i]; h = (w * N[i]).sum(1); cob = bom.any(1) & (np.linalg.norm(w - h[:, None] * N[i], axis=1) < .012) & (h < .01)
        meu = (P.m.f[:, 0] >= a) & (P.m.f[:, 0] < b); F = P.m.f[meu] - a; beira = np.zeros(len(v), bool); beira[F[~cob[F].all(1)]] = True; some = np.zeros(len(P.m.f), bool); some[np.where(meu)[0]] = cob[F].all(1) & ~beira[F].any(1); P.m.f = P.m.f[~some]
def _justa(P):
    """Moletom, manga larga e saia viram malha justa por baixo da armadura."""
    md, k = P.md, P.md.k; xo, yo = md.x_ombro, md.P[O["bracoD"]][1]
    for t in ("cima", "acess"):
        if t not in P.fx: continue
        a, b = P.fx[t]; v = P.m.v[a:b].astype(float); ax = np.abs(v[:, 0]); ar = ax > xo + .015; u = np.clip((ax - xo) / (md.bra + md.ante), 0, 1); lm = (.047 - .018 * u) * k["braco"]; dy, dz = v[:, 1] - yo, v[:, 2] - md.z_ombro; r = np.hypot(dy, dz); e = np.where(ar & (r > lm), (lm + (r - lm) * .12) / np.maximum(r, 1e-6), 1); v[:, 1] = yo + dy * e; v[:, 2] = md.z_ombro + dz * e
        z = v[:, 2]; cy = np.interp(z, [md.z_coxa, md.z_peito, md.z_ombro], [.0, .004, yo]); R = np.interp(z, [md.z_coxa - .1, md.z_coxa + .06, md.z_barriga + .03, md.z_peito + .06, md.z_ombro - .02], [1.0, .98, .80, 1.0, 1.05]); lx, ly = R * (xo * .55 + .052) * k["tronco"], R * .088 * k["tronco"]; r = np.hypot(v[:, 0] / lx, (v[:, 1] - cy) / ly); e = np.where(~ar & (z < md.z_ombro + .01) & (r > 1), (1 + (r - 1) * .10) / np.maximum(r, 1e-6), 1); v[:, 0] *= e; v[:, 1] = cy + (v[:, 1] - cy) * e; P.m.v[a:b] = v
def Personagem_ref():
    from .corpo import Medidas
    r = Medidas(dict(corpo="heroi")); return dict(braco=r.bra, antebraco=r.ante, coxa=r.coxa, canela=r.canela)
# ---- pintura na roupa e na pele
def _forma(n, u, v):
    """Dentro do desenho? u, v de -1 a 1 (v para cima). Nome de figura do estúdio (raio, estrela, chama, lua, circulo, garra, coracao, caveira) ou um texto curto."""
    from .rosto import emblema
    A = emblema(n)[..., 3] > 110; y, x = np.where(A); cx, cy, k = (x.min() + x.max()) / 2, (y.min() + y.max()) / 2, max(np.ptp(x), np.ptp(y)) / 2; H, W = A.shape; i, j = np.round(-v * k + cy).astype(int), np.round(u * k + cx).astype(int); return A[np.clip(i, 0, H - 1), np.clip(j, 0, W - 1)]
def pinta(P, F):
    """Desenha na folha do personagem o que a ficha pede em "pinta". Cada item: tipo (faixas, listra, barra, emblema, cicatriz, tinta, bandeide), onde, cor, lado, tam."""
    from .boneco import mapa, TILES
    L = P.f.get("pinta") or []; L = [L] if isinstance(L, dict) else L
    if not L: return F
    md = P.md; ol = P.olho0; cb = md.k["cabeca"]; M = {}
    def parte(t):
        if t not in M: M[t] = mapa(P, t)
        return M[t]
    for e in L:
        t = e["tipo"]; onde = e.get("onde"); c = np.array(cor(e.get("cor", dict(faixas="#efe9dc", cicatriz="#b0685a", bandeide="#f2d9a8").get(t, "#ffffff")))[:3], "f4") * 255; lado = e.get("lado"); tam = e.get("tam", 1.0)
        if t not in ("faixas", "listra", "barra", "emblema", "cicatriz", "tinta", "bandeide"): raise SystemExit(f'{P.nome}: não sei pintar "{t}". Use: faixas, listra, barra, emblema, cicatriz, tinta ou bandeide.')
        for q in (("face",) if t in ("cicatriz", "tinta", "bandeide") else ("pele",) if t == "faixas" and not e.get("por_cima") else ("pele", "cima", "baixo") if t == "faixas" else ("cima",) if onde in (None, "peito", "costas", "braco") else ("baixo",) if onde == "perna" else ("cima", "baixo")):
            if q not in P.fx: continue
            X, K = parte(q); x, y, z = X[..., 0], X[..., 1], X[..., 2]; ax = np.abs(x); ld = np.ones(x.shape, bool) if not lado else (x > 0) == (lado.upper() == "D"); luz = np.ones(x.shape, "f4"); a0, a1 = md.x_ombro, md.x_ombro + md.bra; a2 = a1 + md.ante
            if t == "faixas":
                u, r0 = dict(punho=((ax - (a2 - .10)) / .19, 1), antebraco=((ax - a1) / (a2 + .09 - a1), 1), braco=((ax - a0 - .06) / (a1 - a0 - .04), 1), canela=((md.z_coxa - md.coxa - z) / md.canela, 0), coxa=((md.z_coxa - .10 - z) / (md.coxa - .12), 0)).get(onde or "punho", (None, 0))
                if u is None: raise SystemExit(f'{P.nome}: faixas em "{onde}"? Use: punho, antebraco, braco, canela ou coxa.')
                w = (u > 0) & (u < 1) & ((ax > a0 + .02) if r0 else (ax < a0 + .05)); s_ = (ax * 1.0 if r0 else -z) + (y - z * r0) * .35; f = (s_ / .020) % 1; luz = 1 - .30 * (f < .10) - .12 * (1 - f); w &= ld
            elif t == "listra":
                la = .016 * tam
                if onde in (None, "braco"): w = (ax > a0 - .01) & (np.abs(y - md.P[O["bracoD"]][1]) < la) & (z > md.z_ombro)
                elif onde == "perna": w = (np.abs(y - .0) < la) & (ax > md.x_coxa + .02)
                else: raise SystemExit(f'{P.nome}: listra em "{onde}"? Use: braco ou perna.')
                w &= ld
            elif t == "barra": zz = dict(peito=md.z_peito + .09, barriga=md.z_barriga, quadril=md.z_coxa + .02, perna=md.z_coxa - md.coxa * .5).get(onde or "peito", md.z_peito); w = (np.abs(z - zz) < .022 * tam) & (ax < a0 + .05)
            elif t == "emblema": r = .075 * tam; fr = onde != "costas"; u = (x - (e.get("x", 0))) / r * (-1 if fr else 1); v = (z - (md.z_peito + e.get("z", .08 if fr else .06))) / r; w = (np.abs(u) < 1) & (np.abs(v) < 1) & ((y > .02) if fr else (y < -.02)); d = _forma(e.get("forma", "raio"), u, v); w = w & d
            else:
                o = ol["E" if (lado or "E").upper() == "E" else "D"]; s_ = -1 if (lado or "E").upper() == "E" else 1; cx, cz = o[0], o[2]; fr = y > .02
                if t == "cicatriz":
                    u, v = (x - cx) * s_ / cb, (z - cz) / cb
                    if (onde or "olho") == "olho": w = fr & (np.abs(u - .10 * v) < .0022 * tam * np.clip(1.3 - np.abs(v + .008) / .042, 0, 1)) & (np.abs(v + .008) < .050)
                    elif onde == "bochecha": vv = v + .042; w = fr & (np.abs(vv - .35 * (u - .01)) < .0021 * tam) & (np.abs(u - .008) < .020)
                    else: w = fr & (np.abs(z - cz + .022 * cb) < .0021 * tam) & (np.abs(x) < .030 * cb)
                elif t == "tinta": u = (ax - abs(cx)) / cb; v = (z - cz) / cb; ok = ld if lado else True; w = fr & ok & (np.abs(u - .006) < .017 * tam) & ((np.abs(v + .034 + u * .25) < .0032) | (np.abs(v + .046 + u * .25) < .0032))
                else:
                    u, v = ((x / cb), (z - cz + .020 * cb) / cb) if onde in (None, "nariz") else (((x - cx) * s_ * .94 + (z - cz + .040 * cb) * .34) / cb, ((z - cz + .040 * cb) * .94 - (x - cx) * s_ * .34) / cb); w = fr & (np.abs(u) < .020 * tam) & (np.abs(v) < .0075 * tam); luz = np.where(np.abs(u) < .0075, .90, 1.0)
            w = w & (K > 0); tx, ty, tw, th = TILES[q]; A = F[ty:ty + th, tx:tx + tw]; B = A[..., :3].astype("f4"); lz = B @ np.array([.3, .59, .11], "f4"); ok = w & (A[..., 3] > 100)
            if not ok.any(): continue
            ref = max(float(np.percentile(lz[ok], 75)), 24.0); som = np.clip(lz / ref, .45, 1.0) if ref > 60 else 1.0; B[ok] = np.clip(c * (luz * som)[ok][:, None], 0, 255); A[..., :3] = B.astype("u1")
    return F
