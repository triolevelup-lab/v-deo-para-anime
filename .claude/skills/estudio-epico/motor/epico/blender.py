"""Ponte com o Blender: leva a cena inteira (malhas, ossos, destruição, câmera, luz) já animada para um .blend, e faz quadros com luz de cinema no Cycles.
Poeira, fogo e raios ficam no nosso desenhista: no .blend vão só as coisas sólidas."""
from .base import *
from .malha import MAT
from .corpo import O, OS, NO
LUZ = {"luz": 1, "lava": 1, "energia": 1}
def _bpy():
    try: import bpy; bpy.app.version; return bpy
    except (ImportError, AttributeError): raise SystemExit("Falta o Blender. Rode: estudio.py preparar --blender")
def _srgb(c): return np.asarray(c, float)[..., :3] ** 2.2
def _materiais(bpy):
    N = {v: k for k, v in MAT.items()}; F = {}
    BR = dict(metal=(.28, 1.0), liso=(.35, 0), vidro=(.03, 0), cabelo=(.42, 0), olho=(.1, 0), agua=(.04, 0), cristal=(.06, 0), couro=(.38, 0))
    def faz(i):
        if i in F: return F[i]
        n = N.get(i, "x"); m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; b = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED"); a = nt.nodes.new("ShaderNodeVertexColor"); a.layer_name = "cor"; nt.links.new(a.outputs["Color"], b.inputs["Base Color"]); r, me = BR.get(n, (.78, 0)); b.inputs["Roughness"].default_value = r; b.inputs["Metallic"].default_value = me * .8
        if n == "fachada":   # prédio de longe: fileiras de janela desenhadas
            tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); so = nt.nodes.new("ShaderNodeMath"); so.operation = "ADD"; mp = nt.nodes.new("ShaderNodeCombineXYZ"); tj = nt.nodes.new("ShaderNodeTexBrick"); tj.offset = 0; tj.inputs["Scale"].default_value = 1; tj.inputs["Brick Width"].default_value = 1.9; tj.inputs["Row Height"].default_value = 3.2; tj.inputs["Mortar Size"].default_value = .5; tj.inputs["Mortar Smooth"].default_value = 0; tj.inputs["Color1"].default_value = (.03, .06, .11, 1); tj.inputs["Color2"].default_value = (.10, .15, .22, 1)
            for x, y in ((tc.outputs["Object"], sp.inputs["Vector"]), (sp.outputs["X"], so.inputs[0]), (sp.outputs["Y"], so.inputs[1]), (so.outputs["Value"], mp.inputs["X"]), (sp.outputs["Z"], mp.inputs["Y"]), (mp.outputs["Vector"], tj.inputs["Vector"]), (a.outputs["Color"], tj.inputs["Mortar"]), (tj.outputs["Color"], b.inputs["Base Color"])): nt.links.new(x, y)
        if n in ("vidro", "cristal"): b.inputs["Transmission Weight"].default_value = .85; b.inputs["IOR"].default_value = 1.2
        if n in LUZ: nt.links.new(a.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 6
        if n == "pele": b.inputs["Subsurface Weight"].default_value = .12; b.inputs["Subsurface Radius"].default_value = (.02, .008, .004)
        if n in ("tijolo", "concreto", "calcada", "asfalto", "rocha", "terra", "areia", "grama", "neve", "reboco", "madeira"):
            tc = nt.nodes.new("ShaderNodeTexCoord"); no = nt.nodes.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 9 if n not in ("grama", "asfalto") else 60; no.inputs["Detail"].default_value = 6; bu = nt.nodes.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = .35; bu.inputs["Distance"].default_value = .03; nt.links.new(tc.outputs["Object"], no.inputs["Vector"]); nt.links.new(no.outputs["Fac"], bu.inputs["Height"]); nt.links.new(bu.outputs["Normal"], b.inputs["Normal"])
            if n == "tijolo": tj = nt.nodes.new("ShaderNodeTexBrick"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (PI / 2, 0, 0); nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], tj.inputs["Vector"]); tj.inputs["Scale"].default_value = 4; tj.inputs["Mortar Size"].default_value = .018; tj.inputs["Mortar"].default_value = (.35, .32, .29, 1); mx = nt.nodes.new("ShaderNodeMixRGB"); mx.blend_type = "MULTIPLY"; mx.inputs["Fac"].default_value = .0; nt.links.new(a.outputs["Color"], tj.inputs["Color1"]); nt.links.new(a.outputs["Color"], tj.inputs["Color2"]); nt.links.new(tj.outputs["Color"], b.inputs["Base Color"])
        F[i] = m; return m
    return faz
