"""Destruição de verdade: cada parede, laje, vidro e móvel é feito de pedaços ligados entre si. Golpes soltam pedaços, o peso que sobra procura apoio,
o que não aguenta cede, e o que cai quebra de novo ao bater. A simulação roda uma vez, fica gravada e toca em qualquer velocidade."""
from .base import *
from .malha import Malha, junta, MAT
# densidade (kg/m3), resistência da ligação (N/m2), dureza na batida, quique, atrito
TIPOS = dict(concreto=(2200, 9e5, 1.0, .05, .9), tijolo=(1700, 3.2e5, .55, .05, .9), vidro=(2400, 5e4, .05, .1, .5), madeira=(520, 5e5, .6, .15, .7), metal=(900, 3e6, 2.6, .12, .6), ferro=(5200, 6e6, 4.0, .1, .6), pedra=(2300, 1.4e6, 1.3, .05, .95), terra=(1300, 1e5, .3, .0, 1.0), planta=(90, 4e5, .5, .2, .7), movel=(260, 4e5, .45, .15, .7), gelo=(900, 4e5, .35, .1, .2), cristal=(2000, 5e5, .6, .2, .5))
def _planos(pts):
    """Planos (n, d) do casco convexo."""
    from scipy.spatial import ConvexHull
    try: h = ConvexHull(pts, qhull_options="QJ"); e = np.unique(np.round(h.equations, 3), axis=0); return e, h.volume
    except Exception: lo, hi = pts.min(0), pts.max(0); return np.r_[np.c_[np.eye(3), -hi], np.c_[-np.eye(3), lo]], float(np.prod(np.maximum(hi - lo, .02)))
