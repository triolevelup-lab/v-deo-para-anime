"""Boneco de anime: personagem modelado (VRM do VRoid Studio) no esqueleto do estúdio. Usa os mesmos movimentos, golpes, olhar e falas do resto do motor.
importa(arquivo.vrm) guarda um MOLDE compacto em motor/elenco; a ficha escolhe molde, altura, cores, cabelo e roupa: um molde vira muitos personagens."""
import io, json, struct
from numba import njit
from .malha import *
from .corpo import O, OS, NO, Personagem
from . import acessorio as AC
DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "elenco")
LUGARES = [DIR, os.path.join(os.path.expanduser("~"), ".cache", "estudio-epico", "moldes")]   # a pasta "moldes" do filme entra na frente
AW, AH = 2048, 2560   # uma folha de textura por personagem, sempre com o mesmo mapa
TILES = dict(face=(0, 0, 1024, 1024), pele=(1024, 0, 1024, 1024), cima=(0, 1024, 1024, 1024), baixo=(1024, 1024, 512, 512), pes=(1536, 1024, 512, 512), cabelo0=(1024, 1536, 512, 512), cabelo1=(1536, 1536, 256, 256), costas=(1792, 1536, 256, 256), iris=(1536, 1792, 256, 256), boca=(1792, 1792, 256, 256),
    cilio=(0, 2048, 512, 512), linha=(512, 2048, 512, 512), acess=(1024, 2048, 512, 512), luz=(1536, 2048, 256, 256), branco=(1792, 2048, 256, 256), sobr=(1536, 2304, 256, 256), cabelo2=(1792, 2304, 256, 256))
TN = list(TILES); TI = {n: i for i, n in enumerate(TN)}; VAZADOS = ("cilio", "linha", "luz", "sobr", "costas")   # transparência de verdade (pinceladas)
ROSTO = ("face", "boca", "iris", "branco", "luz", "cilio", "linha", "sobr")
def _parte(nome, usados):
    n = nome.lower()
    for k, t in (("facebrow", "sobr"), ("facemouth", "boca"), ("eyeiris", "iris"), ("eyehighlight", "luz"), ("eyewhite", "branco"), ("eyeextra", None), ("faceeyelash", "cilio"), ("faceeyeline", "linha"), ("face_", "face"), ("body", "pele"), ("top", "cima"), ("onepiece", "cima"), ("bottom", "baixo"), ("shoe", "pes"), ("accessor", "acess"), ("hairback", "costas")):
        if k in n: return t
    if "hair" in n: return next((t for t in ("cabelo0", "cabelo1", "cabelo2") if t not in usados), "cabelo2")
    return next((t for t in ("acess", "baixo", "pes", "cabelo2") if t not in usados), "acess")
def _sv(a, b, x): x = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
# ---- ler o VRM
class _Glb:
    def __init__(s, arq):
        b = open(arq, "rb").read()
        if b[:4] != b"glTF": raise SystemExit(f"{arq} não é um arquivo VRM/GLB.")
        n = struct.unpack("<I", b[12:16])[0]; s.j = json.loads(b[20:20 + n]); s.b = b[28 + n:]
    def acc(s, i):
        q = s.j["accessors"][i]; c = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}[q["type"]]; d = np.dtype({5126: "f4", 5123: "u2", 5125: "u4", 5121: "u1", 5122: "i2", 5120: "i1"}[q["componentType"]]); n = q["count"]; A = np.zeros((n, c), d)
        def le(bv, off, d, n, c):
            v = s.j["bufferViews"][bv]; o = v.get("byteOffset", 0) + off; st = v.get("byteStride", 0) or d.itemsize * c; return np.lib.stride_tricks.as_strided(np.frombuffer(s.b, d, offset=o, count=(st * (n - 1) + d.itemsize * c) // d.itemsize), (n, c), (st, d.itemsize)).copy()
        if "bufferView" in q: A = le(q["bufferView"], q.get("byteOffset", 0), d, n, c)
        if "sparse" in q: z = q["sparse"]; di = np.dtype({5123: "u2", 5125: "u4", 5121: "u1"}[z["indices"]["componentType"]]); A[le(z["indices"]["bufferView"], z["indices"].get("byteOffset", 0), di, z["count"], 1)[:, 0]] = le(z["values"]["bufferView"], z["values"].get("byteOffset", 0), d, z["count"], c)
        return A / {"u1": 255.0, "u2": 65535.0}.get(d.str[1:], 1.0) if q.get("normalized") else A
    def img(s, t):
        from PIL import Image
        m = s.j["images"][s.j["textures"][t]["source"]]; v = s.j["bufferViews"][m["bufferView"]]; o = v.get("byteOffset", 0); return Image.open(io.BytesIO(s.b[o:o + v["byteLength"]])).convert("RGBA")
HUM = dict(hips="Hips", spine="Spine", chest="Chest", upperChest="UpperChest", neck="Neck", head="Head")
def importa(arq, nome=None, destino=None, livre=None):
    """VRM -> molde (.npz). Só entra na coleção da skill o que for de uso livre; a licença vai junto."""
    g = _Glb(arq); j = g.j; X0 = j.get("extensions", {}).get("VRM"); X1 = j.get("extensions", {}).get("VRMC_vrm"); nd = j["nodes"]; pai = {c: i for i, n in enumerate(nd) for c in n.get("children", [])}
    if not (X0 or X1): raise SystemExit("Esse arquivo não é VRM (personagem do VRoid Studio).")
    M = {}
    def mat(i):
        if i in M: return M[i]
        n = nd[i]; L = np.eye(4)
        if "matrix" in n: L = np.array(n["matrix"], float).reshape(4, 4).T
        else: x, y, z, w = n.get("rotation", (0, 0, 0, 1)); L[:3, :3] = de_quat(np.array([w, x, y, z], float)) * np.array(n.get("scale", (1, 1, 1)), float); L[:3, 3] = n.get("translation", (0, 0, 0))
        M[i] = (mat(pai[i]) if i in pai else np.eye(4)) @ L; return M[i]
    C = np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]]) if X0 else np.array([[-1., 0, 0], [0, 0, 1], [0, 1, 0]])   # VRM 0 olha para -Z; VRM 1 olha para +Z
    hb = {b["bone"]: b["node"] for b in X0["humanoid"]["humanBones"]} if X0 else {k: v["node"] for k, v in X1["humanoid"]["humanBones"].items()}
    P = np.array([C @ mat(i)[:3, 3] for i in range(len(nd))]); lic = {k: v for k, v in (X0 or X1)["meta"].items() if k in ("title", "name", "author", "authors", "licenseName", "licenseUrl", "allowedUserName", "commercialUssageName", "commercialUsage", "avatarPermission")}
    partes, morf, tex, cores_ = {}, {}, {}, {}; mp = X0["materialProperties"] if X0 else None
    for n in nd:
        if "mesh" not in n or "skin" not in n: continue
        me, sk = j["meshes"][n["mesh"]], j["skins"][n["skin"]]; J = np.array(sk["joints"]); IB = g.acc(sk["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1) if "inverseBindMatrices" in sk else None; W = np.array([mat(i) for i in J]); bind = W @ IB if IB is not None else W; nomes = me.get("extras", {}).get("targetNames") or []
        for p in me["primitives"]:
            a = p["attributes"]; mt = j["materials"][p["material"]]; u = {t for t, q in tex.items() if q != p["material"]}; t = next((t for t, q in tex.items() if q == p["material"]), None) or _parte(mt["name"], u)
            if t is None: continue
            tex.setdefault(t, p["material"]); I = g.acc(p["indices"]).ravel().astype(int).reshape(-1, 3); us, inv = np.unique(I, return_inverse=True); v, no_, uv, jj, ww = (g.acc(a[k])[us] for k in ("POSITION", "NORMAL", "TEXCOORD_0", "JOINTS_0", "WEIGHTS_0")); jj = jj.astype(int); ww = ww.astype(float); ww /= np.maximum(ww.sum(1, keepdims=True), 1e-9); B = np.einsum("nk,nkij->nij", ww, bind[jj]); v = np.einsum("nij,nj->ni", B[:, :3, :3], v) + B[:, :3, 3]; no_ = np.einsum("nij,nj->ni", B[:, :3, :3], no_)
            tg = [g.acc(q["POSITION"])[us] @ C.T if "POSITION" in q else np.zeros((len(us), 3)) for q in p.get("targets", [])] if t in ROSTO else []
            nm = nomes or p.get("extras", {}).get("targetNames") or [str(i) for i in range(len(tg))]; partes.setdefault(t, []).append((v @ C.T, no_ @ C.T, uv, J[jj], ww, inv.reshape(-1, 3), dict(zip(nm, tg))))
    us = sorted({int(q) for L in partes.values() for e in L for q in np.unique(e[3][e[4] > 0])} | set(hb.values())); cad = []
    mol = []
    for bg in (X0 or {}).get("secondaryAnimation", {}).get("boneGroups", []):
        for r in bg["bones"]: mol.append((r, bg["stiffiness"], bg["gravityPower"], bg["dragForce"], bg["hitRadius"], bg.get("comment", "")))
    for sp in j.get("extensions", {}).get("VRMC_springBone", {}).get("springs", []): k = sp["joints"][0]; mol.append((k["node"], k.get("stiffness", 1), k.get("gravityPower", 0), k.get("dragForce", .5), k.get("hitRadius", 0), sp.get("name", "")))
    def desce(i): return [i] + [k for c in nd[i].get("children", []) for k in desce(c)]
    for r, *k in mol: cad += [(i, *k) for i in desce(r)]
    todos = sorted(set(us) | {c[0] for c in cad}); ex = list(todos)
    for i in ex:   # leva junto os pais, para a corrente não se soltar
        while i in pai and pai[i] not in todos: todos.append(pai[i]); i = pai[i]
    ordem = []; [ordem.append(i) for r in range(len(nd)) if r not in pai for i in desce(r) if i in set(todos)]; ix = {i: k for k, i in enumerate(ordem)}; D = {}; info = dict(nome=nome, juntas=[nd[i]["name"] for i in ordem], pais=[ix.get(pai.get(i, -1), -1) for i in ordem], humano={k: ix[v] for k, v in hb.items() if v in ix}, molas=[(ix[i], round(a, 3), round(b, 3), round(c, 3), round(d, 4), e) for i, a, b, c, d, e in cad], licenca=lic, partes={}, morfos=[])
    D["P"] = P[ordem].astype("f4"); mo = sorted({k for t in ROSTO for e in partes.get(t, []) for k, d in e[6].items() if np.abs(d).max() > 1e-4}); info["morfos"] = mo
    for t in TILES:
        if t not in partes: continue
        L = partes[t]; of = np.cumsum([0] + [len(e[0]) for e in L[:-1]]); v, n_, uv, jj, ww = (np.concatenate([e[k] for e in L]) for k in range(5)); f = np.concatenate([e[5] + o for e, o in zip(L, of)]); jj = np.array([ix.get(int(q), 0) for q in jj.ravel()]).reshape(jj.shape)
        ch = np.concatenate([np.round(v, 5), np.round(n_, 2), np.round(uv, 5), jj, np.round(ww, 2)], 1); _, k, inv = np.unique(ch, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); lo, hi = v.min(0), v.max(0); u0, u1 = uv.min(0), uv.max(0); m = mp[tex[t]] if mp else None
        D[t + "_v"] = np.round((v[k] - lo) / np.maximum(hi - lo, 1e-9) * 65535).astype("u2"); D[t + "_n"] = np.round(n_[k] / np.maximum(np.linalg.norm(n_[k], axis=1, keepdims=True), 1e-9) * 127).astype("i1"); D[t + "_u"] = np.round((uv[k] - u0) / np.maximum(u1 - u0, 1e-9) * 65535).astype("u2"); D[t + "_b"] = jj[k].astype("u1" if len(ordem) < 256 else "u2"); D[t + "_w"] = np.round(ww[k] * 255).astype("u1"); F = inv[f]; D[t + "_f"] = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])].astype("u2" if len(k) < 65536 else "u4")
        if t in ROSTO and mo: d = np.stack([np.concatenate([e[6].get(q, np.zeros((len(e[0]), 3))) for e in L])[k] for q in mo]); D[t + "_d"] = np.round(d * 1e4).clip(-32767, 32767).astype("i2")
        gm = j["materials"][tex[t]]; tx = (m["textureProperties"].get("_MainTex") if m else gm.get("pbrMetallicRoughness", {}).get("baseColorTexture", {}).get("index")); co = (m["vectorProperties"]["_Color"] if m else gm.get("pbrMetallicRoughness", {}).get("baseColorFactor", (1, 1, 1, 1))); info["partes"][t] = dict(lo=lo.tolist(), hi=hi.tolist(), u0=u0.tolist(), u1=u1.tolist(), cor=[round(float(x), 3) for x in co])
        if tx is not None:
            _, _, w, h = TILES[t]; im = g.img(tx).resize((w, h), 3); b = io.BytesIO(); im.save(b, "WEBP", quality=90, method=6, exact=True); D[t + "_img"] = np.frombuffer(b.getvalue(), "u1")
    D["meta"] = np.array(json.dumps(info, ensure_ascii=False)); destino = destino or DIR; os.makedirs(destino, exist_ok=True); sai = os.path.join(destino, f"{nome}.npz"); np.savez_compressed(sai, **D); veste_molde(sai); return sai, info
