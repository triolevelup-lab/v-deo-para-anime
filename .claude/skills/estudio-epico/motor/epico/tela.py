"""Desenhista: recebe malhas, ossos, câmera, clima e efeitos e devolve o quadro. Usa OpenGL (placa de vídeo, ou o processador via Mesa)."""
import moderngl as mgl, sys
from .base import *
AQ = os.path.dirname(os.path.abspath(__file__)); GL = os.path.join(AQ, "glsl")
def _ler(*n): return "".join(open(os.path.join(GL, x), encoding="utf-8").read() for x in n)
def contexto():
    er = []
    for k in ([dict(backend="egl")] if sys.platform.startswith("linux") else []) + [{}]:
        try: return mgl.create_standalone_context(require=330, **k)
        except Exception as e: er.append(str(e)[:160])
    raise SystemExit("Não consegui abrir o desenho 3D (OpenGL). Rode: python3 estudio.py preparar\n" + "\n".join(er))
FX_MOLE = (0, 1, 2, 12, 13)   # fumaça, fogo e brilhos: meia resolução
class Cam:
    """Câmera pronta: posição, para onde olha, abertura vertical em graus e giro."""
    def __init__(s, p, alvo, fov=40.0, rola=0.0, asp=9 / 16):
        s.p = np.asarray(p, float); f = norm(np.asarray(alvo, float) - s.p); s.R = base_y(f) @ ry(rola); s.fov = fov; s.asp = asp; s.alvo = np.asarray(alvo, float)
    def matriz(s, dx=0.0, dy=0.0, perto=.06, longe=900.0):
        R = s.R; V = np.eye(4); V[0, :3] = R[:, 0]; V[1, :3] = R[:, 2]; V[2, :3] = -R[:, 1]; V[:3, 3] = -V[:3, :3] @ s.p; t = 1 / math.tan(math.radians(s.fov) / 2)
        return np.array([[t / s.asp, 0, dx, 0], [0, t, dy, 0], [0, 0, (longe + perto) / (perto - longe), 2 * longe * perto / (perto - longe)], [0, 0, -1, 0]]) @ V
    def tela(s, P):
        """Ponto do mundo -> (x, y de cima para baixo, distância) em 0-1."""
        q = np.append(np.asarray(P, float), 1.0) @ s.matriz().T; d = q[3]
        return (q[0] / d * .5 + .5, .5 - q[1] / d * .5, d) if d > 1e-3 else (-9.0, -9.0, d)