def _boneco_mat(bpy, P, td, nome):
    """Folha de textura do personagem como material: cor chapada de anime, com luz e sombra do Blender."""
    from . import boneco as BO; from PIL import Image
    arq = os.path.abspath(os.path.join(td, f"{nome}_folha.png")); Image.fromarray(BO.folha(P)).save(arq); im = bpy.data.images.load(arq); im.pack(); m = bpy.data.materials.new(nome + "_pele_e_roupa"); m.use_nodes = True; nt = m.node_tree; b = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED"); t = nt.nodes.new("ShaderNodeTexImage"); t.image = im; nt.links.new(t.outputs["Color"], b.inputs["Base Color"]); nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"]); nt.links.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .18; b.inputs["Roughness"].default_value = .75; b.inputs["Specular IOR Level"].default_value = .15; return m
def _uv_folha(m):
    """UV de cada parte -> lugar dela na folha única (v para cima, como o Blender lê)."""
    from . import boneco as BO
    r = np.asarray(m.r, float).copy(); k = m.m == MAT["boneco"]; ti = np.round(np.asarray(m.c)[:, 3] * 255).astype(int)
    for i, (x, y, w, h) in enumerate(BO.TILES.values()): q = k & (ti == i); uv = np.clip(np.where((r[q, :2] >= 0) & (r[q, :2] <= 1), r[q, :2], np.mod(r[q, :2], 1)), .002, .998); r[q, 0] = (x + uv[:, 0] * w) / BO.AW; r[q, 1] = 1 - (y + uv[:, 1] * h) / BO.AH
    return r
def _malha(bpy, nome, m, mats, v=None, img=None, pele=None):
    """Malha do motor -> objeto do Blender com cor por vértice, UV do rosto e materiais."""
    me = bpy.data.meshes.new(nome); v = m.v if v is None else v; f = np.array(m.f, "i4"); g_ = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); ru = np.einsum("ij,ij->i", g_, np.asarray(m.n, float)[f].sum(1)) < 0; f[ru] = f[ru][:, ::-1];   # face virada ao contrário fica preta no Cycles
    me.vertices.add(len(v)); me.vertices.foreach_set("co", np.asarray(v, "f4").ravel()); me.loops.add(f.size); me.loops.foreach_set("vertex_index", f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(0, f.size, 3, "i4")); me.polygons.foreach_set("loop_total", np.full(len(f), 3, "i4")); mf = np.asarray(m.m)[f[:, 0]]; U = np.unique(mf); ix = np.zeros(len(f), "i4")
    for k, u in enumerate(U): me.materials.append(pele if pele is not None and u == MAT["boneco"] else img if img is not None and u == MAT["imagem"] else mats(int(u))); ix[mf == u] = k
    me.polygons.foreach_set("material_index", ix); ca = me.color_attributes.new("cor", "FLOAT_COLOR", "POINT"); ca.data.foreach_set("color", np.c_[_srgb(np.clip(m.c, 0, 1)), np.ones(len(v))].astype("f4").ravel()); uv = me.uv_layers.new(name="UV"); uv.data.foreach_set("uv", (_uv_folha(m) if pele is not None else np.asarray(m.r))[f.ravel(), :2].astype("f4").ravel()); me.update(); me.validate(); me.polygons.foreach_set("use_smooth", np.ones(len(f), bool)); nr = np.asarray(m.n, float); l = np.linalg.norm(nr, axis=1, keepdims=True); me.normals_split_custom_set_from_vertices((nr / np.maximum(l, 1e-6)).tolist()); o = bpy.data.objects.new(nome, me); bpy.context.scene.collection.objects.link(o); return o