# ---- o molde
_M = {}
LADO = dict(E="left", D="right")
class Molde:
    def __init__(s, nome):
        a = nome if nome.endswith(".npz") else next((q for q in (os.path.join(d, nome + ".npz") for d in LUGARES) if os.path.exists(q)), "")
        if not os.path.exists(a):
            if nome.endswith(".vrm") and os.path.exists(nome): a, _ = importa(nome, os.path.splitext(os.path.basename(nome))[0], LUGARES[-1])
            else: raise SystemExit(f'Não tenho o molde "{nome}". Os que existem: {", ".join(moldes())}. Também aceito o caminho de um arquivo .vrm feito no VRoid Studio.')
        s.nome = nome; s.arq = a; s.z = np.load(a); s.i = json.loads(str(s.z["meta"])); s.P = s.z["P"].astype(float); s.pais = s.i["pais"]; s.h = s.i["humano"]; s.partes = s.i["partes"]; s.morfos = [q.split("Fcl_")[-1] for q in s.i["morfos"]]
        M = {}   # junta do molde -> osso do estúdio
        for k, o in (("hips", "quadril"), ("spine", "barriga"), ("chest", "peito"), ("upperChest", "peito"), ("neck", "pescoco"), ("head", "cabeca")): M[s.h.get(k)] = o
        for l, n in LADO.items():
            for k, o in (("Shoulder", "clav"), ("UpperArm", "braco"), ("LowerArm", "antebraco"), ("Hand", "mao"), ("UpperLeg", "coxa"), ("LowerLeg", "canela"), ("Foot", "pe"), ("Toes", "ponta"), ("Eye", "olho")): M[s.h.get(n + k)] = o + l
            for d, q in enumerate(("Thumb", "Index", "Middle", "Ring", "Little")):
                for z, w in enumerate((("Metacarpal", "Proximal", "Distal") if q == "Thumb" and n + "ThumbMetacarpal" in s.h else ("Proximal", "Intermediate", "Distal"))): M[s.h.get(n + q + w)] = f"dedo{d}{z}{l}"
        M.pop(None, None); s.M = M; s.mola = {q[0]: q[1:] for q in s.i["molas"]}
    def p(s, k): return s.P[s.h[k]]
    def parte(s, t):
        q = s.partes[t]; z = s.z; lo, hi, u0, u1 = (np.array(q[k]) for k in ("lo", "hi", "u0", "u1")); w = z[t + "_w"] / 255.0
        return dict(v=z[t + "_v"] / 65535.0 * (hi - lo) + lo, n=z[t + "_n"] / 127.0, u=z[t + "_u"] / 65535.0 * (u1 - u0) + u0, b=z[t + "_b"].astype(int), w=w / np.maximum(w.sum(1, keepdims=True), 1e-9), f=z[t + "_f"].astype(int), d=z[t + "_d"] * 1e-4 if t + "_d" in z else None)
    def img(s, t):
        from PIL import Image
        return np.asarray(Image.open(io.BytesIO(s.z[t + "_img"].tobytes())).convert("RGBA")) if t + "_img" in s.z else None
    def larg(s):
        """Tamanho do corpo por baixo da roupa: tronco (meia largura, meio e fundura), grossura de braço e perna, pé, mão e cabeça."""
        if hasattr(s, "_lg"): return s._lg
        e = s.parte("pele"); v = e["v"]; j = e["b"][np.arange(len(v)), e["w"].argmax(1)]; nm = np.array([s.M.get(int(q), "") for q in j]); y0 = s.p("leftUpperLeg")[1]; hx = s.p("hips")[0]; L = {}; pc = np.percentile
        for o in ("quadril", "barriga", "peito", "pescoco"): q = v[nm == o]; a, b = pc(q[:, 1], (3, 97)) - y0; L[o] = (float(pc(np.abs(q[:, 0] - hx), 92)), float(a + b) / 2, float(b - a) / 2)
        for o, c in (("braco", (1, 2)), ("antebraco", (1, 2)), ("coxa", (0, 1)), ("canela", (0, 1))): q = v[nm == o + "D"]; L[o] = float(sum(np.subtract(*pc(q[:, i], (95, 5))) for i in c)) / 4
        q = v[(nm == "peD") | (nm == "pontaD")] - s.p("rightFoot"); a, b = pc(q[:, 1], (2, 98)); L["pe"] = (float(np.subtract(*pc(q[:, 0], (97, 3)))), float(a + b) / 2, float(b - a) / 2); L["mao"] = dist(s.p("rightHand"), s.p("rightMiddleDistal")); q = s.parte("face")["v"]; L["cabeca"] = float(pc(np.abs(q[:, 0] - hx), 97)); s._lg = L; return L