class Tela:
    def __init__(s, W, H, sub=4, sombra=2048, camadas=40, img=768):
        c = s.c = contexto(); s.W, s.H, s.sub = W, H, sub; s.lotes = []; s.nimg = camadas; s.timg = img; f2 = dict(dtype="f2"); s.gpu = c.info["GL_RENDERER"]
        cm, ce = _ler("comum.glsl"), _ler("comum.glsl", "ceu.glsl"); tv = _ler("comum.glsl", "tela.vert"); mv = _ler("comum.glsl", "mundo.vert")
        P = lambda v, f: c.program(vertex_shader=v, fragment_shader=f)
        s.pm = P(mv, cm + _ler("mundo.frag")); s.ps = P(mv, cm + _ler("sombra.frag")); s.pl = P(tv, ce + _ler("luz.frag")); s.pf = P(_ler("comum.glsl", "fx.vert"), ce + _ler("fx.frag")); s.pb = P(tv, cm + _ler("borra.frag")); s.pj = P(tv, cm + _ler("junta.frag")); s.pd = P(tv, cm + _ler("foco.frag")); s.pz = P(tv, cm + _ler("final.frag")); s.pr = P(tv, cm + _ler("rastro.frag"))
        q = c.buffer(np.array([-1, -1, 3, -1, -1, 3], "f4").tobytes()); s.q = {p: c.vertex_array(p, [(q, "2f", "p")]) for p in (s.pl, s.pb, s.pj, s.pd, s.pz, s.pr)}
        g = np.random.default_rng(5); r = g.random((256, 256)).astype("f4"); k = np.empty((256, 256, 2), "f4"); k[..., 0] = r; k[..., 1] = np.roll(r, (17, 37), (0, 1)); k[..., 1] = r[(np.arange(256)[:, None] - 17) % 256, (np.arange(256)[None] - 37) % 256]
        s.ruido = c.texture((256, 256), 2, k.tobytes(), dtype="f4"); s.ruido.repeat_x = s.ruido.repeat_y = True; s.ruido.filter = (c.LINEAR, c.LINEAR)
        def tx(w, h, n=4, t="f2", lin=True): x = c.texture((w, h), n, dtype=t); x.filter = (c.LINEAR, c.LINEAR) if lin else (c.NEAREST, c.NEAREST); x.repeat_x = x.repeat_y = False; return x
        s.A, s.N, s.E, s.X = tx(W, H, 4, "f1", False), tx(W, H, 4, "f2", False), tx(W, H, 4, "f2", False), tx(W, H, 4, "f1", False); s.D = c.depth_texture((W, H)); s.D.compare_func = ""; s.D.filter = (c.NEAREST, c.NEAREST); s.D.repeat_x = s.D.repeat_y = False; s.V = tx(W, H, 2, "f2", False); s.fg = c.framebuffer([s.A, s.N, s.E, s.X, s.V], s.D); s.v1, s.v2 = (tx(max(1, W // 16), max(1, H // 16), 2, "f2", False) for _ in "ab"); s.fv1, s.fv2 = c.framebuffer([s.v1]), c.framebuffer([s.v2])
        s.ac = tx(W, H, 4, "f4"); s.fa = c.framebuffer([s.ac]); s.t1, s.t2 = tx(W, H), tx(W, H); s.f1, s.f2 = c.framebuffer([s.t1]), c.framebuffer([s.t2]); w2, h2 = W // 2, H // 2; s.m1 = tx(w2, h2); s.fm = c.framebuffer([s.m1]); s.fx_ = tx(W, H); s.ff = c.framebuffer([s.fx_])
        s.bl = []
        for i in range(1, 5): a, b = tx(max(2, W >> i + 1), max(2, H >> i + 1)), tx(max(2, W >> i + 1), max(2, H >> i + 1)); s.bl.append((a, c.framebuffer([a]), b, c.framebuffer([b])))
        s.rai = tx(W // 4, H // 4); s.fr = c.framebuffer([s.rai]); s.rb = tx(W // 4, H // 4); s.frb = c.framebuffer([s.rb]); s.sai = tx(W, H, 4, "f1"); s.fs = c.framebuffer([s.sai])
        s.S = []
        for n in (sombra, sombra): d = c.depth_texture((n, n)); d.compare_func = "<="; d.filter = (c.LINEAR, c.LINEAR); d.repeat_x = d.repeat_y = False; s.S.append((d, c.framebuffer([], d)))
        s.img = c.texture_array((img, img, camadas), 4, bytes(img * img * camadas * 4)); s.img.filter = (c.LINEAR, c.LINEAR); s.img.repeat_x = s.img.repeat_y = False; s.bon = None; s.folhas([]); s.ossos = s.ossos2 = None; s.qv = c.buffer(np.array([-1, -1, 1, -1, -1, 1, 1, 1], "f4").tobytes()); s.iv = c.buffer(reserve=18 * 4 * 24000, dynamic=True)
        s.vf = c.vertex_array(s.pf, [(s.qv, "2f", "p"), (s.iv, "3f 4f 4f 4f 3f/i", "c", "t", "k", "q", "x")])
    def imagem(s, camada, rgba):
        """rgba: matriz (timg, timg, 4) uint8 de cima para baixo."""
        s.img.write(np.ascontiguousarray(rgba[::-1]).tobytes(), viewport=(0, 0, int(camada), s.timg, s.timg, 1))
    def folhas(s, L):
        """Folhas de textura dos bonecos: lista de (AH, AW, 4) uint8 de cima para baixo."""
        from .boneco import AW, AH, TILES
        if s.bon is not None and L and (s.bon.size[0] != AW or len(L) != s.bon.size[2]): s.bon.release(); s.bon = None
        if s.bon is None: w, h = (AW, AH) if L else (1, 1); s.bon = s.c.texture_array((w, h, max(1, len(L))), 4, None if L else bytes(4)); s.bon.repeat_x = s.bon.repeat_y = False
        if not L: return
        for i, x in enumerate(L): s.bon.write(np.ascontiguousarray(x).tobytes(), viewport=(0, 0, i, AW, AH, 1))
        s.bon.build_mipmaps(0, 4); s.bon.filter = (s.c.LINEAR_MIPMAP_LINEAR, s.c.LINEAR); T = np.zeros((17, 4)); T[:len(TILES)] = [(x / AW, y / AH, w / AW, h / AH) for x, y, w, h in TILES.values()]
        for p in (s.pm, s.ps): s._u(p, uTile=T)
    def muda(s, L, i0, v, c):
        """Troca posição e cor de alguns vértices (rosto que fala e pisca)."""
        V = L["V"]; n = len(v); V["p"][i0:i0 + n] = v; V["c"][i0:i0 + n] = c; L["g"][2].write(V[i0:i0 + n].tobytes(), offset=i0 * V.itemsize)
    def limpa(s):
        for l in s.lotes: [x.release() for x in l["g"]]
        s.lotes = []
    def carrega(s, m, movel=False, sombra=True):
        """Envia a malha. movel=True: usa vários ossos (não é cortada pela visão por caixa)."""
        V = np.zeros(len(m.v), np.dtype([("p", "3f4"), ("n", "3f4"), ("r", "3f4"), ("c", "4f2"), ("m", "2f4"), ("b", "4u2"), ("w", "4f2")])); V["p"], V["n"], V["r"], V["c"], V["b"], V["w"] = m.v, m.n, m.r, m.c, m.b, m.w; V["m"][:, 0] = m.m; V["m"][:, 1] = m.g; c = s.c; vb = c.buffer(V.tobytes()); ib = c.buffer(m.f.astype("i4").tobytes())
        fm = "3f 3f 3f 4f2 2f 4u2 4f2"; va = c.vertex_array(s.pm, [(vb, fm, "p", "n", "r", "c", "m", "b", "w")], ib); U = [x for x in ("p", "n", "r", "c", "m", "b", "w") if x in s.ps]; T = dict(p="3f", n="3f", r="3f", c="4f2", m="2f", b="4u2", w="4f2"); Z = dict(p=12, n=12, r=12, c=8, m=8, b=8, w=8)
        vs = c.vertex_array(s.ps, [(vb, " ".join(T[k] if k in U else f"{Z[k]}x" for k in T), *U)], ib); lo, hi = m.caixa_(); L = dict(va=va, vs=vs, c=(lo + hi) / 2, r=float(np.linalg.norm(hi - lo) / 2), movel=movel, sombra=sombra, g=(va, vs, vb, ib), tri=len(m.f), vis=True, V=V if (m.m == 30).any() else None); s.lotes.append(L); return L
    def _palheta(s, M, qual="ossos"):
        n = len(M); h = (n + 511) // 512; T = getattr(s, qual)
        if T is None or T.size[1] < h: T = s.c.texture((2048, h), 4, dtype="f4"); T.filter = (s.c.NEAREST, s.c.NEAREST); setattr(s, qual, T)
        B = np.zeros((h * 512, 4, 4), "f4"); B[:n] = M; T.write(B.tobytes(), viewport=(0, 0, 2048, h))
    def _u(s, p, **k):
        for a, v in k.items():
            if a not in p: continue
            u = p[a]
            if isinstance(v, np.ndarray):
                x = np.asarray(v, "f4")
                if u.array_length > 1: y = np.zeros((u.array_length, u.dimension), "f4"); x = x.reshape(-1, u.dimension)[:u.array_length]; y[:len(x)] = x; x = y
                u.write(x.tobytes())
            else: u.value = v
    def _tex(s, p, **k):
        for i, (a, t) in enumerate(k.items()):
            if a in p: t.use(i + 1); p[a].value = i + 1
    def _sombra(s, i, sol, foco, raio):
        R = base_y(-sol); c = np.asarray(foco, float); px = 2 * raio / s.S[i][0].size[0]; l = R.T @ c; l[0] = round(l[0] / px) * px; l[2] = round(l[2] / px) * px; c = R @ l; prof = 70 + raio
        L = np.zeros((4, 4)); L[0, :3] = R[:, 0] / raio; L[1, :3] = R[:, 2] / raio; L[2, :3] = R[:, 1] / prof; L[:3, 3] = -L[:3, :3] @ c; L[3, 3] = 1; s.S[i][1].use(); s.S[i][1].clear(depth=1.0); s._u(s.ps, uVP=L.T); s._tex(s.ps, uOssos=s.ossos, uRuido=s.ruido, uBon=s.bon); s._u(s.ps, uT=s.rel_, uVento=s.vento_)
        for l in s.lotes:
            if not (l["sombra"] and l["vis"]): continue
            if not l["movel"]:
                d = l["c"] - c; 
                if max(abs(d @ R[:, 0]), abs(d @ R[:, 2])) > raio + l["r"]: continue
            l["vs"].render()
        return L
    def quadro(s, t, estado, clima, fx=None, efe=None, q=0, abertura=.5 / 24, foco=None, sub=None, rel=None):
        """estado(t) -> (ossos (n,4,4), Cam, luzes [(x,y,z,raio, r,g,b)]). Devolve (H,W,3) uint8."""
        c = s.c; W, H = s.W, s.H; efe = efe or {}; n = sub or s.sub; c.enable(c.DEPTH_TEST); c.disable(c.BLEND | c.CULL_FACE); sol = norm(clima["sol"]); g = np.random.default_rng(q * 7 + 1); s.fa.use(); s.fa.clear(); rel = t if rel is None else rel; s.rel_ = rel; s.vento_ = clima.get("vento", 1.0); K = s._clima(clima, rel); cr = np.array(efe.get("crateras") or [[0, 0, 0, 0]], float); nc = len(efe.get("crateras") or [])
        tp = [t + abertura * ((i + .5) / n - .5) for i in range(n)] if n > 1 else [t]
        for i in range(n):
            ti = tp[i]; M, cam, lz = estado(ti); s._palheta(M); cam.asp = W / H; dx, dy = ((_halton(i + 1, 2) - .5) * 2 / W, (_halton(i + 1, 3) - .5) * 2 / H) if n > 1 else (0, 0); VP = cam.matriz(dx, dy)
            if n > 1: M2, c2, _ = estado(tp[i + 1] if i + 1 < n else tp[i - 1]); s._palheta(M2, "ossos2"); c2.asp = W / H; s._u(s.pm, uVP2=c2.matriz(dx, dy).T, uMede=1)
            else: s._u(s.pm, uMede=0)
            sj = norm(sol + g.normal(size=3) * clima.get("sol_mole", .005)) if n > 1 else sol; alvo = cam.p + cam.R[:, 1] * min(dist(cam.alvo, cam.p), 30.0); r0 = clima.get("sombra_perto") or lim(dist(cam.alvo, cam.p) * .9 + 3, 5, 22)
            if clima.get("sombras", 1):
                if i % 2 == 0: s.L0 = s._sombra(0, sj, alvo, r0)
                if i == 0 or not hasattr(s, "L1"): s.L1 = s._sombra(1, sj, cam.p + cam.R[:, 1] * 45, 85.0)
            s.fg.use(); s.fg.clear(0, 0, 0, 0, depth=1.0); c.disable(c.BLEND); c.enable(c.DEPTH_TEST); s._tex(s.pm, uOssos=s.ossos, uOssos2=s.ossos2 or s.ossos, uRuido=s.ruido, uImg=s.img, uBon=s.bon); s._u(s.pm, uVP=VP.T, uCam=tuple(cam.p), uSolM=tuple(sol), uVento=s.vento_, uT=rel, uCrat=cr, uNCrat=nc, uNoite=clima.get("noite", 0.0), uMolhado=clima.get("molhado", 0.0), uSub=i, uNSub=n)
            tf = math.tan(math.radians(cam.fov) / 2); cone = math.hypot(tf, tf * cam.asp)
            V_ = []
            for l in s.lotes:   # de perto para longe: o que fica escondido atrás nem chega a ser pintado
                if not l["vis"]: continue
                if not l["movel"]:
                    d = l["c"] - cam.p; z = float(d @ cam.R[:, 1])
                    if z < -l["r"] or math.sqrt(max(0., float(d @ d) - z * z)) > max(z, 0) * cone + l["r"] * math.sqrt(1 + cone * cone): continue
                    V_.append((math.sqrt(float(d @ d)) + (l["r"] if l["r"] > 9 else 0), len(V_), l))
                else: V_.append((0.0, len(V_), l))
            for _, _, l in sorted(V_, key=lambda q: q[:2]): l["va"].render()
            c.disable(c.DEPTH_TEST); c.blend_func = c.ONE, c.ONE; (s.f1 if n > 1 else s.fa).use(); LP = np.array([x[:4] for x in lz] or [[0] * 4], float)[:16]; LC = np.array([[*x[4:7], 0] for x in lz] or [[0] * 4], float)[:16]; inv = np.linalg.inv(VP)
            s._tex(s.pl, tA=s.A, tN=s.N, tE=s.E, tX=s.X, tD=s.D, tS0=s.S[0][0], tS1=s.S[1][0], uRuido=s.ruido); s._u(s.pl, uInv=inv.T, uVP=VP.T, uL0=s.L0.T, uL1=s.L1.T, uCam=tuple(cam.p), uT=rel, uRes=(W, H), uLP=LP, uLC=LC, uNL=min(16, len(lz)), uSub=i, uNSub=n, uPeso=1.0, **K); s.q[s.pl].render()
            if n > 1:
                for md, fb, tx_ in ((0, s.fv1, dict(tV=s.V)), (1, s.fv2, dict(tM=s.v1)), (2, s.fa, dict(tC=s.t1, tV=s.V, tD=s.D, tM=s.v2))):
                    fb.use(); (c.enable(c.BLEND) if md == 2 else None); s._tex(s.pr, **tx_, uRuido=s.ruido); s._u(s.pr, uModo=md, uRes=(W, H), uPeso=1.0 / n, uSub=i); s.q[s.pr].render()
                c.disable(c.BLEND)
        c.disable(c.BLEND); M, cam, lz = estado(t); cam.asp = W / H; VP = cam.matriz(); inv = np.linalg.inv(VP); cor_ = s.ac
        if foco: s.f1.use(); s._tex(s.pd, tC=cor_, tD=s.D, uRuido=s.ruido); s._u(s.pd, uInv=inv.T, uCam=tuple(cam.p), uFoco=(float(foco[0]), .055 * float(foco[1]), .012, .0022), uAsp=H / W); s.q[s.pd].render(); cor_ = s.t1
        # efeitos
        s.ff.use(); s.ff.clear(); tem = fx is not None and len(fx)
        if tem:
            fx = np.asarray(fx, "f4"); d = (fx[:, :3] - cam.p) @ cam.R[:, 1]; tam = np.maximum(fx[:, 3], fx[:, 4]); fx = fx[d > -tam]; d = d[d > -tam]; o = np.argsort(-d); fx = fx[o][-24000:]; mole = np.isin(fx[:, 11], FX_MOLE)
            s._tex(s.pf, tD=s.D, tG=s.N, uRuido=s.ruido); s._u(s.pf, uVP=VP.T, uInv=inv.T, uDir=tuple(cam.R[:, 0]), uCima=tuple(cam.R[:, 2]), uCam=tuple(cam.p), uT=rel, uLP=LP, uLC=LC, uNL=min(16, len(lz)), **K); c.enable(c.BLEND); c.blend_func = c.ONE, c.ONE_MINUS_SRC_ALPHA
            for fb, sel in ((s.fm, mole), (s.ff, ~mole)):
                L = fx[sel]; fb.use()
                if fb is s.fm: fb.clear()
                if len(L): s._tex(s.pf, tD=s.D, tG=s.N, uRuido=s.ruido); s._u(s.pf, uTela=tuple(float(v) for v in fb.size)); s.iv.orphan(s.iv.size); s.iv.write(L.tobytes()); s.vf.render(c.TRIANGLE_STRIP, vertices=4, instances=len(L))
                if fb is s.fm:
                    c.disable(c.BLEND); s.f2.use(); s._tex(s.pj, tC=cor_, tF=s.m1, tD=s.D); s._u(s.pj, uNOnda=0, uAsp=H / W, uFaz=(*[float(v) for v in s.m1.size], 1 / W, 1 / H)); s.q[s.pj].render(); cor_ = s.t2; c.enable(c.BLEND)
            c.disable(c.BLEND)
        al = s.f1 if cor_ is not s.t1 else s.f2; on = []
        for x in efe.get("ondas", [])[:6]:
            X = cam.tela(x[0]); 
            if X[2] > .3: on.append((X[0], 1 - X[1], x[1] / X[2] / math.tan(math.radians(cam.fov) / 2) / 2, x[2]))
        al.use(); s._tex(s.pj, tC=cor_, tF=s.fx_, tD=s.D); s._u(s.pj, uFaz=(*[float(v) for v in s.fx_.size], 1 / W, 1 / H), uOnda=np.array(on or [[0] * 4], float), uNOnda=len(on), uAsp=H / W); s.q[s.pj].render(); cor_ = s.t1 if al is s.f1 else s.t2
        # brilho
        an = cor_; cp = np.array([.5, .5])
        for i, (a, fa, b, fb) in enumerate(s.bl):
            for pr, fbo, src in ((0, fa, an), (1, fb, a), (1, fa, b)): fbo.use(); s._tex(s.pb, t=src); w, h = src.size; s._u(s.pb, uModo=pr, uPx=(1 / w, 1 / h) if pr == 0 else ((1.0 / w, 0.0) if fbo is fb else (0.0, 1.0 / h)), uLim=clima.get("brilho_de", 1.45) if i == 0 and pr == 0 else 0.0); s.q[s.pb].render()
            an = a
        sp = cam.tela(cam.p + sol * 400); raio = clima.get("raios", 0.0) * (1 if sp[2] > 0 and abs(sp[0] - .5) < 1.3 and abs(sp[1] - .5) < 1.1 else 0)
        s.frb.use(); s._tex(s.pb, t=s.ac, tD=s.D); s._u(s.pb, uModo=3, uPx=(2 / W, 2 / H)); s.q[s.pb].render(); s.fr.use(); s.fr.clear()
        if raio > 0: s._tex(s.pb, t=s.rb); s._u(s.pb, uModo=2, uC=(sp[0], 1 - sp[1]), uPx=(0, 0)); s.q[s.pb].render()
        ce = efe.get("centro", (.5, .5)); s.fs.use(); s._tex(s.pz, tC=cor_, tB0=s.bl[0][0], tB1=s.bl[1][0], tB2=s.bl[2][0], tB3=s.bl[3][0], tR=s.rai, tN=s.N, uRuido=s.ruido)
        s._u(s.pz, uRes=(W, H), uCor1=(clima.get("exp", 1.0) * efe.get("exp", 1.0), clima.get("contraste", 1.08), clima.get("sat", 1.12), clima.get("vinheta", .28)), uCor2=(clima.get("brilho", .36), raio, clima.get("grao", .022), clima.get("aberra", .005) + efe.get("aberra", 0.0)), uTomS=tuple(clima.get("tom_s", (1, 1, 1))), uTomL=tuple(clima.get("tom_l", (1, 1, 1))),
            uAcao=(float(efe.get("linhas", 0)), float(efe.get("impacto", 0)), float(efe.get("clarao", 0)), float(efe.get("zoom", 0))), uCentro=(float(ce[0]), 1 - float(ce[1])), uQuadro=float(q), uPreto=float(efe.get("preto", 0))); s.q[s.pz].render()
        s.ult = (cam, M); return np.frombuffer(s.fs.read(components=3), "u1").reshape(H, W, 3)[::-1]
    def grupos(s):
        """Número do grupo por pixel (para conferir quem aparece e quanto)."""
        return np.frombuffer(s.fg.read(attachment=1, components=4, dtype="f2"), "f2").reshape(s.H, s.W, 4)[::-1, :, 3]
    def _clima(s, k, t):
        L = lambda c, f=1.0: tuple(float(x) ** 2.2 * f for x in cor(c)); pl = k.get("planetas", []); a = np.zeros((3, 4)); b, d = a.copy(), a.copy()
        for i, p in enumerate(pl[:3]): a[i] = [*norm(p["dir"]), p["raio"]]; b[i] = [*L(p["cor"]), p.get("anel", 0)]; d[i] = [*L(p.get("cor2", p["cor"])), p.get("faixas", 0)]
        sc = k.get("sol_forca", 1.5)
        return dict(uSol=tuple(norm(k["sol"])), uSolCor=L(k.get("sol_cor", "#fff0d8"), sc), uZen=L(k["zenite"], k.get("ceu_forca", 1.0)), uHor=L(k["horizonte"], k.get("ceu_forca", 1.0)), uChaoCeu=L(k.get("abaixo", k["horizonte"]), .8), uNuvemL=L(k.get("nuvem", "#ffffff"), 1.25), uNuvemS=L(k.get("nuvem_s", "#9fb2d0")), uNebA=L(k.get("neb_a", "#7a2bd6")), uNebB=L(k.get("neb_b", "#1f7be0")),
            uCeu=(k.get("nuvens", .0), k.get("estrelas", 0.0), k.get("nebulosa", 0.0), 1.0), uCeu2=(k.get("cumulos", 0.0), k.get("vortice", 0.0), k.get("vento_ceu", 1.0), k.get("aurora", 0.0)), uPlan=a, uPlanC=b, uPlanD=d, uNPlan=min(3, len(pl)), uRede=tuple(float(x) for x in k.get("vortice_dir", (0, 1, .6))), uRedeC=L(k.get("vortice_cor", "#8a3cff"), 1.6),
            uAmbC=L(k.get("amb", "#9db8e6"), k.get("amb_forca", .72)), uAmbB=L(k.get("amb_b", "#8a7a6c"), k.get("amb_forca", .72) * .7), uSombra=L(k.get("sombra", "#b9a8e0"), 1.25), uNevoa=L(k.get("nevoa", k["horizonte"])), uRim=L(k.get("rim", "#dfeaff"), k.get("rim_forca", .7)), uNev=(k.get("nevoa_dens", .004), k.get("nevoa_alt", .03), k.get("nevoa_sol", .6), k.get("nevoa_de", 12.0)), uCheia=L(k.get("cheia", "#fff1e4"), k.get("cheia_forca", .30)), uTraco=float(k.get("traco", 1.0)), uEstilo=float(k.get("estilo", .75)))
def _halton(i, b):
    f, r = 1.0, 0.0
    while i > 0: f /= b; r += f * (i % b); i //= b
    return r
# ---- efeitos: uma linha de 18 números por partícula
def parte(c, tam, giro=0.0, modo=0, cor_=(1, 1, 1), a=1.0, tipo=0, idade=0.0, sem=0.0, ex=0.0, eixo=(0, 0, 1)):
    """modo 0 = de frente para a câmera, 1 = esticada no eixo, 2 = deitada com o eixo de normal. Aceita vetores (n partículas)."""
    c = np.atleast_2d(np.asarray(c, "f4")); n = len(c); P = np.empty((n, 18), "f4"); P[:, :3] = c; tam = np.asarray(tam, "f4"); tam = np.stack([tam, tam], -1) if tam.ndim < 2 and not (tam.ndim == 1 and tam.shape == (2,) and n != 2) else tam
    P[:, 3:5] = tam; P[:, 5] = giro; P[:, 6] = modo; P[:, 7:10] = cor_; P[:, 10] = a; P[:, 11] = tipo; P[:, 12] = idade; P[:, 13] = sem; P[:, 14] = ex; P[:, 15:18] = eixo; return P