def _curvas(bpy, alvo, caminho, fr, V):
    """Grava quadros-chave em bloco (rápido)."""
    if not alvo.animation_data: alvo.animation_data_create()
    if not alvo.animation_data.action: alvo.animation_data.action = bpy.data.actions.new(alvo.name)
    ac = alvo.animation_data.action
    for j in range(V.shape[1]):
        fc = ac.fcurves.new(caminho, index=j) if V.shape[1] > 1 else ac.fcurves.new(caminho); fc.keyframe_points.add(len(fr)); fc.keyframe_points.foreach_set("co", np.c_[fr, V[:, j]].astype("f4").ravel()); fc.keyframe_points.foreach_set("interpolation", np.full(len(fr), 1, "i4")); fc.update()
    ad = alvo.animation_data
    if hasattr(ad, "action_slot") and ad.action_slot is None and len(getattr(ac, "slots", ())): ad.action_slot = ac.slots[0]   # do Blender 4.4 em diante a ação só toca se o encaixe estiver ligado
def _quats(R):
    Q = np.array([quat(r) for r in R]); 
    for i in range(1, len(Q)):
        if Q[i] @ Q[i - 1] < 0: Q[i] *= -1
    return Q
def _mundo(bpy, c, w=0.0):
    k = c.clima_em(w); sc = bpy.context.scene; wo = bpy.data.worlds.new("ceu"); sc.world = wo; wo.use_nodes = True; nt = wo.node_tree; bg = nt.nodes["Background"]; tc, se, ra = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeValToRGB"); nt.links.new(tc.outputs["Generated"], se.inputs["Vector"]); nt.links.new(se.outputs["Z"], ra.inputs["Fac"]); nt.links.new(ra.outputs["Color"], bg.inputs["Color"]); e = ra.color_ramp.elements; e[0].position, e[0].color = .0, (*_srgb(cor(k["horizonte"])), 1); e[1].position, e[1].color = .55, (*_srgb(cor(k["zenite"])), 1); bg.inputs["Strength"].default_value = .9
    L = bpy.data.lights.new("sol", "SUN"); L.energy = 4.2 * k.get("sol_forca", 1.35) / 1.35; L.color = _srgb(cor(k.get("sol_cor", "#fff0d8"))); L.angle = .02; o = bpy.data.objects.new("sol", L); sc.collection.objects.link(o); d = norm(k["sol"]); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = quat(base_z(d))
def _rosto_mat(bpy, img, i): m = bpy.data.materials.new(f"rosto{i}"); m.use_nodes = True; nt = m.node_tree; b = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED"); t = nt.nodes.new("ShaderNodeTexImage"); t.image = img; nt.links.new(t.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .7; b.inputs["Subsurface Weight"].default_value = .1; b.inputs["Subsurface Radius"].default_value = (.02, .008, .004); return m
def _foto(a, im):
    """Rosto desenhado por cima da pele (o desenho é transparente)."""
    from PIL import Image
    x = np.asarray(im, float) / 255; al = x[..., 3:4]; p = np.asarray(cor(a.f.get('pele', 'pele2')), float)[:3]; return Image.fromarray((np.clip(x[..., :3] + (1 - al) * p, 0, 1) * 255).astype('u1'))
def _rosto(c, a, tf, w, so=False):
    from . import rosto as RO
    b = None
    for at, v, t0, r in c.falas:
        if at is a and r is not None and r - .05 <= tf < r + v.dur + .1: b = v.boca(tf - r)
    e = a.expressao(w, b)
    if so: return e
    return repr([(k, np.round(x, 2)) for k, x in e.items()]), lambda: RO.rosto(dict(a.f.get("rosto", {}), pele=a.f.get("pele", "pele2"), cor_cabelo=(a.f.get("cabelo") or {}).get("cor")), e, w)[0]