def molde(n): _M[n] = _M.get(n) or Molde(n); return _M[n]
def moldes(): return sorted({a[:-4] for d in LUGARES if os.path.isdir(d) for a in os.listdir(d) if a.endswith(".npz")})
# ---- medidas: as do molde, no formato que poses, golpes e câmera já entendem
MEDIDAS = dict(cabeca=1, ombro=1, bacia=1, braco=1, perna=1, tronco=1, pescoco=1, mao=1, pe=1, braco_c=1, perna_c=1, cintura=1)
CORPOS = dict(normal={}, heroi=dict(ombro=1.10, braco=1.10, tronco=1.05, perna=1.03, perna_c=1.03), atleta=dict(ombro=1.18, braco=1.26, tronco=1.11, perna=1.12, pescoco=1.12, perna_c=1.02), gigante=dict(ombro=1.34, braco=1.55, tronco=1.24, perna=1.28, pescoco=1.3, mao=1.25, pe=1.15, cabeca=.88), esguio=dict(braco=.94, perna=.94, tronco=.96, perna_c=1.06), crianca=dict(cabeca=1.16, perna_c=.80, braco_c=.84, tronco=.92, ombro=.90, mao=1.05), alto=dict(perna_c=1.08, cabeca=.96))
class Medidas:
    def __init__(s, m, f):
        k = dict(MEDIDAS); c = f.get("corpo", "normal")
        if c not in CORPOS: raise SystemExit(f'{f.get("nome")}: corpo "{c}" não existe para boneco. Use: {", ".join(CORPOS)}')
        k.update(CORPOS[c]); k.update(f.get("medidas", {})); s.k = k; p = m.p; D = lambda a, b: float(np.linalg.norm(p(a) - p(b))); s.alt = f.get("altura", 1.75); ch = float(m.partes["pes"]["lo"][2] if "pes" in m.partes else m.partes["pele"]["lo"][2])
        s.coxa, s.canela = D("leftUpperLeg", "leftLowerLeg") * k["perna_c"], D("leftLowerLeg", "leftFoot") * k["perna_c"]; s.torn = (p("leftFoot")[2] - ch) * k["pe"]; s.x_coxa = abs(p("leftUpperLeg")[0] - p("hips")[0]) * (k["bacia"] * .6 + k["perna"] * .4); s.z_coxa = z = s.torn + s.coxa + s.canela; s.z_quadril = z + .045; q = p("leftUpperLeg"); y0 = q[1]; t = lambda n: z + p(n)[2] - q[2]; T = k["tronco"]
        s.z_barriga, s.z_peito, s.z_pesc = t("spine"), t("chest"), t("neck"); s.z_ombro = t("leftUpperArm"); s.cl = D("leftShoulder", "leftUpperArm"); s.x_ombro = abs(p("leftUpperArm")[0] - p("hips")[0]) * k["ombro"]; s.cb = .80 * k["cabeca"]; s.z_cab = t("head") + .10 * s.cb; s.bra, s.ante = D("leftUpperArm", "leftLowerArm") * k["braco_c"], D("leftLowerArm", "leftHand") * k["braco_c"]; s.topo = t("head") + .222 * k["cabeca"]; s.esc = s.alt / s.topo; s.by = ((p("leftToes")[1] - p("leftFoot")[1]) * k["pe"] * .96, -.052 * k["pe"]); s.boneco = True
        P = np.zeros((NO, 3)); P[O["quadril"]] = (0, 0, s.z_quadril)
        for o, n in (("barriga", "spine"), ("peito", "chest"), ("pescoco", "neck"), ("cabeca", "head")): P[O[o]] = (0, p(n)[1] - y0, t(n))
        P[O["cabelo"]] = P[O["cabeca"]]; s.clav = {}; ys = p("leftUpperArm")[1] - y0
        for l, x in (("E", -1), ("D", 1)):
            a = LADO[l]; P[O["braco" + l]] = (x * s.x_ombro, ys, s.z_ombro); P[O["antebraco" + l]] = (x * (s.x_ombro + s.bra), ys, s.z_ombro); m_ = P[O["mao" + l]] = (x * (s.x_ombro + s.bra + s.ante), ys, s.z_ombro); P[O["coxa" + l]] = (x * s.x_coxa, 0, z); P[O["canela" + l]] = (x * s.x_coxa, 0, z - s.coxa); P[O["pe" + l]] = (x * s.x_coxa, 0, s.torn); P[O["ponta" + l]] = P[O["pe" + l]] + (p(a + "Toes") - p(a + "Foot")) * k["pe"] * (.3, 1, 1); c = p(a + "Shoulder"); s.clav[l] = np.array([(c[0] - p("hips")[0]) * k["ombro"], c[1] - y0, t(a + "Shoulder")])
            for j, o in m.M.items():
                if o.startswith("dedo") and o[-1] == l and o[5] != "2": P[O[o]] = np.array(m_) + (m.P[j] - p(a + "Hand")) * k["mao"]
        s.P = P
# ---- ossos a mais, calculados a partir da pose: clavícula, ombro e antebraço que torcem aos poucos, ponta dos dedos, olhos
EX = [n + l for l in "ED" for n in ("clav", "delt", "cotov", "pulso", "olho")] + [f"dedo{d}2{l}" for l in "ED" for d in range(5)]
OX = {n: NO + i for i, n in enumerate(EX)}; NX = len(EX)
def _de_para(a, b):
    """Menor giro que leva a direção a até b."""
    a, b = norm(a), norm(b); v = np.array([a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]); c = float(a @ b)
    if c < -.9999: return eixo(norm(np.cross(a, (.3, .5, .8))), PI)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)
