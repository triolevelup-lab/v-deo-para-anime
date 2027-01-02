"""Ponte com o Sculta (github.com/wrong-nebula/sculta, MIT): modelo 3D escrito em texto (.sculta) -> malha do estúdio.
O Sculta modela sólidos (armadura, arma, robô, nave, moto); quem anima é o estúdio. Os modelos que vêm junto já estão prontos em modelos/prontos: só precisa do Node para criar ou mudar um."""
import glob, shutil, struct, subprocess, tempfile
from .base import *
from .malha import Malha, MAT, junta, caixa
VERSAO = "0.6.0"; AQUI = os.path.dirname(os.path.abspath(__file__)); MODELOS = os.path.join(os.path.dirname(AQUI), "modelos"); PRONTOS = os.path.join(MODELOS, "prontos"); CASA = os.path.join(os.path.expanduser("~"), ".cache", "estudio-epico")
PROG = os.path.join(CASA, "sculta", "node_modules", "sculta-3d", "bin", "sculta.mjs")
def instala():
    """Baixa o Sculta do npm (sem rodar nenhum script de instalação). Devolve a versão, ou None se a máquina não tem Node."""
    if not (shutil.which("node") and shutil.which("npm")): return None
    if not os.path.exists(PROG): d = os.path.join(CASA, "sculta"); os.makedirs(d, exist_ok=True); subprocess.run(["npm", "install", "--prefix", d, "--ignore-scripts", "--no-audit", "--no-fund", "--silent", f"sculta-3d@{VERSAO}"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    r = subprocess.run(["node", PROG, "--version"], capture_output=True, text=True) if os.path.exists(PROG) else None; return r.stdout.strip() if r and r.returncode == 0 else None
def roda(codigo, *extra, saida=None):
    """Roda um texto em Sculta. Erro do modelo vira mensagem clara."""
    if not os.path.exists(PROG) and not instala(): raise SystemExit("Para criar ou mudar modelo no Sculta é preciso o Node (nodejs.org). Os modelos que já vêm com o estúdio funcionam sem ele.")
    r = subprocess.run(["node", PROG, "eval", "--strict", "--scene", "--smooth", "32", *(["--out", saida] if saida else []), *extra, "-"], input=codigo, capture_output=True, text=True)
    if r.returncode: raise SystemExit("O Sculta recusou o modelo:\n" + (r.stdout + r.stderr)[-1500:])
    return r.stdout
def _srgb(c): c = np.clip(np.asarray(c, float), 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
def le_glb(arq):
    """GLB -> [(nome, v, n, f, nome do material, cor sRGB, metálico)] com Z para cima."""
    b = open(arq, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); bi = b[28 + n:]; T = {5126: "f4", 5123: "u2", 5125: "u4", 5121: "u1"}; K = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4); L = []
    def ac(i): a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; k = K[a["type"]]; d = np.dtype(T[a["componentType"]]); o = v.get("byteOffset", 0) + a.get("byteOffset", 0); return np.frombuffer(bi, d, a["count"] * k, o).reshape(-1, k)
    def no(i, M):
        q = j["nodes"][i]; A = np.eye(4)
        if "matrix" in q: A = np.array(q["matrix"]).reshape(4, 4).T
        else: x, y, z, w = q.get("rotation", (0, 0, 0, 1)); A[:3, :3] = de_quat(np.array([w, x, y, z])) @ np.diag(q.get("scale", (1, 1, 1))); A[:3, 3] = q.get("translation", (0, 0, 0))
        A = M @ A
        if "mesh" in q:
            m = j["meshes"][q["mesh"]]
            for p in m["primitives"]: v = ac(p["attributes"]["POSITION"]) @ A[:3, :3].T + A[:3, 3]; N = ac(p["attributes"]["NORMAL"]) @ A[:3, :3].T; f = ac(p["indices"]).reshape(-1, 3).astype("i4"); mt = j["materials"][p["material"]] if "material" in p else {}; pb = mt.get("pbrMetallicRoughness", {}); z = lambda V: np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1); L.append((q.get("name") or m.get("name", "peca"), z(v), z(N), f, mt.get("name", "liso"), _srgb(pb.get("baseColorFactor", (.8, .8, .8))[:3]), pb.get("metallicFactor", 0)))
        [no(k, A) for k in q.get("children", [])]
    [no(i, np.eye(4)) for i in j["scenes"][j.get("scene", 0)]["nodes"]]; return L
def _arquivo(nome):
    for p in (nome, nome + ".sculta", os.path.join("modelos", nome + ".sculta"), os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])), "modelos", nome + ".sculta"), os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])), nome + ".sculta"), os.path.join(MODELOS, nome + ".sculta")):
        if os.path.isfile(p): return p
    raise SystemExit(f'Não achei o modelo "{nome}". Os que vêm prontos: {", ".join(lista())}. Ou escreva um {nome}.sculta na pasta do filme.')