def exporta(f, qual, saida, glb=None, avisa=print):
    """Cena inteira no tempo do filme (câmera lenta incluída), 24 quadros por segundo, para abrir e mexer no Blender."""
    bpy = _bpy(); from PIL import Image; f.prepara(); c = f.cenas[qual]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; fps = f.fps; sc.render.fps = fps; n = int(c.dur * fps); sc.frame_start, sc.frame_end = 1, n; fr = np.arange(1, n + 1); mats = _materiais(bpy); tfs = (fr - 1) / fps; W = []; CA = []
    for tf in tfs: p = c._p(tf); W.append(p.mundo(lim(tf - p.f0, 0, p.dur))); CA.append(c.camera(p, lim(tf - p.f0, 0, p.dur)))
    B = np.stack([c.ossos(w) for w in W]); avisa(f"  levando {n} quadros e {c.nb} peças para o Blender..."); rd = os.path.splitext(os.path.abspath(saida))[0] + "_rostos"; os.makedirs(rd, exist_ok=True); _mundo(bpy, c)
    def solido(nome, m, b):
        M = B[:, b]; mexe = np.abs(M[:, :3] - M[:1, :3]).max() > 1e-4; v0 = M[0, :3]; o = _malha(bpy, nome, m, mats); cen = m.v.mean(0); me = o.data; me.vertices.foreach_set("co", (m.v - cen).astype("f4").ravel()); P = M[:, :3, 3] + np.einsum("nij,j->ni", M[:, :3, :3], cen); o.rotation_mode = "QUATERNION"; o.location = P[0]; o.rotation_quaternion = quat(v0[:, :3] / max(np.linalg.norm(v0[:, 0]), 1e-6))
        if mexe: s = np.maximum(np.linalg.norm(M[:, :3, 0], axis=1), 1e-6); _curvas(bpy, o, "location", fr, P); _curvas(bpy, o, "rotation_quaternion", fr, _quats(M[:, :3, :3] / s[:, None, None])); o.scale = (s[0],) * 3
        vi = M[:, 3, 0] < .5
        if vi.any(): [_curvas(bpy, o, q, fr, vi[:, None].astype(float)) for q in ("hide_render", "hide_viewport")]
    for i, (m, mv) in enumerate(c.malhas):
        bs = np.unique(m.b[:, 0]) if mv else [0]; a = next((a for a in c.atores if mv and a.b0 <= bs[0] < a.b0 + a.P.nos), None)
        if not mv: _malha(bpy, f"cenario{i}", m, mats); continue
        if a is None:   # pedaços soltos: junta os que nunca se mexem
            par = []; fi = m.b[:, 0][m.f[:, 0]]; o = np.argsort(fi, kind="stable"); co = np.split(o, np.where(np.diff(fi[o]))[0] + 1)
            def pega(F): u, iv = np.unique(m.f[F], return_inverse=True); q = m.__class__.__new__(m.__class__); [setattr(q, k, getattr(m, k)[u]) for k in m.CAMPOS]; q.f = iv.reshape(-1, 3); return q
            for F in co:
                b = int(fi[F[0]])
                if np.abs(B[:, b, :3] - B[:1, b, :3]).max() > 1e-4 or (B[:, b, 3, 0] < .5).any(): solido(f"pedaco{b}", pega(F), b)
                else: par.append(F)
            if par: _malha(bpy, f"parado{i}", pega(np.concatenate(par)), mats)
            continue
        if a.P.boneco:
            mr = None; pl = _boneco_mat(bpy, a.P, rd, a.nome); o = _malha(bpy, a.nome, m, mats, pele=pl); nr = a.P.nr; PW = [a.P.pesos(_rosto(c, a, tf, W[j], True)) for j, tf in enumerate(tfs)]; me = o.data; o.shape_key_add(name="base"); base = np.asarray(m.v, "f4")   # rosto: uma chave de forma por morfo, com a fala e a emoção já animadas
            for nm_ in sorted({q for w_ in PW for q, x_ in w_.items() if abs(x_) > .004 and q in a.P.im}): sk = o.shape_key_add(name=nm_); z_ = base.copy(); z_[:nr] += a.P.morf[a.P.im[nm_]].astype("f4"); sk.data.foreach_set("co", z_.ravel()); sk.slider_max = 2; _curvas(bpy, me.shape_keys, f'key_blocks["{nm_}"].value', fr, np.array([[w_.get(nm_, 0.0)] for w_ in PW]))
        ult, k_, im0 = None, 0, None
        for j, tf in enumerate(tfs if not a.P.boneco else []):   # rosto falando: sequência de imagens
            s, faz = _rosto(c, a, tf, W[j])
            if s != ult: ult = s; im0 = _foto(a, faz()).resize((512, 512))
            im0.save(os.path.join(rd, f"{a.nome}_{j + 1:04d}.png"), compress_level=1)
        if not a.P.boneco: img = bpy.data.images.load(os.path.join(rd, f"{a.nome}_0001.png")); img.source = "SEQUENCE"; mr = _rosto_mat(bpy, img, a.nome); tx = next(x for x in mr.node_tree.nodes if x.type == "TEX_IMAGE"); tx.image_user.frame_duration = n; tx.image_user.use_auto_refresh = True
        o = o if a.P.boneco else _malha(bpy, a.nome, m, mats, img=mr); ar = bpy.data.armatures.new(a.nome + "_ossos"); ao = bpy.data.objects.new(a.nome + "_ossos", ar); sc.collection.objects.link(ao); bpy.context.view_layer.objects.active = ao; bpy.ops.object.mode_set(mode="EDIT"); P0 = a.md.P; nm = []
        pos_ = {i_: q for i_, q in enumerate(a.P.P0)} if a.P.boneco else {i_: P0[i_] for i_ in range(NO)}; from .boneco import EX; NM = list(OS[:NO]) + (EX if a.P.boneco else [])
        for cc in a.P.correntes: Q = np.array(cc["P"]).reshape(-1, 3); pos_.update({cc["i0"] + z: q for z, q in enumerate(Q)})
        for z in range(a.P.nos): e = ar.edit_bones.new(NM[z] if z < len(NM) else f"pano{z}"); q = pos_.get(z, np.zeros(3)); e.head = q; e.tail = q + np.array([0, .05, 0]); e.roll = 0; nm.append(e.name)
        bpy.ops.object.mode_set(mode="OBJECT"); md = o.modifiers.new("ossos", "ARMATURE"); md.object = ao; G = [o.vertex_groups.new(name=x) for x in nm]; bb, ww = m.b.astype(int) - a.b0, np.asarray(m.w, float)
        for z in range(a.P.nos):
            for q in range(4):
                s_ = np.where((bb[:, q] == z) & (ww[:, q] > .004))[0]
                if len(s_): vals = np.round(ww[s_, q], 2); [G[z].add(s_[vals == v].tolist(), float(v), "ADD") for v in np.unique(vals) if v > 0]
        for z in range(a.P.nos):
            M = B[:, a.b0 + z, :3].astype(float); q = pos_.get(z, np.zeros(3)); s = np.maximum(np.linalg.norm(M[:, :, 0], axis=1), 1e-6); pb = ao.pose.bones[nm[z]]; pb.rotation_mode = "QUATERNION"; cb = f'pose.bones["{nm[z]}"].'; _curvas(bpy, ao, cb + "location", fr, M[:, :, 3] + np.einsum("nij,j->ni", M[:, :, :3], q) - q); _curvas(bpy, ao, cb + "rotation_quaternion", fr, _quats(M[:, :, :3] / s[:, None, None])); (_curvas(bpy, ao, cb + "scale", fr, np.repeat(s[:, None], 3, 1)) if abs(s - 1).max() > 1e-3 else None)
        vi = B[:, a.b0, 3, 0] < .5
        if vi.any(): _curvas(bpy, o, "hide_render", fr, vi[:, None].astype(float))
    K = bpy.data.cameras.new("camera"); ko = bpy.data.objects.new("camera", K); sc.collection.objects.link(ko); sc.camera = ko; ko.rotation_mode = "QUATERNION"; K.sensor_fit = "VERTICAL"; K.sensor_height = 24; _curvas(bpy, ko, "location", fr, np.array([C.p for C in CA])); _curvas(bpy, ko, "rotation_quaternion", fr, np.array([quat(np.stack([C.R[:, 0], C.R[:, 2], -C.R[:, 1]], 1)) for C in CA])); _curvas(bpy, K, "lens", fr, np.array([[12 / math.tan(math.radians(C.fov) / 2)] for C in CA])); [fc.keyframe_points.foreach_set("interpolation", np.zeros(n, "i4")) for fc in ko.animation_data.action.fcurves]; t = 0
    for z, p in enumerate(c.planos): mk = sc.timeline_markers.new(f"plano {z + 1}", frame=int(p.f0 * fps) + 1)
    sc.render.resolution_x, sc.render.resolution_y = f.W, f.H; sc.view_settings.view_transform = "AgX"; sc.render.engine = "CYCLES"; sc.cycles.samples = 64; sc.cycles.use_denoising = True; bpy.ops.file.make_paths_absolute(); saida = os.path.abspath(saida); bpy.ops.wm.save_as_mainfile(filepath=saida, compress=True)
    if glb: bpy.ops.export_scene.gltf(filepath=os.path.abspath(glb), export_format="GLB", export_animations=True)
    return saida