class Boneco:
    """ficha -> mesma interface do Personagem (m, md, nos), mais folha de textura, rosto com morfos e molas."""
    boneco = True
    def __init__(s, ficha, g=10):
        f = dict(ficha); liso = f.get("manequim") and f["manequim"] != "roupa"
        if liso: f = {**{k: v for k, v in f.items() if k not in ("armadura", "pinta", "cabelo")}, "molde": "rapaz", "roupa": dict(baixo=dict(molde="elegante"))}   # manequim: corpo neutro, sempre o mesmo
        s.f = f; s.nome = f.get("nome", "x"); s.g = g; b = s.b = molde(f["molde"]); s.md = md = Medidas(b, f); s.correntes = []; s.cam_rosto = None; s.robo = False
        cab = f.get("cabelo"); cab = dict(tipo=cab) if isinstance(cab, str) else dict(cab or {}); s.cab = cab; ruim = [k for k in (f.get("roupa") or {}) if k not in ("cima", "baixo", "pes", "acess", "bermuda", "extras")]
        if ruim: raise SystemExit(f'{s.nome}: no boneco de molde a roupa se escreve com cima, baixo, pes, acess, bermuda e extras (achei {", ".join(ruim)})')
        r = s.r = {k: (dict(molde=v) if isinstance(v, str) else dict(v)) for k, v in (f.get("roupa") or {}).items() if k in ("cima", "baixo", "pes", "acess", "bermuda")}
        s.fonte = {}   # de que molde vem cada parte
        for t in TN:
            q = b
            if t.startswith("cabelo") or t == "costas": q = molde(cab["tipo"]) if cab.get("tipo") else b
            elif t in ("cima", "baixo", "pes", "acess"): q = molde(r[t]["molde"]) if r.get(t, {}).get("molde") else molde(r["cima"]["molde"]) if t == "acess" and r.get("cima", {}).get("molde") else b
            if liso and t not in LISO: continue
            if t in q.partes and not r.get(t, {}).get("sem"): s.fonte[t] = q
        s.js, L, s.fx = [], [], {}; s.jx = {}; s.rosto_i = None; morf = []; n0 = 0
        for t in ("face", "boca", "iris", "branco", "luz", "cilio", "linha", "sobr", "pele", "cima", "baixo", "pes", "acess", "costas", "cabelo0", "cabelo1", "cabelo2"):
            if t not in s.fonte: continue
            q = s.fonte[t]; e = q.parte(t); v, n, B, W = s._canon(q, e, t); k = len(v); m = Malha.__new__(Malha); m.v, m.n, m.f = v.astype("f4"), n.astype("f4"), e["f"].astype("i4"); m.r = np.concatenate([e["u"], np.zeros((k, 1))], 1).astype("f4"); m.c = np.ones((k, 4), "f4"); m.c[:, 3] = TI[t] / 255; m.m = np.full(k, MAT["boneco"], "f4"); m.g = np.full(k, dict(cima=3, baixo=4, pes=5, acess=6, costas=7).get(t, 7 if t.startswith("cabelo") else 1), "f4"); m.b, m.w = B.astype("u2"), W.astype("f4"); s.fx[t] = (n0, n0 + k); L.append(m); n0 += k
            if t in ROSTO: morf.append(e["d"] if e["d"] is not None else np.zeros((len(b.morfos), k, 3)))
        s.nr = s.fx["sobr" if "sobr" in s.fx else "face"][1]; s.nr = max(b_ for t, (a_, b_) in s.fx.items() if t in ROSTO); s.morf = np.concatenate(morf, 1) * md.k["cabeca"]; s.im = {n: i for i, n in enumerate(b.morfos)}; s.nos = NO + NX + len(s.js); s.m = junta(L); s.m.g = s.m.g + g; s._sobr(); s.v0 = s.m.v[:s.nr].astype(float).copy(); s._rosto_base(); s._molas_pronto(); s.partes = []; n1 = len(s.m.v)
        AC.veste(s); liso and _camiseta(s)
        for e in [dict(tipo="cinto", z=.122)] if liso else (f.get("roupa") or {}).get("extras", []): AC.extra(s, e)
        if f.get("armadura") and not liso: AC.armadura(s, dict(modelo=f["armadura"]) if isinstance(f["armadura"], str) else f["armadura"])
        for q in s.partes: q.g[:] = q.g + g
        if s.partes: s.m = junta([s.m, *s.partes])
        if f.get("manequim"): l = s.m.c[n1:, :3] @ np.array([.3, .59, .11]); s.m.c[n1:, :3] = (.70 + .24 * l)[:, None]; s.m.m[n1:][s.m.m[n1:] != MAT["luz"]] = MAT["tecido"]
    por, _painel = Personagem.por, Personagem._painel
    def _junta(s, q, j, t):
        """Índice do osso (estúdio, extra ou mola) para a junta j do molde q."""
        o = q.M.get(j)
        if o is not None: return O[o] if o in O else OX[o]
        if (q.nome, j) in s.jx: return s.jx[q.nome, j]
        if j in q.mola and not ("bust" in str(q.mola[j][-1]).lower()):
            pi = s._junta(q, q.pais[j], t); s.jx[q.nome, j] = i = NO + NX + len(s.js); s.js.append(dict(q=q, j=j, pai=pi, k=q.mola[j])); return i
        r = s._junta(q, q.pais[j], t) if q.pais[j] >= 0 else O["quadril"]; s.jx[q.nome, j] = r; return r
    def _afim(s, q):
        """Por junta do molde q: (A, origem, destino) que leva o molde para o esqueleto do estúdio em pose T."""
        if (q.nome, s.nome) in getattr(s, "_af", {}): return s._af[q.nome, s.nome]
        md, k = s.md, s.md.k; P = q.P; n = len(P); A = np.tile(np.eye(3), (n, 1, 1)); T = np.zeros((n, 3)); ok = np.zeros(n, bool); p = q.p; y0 = p("leftUpperLeg")[1]; hx = p("hips")[0]; B = s.b; outro = q is not B; LB, LQ = (B.larg(), q.larg()) if outro else (None, None); rz_ = lambda o: lim(LB[o] / LQ[o], .6, 1.6) if outro else 1.0   # roupa de outro molde: ajusta no corpo de quem veste
        if outro: zq = [p(c)[2] for c in ("leftUpperLeg", "spine", "chest", "neck", "head")]; zb = [md.z_coxa, md.z_barriga, md.z_peito, md.z_pesc, md.P[O["cabeca"]][2]]; inc = [(zb[i + 1] - zb[i]) / max(zq[i + 1] - zq[i], .01) for i in range(4)]
        def tronco(j, o, kx, ky): i = ("quadril", "barriga", "peito", "pescoco").index(o); (bx, bc, bd), (ax, ac, ad) = LB[o], LQ[o]; rx_, ry_ = lim(bx / ax, .6, 1.6), lim(bd / ad, .6, 1.6); yb = B.p(("hips", "spine", "chest", "neck")[i])[1] - B.p("leftUpperLeg")[1]; A[j] = np.diag([kx * rx_, ky * ry_, inc[i]]); T[j] = (0, yb + ky * (bc - yb) + ky * ry_ * (P[j][1] - y0 - ac), zb[i] + (P[j][2] - zq[i]) * inc[i])
        def osso(a, de, para, alvo, comp, gr): d = norm(P[q.h[para]] - P[q.h[de]]); R = _de_para(d, alvo); u = np.array(alvo, float); S_ = np.eye(3) * gr + np.outer(u, u) * (comp - gr); return S_ @ R
        for j, o in q.M.items():
            ok[j] = True; l = o[-1]; a = LADO.get(l); x = -1 if l == "E" else 1
            if outro and o in ("quadril", "barriga", "peito", "pescoco"): tronco(j, o, *dict(quadril=(k["bacia"], .5 + .5 * k["tronco"]), barriga=(k["cintura"] * (.5 + .5 * k["tronco"]), .5 + .5 * k["tronco"]), peito=(k["tronco"] * .5 + k["ombro"] * .5, k["tronco"]), pescoco=(k["pescoco"],) * 2)[o])
            elif o in ("quadril", "barriga"): A[j] = np.diag([k["bacia"] if o == "quadril" else k["cintura"] * (.5 + .5 * k["tronco"]), .5 + .5 * k["tronco"], 1]); T[j] = (0, P[j][1] - y0, md.z_coxa + P[j][2] - p("leftUpperLeg")[2])
            elif o == "peito": A[j] = np.diag([k["tronco"] * .5 + k["ombro"] * .5, k["tronco"], 1]); T[j] = (0, P[j][1] - y0, md.z_coxa + P[j][2] - p("leftUpperLeg")[2])
            elif o == "pescoco": A[j] = np.diag([k["pescoco"], k["pescoco"], 1]); T[j] = md.P[O[o]]
            elif o == "cabeca": A[j] = np.eye(3) * k["cabeca"] * rz_("cabeca"); T[j] = md.P[O[o]]
            elif o[:4] == "olho": A[j] = np.eye(3) * k["cabeca"]; T[j] = md.P[O["cabeca"]] + (P[j] - p("head")) * k["cabeca"]
            elif o[:4] == "clav": A[j] = np.diag([md.x_ombro / max(abs(p(a + "UpperArm")[0] - hx), 1e-6), k["tronco"] * (lim(LB["peito"][2] / LQ["peito"][2], .6, 1.6) if outro else 1), k["tronco"] * (inc[2] if outro else 1)]); T[j] = md.clav[l]
            elif o[:5] == "braco": A[j] = osso(j, a + "UpperArm", a + "LowerArm", (x, 0, 0), md.bra / np.linalg.norm(p(a + "UpperArm") - p(a + "LowerArm")), k["braco"] * rz_("braco")); T[j] = md.P[O[o]]
            elif o[:9] == "antebraco": A[j] = osso(j, a + "LowerArm", a + "Hand", (x, 0, 0), md.ante / np.linalg.norm(p(a + "Hand") - p(a + "LowerArm")), (k["braco"] * .9 + .1) * rz_("antebraco")); T[j] = md.P[O[o]]
            elif o[:3] == "mao" or o[:4] == "dedo": km = k["mao"] * rz_("mao"); A[j] = np.eye(3) * km; T[j] = md.P[O["mao" + l]] + (P[j] - p(a + "Hand")) * km
            elif o[:4] == "coxa": A[j] = osso(j, a + "UpperLeg", a + "LowerLeg", (0, 0, -1), md.coxa / np.linalg.norm(p(a + "UpperLeg") - p(a + "LowerLeg")), k["perna"] * rz_("coxa")); T[j] = md.P[O[o]]
            elif o[:6] == "canela": A[j] = osso(j, a + "LowerLeg", a + "Foot", (0, 0, -1), md.canela / np.linalg.norm(p(a + "Foot") - p(a + "LowerLeg")), k["perna"] * rz_("canela")); T[j] = md.P[O[o]]
            else:   # pé e ponta
                i = q.h[a + "Foot"]; ez = md.torn / max(P[i][2] - (q.partes["pes"]["lo"][2] if "pes" in q.partes else 0), .02); (bw, bc, bd), (aw, ac, ad) = (LB["pe"], LQ["pe"]) if outro else ((1, 0, 1), (1, 0, 1)); ex, ey = k["pe"] * lim(bw / aw, .6, 1.6), k["pe"] * lim(bd / ad, .6, 1.6); A[j] = np.diag([ex, ey, ez]); T[j] = md.P[O["pe" + l]] + (P[j] - P[i]) * (ex, ey, ez) + [0, k["pe"] * bc - ey * ac, 0]
        for j in range(n):   # o resto acompanha o pai
            if not ok[j]: pi = q.pais[j]; A[j] = A[pi] if pi >= 0 else np.eye(3); T[j] = T[pi] + A[pi] @ (P[j] - P[pi]) if pi >= 0 else P[j]; ok[j] = True
        s.__dict__.setdefault("_af", {})[q.nome, s.nome] = (A, P, T); return s._af[q.nome, s.nome]
    def _canon(s, q, e, t):
        A, P, T = s._afim(q); b, w, v = e["b"], e["w"], e["v"]; V = np.zeros_like(v); N = np.zeros_like(v); IA = np.linalg.inv(A).transpose(0, 2, 1)
        for c in range(4): V += w[:, c:c + 1] * (np.einsum("nij,nj->ni", A[b[:, c]], v - P[b[:, c]]) + T[b[:, c]]); N += w[:, c:c + 1] * np.einsum("nij,nj->ni", IA[b[:, c]], e["n"])
        N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); us = np.unique(b[w > 0]); mp = {int(j): s._junta(q, int(j), t) for j in us}; md = s.md; k = len(v); cols = {}
        def soma(o, p): cols[o] = cols.get(o, 0) + p
        for j, o in mp.items():
            p = np.where(b == j, w, 0).sum(1); nm = OS[o] if o < NO else ""
            if nm[:5] == "braco": l = nm[-1]; x = np.clip((np.abs(V[:, 0]) - md.x_ombro) / md.bra, 0, 1); d = np.clip(1 - x / .62, 0, 1); soma(OX["delt" + l], p * d); soma(o, p * (1 - d))
            elif nm[:9] == "antebraco": l = nm[-1]; x = np.clip((np.abs(V[:, 0]) - md.x_ombro - md.bra) / md.ante, 0, 1); a, c = np.clip(1 - 2 * x, 0, 1), np.clip(2 * x - 1, 0, 1); soma(OX["cotov" + l], p * a); soma(OX["pulso" + l], p * c); soma(o, p * (1 - a - c))
            else: soma(o, p)
        ks = np.array(list(cols)); M = np.stack([cols[o] * np.ones(k) for o in ks], 1)
        if M.shape[1] < 4: ks = np.r_[ks, [0] * (4 - len(ks))]; M = np.concatenate([M, np.zeros((k, 4 - M.shape[1]))], 1)
        i = np.argsort(-M, 1)[:, :4]; W = np.take_along_axis(M, i, 1); return V, N, ks[i], W / np.maximum(W.sum(1, keepdims=True), 1e-9)
    # ---- ossos
    def extras(s, R, p, olhar=(0.0, 0.0)):
        """Matrizes dos ossos extras (NX,3,3),(NX,3) em unidades de desenho, e a origem de cada um no repouso."""
        md, B0 = s.md, s.md.P; RX = np.empty((NX, 3, 3)); PX = np.empty((NX, 3)); Rt, pt = R[O["peito"]], p[O["peito"]]; iP = O["peito"]; Rh, ph = R[O["cabeca"]], p[O["cabeca"]]
        for l, x in (("E", -1.0), ("D", 1.0)):
            i, j, m = O["braco" + l], O["antebraco" + l], O["mao" + l]; C = md.clav[l]; u0 = B0[i] - C; u1 = Rt.T @ (p[i] - pt) + B0[iP] - C; Rc = Rt @ _de_para(u0, u1); a = OX["clav" + l] - NO; RX[a], PX[a] = Rc, pt + Rt @ (C - B0[iP]); d = R[i][:, 0]; a = OX["delt" + l] - NO
            e = Rc.T @ d; ds = _de_para((x, 0, 0), e * x)   # braço girado o mínimo possível a partir da clavícula: o ombro não torce como pano molhado
            RX[a], PX[a] = Rc @ ds, p[i]; q = R[j].T @ R[m]; an = math.atan2(q[2, 1], q[1, 1]); a = OX["cotov" + l] - NO; RX[a], PX[a] = R[j] @ rx(-an), p[j]; a = OX["pulso" + l] - NO; RX[a], PX[a] = R[j] @ rx(an), p[j]
            a = OX["olho" + l] - NO; RX[a], PX[a] = Rh @ rz(-olhar[0] * .30) @ rx(olhar[1] * .20), ph + Rh @ (s.olho0[l] - B0[O["cabeca"]])
            for dd in range(5): a = OX[f"dedo{dd}2{l}"] - NO; b = O[f"dedo{dd}1{l}"]; r = R[O[f"dedo{dd}0{l}"]].T @ R[b]; RX[a] = R[b] @ rmix(np.eye(3), r, .62); PX[a] = p[b] + R[b] @ (s.PX0[a] - B0[b])
        return RX, PX
    def _molas_pronto(s):
        md, B0 = s.md, s.md.P; s.PX0 = np.zeros((NX, 3)); s.olho0 = {}; A, P, T = s._afim(s.b)
        for j, o in s.b.M.items():
            if o in OX: s.PX0[OX[o] - NO] = T[j]
        for l in "ED":
            s.PX0[OX["clav" + l] - NO] = md.clav[l]; s.PX0[OX["delt" + l] - NO] = B0[O["braco" + l]]; s.PX0[OX["cotov" + l] - NO] = s.PX0[OX["pulso" + l] - NO] = B0[O["antebraco" + l]]; q = s.PX0[OX["olho" + l] - NO]
            if not q.any(): a, b = s.fx["iris"]; v = s.m.v[a:b]; v = v[(v[:, 0] < 0) == (l == "E")]; q = v.mean(0) - np.array([0, .03, 0]); s.PX0[OX["olho" + l] - NO] = q
            s.olho0[l] = q.copy()
        n = len(s.js); s.mp, s.mt, s.mk, s.mpai = np.zeros((n, 3)), np.zeros((n, 3)), np.zeros((n, 5)), np.zeros(n, "i4")
        for i, J in enumerate(s.js):
            q, j = J["q"], J["j"]; A, P, T = s._afim(q); s.mp[i] = T[j]; fi = [c for c, a in enumerate(q.pais) if a == j]; s.mt[i] = np.mean([T[c] for c in fi], 0) if fi else T[j] + (norm(T[j] - T[q.pais[j]]) * .06 if q.pais[j] >= 0 else np.array([0, 0, -.06]))
            if np.linalg.norm(s.mt[i] - s.mp[i]) < .012: s.mt[i] = s.mp[i] + (norm(s.mp[i] - T[q.pais[j]] + 1e-9) * .05)
            rig, gp, dr, ra, nome = J["k"]; s.mpai[i] = J["pai"]; L = np.linalg.norm(s.mt[i] - s.mp[i]); c = j
            while True:   # mecha curta é firme, cabelo comprido é solto
                fi = [x for x, a in enumerate(q.pais) if a == c]
                if not fi: break
                L += np.linalg.norm(T[fi[0]] - T[c]); c = fi[0]
            c = j
            while q.pais[c] in q.mola: L += np.linalg.norm(T[c] - T[q.pais[c]]); c = q.pais[c]
            rig *= lim(.34 / max(L, .05), .8, 2.6); s.mk[i] = (rig, gp, dr, ra, 1.0 if "irt" in nome else 2.0 if "ood" in nome or "leeve" in nome else 0.0)
        s.P0 = np.concatenate([B0, s.PX0, s.mp]) if n else np.concatenate([B0, s.PX0])
    # ---- rosto
    def _sobr(s):
        """Sobrancelha com mais corpo: o traço original some de longe."""
        if "sobr" not in s.fx: return
        a, b = s.fx["sobr"]; v = s.m.v[a:b]; k = s.f.get("sobrancelha", 1.5)
        for z in (v[:, 0] < 0, v[:, 0] >= 0): c = v[z].mean(0); x = v[z]; q = np.polyfit(x[:, 0], x[:, 2], 2); e = np.polyval(q, x[:, 0]); x[:, 2] = e + (x[:, 2] - e) * k; v[z] = x
    def _rosto_base(s):
        m, md = s.m, s.md; h = md.P[O["cabeca"]]; k = md.k["cabeca"]; a, b = s.fx["face"]; v = m.v[a:b] - h; c = np.array([0, .005, .095]) * k; e = (v - c) / (np.array([.80, 1.0, 1.15])); e /= np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-9); w = _sv(-.02 * k, .05 * k, v[:, 1])[:, None] * .78; N = m.n[a:b] * (1 - w) + e * w; m.n[a:b] = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)   # normais de bola: a sombra do rosto fica limpa, como no desenho
        for t in ROSTO[1:]:
            if t in s.fx: a, b = s.fx[t]; m.n[a:b] = (0, 1, 0)
        s.c0 = m.c[:s.nr].copy(); s.ho = h
        for t in ("iris", "luz"):
            if t in s.fx: a, b = s.fx[t]; v = s.v0[a:b]; s.__dict__.setdefault("cen", {})[t] = [(np.where(z)[0] + a, v[z].mean(0)) for z in (v[:, 0] < 0, v[:, 0] >= 0)]
    def pesos(s, e):
        """Expressão do estúdio -> peso de cada morfo do rosto."""
        w = {}; L = lim; ab = e["ab"]; sor, ang, sob = e["sor"], e["ang"], e["sob"]; ol = e["olho"] if not isinstance(e["olho"], tuple) else min(e["olho"])
        def p(n, v): w[n] = w.get(n, 0) + v
        ar = L(e["arco"]); fe = L(max(0, 1 - ol) * (1 - ar)); p("EYE_Joy", ar); p("EYE_Close", fe ** 1.05 * .98); ab_ = 1 - max(ar, fe)
        if ol > 1: p("EYE_Surprised", L((ol - 1) * 4.5, 0, 1.25))
        if ang > 0: p("BRW_Angry", L(ang * 1.35, 0, 1.7)); p("EYE_Angry", L(ang) * .9 * ab_)
        else: p("BRW_Sorrow", L(-ang * 1.5, 0, 1.6)); p("EYE_Sorrow", L(-ang) * .9 * ab_)
        if sob > 0: p("BRW_Surprised", L(sob * 1.4, 0, 1.3))
        elif ang < .3: p("BRW_Angry", L(-sob) * .35)
        if sor > 0 and ab < .05 and ang <= .2: p("BRW_Fun", sor * .4); p("EYE_Joy", sor * .10 * ab_)
        d = L(e["dentes"]); b = L(e["bico"]); lar = e["lar"]
        if ab < .05:
            if sor > 0: p("MTH_Fun", L(sor)); 
            else: p("MTH_Sorrow" if ang < 0 else "MTH_Angry", L(-sor) * (.9 if d < .5 else .5))
            if d > .5: p("MTH_I", .55)
        else:
            q = L(ab, 0, 1.1) * (1 + .22 * L((ab - .55) / .4)); r = 1 - b
            if sor > .3 and d < .5: p("MTH_Joy", q * r * .9)
            elif d > .5 and ab < .5: p("MTH_I", .75 + .3 * q); p("MTH_Angry", .35)
            elif d > .5: p("MTH_A", q * 1.08); p("MTH_I", .35); p("MTH_Angry", .25)
            else: la = L((lar - .75) / .6); p("MTH_A", q * r * (1 - .55 * la)); p("MTH_E", q * r * la * .75); p("MTH_O", q * b * .9); p("MTH_U", b * .5)
            if sor < -.3 and d < .5: p("MTH_Sorrow", .5)
        return w
    def rosto(s, e, t=0.0):
        """Vértices e cor do rosto para esta expressão: (v (nr,3), c (nr,4))."""
        W = s.pesos(e); V = s.v0.copy(); k = [(s.im[n], x) for n, x in W.items() if n in s.im and abs(x) > .004]
        if k: V += np.tensordot(np.array([x for _, x in k]), s.morf[[i for i, _ in k]], 1)
        C = s.c0.copy(); fe = lim(1 - (e["olho"] if not isinstance(e["olho"], tuple) else min(e["olho"])))
        for t_, L in s.cen.items():
            z = e["iris"] * (1.0 if t_ == "iris" else max(0.0, 1 - e["semluz"]))
            for ix, c in L: 
                if z != 1: V[ix] = c + (V[ix] - c) * z
        if e["brilha"] > .02 and "iris" in s.fx: a, b = s.fx["iris"]; C[a:b, :3] = 1 + 2.6 * e["brilha"]
        a, b = s.fx["face"]; q = (s.v0[a:b] - s.ho) / s.md.k["cabeca"]
        if e["rub"] > .02: g = np.exp(-((np.abs(q[:, 0]) - .052) / .022) ** 2 - ((q[:, 2] - .028) / .016) ** 2) * (q[:, 1] > .02) * e["rub"] * .8; C[a:b, :3] *= 1 - g[:, None] * (0, .36, .30)
        if e["sombra"] > .02:   # sombra de mistério na testa e nos olhos
            for t_ in ROSTO:
                if t_ in s.fx: a, b = s.fx[t_]; h = _sv(.028, .085, (s.v0[a:b, 2] - s.ho[2]) / s.md.k["cabeca"])[:, None] * e["sombra"] * (.35 if t_ in ("iris", "luz", "branco") else 1); C[a:b, :3] *= 1 - h * (.80, .84, .68)
        return V.astype("f4"), C