def lista(): return sorted(os.path.basename(a)[:-7] for a in glob.glob(os.path.join(MODELOS, "*.sculta")))
import sys
_C = {}
def assa():
    """Guarda em modelos/prontos todos os modelos que vêm com o estúdio (python -m epico.sculta), para funcionar sem o Node."""
    os.makedirs(PRONTOS, exist_ok=True); [os.remove(a) for a in glob.glob(os.path.join(PRONTOS, "*.npz"))]; _C.clear()
    for n in lista(): pecas(n); k = assinatura(open(_arquivo(n), encoding="utf-8").read(), VERSAO) + ".npz"; shutil.copy(os.path.join(CASA, "modelos", k), os.path.join(PRONTOS, k)); print(n, k, os.path.getsize(os.path.join(PRONTOS, k)) // 1024, "KB")
def pecas(nome):
    """{nome da peça: (v, n, f, material, cor, metálico)} de um modelo; só chama o Sculta se o texto mudou."""
    a = _arquivo(nome); tx = open(a, encoding="utf-8").read(); k = assinatura(tx, VERSAO)
    if k in _C: return _C[k]
    for d in (PRONTOS, os.path.join(CASA, "modelos")):
        p = os.path.join(d, k + ".npz")
        if os.path.exists(p): break
    else:
        os.makedirs(d, exist_ok=True)
        with tempfile.TemporaryDirectory() as t: g = os.path.join(t, "m.glb"); roda(tx, saida=g); L = le_glb(g)
        D = {"meta": json.dumps([(n, m, [round(float(x), 4) for x in c], float(me)) for n, _, _, _, m, c, me in L])}
        for i, (_, v, n, f, *_r) in enumerate(L): D[f"v{i}"] = v.astype("f4"); D[f"n{i}"] = np.round(n * 127).astype("i1"); D[f"f{i}"] = f.astype("u2" if len(v) < 65536 else "i4")
        np.savez_compressed(p, **D)
    z = np.load(p, allow_pickle=False); R = {}
    for i, (n, m, c, me) in enumerate(json.loads(str(z["meta"]))): R[n if n not in R else f"{n}.{i}"] = (z[f"v{i}"], z[f"n{i}"].astype("f4") / 127, z[f"f{i}"].astype("i4"), m, tuple(c), me)
    _C[k] = R; return R
def malha(p, cores=None, g=1):
    """Uma peça vira Malha. Nome do material no Sculta: c1, c2, c3 e luz trocam de cor pela ficha; nomes do estúdio (vidro, couro, borracha, madeira...) valem direto; o resto é metal ou liso."""
    v, n, f, m, c, me = p; cores = cores or {}; c = cor(cores[m]) if cores.get(m) else c; mt = "luz" if m.startswith("luz") else m if m in MAT else "metal" if me > .35 else "liso"; return Malha(v, f, n=n, c=c, mat=mt, aux=.55 if mt == "luz" else .12 if mt == "metal" else 0, g=g)
def modelo(nome, cores=None, escala=1.0, so=None):
    """Modelo inteiro numa malha só (so = começo do nome das peças que interessam)."""
    return junta([malha(p, cores, i + 1).move(e=escala) for i, (n, p) in enumerate(pecas(nome).items()) if so is None or n.startswith(so)])
OSSOS_LADO = ("braco", "antebraco", "mao", "coxa", "canela", "pe", "ponta")
def no_corpo(nome, md, cores=None, sem=(), g0=70):
    """Peças presas nos ossos: [(malha na pose T, osso)]. Nome da peça = osso_qualquercoisa; braço e perna se escrevem só do lado direito."""
    from .corpo import Medidas, O
    P = pecas(nome); ref = Medidas(dict(corpo="robo" if nome.startswith("robo") else "heroi")); L = []; g = g0; kx = lambda n: md.k[n] / ref.k[n]
    comp = dict(braco=(0, md.bra / ref.bra), antebraco=(0, md.ante / ref.ante), coxa=(2, md.coxa / ref.coxa), canela=(2, md.canela / ref.canela)); tam = dict(peito=(kx("ombro"), .5 + .5 * kx("tronco"), 1), barriga=(kx("cintura"), .5 + .5 * kx("tronco"), 1), quadril=(kx("bacia"), .5 + .5 * kx("tronco"), 1), cabeca=(kx("cabeca"),) * 3, pescoco=(kx("pescoco"), kx("pescoco"), 1), mao=(kx("mao"),) * 3, pe=(kx("pe"),) * 3, ponta=(kx("pe"),) * 3)
    for n, p in P.items():
        o = n.split("_")[0]; g += 1
        if o in sem or n in sem: continue
        if o not in tam and o not in comp: raise SystemExit(f'{nome}: a peça "{n}" precisa começar com o nome de um osso ({", ".join([*tam, *comp])})')
        if o in comp: gr = kx("braco") ** .6 if "braco" in o else kx("perna") ** .6; e = [gr] * 3; e[comp[o][0]] = comp[o][1]
        else: e = tam[o]
        m = malha(p, cores, g).move(e=e)
        for l in ("D", "E") if o in OSSOS_LADO else ("",): q = m if l != "E" else m.move(e=(-1, 1, 1)); L.append((q.move(md.P[O[o + l]]).pinta(osso=O[o + l], g=g + (40 if l == "E" else 0)), o + l))
    return L
def acomoda(corpo, placas, md, folga=.004):
    """A roupa e a pele que furariam a armadura entram para baixo dela. corpo: malhas do boneco; placas: [(malha, osso)]."""
    from .corpo import O
    V, N = [], []
    for m, o in placas:
        if o in ("cabeca", "pescoco"): continue
        T = m.v[m.f].astype(float); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ar = np.linalg.norm(n, axis=1); ok = ar > 1e-9; T, n, ar = T[ok], n[ok] / ar[ok, None], ar[ok]; c = T.mean(1); e = np.array([1., 0, 0]) if "braco" in o or "mao" in o else np.array([0, 0, 1.]); q = c - md.P[O[o]]; r = q - (q @ e)[:, None] * e; fora = (n * r).sum(1) > .25 * np.linalg.norm(r, axis=1); T, n, ar = T[fora], n[fora], ar[fora]   # só a face de fora
        v_, n_ = pontos(T, n, ar); V += v_; N += n_
    if not V: return
    V, N = np.concatenate(V), np.concatenate(N)
    for m in corpo:
        if len(m.v) and (m.m == MAT["cabelo"]).mean() <= .5: m.v = entra(m.v, V, N, .012 + folga)
def entra(v, V, N, esp, nv=None, alcance=.045):
    """Pontos v que passam da superfície (pontos V, normais N) vão para esp abaixo dela. nv: normais de v; só conta a superfície virada para o mesmo lado."""
    from scipy.spatial import cKDTree
    A = cKDTree(V); v = np.array(v, "f4")
    for _ in range(3):
        if nv is None: d, i = A.query(v, distance_upper_bound=alcance)
        else: D, I = A.query(v, k=40, distance_upper_bound=alcance); bom = np.isfinite(D); bom &= (N[np.minimum(I, len(N) - 1)] * nv[:, None]).sum(2) > .2; c = bom.argmax(1); r = np.arange(len(v)); d, i = np.where(bom.any(1), D[r, c], np.inf), I[r, c]
        q = np.where(np.isfinite(d))[0]
        if not len(q): break
        i = i[q]; w = v[q] - V[i]; h = (w * N[i]).sum(1); lado = np.linalg.norm(w - h[:, None] * N[i], axis=1); falta = np.clip(h + esp, 0, alcance + .005) * (lambda z: z * z * (3 - 2 * z))(np.clip((.030 - lado) / .018, 0, 1)); v[q] = (v[q] - falta[:, None] * N[i]).astype("f4")
    return v
def pontos(T, n, ar, p=.011):
    """Pontos espalhados pelos triângulos T (k,3,3): (posição, normal)."""
    V, N = [], []
    for t, k, a in zip(T, n, ar): g = max(1, min(14, int(math.sqrt(a) / p))); i, j = np.meshgrid(np.arange(g), np.arange(g)); z = i + j < g; u, w = (i[z] + 1 / 3) / g, (j[z] + 1 / 3) / g; V.append(t[0] + u[:, None] * (t[1] - t[0]) + w[:, None] * (t[2] - t[0])); N.append(np.repeat(k[None], len(u), 0))
    return V, N
def dedos(md, c="#3a3f4c", g=68):
    """Dedos de robô: dois gomos por dedo."""
    from .corpo import DEDOS, O
    L = []
    for l, s in (("D", 1), ("E", -1)):
        for d, (_, _, _, t) in enumerate(DEDOS):
            a = t * .5 * md.k["mao"]; e = .0215 * md.k["mao"]; dr = norm(np.array([s * (.55 if d == 0 else 1), .82 if d == 0 else 0, -.1 if d == 0 else 0]))
            for j in (0, 1): i = O[f"dedo{d}{j}{l}"]; x = dr; y = norm(np.cross((0, 0, 1), x)); L.append(caixa((a * .94, e * (.95 - .1 * j), e * (1 - .1 * j)), (a * .5, 0, 0), e * .18, c=c, mat="metal", aux=.12).move(md.P[i], np.stack([x, y, np.cross(x, y)], 1)).pinta(osso=i, g=g))
    return L
if __name__ == "__main__": assa()