def cinema(f, tf, saida, amostras=48, altura=1920, avisa=print):
    """Um quadro com luz de verdade (Cycles): capa, pôster ou plano especial."""
    bpy = _bpy(); import tempfile; from PIL import Image; f.prepara(); c, t = f.onde(tf); p = c._p(t); tl = lim(t - p.f0, 0, p.dur); w = p.mundo(tl); C = c.camera(p, tl); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; mats = _materiais(bpy); _mundo(bpy, c, w); B = c.ossos(w).astype(float); td = tempfile.mkdtemp()
    for i, (m, mv) in enumerate(c.malhas):
        v, q = m.v, m
        if mv:
            b, ww = m.b.astype(int), np.asarray(m.w, float); ww = ww / np.maximum(ww.sum(1, keepdims=True), 1e-6); V4 = np.c_[m.v, np.ones(len(m.v))]; v, nr = np.zeros((len(m.v), 3)), np.zeros((len(m.v), 3))
            for k in range(4): v += ww[:, k:k + 1] * np.einsum("nij,nj->ni", B[b[:, k], :3], V4); nr += ww[:, k:k + 1] * np.einsum("nij,nj->ni", B[b[:, k], :3, :3], np.asarray(m.n, float))
            ok = B[b[:, 0], 3, 0] > .5; fa = m.f[ok[m.f[:, 0]]]
            if not len(fa): continue
            q = m.copia(); q.n = nr; q.f = fa
        a = next((a for a in c.atores if mv and a.b0 <= m.b[0, 0] < a.b0 + a.P.nos), None); mr = None
        if a is not None and a.P.boneco: pl = _boneco_mat(bpy, a.P, td, a.nome); e_ = _rosto(c, a, t, w, True); V_ = a.P.rosto(e_, w)[0]; q = q.copia(); bm, wm = m.b[:a.P.nr].astype(int), np.asarray(m.w, float)[:a.P.nr]; wm = wm / np.maximum(wm.sum(1, keepdims=True), 1e-6); V4 = np.c_[V_, np.ones(len(V_))]; v[:a.P.nr] = sum(wm[:, k:k + 1] * np.einsum("nij,nj->ni", B[bm[:, k], :3], V4) for k in range(4)); _malha(bpy, f"m{i}", q, mats, v, None, pl); continue
        if a is not None: r = os.path.join(td, a.nome + ".png"); _foto(a, _rosto(c, a, t, w)[1]()).save(r); mr = _rosto_mat(bpy, bpy.data.images.load(r), a.nome)
        _malha(bpy, f"m{i}", q, mats, v, mr)
    for x in c.fx.luz_em(w)[:12]:
        L = bpy.data.lights.new("l", "POINT"); e = np.array(x[4:7], float); m_ = max(e.max(), 1e-3); L.energy = m_ * 60; L.color = e / m_; L.shadow_soft_size = .25; o = bpy.data.objects.new("l", L); o.location = x[:3]; sc.collection.objects.link(o)
    K = bpy.data.cameras.new("c"); K.sensor_fit = "VERTICAL"; K.sensor_height = 24; K.lens = 12 / math.tan(math.radians(C.fov) / 2); K.dof.use_dof = True; K.dof.focus_distance = max(.5, dist(C.p, C.alvo)); K.dof.aperture_fstop = 2.8; ko = bpy.data.objects.new("c", K); ko.rotation_mode = "QUATERNION"; ko.location = C.p; ko.rotation_quaternion = quat(np.stack([C.R[:, 0], C.R[:, 2], -C.R[:, 1]], 1)); sc.collection.objects.link(ko); sc.camera = ko; h = altura if f.H >= f.W else altura * 9 // 16; sc.render.resolution_x, sc.render.resolution_y = int(h * f.W / f.H), h; sc.render.engine = "CYCLES"; sc.cycles.samples = amostras; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.render.image_settings.file_format = "PNG"; sc.render.filepath = os.path.abspath(saida); avisa("  Cycles trabalhando..."); bpy.ops.render.render(write_still=True); return saida