# ---- molas: cabelo, capuz, saia, cordões
@njit(cache=True, fastmath=True)
def _gira(a, b):
    la, lb = math.sqrt(a[0] ** 2 + a[1] ** 2 + a[2] ** 2) + 1e-12, math.sqrt(b[0] ** 2 + b[1] ** 2 + b[2] ** 2) + 1e-12; x, y, z = (a[1] * b[2] - a[2] * b[1]) / la / lb, (a[2] * b[0] - a[0] * b[2]) / la / lb, (a[0] * b[1] - a[1] * b[0]) / la / lb; c = (a[0] * b[0] + a[1] * b[1] + a[2] * b[2]) / la / lb; k = 1 / max(1 + c, 1e-3); R = np.empty((3, 3))
    R[0, 0] = c + x * x * k; R[0, 1] = x * y * k - z; R[0, 2] = x * z * k + y; R[1, 0] = x * y * k + z; R[1, 1] = c + y * y * k; R[1, 2] = y * z * k - x; R[2, 0] = x * z * k - y; R[2, 1] = y * z * k + x; R[2, 2] = c + z * z * k; return R
@njit(cache=True, fastmath=True)
def _solta(RB, PB, W, mp, mt, mk, pai, nb, P0, CA, CB, cr, hz, esc):
    """Molas no tempo. RB (n,nb,3,3), PB (n,nb,3) em metros; devolve a ponta de cada junta (n,J,3)."""
    n, J = len(RB), len(mp); out = np.zeros((n, J, 3), np.float32); cur, ant = np.zeros((J, 3)), np.zeros((J, 3)); RJ, HJ = np.zeros((J, 3, 3)), np.zeros((J, 3)); dt = 1 / hz; v, d = np.zeros(3), np.zeros(3)
    for f in range(n):
        for j in range(J):
            p = pai[j]; Rp = RB[f, p] if p < nb else RJ[p - nb]; pp = PB[f, p] if p < nb else HJ[p - nb]; p0 = P0[p]
            for a in range(3): HJ[j, a] = pp[a] + esc * (Rp[a, 0] * (mp[j, 0] - p0[0]) + Rp[a, 1] * (mp[j, 1] - p0[1]) + Rp[a, 2] * (mp[j, 2] - p0[2])); d[a] = Rp[a, 0] * (mt[j, 0] - mp[j, 0]) + Rp[a, 1] * (mt[j, 1] - mp[j, 1]) + Rp[a, 2] * (mt[j, 2] - mp[j, 2])
            L = math.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2); tp = mk[j, 4]; Lm = L * esc
            if f == 0:
                for a in range(3): cur[j, a] = ant[j, a] = HJ[j, a] + d[a] * esc
            rig = mk[j, 0] * (1.5 if tp == 1 else 1.0); k = 1 - math.exp(-rig * 11.0 * dt / math.sqrt(max(Lm, .03) / .10)); fr = 1 - min(.85, max(.10, mk[j, 2])) * .55; gr = (mk[j, 1] + .30) * 1.1 * dt * dt * 9.8
            for a in range(3):
                nx = cur[j, a] + (cur[j, a] - ant[j, a]) * fr; nx += (HJ[j, a] + d[a] * esc - nx) * k * .55 + W[f, a] * dt * .030 * (1 + .6 * math.sin(f * .11 + j * 1.7)); v[a] = nx
            v[2] -= gr
            for _ in range(2):
                for c in range(CA.shape[1]):   # não entra no corpo
                    ax, ay, az = CA[f, c]; bx, by, bz = CB[f, c]; ux, uy, uz = bx - ax, by - ay, bz - az; uu = ux * ux + uy * uy + uz * uz + 1e-9; q = min(1., max(0., ((v[0] - ax) * ux + (v[1] - ay) * uy + (v[2] - az) * uz) / uu)); x, y, z = v[0] - ax - ux * q, v[1] - ay - uy * q, v[2] - az - uz * q; D = math.sqrt(x * x + y * y + z * z) + 1e-9; r = cr[c] + mk[j, 3] * .5 * esc
                    hx, hy, hz_ = HJ[j, 0] + d[0] * esc - ax - ux * q, HJ[j, 1] + d[1] * esc - ay - uy * q, HJ[j, 2] + d[2] * esc - az - uz * q; r = min(r, math.sqrt(hx * hx + hy * hy + hz_ * hz_) * .98)   # no repouso ele já mora ali: não empurra
                    if D < r: z_ = (r - D) / D; v[0] += x * z_; v[1] += y * z_; v[2] += z * z_
                x, y, z = v[0] - HJ[j, 0], v[1] - HJ[j, 1], v[2] - HJ[j, 2]; D = math.sqrt(x * x + y * y + z * z) + 1e-9; v[0] = HJ[j, 0] + x / D * Lm; v[1] = HJ[j, 1] + y / D * Lm; v[2] = HJ[j, 2] + z / D * Lm
            # limite: nunca vira do avesso
            x, y, z = v[0] - HJ[j, 0], v[1] - HJ[j, 1], v[2] - HJ[j, 2]; c = (x * d[0] + y * d[1] + z * d[2]) / max(Lm * L, 1e-9); lm = .55 if tp != 0 else .05
            if c < lm:
                e = (lm - c) * 1.15 * Lm / L; x += d[0] * e; y += d[1] * e; z += d[2] * e; D = math.sqrt(x * x + y * y + z * z) + 1e-9; v[0] = HJ[j, 0] + x / D * Lm; v[1] = HJ[j, 1] + y / D * Lm; v[2] = HJ[j, 2] + z / D * Lm
            for a in range(3): ant[j, a] = cur[j, a]; cur[j, a] = v[a]; out[f, j, a] = v[a]
            x, y, z = cur[j, 0] - HJ[j, 0], cur[j, 1] - HJ[j, 1], cur[j, 2] - HJ[j, 2]; RJ[j] = _gira(d, np.array([x, y, z])) @ Rp
    return out