class Mundo:
    def __init__(s, chao=0.0, grav=9.8, hz=120):
        s.portas = []
        s.chao, s.grav, s.hz = chao, grav, hz; s.malhas = []; s.pts = []; s.pl = []; s.vol = []; s.tipo = []; s.fixa = []; s.est = []; s.nest = 0; s.solta = []; s.resist = []; s.nomes = []; s.ev = []; s.atores = []; s.lig_ok = []; s.fantasma = []; s.some = []
    def nova(s, nome="", solta=False, resist=2.2):
        """Abre uma construção (ou objeto). solta=True: objeto que pode ser empurrado inteiro (carro, mesa)."""
        s.nest += 1; s.solta.append(solta); s.resist.append(resist); s.nomes.append(nome); return s.nest - 1
    def peca(s, malha, tipo="concreto", fixa=False, est=None, pts=None, planos=None, vol=None, fantasma=False, some=False):
        """Um pedaço. pts = cantos do casco convexo (se faltar, sai da malha). fantasma: quebra e some sem colisão (folhagem, luz)."""
        p = np.asarray(malha.v if pts is None else pts, float); p = np.unique(np.round(p, 4), axis=0)
        if planos is None: planos, v_ = _planos(p); vol = vol or v_
        s.malhas.append(malha); s.pts.append(p); s.pl.append(np.asarray(planos, float)); s.vol.append(max(1e-4, vol)); s.tipo.append(tipo); s.fixa.append(fixa); s.est.append(s.nest - 1 if est is None else est); s.fantasma.append(fantasma); s.some.append(some); return len(s.malhas) - 1
    # ---- o que acontece
    def golpe(s, t, p, d, raio=.6, forca=8.0, vidros=0.0, abre=.35): s.ev.append(dict(k="golpe", t=t, p=pos3(p), d=norm(d), r=raio, f=forca, vid=vidros, abre=abre)); return s
    def explode(s, t, p, raio=3.0, forca=14.0, vidros=None): s.ev.append(dict(k="explode", t=t, p=pos3(p), r=raio, f=forca, vid=vidros if vidros is not None else raio * 3)); return s
    def atravessa(s, f, t0, t1, raio=.55, k=.75): s.ev.append(dict(k="varre", t=t0, t1=t1, f=f, r=raio, kv=k)); return s
    def raio(s, f0, f1, t0, t1, raio=.9, forca=16.0): s.ev.append(dict(k="feixe", t=t0, t1=t1, f0=f0, f1=f1, r=raio, f=forca)); return s
    def derruba(s, est, t, lado=None, parte=.6): s.ev.append(dict(k="derruba", t=t, est=est, lado=None if lado is None else norm(pos3(lado)), q=parte)); return s
    def vidros(s, t, p, raio): s.ev.append(dict(k="vidros", t=t, p=pos3(p), r=raio)); return s
    def empurra(s, est, t, v, gira=(0, 0, 0)): s.ev.append(dict(k="lanca", t=t, est=est, v=pos3(v), w=pos3(gira))); return s
    def ator(s, f, raio=.28, alt=1.2): s.atores.append((f, raio, alt)); return s
    def chave(s): 
        h = hashlib.md5()
        for p in s.pts: h.update(np.round(p, 3).tobytes())
        h.update(repr((s.tipo, s.fixa, s.est, s.solta, s.resist, s.grav, s.chao, 16)).encode())
        for e in s.ev: h.update(repr([(k, np.round(v, 3).tolist() if isinstance(v, np.ndarray) else v) for k, v in e.items() if not callable(v)]).encode()); [h.update(np.round([np.asarray(f(u)) for u in np.linspace(e["t"], e["t1"], 24)], 2).tobytes()) for f in e.values() if callable(f)]
        for f, r, a in s.atores: h.update(np.round([f(u) for u in np.arange(0, max([12.0] + [e["t"] + 5 for e in s.ev]), .25)], 2).tobytes())
        return h.hexdigest()[:18]
    # ---- ligações: pedaços que encostam
    def _liga(s):
        from scipy.spatial import cKDTree
        n = len(s.pts); s.C = np.array([p.mean(0) for p in s.pts]); lo = np.array([p.min(0) for p in s.pts]); hi = np.array([p.max(0) for p in s.pts]); s.lo, s.hi = lo, hi; est = np.array(s.est); R = np.linalg.norm(hi - lo, axis=1) / 2; am = []
        for p in s.pts: q = p[: 24]; m = (q[:, None] + q[None]).reshape(-1, 3) / 2; am.append(m)
        # pares por caixa: ordena em x
        o = np.argsort(lo[:, 0]); L = []; ls = lo[o]; hs = hi[o]; E = .035
        for a in range(n):
            b = np.searchsorted(ls[:, 0], hs[a, 0] + E); k = np.arange(a + 1, b)
            if not len(k): continue
            k = k[(est[o[k]] == est[o[a]]) & (ls[k, 1] < hs[a, 1] + E) & (hs[k, 1] > ls[a, 1] - E) & (ls[k, 2] < hs[a, 2] + E) & (hs[k, 2] > ls[a, 2] - E)]
            i = o[a]
            for j in o[k]:
                ar = 0
                for x, y in ((i, j), (j, i)):
                    P = am[x]; e = s.pl[y]; d = (P @ e[:, :3].T + e[:, 3]).max(1) < .03
                    if d.any(): q = P[d]; sp = np.sort(q.max(0) - q.min(0)); ar = max(ar, max(.015, sp[2] * max(sp[1], .05)))
                if ar > 0: L.append((i, j, ar))
        s.L = np.array([(a, b) for a, b, _ in L], int).reshape(-1, 2); s.A = np.array([x[2] for x in L], float)
    def prepara(s):
        n = len(s.malhas); T = [TIPOS[t] for t in s.tipo]; s.M = np.array([v * t[0] for v, t in zip(s.vol, T)]); s.Rs = np.array([t[1] for t in T]); s.Du = np.array([t[2] for t in T]); s.est_ = np.array(s.est, int); s.fx = np.array(s.fixa, bool); s._liga(); s.vidro = np.array([t == "vidro" for t in s.tipo]); s.viva = np.ones(len(s.L), bool); 
        s.A0 = np.zeros(n); [np.add.at(s.A0, s.L[:, k], s.A) for k in (0, 1)] if len(s.L) else None
        s._cortes(np.ones(n, bool), True)
    def _cortes(s, ok, inicio=False):
        """Andar por andar: área que ainda segura x peso de cima. Devolve as ligações dos andares que cedem."""
        if inicio: s.ct = {}
        cai = []
        if not len(s.L): return cai
        za, zb = s.C[s.L[:, 0], 2], s.C[s.L[:, 1], 2]; lo, hi = np.minimum(za, zb), np.maximum(za, zb); eb = s.est_[s.L[:, 0]]; f = s.Rs[s.L].min(1) / 1e6
        for e in range(s.nest):
            if s.solta[e] or (not inicio and e not in s.ct): continue
            m = (s.est_ == e) & ok
            if not m.any(): continue
            if inicio:
                z = s.C[m, 2]; h = z.max() - z.min()
                if h < 2 or m.sum() < 12: continue
                s.ct[e] = dict(z=np.arange(z.min() + .4, z.max() - .5, .75), r=[])
            le = np.where(s.viva & (eb == e) & ok[s.L[:, 0]] & ok[s.L[:, 1]])[0]; c = s.ct[e]; P = s.M * m
            for k, z in enumerate(c["z"]):
                q = le[(lo[le] < z) & (hi[le] >= z)]; ac = m & (s.C[:, 2] > z); w = P[ac].sum()
                if w < 200: (c["r"].append(0) if inicio else None); continue
                a = (s.A[q] * f[q]).sum(); r = w / max(a, 1e-6)
                if inicio: c["r"].append(r); continue
                if c["r"][k] <= 0 or not len(q): continue
                fora = False
                if len(q) > 2: mi = .5 * (s.C[s.L[q, 0]] + s.C[s.L[q, 1]])[:, :2]; cm = (P[ac, None] * s.C[ac]).sum(0)[:2] / w; b0, b1 = mi.min(0), mi.max(0); mg = (b1 - b0) * .06; fora = bool((cm < b0 + mg).any() or (cm > b1 - mg).any()) and s.hi[ac, 2].max() - z > 1.2
                if r / c["r"][k] > s.resist[e] or fora: cai.append(q); break
        return cai
    def _nivel(s, ok):
        from scipy.sparse import csr_matrix; from scipy.sparse.csgraph import dijkstra
        n = len(s.M); v = s.viva & ok[s.L[:, 0]] & ok[s.L[:, 1]]; L = s.L[v]; anc = np.where(s.fx & ok)[0]
        if not len(anc): return np.full(n, np.inf), v
        G = csr_matrix((np.ones(len(L)), (L[:, 0], L[:, 1])), (n, n)); return dijkstra(G, directed=False, indices=anc, unweighted=True, min_only=True), v
    def _fiapos(s, ok):
        """Pedaços que ficaram presos por quase nada."""
        A = np.zeros(len(s.M)); L = s.L[s.viva]; [np.add.at(A, L[:, k], s.A[s.viva]) for k in (0, 1)]; q = ok & ~s.fx & (A < .24 * s.A0) & (A > 0); return (q[s.L[:, 0]] | q[s.L[:, 1]]) & s.viva
    # ---- simulação
    def simula(s, dur, cache=None, avisa=None):
        ch = s.chave(); arq = os.path.join(cache or os.path.join(os.path.expanduser("~"), ".cache", "estudio-epico"), f"fis_{ch}_{dur:.2f}.npz")
        if os.path.exists(arq): return Gravacao(s, dict(np.load(arq)))
        from panda3d.bullet import BulletWorld, BulletRigidBodyNode, BulletPlaneShape, BulletConvexHullShape, BulletCapsuleShape, ZUp; from panda3d.core import Vec3, Point3, TransformState, LQuaternionf, BitMask32
        s.prepara(); n = len(s.M); W = BulletWorld(); W.setGravity(Vec3(0, 0, -s.grav)); dt = 1 / s.hz; T = [TIPOS[t] for t in s.tipo]; M1, M2, M4 = BitMask32.bit(1), BitMask32.bit(2), BitMask32.bit(3)
        pl = BulletRigidBodyNode("chao"); pl.addShape(BulletPlaneShape(Vec3(0, 0, 1), s.chao)); pl.setFriction(.9); pl.setIntoCollideMask(M1 | M2); W.attachRigidBody(pl); g = rng("fis", ch)
        H = [None] * n
        def casco(i):
            if H[i] is None: h = BulletConvexHullShape(); c = s.C[i]; q = (s.pts[i] - c) * .93; [h.addPoint(Point3(*map(float, x))) for x in (q if len(q) <= 32 else q[np.linspace(0, len(q) - 1, 32).astype(int)])]; h.setMargin(.012); H[i] = h
            return H[i]
        est = [None] * n; corpo = np.full(n, -1); B = []   # corpo: dict(no, c0, ps, m)
        def estatico(i):
            if s.fantasma[i]: return
            b = BulletRigidBodyNode(f"e{i}"); b.addShape(casco(i), TransformState.makePos(Point3(*map(float, s.C[i])))); b.setFriction(T[i][4]); b.setRestitution(T[i][3]); b.setIntoCollideMask(M1); b.setPythonTag("e", i); W.attachRigidBody(b); est[i] = b
        def novo(ps, R=None, pos0=None, c_=None, v=None, w=None, dorme=False):
            ps = np.asarray(ps); m = float(s.M[ps].sum()); c0 = (s.M[ps, None] * s.C[ps]).sum(0) / m; b = BulletRigidBodyNode(f"d{len(B)}"); sol = [i for i in ps if not s.fantasma[i]] or [ps[0]]
            for i in sol: b.addShape(casco(i), TransformState.makePos(Point3(*map(float, s.C[i] - c0))))
            b.setMass(max(.2, m)); i0 = ps[np.argmax(s.M[ps])]; b.setFriction(T[i0][4]); b.setRestitution(T[i0][3]); b.setLinearDamping(.02); b.setAngularDamping(.12); b.setLinearSleepThreshold(.35); b.setAngularSleepThreshold(.5); b.setIntoCollideMask(M1 | M2); b.setPythonTag("d", len(B))
            R = np.eye(3) if R is None else R; p = c0 if pos0 is None else pos0 + R @ (c0 - c_); q = quat(R); b.setTransform(TransformState.makePosQuatScale(Point3(*map(float, p)), LQuaternionf(*map(float, q)), Vec3(1, 1, 1))); W.attachRigidBody(b)
            if v is not None: b.setLinearVelocity(Vec3(*map(float, np.clip(v, -60, 60))))
            if w is not None: b.setAngularVelocity(Vec3(*map(float, np.clip(w, -25, 25))))
            b.setActive(not dorme, not dorme); k = len(B); B.append(dict(no=b, c0=c0, ps=ps, m=m, t=-1.0)); corpo[ps] = k; return k
        for e in range(s.nest):
            ps = np.where(s.est_ == e)[0]
            if not len(ps): continue
            if s.solta[e]: novo(ps, dorme=True)
            else: [estatico(i) for i in ps]
        # atores que empurram o entulho
        AT = []
        for f, r, a in s.atores: b = BulletRigidBodyNode("ator"); b.addShape(BulletCapsuleShape(r, a, ZUp)); b.setKinematic(True); b.setIntoCollideMask(M2); AT.append([b, f, a, False, np.asarray(f(0), float)])
        quebras = []; ev = sorted(s.ev, key=lambda e: e["t"]); ativos = []; teima = []; ie = 0; F = int(dur * 60) + 2; PP = np.zeros((F, n, 3), "f4"); QQ = np.zeros((F, n, 4), "f4"); QQ[..., 0] = 1; PP[:] = s.C; t_sol = np.full(n, 1e9); sujo = False; t = 0.0; passos = s.hz // 60; lim_corpos = 2200
        def est_de(k): ts = B[k]["no"].getTransform(); p = ts.getPos(); q = ts.getQuat(); return np.array([p[0], p[1], p[2]]), de_quat(np.array([q[0], q[1], q[2], q[3]]))
        def onde():
            P = s.C.copy(); vv = [k for k, b in enumerate(B) if b["no"] is not None]
            if vv: ts = [B[k]["no"].getTransform() for k in vv]; p = np.array([tuple(x.getPos()) for x in ts]); R = de_quat(np.array([tuple(x.getQuat()) for x in ts])); ix = np.full(len(B), -1); ix[vv] = np.arange(len(vv)); dn = np.where(corpo >= 0)[0]; j = ix[corpo[dn]]; P[dn] = p[j] + np.einsum("nab,nb->na", R[j], s.C[dn] - np.array([B[k]["c0"] for k in vv])[j])
            return P
        PO = [s.C.copy(), -1.0]
        def posicoes():
            if PO[1] != t: PO[0], PO[1] = onde(), t
            return PO[0]
        def solta(ps, vel, giro=6.0):
            """Pedaços ps viram corpos soltos com velocidade vel (n,3)."""
            nonlocal sujo
            ps = np.asarray(ps, int); dono = {}
            for i, v in zip(ps, vel):
                k = corpo[i]; m = (s.L[:, 0] == i) | (s.L[:, 1] == i) if len(ps) < 4 else None
                if k < 0:
                    if est[i] is not None: W.removeRigidBody(est[i]); est[i] = None
                    novo([i], v=v, w=g.normal(size=3) * giro); t_sol[i] = min(t_sol[i], t); quebras.append((t, *s.C[i], s.vol[i], MAT_[i], np.linalg.norm(v)))
                else: dono.setdefault(k, []).append((i, v))
            vv = np.isin(s.L, ps).any(1) if len(s.L) else np.zeros(0, bool); s.viva[vv] = False
            for k, L in dono.items():
                if len(B[k]["ps"]) == 1: b = B[k]["no"]; b.setActive(True, True); b.setLinearVelocity(Vec3(*map(float, np.clip(L[0][1], -60, 60)))); t_sol[L[0][0]] = min(t_sol[L[0][0]], t)
                else: parte_(k, {i: v for i, v in L})
            sujo = True; acorda(s.C[ps] if len(ps) < 400 else s.C[ps[::5]])
        def acorda(C):
            lo, hi = C.min(0) - 1.2, C.max(0) + 2.0
            for b in B:
                if b["no"] is not None and not b["no"].isActive():
                    p = b["no"].getTransform().getPos()
                    if lo[0] < p[0] < hi[0] and lo[1] < p[1] < hi[1] and lo[2] < p[2] < hi[2]: b["no"].setActive(True, True)
        def comps(ps):
            from scipy.sparse import csr_matrix; from scipy.sparse.csgraph import connected_components
            ix = np.full(n, -1); ix[ps] = np.arange(len(ps)); m = s.viva & (ix[s.L[:, 0]] >= 0) & (ix[s.L[:, 1]] >= 0); L = ix[s.L[m]]; return connected_components(csr_matrix((np.ones(len(L)), (L[:, 0], L[:, 1])), (len(ps), len(ps))), False)
        def parte_(k, vel=None, vant=None):
            """Divide o corpo k conforme as ligações que sobraram."""
            b = B[k]; ps = b["ps"]; nc, lb = comps(ps)
            if nc == 1 and not vel: return
            p, R = est_de(k); v = b["no"].getLinearVelocity(); v = np.array([v[0], v[1], v[2]]); w = b["no"].getAngularVelocity(); w = np.array([w[0], w[1], w[2]])
            if vant is not None: v = mix(v, vant[0], .65); w = mix(w, vant[1], .5)
            W.removeRigidBody(b["no"]); b["no"] = None
            for c in range(nc):
                q = ps[lb == c]; ce = p + R @ ((s.M[q, None] * s.C[q]).sum(0) / s.M[q].sum() - b["c0"]); ve = v + np.cross(w, ce - p) + g.normal(size=3) * .25
                if vel and len(q) == 1 and q[0] in vel: ve = vel[q[0]]
                novo(q, R, p, b["c0"], ve, w + g.normal(size=3) * (1.6 if len(q) == 1 else .1)); t_sol[q] = np.minimum(t_sol[q], t)
                if len(q) < 12: quebras.extend((t, *(p + R @ (s.C[i] - b["c0"])), s.vol[i], MAT_[i], np.linalg.norm(ve)) for i in q)
        MAT_ = np.array([list(TIPOS).index(x) for x in s.tipo])
        def fere(p, d, r, f, abre=.35, radial=.5, cone=1.0, vel=None):
            """Abre um buraco em p na direção d. Devolve quantos pedaços soltou."""
            P = posicoes(); D = P - p; l = np.linalg.norm(D, axis=1); ex = np.linalg.norm(s.hi - s.lo, axis=1) * .22; q = np.where(l - ex < r)[0]; q = q[~s.fx[q] | (s.lo[q, 2] > s.chao - .05)]
            if not len(q): return 0
            # perto: voa; borda: solta e cai
            k = lim_v(1 - (l[q] - ex[q]) / r); base = d * f if vel is None else vel; V = base * (k[:, None] * .75 + .25) * g.uniform(.55, 1.15, (len(q), 1)) * (np.minimum(1, (60 / np.maximum(s.M[q], 1)) ** .12)[:, None]) + D[q] / np.maximum(l[q], .05)[:, None] * f * radial * k[:, None] * g.uniform(.4, 1.2, (len(q), 1)) + g.normal(size=(len(q), 3)) * f * .07 + np.array([0, 0, f * .10]) * k[:, None]
            solta(q, V); # trinca em volta
            if len(s.L): m = .5 * (P[s.L[:, 0]] + P[s.L[:, 1]]); dl = np.linalg.norm(m - p, axis=1); s.viva[(dl < r * (1 + abre * 1.6)) & (g.random(len(dl)) < .75 - .5 * (dl / (r * (1 + abre * 1.6))))] = False
            return len(q)
        def lim_v(x): return np.clip(x, 0, 1)
        def quebra_vidros(p, r, d=None):
            P = posicoes(); l = np.linalg.norm(P - p, axis=1); q = np.where(s.vidro & (l < r) & (t_sol > 1e8) & (g.random(n) < 1.25 - l / r))[0]
            if len(q): D = (P[q] - p) / np.maximum(l[q], .1)[:, None]; solta(q, D * (5.5 * (1 - l[q] / r)[:, None] + .8) + g.normal(size=(len(q), 3)) * .6, 9)
        def cede(e):
            """Prédio condenado não para de pé em cima do próprio entulho: o bloco que assentou perde o andar de baixo, depois o outro, até virar monte."""
            tudo = np.where(s.est_ == e["est"])[0]; P = posicoes(); gr = [q for q in ([np.where((s.est_ == e["est"]) & (corpo < 0) & (s.C[:, 2] > s.chao + 2.6))[0]] + [b["ps"] for b in B if b["no"] is not None and len(b["ps"]) >= 30 and s.est_[b["ps"][0]] == e["est"]]) if len(q) >= 30]
            e["n"] += 1; e["t"] = t + .30
            if e["n"] > 26 or not gr: teima.remove(e); return
            for q in gr:
                k = corpo[q[0]]; vz = B[k]["no"].getLinearVelocity()[2] if k >= 0 else 0.0; z = P[q, 2]; z0 = np.quantile(z, .02); alt = z.max() - z0
                if vz < -2.2 or (k >= 0 and z.max() < s.chao + 3.6): continue
                f = q[z < z0 + min(3.2, max(1.2, alt * .5))]
                if e["lado"] is not None and len(f) > 12: pr = (P[f] - P[q].mean(0)) @ e["lado"]; f = f[pr > np.quantile(pr, .30)]
                m = (np.isin(s.L[:, 0], q)) & (np.abs(P[s.L[:, 0], 2] - P[s.L[:, 1], 2]) > .9) & (P[s.L[:, 0], 2] < z0 + 7); s.viva[m & (g.random(len(m)) < .45)] = False   # a parede logo acima racha
                solta(f, g.normal(size=(len(f), 3)) * 1.1 + (e["lado"] * 1.6 if e["lado"] is not None else 0) + [0, 0, -1.0], 2)
                if k >= 0 and B[corpo[q[-1]]]["no"] is not None and len(B[corpo[q[-1]]]["ps"]) > 1: parte_(corpo[q[-1]])
        ult_t = -1.0; import time; rel = time.time(); rel0 = rel
        for fr in range(F):
            if avisa and time.time() - rel > 8: rel = time.time(); avisa(f"  física: {t:.1f} de {dur:.1f} s ({n} pedaços, {sum(b['no'] is not None and b['no'].isActive() for b in B)} em movimento, {rel - rel0:.0f} s)")
            for _ in range(passos):
                while ie < len(ev) and ev[ie]["t"] <= t + 1e-9:
                    e = ev[ie]; ie += 1; k = e["k"]
                    if k == "golpe": fere(e["p"], e["d"], e["r"], e["f"], e["abre"]); (quebra_vidros(e["p"], e["vid"]) if e["vid"] > 0 else None)
                    elif k == "explode": fere(e["p"], np.array([0, 0, .35]), e["r"], e["f"], .5, 1.0); quebra_vidros(e["p"], e["vid"])
                    elif k == "vidros": quebra_vidros(e["p"], e["r"])
                    elif k in ("varre", "feixe"): ativos.append(e)
                    elif k == "racha":   # a laje cede: o bloco que está descendo se abre em pedaços grandes, do tamanho de um cômodo
                        ps = np.where((s.est_ == e["est"]) & (s.C[:, 2] > e["z"][0]) & (s.C[:, 2] < e["z"][1]))[0]
                        if len(ps):
                            cel = np.floor((s.C + e["d"]) / np.array([2.7, 2.7, 3.0])).astype(int); m = np.isin(s.L, ps).any(1); cruza = (cel[s.L[:, 0]] != cel[s.L[:, 1]]).any(1); s.viva[m & (g.random(len(s.L)) < np.where(cruza, 1.1, e.get("miudo", .10)))] = False; sujo = True
                            for c_ in np.unique(corpo[ps]):
                                if c_ >= 0 and len(B[c_]["ps"]) > 1: parte_(c_)
                            eixo_ = s.C[s.est_ == e["est"]].mean(0)   # cada pedaço de andar tomba para fora e gira: o prédio se desmancha em vez de descer inteiro
                            for c_ in np.unique(corpo[ps]):
                                if c_ < 0 or B[c_]["no"] is None or len(B[c_]["ps"]) > 400 or e.get("miudo"): continue
                                no_ = B[c_]["no"]; d_ = s.C[B[c_]["ps"]].mean(0) - eixo_; d_[2] = 0; l_ = np.linalg.norm(d_); d_ = d_ / max(l_, .5); v_ = no_.getLinearVelocity(); v_ = np.array([v_[0], v_[1], v_[2]]) + d_ * g.uniform(.6, 3.0) + [0, 0, -g.uniform(.5, 3.0)]; w_ = np.cross([0, 0, 1], d_) * g.uniform(.1, .9) + g.normal(size=3) * .25; no_.setActive(True, True); no_.setLinearVelocity(Vec3(*map(float, v_))); no_.setAngularVelocity(Vec3(*map(float, w_)))
                    elif k == "lanca":
                        for b in B:
                            if b["no"] is not None and s.est_[b["ps"][0]] == e["est"]: b["no"].setActive(True, True); b["no"].setLinearVelocity(Vec3(*map(float, e["v"]))); b["no"].setAngularVelocity(Vec3(*map(float, e["w"])))
                    elif k == "derruba":
                        ps = np.where((s.est_ == e["est"]) & (corpo < 0))[0]; z0 = s.lo[ps, 2].min(); alt = s.hi[ps, 2].max() - z0; c = s.C[ps].mean(0); faixa = ps[(s.C[ps, 2] < z0 + min(3.4, alt * .4)) & (s.hi[ps, 2] - s.lo[ps, 2] > .25)]
                        if e["lado"] is not None: pr = (s.C[faixa] - c) @ e["lado"]; faixa = faixa[pr > np.quantile(pr, 1 - e["q"])]
                        else: faixa = faixa[g.random(len(faixa)) < max(.75, e["q"])]
                        solta(faixa, g.normal(size=(len(faixa), 3)) * 1.4 + (e["lado"] * 1.5 if e["lado"] is not None else 0), 2); s.viva[np.isin(s.L, faixa).any(1)] = False
                        teima.append(dict(est=e["est"], lado=e["lado"], t=t + (.45 if len(ps) < .5 * (s.est_ == e["est"]).sum() else .9), n=0))
                for e in list(ativos):
                    if t > e["t1"]: ativos.remove(e); continue
                    if e["k"] == "varre":
                        p = np.asarray(e["f"](t), float); v = (np.asarray(e["f"](t + .008), float) - np.asarray(e["f"](t - .008), float)) / .016; sp = np.linalg.norm(v)
                        if sp > 3: P = posicoes(); a = p - v * dt; u = norm(v); D = P - a; al = np.clip(D @ u, 0, sp * dt + e["r"] * .6); l = np.linalg.norm(D - al[:, None] * u, axis=1); ex = np.linalg.norm(s.hi - s.lo, axis=1) * .18; perto = (l - ex < e["r"]) & ((t_sol > 1e8) | (np.array([len(B[k]["ps"]) > 1 if k >= 0 else True for k in corpo]))) if (l - ex < e["r"]).any() else None
                        if sp > 3 and perto is not None and perto.any(): fere(p + u * e["r"] * .4, u, e["r"], sp * e["kv"] * .5, .5, .35, vel=v * e["kv"]); quebra_vidros(p, e["r"] * 2.5)
                    elif int(t * 60) != ult_t:
                        p0, p1 = np.asarray(e["f0"](t), float), np.asarray(e["f1"](t), float); P = posicoes(); ab = p1 - p0; L_ = np.linalg.norm(ab) + 1e-6; u = ab / L_; al = np.clip((P - p0) @ u, 0, L_); D = P - p0 - al[:, None] * u; l = np.linalg.norm(D, axis=1); q = np.where((l < e["r"] * 1.15) & ((t_sol > 1e8) | (l < e["r"] * .6)))[0]
                        if len(q): solta(q, u * e["f"] * g.uniform(.5, 1.1, (len(q), 1)) + D[q] / np.maximum(l[q], .1)[:, None] * e["f"] * .55 * g.uniform(.3, 1, (len(q), 1)) + g.normal(size=(len(q), 3)) * e["f"] * .1, 10)
                for e in [e for e in teima if t >= e["t"]]: cede(e)
                ult_t = int(t * 60)
                # apoio: quem perdeu o caminho até o chão cai; quem ficou sobrecarregado cede
                if sujo and (fr % 3 == 0):
                    ok = corpo < 0; ne = ok & ~np.array(s.solta, bool)[s.est_]; sujo = False
                    if ne.any():
                        es = s._fiapos(ne)
                        if es.any(): s.viva[es] = False; sujo = True
                        s._lv = s._nivel(ne)[0]; cd = s._cortes(ne & np.isfinite(s._lv))
                        if cd:
                            for q in cd: s.viva[q] = False
                            sujo = True; s._lv = s._nivel(ne)[0]
                        so = np.where(ne & ~np.isfinite(s._lv))[0]
                        if len(so):
                            nc, lb = comps(so)
                            for c in range(nc):
                                q = so[lb == c]
                                for i in q:
                                    if est[i] is not None: W.removeRigidBody(est[i]); est[i] = None
                                novo(q, v=g.normal(size=3) * .05); t_sol[q] = t; acorda(s.C[q][:: max(1, len(q) // 200)])
                                if len(q) < 30: quebras.extend((t, *s.C[i], s.vol[i], MAT_[i], .5) for i in q)
                                else: quebras.append((t, *s.C[q].mean(0), float(s.vol[q[0]]) * 3, MAT_[q[0]], 1.0))
                            sujo = True
                for a in AT:
                    p = np.asarray(a[1](t), float); sp = np.linalg.norm(p - a[4]) / dt; a[4] = p; q = sp < 9
                    if q != a[3]: (W.attachRigidBody if q else W.removeRigidBody)(a[0]); a[3] = q
                    if q: a[0].setTransform(TransformState.makePos(Point3(float(p[0]), float(p[1]), float(p[2] + a[2] / 2 + .3))))
                gr = [k for k, b in enumerate(B) if b["no"] is not None and len(b["ps"]) > 1 and b["no"].isActive()]; va = {}
                for k in gr: v = B[k]["no"].getLinearVelocity(); w = B[k]["no"].getAngularVelocity(); va[k] = (np.array([v[0], v[1], v[2]]), np.array([w[0], w[1], w[2]]))
                W.doPhysics(dt, 0); t += dt; vivos = sum(b["no"] is not None for b in B) if gr else 0
                if fr % 3 == 0 and _ == 0:   # caco espremido não vira bala
                    for b in B:
                        if b["no"] is not None and b["no"].isActive():
                            v = b["no"].getLinearVelocity(); l = v.length()
                            if l > 34: b["no"].setLinearVelocity(v * (20 / l))
                # bloco pesado esmaga o que ficou de pé embaixo
                if fr % 5 == 0 and _ == 0:
                    for k in gr:
                        b = B[k]
                        if b["no"] is None or b["m"] < 12000: continue
                        sob = {}
                        for c in W.contactTest(b["no"]).getContacts():
                            o = c.getNode1() if c.getNode0() == b["no"] else c.getNode0()
                            if o.hasPythonTag("e"): i = o.getPythonTag("e"); sob[i] = sob.get(i, 0) + c.getManifoldPoint().getAppliedImpulse()
                        q = np.array([i for i, f in sob.items() if corpo[i] < 0 and not s.fx[i] and f / dt > 9e4 * s.Du[i]], int)
                        if len(q): q = q[g.random(len(q)) < .5]; solta(q, g.normal(size=(len(q), 3)) * 1.2, 2) if len(q) else None
                for k in gr:   # bloco grande batendo: o andar que encosta se desfaz e o resto continua caindo
                    b = B[k]
                    if b["no"] is None or b["m"] < 9000 or len(b["ps"]) < 25: continue
                    vh = b.setdefault("vh", []); vh.append(va[k]); 
                    if len(vh) > 9: vh.pop(0)
                    v = b["no"].getLinearVelocity(); dv = np.linalg.norm(np.array([v[0], v[1], v[2]]) - vh[0][0] + np.array([0, 0, s.grav * dt * len(vh)])); w = b["no"].getAngularVelocity(); dw = np.linalg.norm(np.array([w[0], w[1], w[2]]) - vh[0][1]) * 3.0
                    if dv + dw < 1.1 or np.linalg.norm(vh[0][0]) + np.linalg.norm(vh[0][1]) * 3 < 1.6 or t - b.get("tb", -1) < .10 or vivos > lim_corpos: continue
                    cz = [c.getManifoldPoint().getPositionWorldOnA() for c in W.contactTest(b["no"]).getContacts()]
                    if not cz: continue
                    b["tb"] = t; p, R = est_de(k); ids = np.where(s.viva & (corpo[s.L[:, 0]] == k))[0]; mid = .5 * (s.C[s.L[ids, 0]] + s.C[s.L[ids, 1]]); mw = p + (mid - b["c0"]) @ R.T; CZ = np.array([[c[0], c[1], c[2]] for c in cz[:: max(1, len(cz) // 40)]]); dmin = np.sqrt(((mw[:, None] - CZ[None]) ** 2).sum(-1)).min(1); f = min(1.0, (dv + dw) / 4); alc = 1.3 + 2.2 * f; zc = CZ[:, 2].min()
                    corta = ((dmin < alc) & (g.random(len(ids)) < .85)) | ((mw[:, 2] < zc + 1.2 + 1.6 * f) & (g.random(len(ids)) < .5 + .3 * f)) | (g.random(len(ids)) < .07 * f); s.viva[ids[corta]] = False; parte_(k, None, vh[0])
                for k in gr:
                    b = B[k]
                    if b["no"] is None or t - b["t"] < .035: continue
                    v = b["no"].getLinearVelocity(); dv = np.array([v[0], v[1], v[2]]) - va[k][0] + np.array([0, 0, s.grav * dt]); J = np.linalg.norm(dv) * b["m"]; w = b["no"].getAngularVelocity(); J += np.linalg.norm(np.array([w[0], w[1], w[2]]) - va[k][1]) * b["m"] * .25 * min(3.0, np.ptp(s.C[b["ps"]], axis=0).max())
                    du = float(np.median(s.Du[b["ps"]])); sv = np.linalg.norm(va[k][0]) + np.linalg.norm(va[k][1])
                    if J < 260 * du * min(6.0, max(.25, b["m"] / 900)) or sv < 1.6 * du ** .5: continue
                    R_ = W.contactTest(b["no"]); C = []
                    for c in R_.getContacts():
                        o = c.getNode1() if c.getNode0() == b["no"] else c.getNode0(); q = c.getManifoldPoint(); pw = q.getPositionWorldOnA(); C.append((q.getAppliedImpulse(), pw[0], pw[1], pw[2], o.getPythonTag("e") if o.hasPythonTag("e") else -1))
                    if not C: continue
                    C.sort(reverse=True); C = C[:10]; p, R = est_de(k); b["t"] = t; en = (J * sv) / (9000.0 * du); rr = lim(.35 * en ** .34, .35, 3.2); ce = s.C[b["ps"]]; L = s.L; ins = s.viva & (corpo[L[:, 0]] == k); ids = np.where(ins)[0]; mid = .5 * (s.C[L[ids, 0]] + s.C[L[ids, 1]]); corta = np.zeros(len(ids), bool)
                    for im, x, y, z, e_ in C:
                        pr = R.T @ (np.array([x, y, z]) - p) + b["c0"]; l = np.linalg.norm(mid - pr, axis=1); corta |= (l < rr) & (g.random(len(l)) < (1.05 - .55 * l / rr) * (.9 if vivos < lim_corpos else .3))
                        if e_ >= 0 and corpo[e_] < 0 and J > 2600 * s.Du[e_]: # o que estava inteiro também sente
                            al = np.where((np.linalg.norm(s.C - s.C[e_], axis=1) < min(rr, 1.6)) & (corpo < 0) & ~s.fx)[0]; al = al[g.random(len(al)) < .8]
                            if len(al) and vivos < lim_corpos: solta(al, np.tile(va[k][0] * .45, (len(al), 1)) + g.normal(size=(len(al), 3)) * .8, 2)
                    s.viva[ids[corta]] = False
                    if B[k]["no"] is not None and corta.any(): parte_(k, None, va[k])
            # grava
            vv = [k for k, b in enumerate(B) if b["no"] is not None]
            if fr: PP[fr] = PP[fr - 1]; QQ[fr] = QQ[fr - 1]
            if vv:
                ts = [B[k]["no"].getTransform() for k in vv]; p = np.array([tuple(x.getPos()) for x in ts]); q = np.array([tuple(x.getQuat()) for x in ts]); R = de_quat(q); ix = np.full(len(B), -1); ix[vv] = np.arange(len(vv)); dn = np.where(corpo >= 0)[0]; j = ix[corpo[dn]]; c0 = np.array([B[k]["c0"] for k in vv]); PP[fr, dn] = p[j] + np.einsum("nab,nb->na", R[j], s.C[dn] - c0[j]); QQ[fr, dn] = q[j]
            if fr % 6 == 0:   # entulho que já assentou dorme (acorda se algo bater nele)
                for k in vv:
                    b = B[k]; no = b["no"]
                    if not no.isActive(): continue
                    b["q"] = b.get("q", 0) + 1 if no.getLinearVelocity().length() < .40 and no.getAngularVelocity().length() < 1.0 else 0
                    if b["q"] >= 4: no.setActive(False, True); b["q"] = 0
        mv = np.where(np.abs(PP - s.C[None]).max((0, 2)) > .002)[0]; G = dict(mv=mv.astype("i4"), P=PP[:, mv], Q=QQ[:, mv].astype("f2"), C=s.C.astype("f4"), t_sol=t_sol.astype("f4"), M=s.M.astype("f4"), MT=MAT_.astype("i2"), some=np.array(s.some, bool), quebras=np.array(quebras or np.zeros((0, 7)), "f4").reshape(-1, 7)); os.makedirs(os.path.dirname(arq), exist_ok=True); np.savez(arq, **G); _poda(os.path.dirname(arq)); return Gravacao(s, G)
def _poda(d, teto=1.2e9):
    """As gravações de física mais antigas saem quando passam do teto (elas se refazem sozinhas)."""
    L = sorted((os.path.join(d, a) for a in os.listdir(d) if a.startswith("fis_") and a.endswith(".npz")), key=os.path.getmtime, reverse=True); soma = 0
    for i, a in enumerate(L):
        soma += os.path.getsize(a)
        if i and soma > teto: os.remove(a)
class Gravacao:
    def __init__(s, M, G):
        s.__dict__.update(G); s.n = len(s.C); s.F = len(s.P); s._bat()
    def _bat(s):
        """Batidas: mudança brusca de velocidade (para poeira e som)."""
        s.batidas = np.zeros((0, 6), "f4")
        if s.F < 4 or not len(s.mv): return
        V = np.diff(s.P, axis=0) * 60; dv = V[1:] - V[:-1]; dv[..., 2] += 9.8 / 60; a = np.linalg.norm(dv, axis=2); up = dv[..., 2] > .25 * a; m = s.M[s.mv]; f, i = np.where((a > 1.6) & up & (np.linalg.norm(V[:-1], axis=2) > 1.2)); e = .5 * m[i] * a[f, i] ** 2; s.batidas = np.stack([(f + 1) / 60, *s.P[f + 1, i].T, e, s.MT[s.mv[i]]], 1).astype("f4") if len(f) else s.batidas
    def matrizes(s, t):
        """(n, 3, 4): onde está cada pedaço."""
        M = np.zeros((s.n, 3, 4)); M[:, 0, 0] = M[:, 1, 1] = M[:, 2, 2] = 1
        if len(s.mv): x = lim(t * 60, 0, s.F - 1.001); i = int(x); u = x - i; P = mix(s.P[i].astype(float), s.P[i + 1], u); R = de_quat(qmix(s.Q[i].astype(float), s.Q[i + 1].astype(float), u)); M[s.mv, :, :3] = R; M[s.mv, :, 3] = P - np.einsum("nab,nb->na", R, s.C[s.mv].astype(float))
        return M
    def visivel(s, t): return ~(s.some & (s.t_sol <= t))