_LE = r"""
import bpy, sys, numpy as np
a, sai = sys.argv[-2:]; bpy.ops.wm.read_factory_settings(use_empty=True); e = a.lower().rsplit(".", 1)[-1]
if e in ("glb", "gltf"): bpy.ops.import_scene.gltf(filepath=a)
elif e == "fbx": bpy.ops.import_scene.fbx(filepath=a)
elif e == "obj": bpy.ops.wm.obj_import(filepath=a)
elif e == "stl": bpy.ops.wm.stl_import(filepath=a)
elif e == "blend": bpy.ops.wm.open_mainfile(filepath=a, use_scripts=False)
else: raise SystemExit("formato desconhecido: " + e)
dg = bpy.context.evaluated_depsgraph_get(); V, N, F, C, b = [], [], [], [], 0; IM = {}
for o in bpy.context.scene.objects:
    if o.type not in ("MESH", "CURVE", "SURFACE", "FONT", "META") or o.hide_render: continue
    me = o.evaluated_get(dg).to_mesh(); me.calc_loop_triangles(); n = len(me.loops)
    if not n: continue
    M = np.array(o.matrix_world); co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; vi = np.empty(n, int); me.loops.foreach_get("vertex_index", vi); no = np.array([c.vector for c in me.corner_normals]) @ np.linalg.inv(M[:3, :3]); t = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("loops", t); mi = np.empty(len(me.loop_triangles), int); me.loop_triangles.foreach_get("material_index", mi); t = t.reshape(-1, 3); cor = np.full((n, 3), .7); uv = None
    if me.uv_layers.active: uv = np.empty(n * 2); me.uv_layers.active.data.foreach_get("uv", uv); uv = uv.reshape(-1, 2)
    for k, ms in enumerate(o.material_slots):
        m = ms.material; L = np.unique(t[mi == k])
        if m is None or not len(L): continue
        c, img = np.array(m.diffuse_color[:3]), None
        if m.use_nodes:
            p = next((x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"), None)
            if p:
                s = p.inputs["Base Color"]; c = np.array(s.default_value[:3])
                if s.is_linked: img = next((x.image for x in m.node_tree.nodes if x.type == "TEX_IMAGE" and x.image and x.image.size[0]), None)
        cor[L] = np.clip(c, 0, 1) ** (1 / 2.2)
        if img is not None and uv is not None:
            if img.name not in IM: w, h = img.size; IM[img.name] = np.array(img.pixels[:], "f4").reshape(h, w, 4)
            I = IM[img.name]; h, w = I.shape[:2]; cor[L] = I[(uv[L, 1] % 1 * (h - 1)).astype(int), (uv[L, 0] % 1 * (w - 1)).astype(int), :3]
    V.append(co[vi]); N.append(no); F.append(t + b); C.append(cor); b += n
np.savez(sai, v=np.concatenate(V), n=np.concatenate(N), f=np.concatenate(F), c=np.concatenate(C))
"""
def importa(arquivo, alt=None, mat="liso"):
    """Modelo 3D de fora -> Malha do motor, com as cores do material ou da textura. Pés no chão, centro na origem, altura alt (m)."""
    import hashlib, subprocess, sys, tempfile; from .malha import Malha
    h = hashlib.sha1(open(arquivo, "rb").read() + _LE.encode()).hexdigest()[:14]; cd = os.path.join(os.path.expanduser("~"), ".cache", "estudio-epico", "modelos"); os.makedirs(cd, exist_ok=True); z = os.path.join(cd, h + ".npz")
    if not os.path.exists(z):
        t = os.path.join(cd, "le_modelo.py"); open(t, "w").write(_LE); r = subprocess.run([sys.executable, "-I", t, os.path.abspath(arquivo), z], capture_output=True, text=True)
        if r.returncode or not os.path.exists(z): raise SystemExit(("Falta o Blender. Rode: estudio.py preparar --blender" if "No module named 'bpy'" in r.stderr else f"Não consegui abrir {arquivo}: {r.stderr[-300:]}"))
    d = np.load(z); v = d["v"]; lo, hi = v.min(0), v.max(0); v = v - [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]]; e = (alt / max(hi[2] - lo[2], 1e-6)) if alt else 1.0
    if len(d["f"]) > 400000: raise SystemExit(f"{os.path.basename(arquivo)} tem {len(d['f'])} triângulos. Reduza no Blender (modificador Decimate) para menos de 400 mil.")
    m = Malha(v * e, d["f"], d["n"], c=(.7, .7, .7), mat=mat); m.c[:, :3] = d["c"]; return m