@njit(cache=True, fastmath=True)
def _molas_m(RB, PB, X, mp, mt, pai, nb, P0, esc):
    """Ponta de cada junta -> matrizes (J,3,4)."""
    J = len(mp); M = np.zeros((J, 3, 4)); RJ, HJ = np.zeros((J, 3, 3)), np.zeros((J, 3))
    for j in range(J):
        p = pai[j]; Rp = RB[p].copy() if p < nb else RJ[p - nb].copy(); pp = PB[p] if p < nb else HJ[p - nb]; HJ[j] = pp + esc * (Rp @ (mp[j] - P0[p])); d = Rp @ (mt[j] - mp[j]); RJ[j] = _gira(d, X[j].astype(np.float64) - HJ[j]) @ Rp; M[j, :, :3] = RJ[j] * esc; M[j, :, 3] = HJ[j] - esc * (RJ[j] @ mp[j])
    return M
# ---- folha de textura
@njit(cache=True)
def _raster(P, U, F, w, h):
    """Mapa textura -> posição 3D: diz que ponto do corpo cada pixel da folha cobre."""
    M = np.zeros((h, w, 3), np.float32); K = np.zeros((h, w), np.uint8)
    for a, b, c in F:
        x0, y0, x1, y1, x2, y2 = U[a, 0] * w, U[a, 1] * h, U[b, 0] * w, U[b, 1] * h, U[c, 0] * w, U[c, 1] * h; D = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(D) < 1e-9: continue
        for y in range(max(0, int(min(y0, y1, y2) - 1.5)), min(h, int(max(y0, y1, y2) + 2.5))):
            for x in range(max(0, int(min(x0, x1, x2) - 1.5)), min(w, int(max(x0, x1, x2) + 2.5))):
                px, py = x + .5, y + .5; l1 = ((px - x0) * (y2 - y0) - (x2 - x0) * (py - y0)) / D; l2 = ((x1 - x0) * (py - y0) - (px - x0) * (y1 - y0)) / D; l0 = 1 - l1 - l2; m = min(l0, l1, l2); g = 1.5 * (abs(x1 - x0) + abs(x2 - x0) + abs(y1 - y0) + abs(y2 - y0) + 1) / abs(D)
                if m >= -1e-6 or (m > -g and not K[y, x]): K[y, x] = 2 if m >= -1e-6 else 1; M[y, x] = P[a] * l0 + P[b] * l1 + P[c] * l2
    return M, K
def mapa(s, t):
    """(h, w, 3) posição em pose T de cada pixel da parte t, e onde existe corpo."""
    a, b = s.fx[t]; f = s.m.f; F = f[(f[:, 0] >= a) & (f[:, 0] < b)] - a; _, _, w, h = TILES[t]; return _raster(s.m.v[a:b].astype(float), np.mod(s.m.r[a:b, :2].astype(float), 1.0000001), F.astype("i8"), w, h)
LISO = ("face", "boca", "iris", "branco", "cilio", "linha", "sobr", "pele", "baixo", "pes")   # partes do manequim
def _gola(x, z, md): return (x < md.x_ombro + .42 * md.bra) & (z < md.z_pesc - .020 + .012 * np.clip(x / .06, 0, 1)) & (z > md.z_coxa + .02)
def _camiseta(s):
    """A camiseta do manequim: o tronco cresce um dedo, liso."""
    a, b = s.fx["pele"]; v = s.m.v; x, z = np.abs(v[a:b, 0]), v[a:b, 2]; v[a:b] += s.m.n[a:b] * (.010 * _gola(x, z, s.md) * np.clip((z - s.md.z_coxa - .08) / .08, 0, 1))[:, None]
def _manequim(s, t, im):
    """Tudo branco: guarda só o desenho de luz e sombra. No corpo, um risco claro marca cada junta."""
    o = im.copy(); liso = s.f["manequim"] != "roupa"; md = s.md; junta_ = t == "pele" or liso and t == "baixo"; a, b = dict(pele=(.915, 0), face=(.855, .075), branco=(.80, .14), boca=(.50, .25), iris=(.62, .22), luz=(.95, 0), cilio=(.48, .1), linha=(.48, .1), sobr=(.48, .1)).get(t, (0, 0))
    if not a and not (liso and t == "baixo"): l = im[..., :3].astype("f4") @ np.array([.3, .59, .11], "f4") / 255; w = im[..., 3] > 127; r = max(float(np.percentile(l[w], 90)) if w.any() else 1, .04); o[..., :3] = np.clip((.60 + .30 * np.clip(l / r, 0, 1.1))[..., None] * np.array([1, 1.004, 1.012]) * 255, 0, 255).astype("u1"); return o
    q = np.full(im.shape[:2], .86) if t == "baixo" else a + b * (im[..., :3].astype("f4") @ np.array([.3, .59, .11], "f4") / 255)
    if junta_:
        M, K = mapa(s, t); x, z = np.abs(M[..., 0]), M[..., 2]; br = z > md.z_ombro - .12; pn = ~br | (x < md.x_ombro * .9); risco = np.zeros(z.shape, bool); g = _gola(x, z, md) & liso; q = np.where(g & (K > 0), .86, q); o[..., 3] = 255 if t == "pele" else o[..., 3]
        L = [(x - md.x_ombro - md.bra, br), (x - md.x_ombro - md.bra - md.ante, br), (z - md.z_coxa + md.coxa, pn), (z - md.z_barriga - .01, pn & (z < md.z_ombro - .1))] + ([] if liso else [(z - md.z_pesc - .012, x < md.x_ombro * .6), (z - md.torn - .012, pn)])
        if liso: L += [(x - md.x_ombro - .42 * md.bra, br), (z - md.z_pesc + .020 - .012 * np.clip(x / .06, 0, 1), x < md.x_ombro * .6), (x - md.x_ombro + .004, br)]
        for c, onde in L: risco |= onde & (np.abs(c) < .0026)
        q = np.where(risco & (K > 0), .62, q)
    o[..., :3] = np.clip(q[..., None] * np.array([1, 1.004, 1.012]) * 255, 0, 255).astype("u1"); return o
PANO = (34, 36, 46)   # cor com que a camiseta e a bermuda vêm pintadas no molde
def _tronco(M, K, md):
    """Onde ficam a bermuda e a camiseta de baixo: (bermuda, camiseta, altura da barra)."""
    x, z = np.abs(M[..., 0]), M[..., 2]; base = md.z_coxa - .46 * md.coxa; q = (K > 0) & (z > base) & (z < md.z_coxa + .17); return q, (K > 0) & ~q & (z > base) & (x < md.x_ombro + .005) & (z < md.z_ombro - .035 - .045 * np.exp(-(x / .055) ** 2)), base
def _bermuda(s, im):
    """Todo boneco veste bermuda e camiseta por baixo da roupa. Não tem opção para tirar."""
    M, K = mapa(s, "pele"); md = s.md; z = M[..., 2]; q, ca, base = _tronco(M, K, md); cb_ = s.r.get("bermuda", {}).get("cor", "#22242e"); c = np.array(cor(cb_)[:3], "f4") * 255; o = im.copy(); v = 1 - .25 * np.clip(1 - (z - base) / .012, 0, 1); vazio = (im[..., 3] < 128) & (K > 0) if s.fonte.get("cima") is not s.b else np.zeros(z.shape, bool)
    if vazio.any(): bom = (im[..., 3] > 200) & (K > 0) & (im[..., 0] > 150) & (im[..., 0].astype(int) - im[..., 2] > 12); o[vazio, :3] = np.median(im[bom][:, :3], 0) if bom.any() else 200; o[vazio, 3] = 255   # o molde não desenha a pele que a roupa dele esconde
    ca &= vazio | (np.abs(im[..., :3].astype(int) - PANO).max(2) < 16) & (im[..., 3] > 128); o[ca, :3] = np.clip(c, 0, 255).astype("u1")
    if s.f.get("armadura"): q2 = (K > 0) & (z < md.z_pesc - .010) & (np.abs(M[..., 0]) < md.x_ombro + md.bra + md.ante - .012); o[q2, :3] = np.array(cor(s.r.get("cima", {}).get("cor") or s.r.get("baixo", {}).get("cor") or "#20242e")[:3]) * 205; o[q2, 3] = 255   # malha de corpo inteiro sob a armadura
    o[q, :3] = np.clip(c * v[q][:, None], 0, 255).astype("u1"); o[q, 3] = 255; return o
def veste_molde(arq):
    """Pinta camiseta e bermuda na pele guardada no molde: o corpo nunca existe sem roupa, nem no arquivo."""
    z = dict(np.load(arq)); n = arq; _M.pop(n, None); s = Boneco(dict(nome="m", molde=n)); M, K = mapa(s, "pele"); im = s.b.img("pele").copy(); q, ca, _ = _tronco(M, K, s.md); ca &= (im[..., 0] > 150) & (im[..., 0].astype(int) - im[..., 2] > 4); k = (q | ca) & (im[..., 3] > 0)
    from PIL import Image
    im[k, :3] = PANO; b = io.BytesIO(); Image.fromarray(im).save(b, "WEBP", quality=90, method=6, exact=True); z["pele_img"] = np.frombuffer(b.getvalue(), "u1"); _M.pop(n, None); np.savez_compressed(arq, **z)
def _rampa(im, c, forte=1.0, ref=None, c2=None, alvo=.80):
    """Troca a cor guardando o desenho: luz e sombra viram variações da cor nova."""
    a = im[..., 3:] / 255.0; x = im[..., :3].astype("f4") / 255; l = x @ np.array([.3, .59, .11], "f4"); w = a[..., 0] > .5; r = ref or (float(np.percentile(l[w], 72)) if w.any() else .7); k = l / max(r, .05); k = np.where(k > 1, 1 + np.minimum(k - 1, 1.5) * .30, k) if r > .25 else .55 + .45 * np.clip(k, 0, 2.4) ** .6; suja = lambda q: np.array(cor(q)[:3], "f4") * .90 + float(np.dot(cor(q)[:3], (.3, .59, .11))) * .10 + .008; co = suja(c) * np.ones((*l.shape, 3), "f4")
    if c2 is not None: u = np.linspace(0, 1, len(l), dtype="f4")[:, None, None]; u = np.clip((u - .35) / .6, 0, 1); co = co * (1 - u) + suja(c2) * u
    e = k[..., None]; s_ = np.clip(1 - e, 0, 1); y = co * np.minimum(e, 1) ** np.array([1.05, 1.15, .95], "f4") * (1 - s_ * .10); y = y + np.clip(e - 1, 0, 1) * (1 - co) * .55; o = im.copy(); o[..., :3] = np.clip((x * (1 - forte) + y * forte) * 255, 0, 255).astype("u1"); return o
def folha(s):
    """(AH, AW, 4) uint8 de cima para baixo: todas as texturas do personagem, já nas cores da ficha."""
    from PIL import Image
    f = s.f; F = np.zeros((AH, AW, 4), "u1"); r = s.r; cc = s.cab; pele = f.get("pele")
    for t, q in s.fonte.items():
        x, y, w, h = TILES[t]; im = q.img(t); tint = np.array(q.partes[t]["cor"][:3])
        if im is None: im = np.full((h, w, 4), 255, "u1")
        im = im.copy(); cl = None
        if t.startswith("cabelo") or t == "costas":
            co = cc.get("cor") if t != "cabelo1" else cc.get("cor_mecha", cc.get("cor")); co = cc.get("cor_enfeite") if t == "cabelo2" and cc.get("cor_enfeite") else co
            im = _rampa(im, co, c2=cc.get("cor2")) if co else _tinge(im, tint)
        elif t in ("cima", "baixo", "pes", "acess"): co = r.get(t, {}).get("cor"); im = _rampa(im, co, r.get(t, {}).get("forca", 1.0), c2=r.get(t, {}).get("cor2")) if co else _tinge(im, tint)
        elif t == "iris" and f.get("cor_olho"): im = _iris(im, f["cor_olho"])
        elif t == "sobr": im = _tinge(im, np.array(cor(cc["cor"])[:3]) * .55 if cc.get("cor") else tint)
        elif t in ("cilio", "linha"): im = _tinge(im, np.array(cor(f["cor_cilio"])[:3]) if f.get("cor_cilio") else tint)
        else: im = _tinge(im, tint)
        if t in ("face", "pele") and pele: im = _pele(im, pele)
        if t not in VAZADOS and not t.startswith("cabelo"): im = im if t in ("cima", "baixo", "pes", "acess", "pele", "boca", "iris") else np.dstack([im[..., :3], np.full(im.shape[:2], 255, "u1")])
        if f.get("manequim"): im = _manequim(s, t, im)
        elif t == "pele": im = _bermuda(s, im)
        F[y:y + h, x:x + w] = im
    return F if f.get("manequim") else AC.pinta(s, F)
def _tinge(im, c): o = im.copy(); o[..., :3] = np.clip(im[..., :3] * np.asarray(c, "f4"), 0, 255).astype("u1"); return o
PELES = dict(clara=(1.0, .955, .92), rosada=(1.0, .93, .90), media=(.93, .80, .68), dourada=(.96, .84, .66), morena=(.80, .62, .48), negra=(.54, .385, .30), retinta=(.38, .27, .225), azul=(.60, .74, .98), verde=(.66, .88, .62), cinza=(.74, .76, .82), roxa=(.76, .64, .96), vermelha=(.95, .46, .42))
def _pele(im, c):
    k = np.array(PELES.get(c) or cor(c)[:3], "f4") if isinstance(c, str) else np.array(c, "f4"); x = im[..., :3].astype("f4") / 255; b = np.array([.985, .90, .845], "f4"); o = im.copy(); q = x / b; q = np.clip(q, 0, 1.15) ** (1.0 if k.mean() > .6 else .82); o[..., :3] = np.clip(q * k * 255, 0, 255).astype("u1"); return o
def _iris(im, c):
    co = [cor(q)[:3] for q in (c if isinstance(c, (list, tuple)) and isinstance(c[0], str) else [c])]; x = im[..., :3].astype("f4") / 255; l = x.max(-1); w = im[..., 3] > 128; a = float(np.percentile(l[w], 92)) if w.any() else 1; k = np.clip(l / a, 0, 1)[..., None]; c0 = np.array(co[0], "f4"); cl = np.clip(c0 * 1.25 + .16, 0, 1); y = np.where(k < .55, c0 * (k / .55) ** 1.1 * .72, c0 * .72 + (cl - c0 * .72) * (k - .55) / .45); o = im.copy(); o[..., :3] = np.clip(y * 255, 0, 255).astype("u1"); return o
