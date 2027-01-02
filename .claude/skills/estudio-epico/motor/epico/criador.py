"""O criador de personagens numa página só (HTML): os mesmos moldes, luz, pintura, roupa, acessórios e movimentos do estúdio, sem instalar nada.
python3 estudio.py criador [saida.html]. As partes da página ficam em motor/criador; aqui os dados são empacotados e tudo vira um arquivo."""
import base64, glob, io, json, zlib
from .base import *
AQ = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "criador"); FONTES = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "fontes")
MORFOS = ["EYE_Joy", "EYE_Close", "EYE_Surprised", "EYE_Angry", "EYE_Sorrow", "BRW_Angry", "BRW_Sorrow", "BRW_Surprised", "BRW_Fun", "MTH_Fun", "MTH_Sorrow", "MTH_Angry", "MTH_Joy", "MTH_A", "MTH_I", "MTH_U", "MTH_E", "MTH_O"]
CLIPES = ["b_calmo", "b_parado", "b_forte", "b_escuta", "b_guarda", "c_normal", "c_confiante", "c_legal", "c_correr", "acena", "comemora", "danca", "danca_rua", "gargalha", "kata", "espadachim", "conjura", "surpresa", "medo", "explica", "boceja"]
POSES_ = ["neutro", "confiante", "bracos_cruzados", "maos_cintura", "pensa", "aponta", "poder", "guarda", "guarda_baixa", "guarda_vilao", "comemora", "triste", "pouso", "salto", "flutua", "voo", "dispara_frente", "ajoelhado"]
def _pacote(D, meta):
    """{nome: matriz} -> texto: cabeçalho JSON + bytes alinhados, comprimido."""
    L, o, B = {}, 0, []
    for k, a in D.items():
        a = np.ascontiguousarray(a); t = {"uint8": "u1", "int8": "i1", "uint16": "u2", "int16": "i2", "uint32": "u4", "int32": "i4", "float32": "f4"}[a.dtype.name]; b = a.tobytes(); L[k] = [t, o, a.size]; b += bytes(-len(b) % 4); B.append(b); o += len(b)
    h = json.dumps(dict(meta=meta, arr=L), ensure_ascii=False, separators=(",", ":")).encode(); h += b" " * (-len(h) % 4); return base64.b64encode(zlib.compress(struct.pack("<I", len(h)) + h + b"".join(B), 9)).decode()
import struct
def _molde(arq):
    from PIL import Image
    z = np.load(arq); i = json.loads(str(z["meta"])); nm = [q.split("Fcl_")[-1] for q in i["morfos"]]; ix = [nm.index(q) for q in MORFOS]; D, im = {}, {}
    for k in z.files:
        if k == "meta": continue
        if k.endswith("_img"):   # cor e transparência separadas: o navegador não estraga a cor do que é transparente
            p = Image.open(io.BytesIO(z[k].tobytes())).convert("RGBA"); q = []; a = np.asarray(p)[..., 3]
            b = io.BytesIO(); p.convert("RGB").save(b, "WEBP", quality=96 if k[:-4] in ("iris", "luz") else 88, method=6); q.append(b.getvalue())
            if a.min() < 255: b = io.BytesIO(); Image.fromarray(a).convert("RGB").save(b, "WEBP", lossless=True, method=6); c = io.BytesIO(); Image.fromarray(a).convert("RGB").save(c, "WEBP", quality=90, method=6); q.append(min(b.getvalue(), c.getvalue(), key=len))
            im[k[:-4]] = [base64.b64encode(x).decode() for x in q]
        elif k.endswith("_d"): D[k] = z[k][ix]
        else: D[k] = z[k]
    i.pop("morfos"); return _pacote(D, i), im
def _movimentos():
    from . import clipes as CL; from .pose import POSES, CAMPOS, NP
    D, M = {}, {}; B = CL.banco(); esc = np.zeros(NP)
    for n in CLIPES: esc = np.maximum(esc, np.abs(B[n].X).max(0))
    for n in POSES_: esc = np.maximum(esc, np.abs(POSES[n]))
    esc = np.maximum(esc, 1e-6) / 32000; D["esc"] = esc.astype("f4")
    for n in CLIPES: c = B[n]; X = c.X[::2] if c.hz == 60 else c.X; D["c_" + n] = np.round(X / esc).astype("i2").T; M[n] = dict(n=len(X), hz=c.hz / 2 if c.hz == 60 else c.hz)   # por coluna: comprime melhor
    for n in POSES_: D["p_" + n] = np.round(POSES[n] / esc).astype("i2")
    return _pacote(D, dict(campos=CAMPOS, clipes=M, poses=POSES_))
def _modelos():
    from . import sculta as SC; from .malha import MAT
    D, M = {}, {}
    for nome in ("armadura_falcao", "espada_aurora", "espadao_trovao"):
        L = []
        for i, (n, (v, no, f, m, c, me)) in enumerate(SC.pecas(nome).items()):
            k = f"{nome}{i}"; lo, hi = v.min(0), v.max(0); D[k + "v"] = np.round((v - lo) / np.maximum(hi - lo, 1e-9) * 65535).astype("u2"); D[k + "n"] = np.round(no * 127).astype("i1"); D[k + "f"] = f.astype("u2"); mt = "luz" if m.startswith("luz") else m if m in MAT else "metal" if me > .35 else "liso"; L.append(dict(n=n, k=k, lo=lo.round(5).tolist(), hi=hi.round(5).tolist(), m=m, mat=MAT[mt], aux=.55 if mt == "luz" else .12 if mt == "metal" else 0, c=[round(float(x), 4) for x in c]))
        M[nome] = L
    from .acessorio import Personagem_ref
    return _pacote(D, dict(modelos=M, ref=Personagem_ref()))
def _sem_gradiente(s, nomes):
    """texture(x, uv) -> textureLod(x, uv, 0.) nas texturas sem versões menores: compila muito mais rápido no Windows."""
    for n in nomes:
        k = 0
        while (k := s.find(f"texture({n},", k)) >= 0:
            j, d = k + 8, 1
            while d: d += (s[j] == "(") - (s[j] == ")"); j += 1
            s = s[:k] + "textureLod" + s[k + 7:j - 1] + ",0.)" + s[j:]; k += 10
    return s
def _troca(s, *pares):
    for a, b in pares:
        if s.count(a) != 1: raise SystemExit(f"criador: o desenho do motor mudou, confira o trecho: {a[:60]}")
        s = s.replace(a, b)
    return s
MATERIAIS = (0, 1, 2, 4, 5, 8, 9, 13, 14, 18, 22, 26, 27, 28, 30)
def glsl():
    """Os mesmos desenhistas do motor, na língua do navegador (WebGL 2)."""
    L = lambda n: open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "glsl", n), encoding="utf-8").read(); import re
    com = _troca(L("comum.glsl"), ("#version 330\nprecision highp float;", "#version 300 es\nprecision highp float;precision highp int;precision highp sampler2D;precision highp sampler2DShadow;precision highp sampler2DArray;")); com = "\n".join(l for l in com.split("\n") if not l.startswith(("vec3 folhas", "vec3 vento", "uniform float uVento", "// cart")))
    mv = L("mundo.vert"); mv = "\n".join(l for l in mv.split("\n") if not l.startswith(" if(uMede>0)")); mv = _troca(mv, ("uniform mat4 uVP,uVP2; uniform sampler2D uOssos,uOssos2; uniform vec3 uCam; uniform int uMede;", "uniform mat4 uVP; uniform sampler2D uOssos; uniform vec3 uCam;"), ("if(m.x>30.5&&m.x<32.5)vP+=vento(vP,c.a);", ""), (" out vec4 vA,vB;", ""), ("vA=gl_Position;vB=vA;", ""))
    mf = []
    for l in L("mundo.frag").split("\n"):
        m = re.match(r" else if\(k==(\d+)", l)
        if m and int(m[1]) not in MATERIAIS or l.startswith((" // crateras", " if(vM.y<-.5)for", "void tijolo")): continue
        mf.append(l)
    mf = _troca("\n".join(mf), (" uniform sampler2DArray uImg; uniform vec4 uCrat[8]; uniform int uNCrat;", ""), (" layout(location=4) out vec2 oV; in vec4 vA,vB;", ""), ("if(!gl_FrontFacing&&k!=31&&k!=32)", "if(!gl_FrontFacing)"), ("oV=vB.w>.05&&vA.w>.05?clamp((vB.xy/vB.w-vA.xy/vA.w)*.5,-.35,.35):vec2(0.);", ""), (" else if(k==30)", " else if(k==40){ti=8.;li=0.;ro=1.;sp=0.;}\n else if(k==30)"))
    sf = _troca(L("sombra.frag"), (" in vec4 vA,vB; uniform sampler2DArray uImg;", ""), ("if(k==31&&folhas(vR.xy,vR.z).x<.5)discard;", ""), ("if(k==16){if(no(vR*26.)<.38+.2*vC.a)discard;}", ""))
    lf = _sem_gradiente(L("luz.frag"), ("tA", "tN", "tE", "tX", "tD", "t", "tS0", "tS1")); lf = "\n".join(l for l in lf.split("\n") if not l.startswith((" for(int i=0;i<uNL;i++)", " // luzes do")))
    lf = _troca(lf, ("uniform vec4 uLP[16],uLC[16]; uniform int uNL,uSub,uNSub;", "uniform int uSub,uNSub; uniform vec3 uFundoA,uFundoB; uniform vec2 uFundo;\nvec3 palco(vec2 q){q=(q-vec2(.5,.52))*vec2(min(uRes.x/uRes.y,1.4),1.);return mix(uFundoA,uFundoB,smoothstep(.05,.85,length(q)));}"), ("o=vec4(ceu(D,true),1.)*uPeso;return;", "o=(uFundo.y>0.?vec4(0.):vec4(uFundo.x>0.?palco(u):ceu(D,true),1.))*uPeso;return;"),
        (" vec3 am=mix(uAmbB,uAmbC,N.z*.5+.5)", " if(ti==8){float k=smoothstep(9.,4.,length(P.xy));o=vec4(palco(u)*mix(vec3(1.),vec3(.50,.50,.62),clamp((1.-sh)*.75+(1.-ao)*.55,0.,1.)*k),1.)*uPeso;return;}\n vec3 am=mix(uAmbB,uAmbC,N.z*.5+.5)"))
    tv = com + L("tela.vert"); ceu = com + L("ceu.glsl"); q = lambda n: com + _ler("glsl/" + n + ".glsl")
    return dict(mundo=[com + mv, com + mf], sombra=[com + mv, com + sf], luz=[tv, ceu + lf], borra=[tv, q("borra")], final=[tv, q("final")], fxaa=[tv, q("fxaa")])
def _emblemas():
    from .rosto import emblema; o = {}
    for n in ("raio", "estrela", "chama", "lua", "circulo", "garra", "coracao", "caveira"):
        A = emblema(n)[..., 3] > 110; y, x = np.where(A); k = max(np.ptp(x), np.ptp(y)) / 2; g = (np.arange(128) + .5) / 64 - 1; i = np.clip(np.round(g * k + (y.min() + y.max()) / 2).astype(int), 0, A.shape[0] - 1); j = np.clip(np.round(g * k + (x.min() + x.max()) / 2).astype(int), 0, A.shape[1] - 1); o[n] = base64.b64encode(np.packbits(A[i][:, j]).tobytes()).decode()
    return o
def _climas(): from .mundo import CLIMAS; return CLIMAS
def _ler(n): return open(os.path.join(AQ, n), encoding="utf-8").read()
def fichas():
    """Os personagens prontos que aparecem na página."""
    d = os.path.join(os.path.dirname(FONTES), "exemplos", "personagens"); L = [json.load(open(os.path.join(d, n + ".json"), encoding="utf-8")) for n in ("ravi", "nina", "morvo", "kaen", "teo", "duda")]; return L + json.loads(_ler("prontos.json"))
def pagina(saida, minis=True, avisa=print, modelo="pagina.html", extra=("salva.js", "app.js")):
    from . import rosto as RO, boneco as BO
    dados, imagens = {}, {}
    for a in sorted(glob.glob(os.path.join(BO.DIR, "*.npz"))): n = os.path.basename(a)[:-4]; dados[n], imagens[n] = _molde(a); avisa(f"  molde {n}: {(len(dados[n]) + sum(len(x) for q in imagens[n].values() for x in q)) // 1024} KB")
    cfg = dict(tiles=BO.TILES, folha=[BO.AW, BO.AH], vazados=BO.VAZADOS, rosto=BO.ROSTO, ti=BO.TI, emblemas=_emblemas(), climas=_climas(), corpos=BO.CORPOS, medidas=BO.MEDIDAS, peles=BO.PELES, cores=CORES, morfos=MORFOS, expr=RO.EXPR, base=RO.BASE, fichas=fichas(), tem={n: [t for t in BO.TN if t in BO.molde(n).partes] for n in dados})
    mi = json.load(open(os.path.join(AQ, "miniaturas.json"))) if minis and os.path.exists(os.path.join(AQ, "miniaturas.json")) else {}
    h = _ler(modelo); J = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c"); txt = lambda i, x: f'<script type="text/plain" id="{i}">{x}</script>\n'
    blocos = "".join(txt("m-" + n, x) for n, x in dados.items()) + "".join(txt(f"i-{n}", J(x)) for n, x in imagens.items()) + txt("d-mov", _movimentos()) + txt("d-mod", _modelos()) + txt("d-cfg", J(cfg)) + txt("d-min", J(mi))
    blocos += txt("d-glsl", J(glsl()))
    h = h.replace("/*FONTES*/", f"@font-face{{font-family:Titulo;src:url(data:font/woff;base64,{base64.b64encode(open(os.path.join(AQ, 'titulo.woff'), 'rb').read()).decode()})}}"); h = h.replace("<!--DADOS-->", blocos); h = h.replace("<!--CODIGO-->", "<script>\n" + "\n".join(_ler(n) for n in ("malha.js", "corpo.js", "roupa.js", "tela.js", "cena.js", *extra)) + "\n</script>")
    open(saida, "w", encoding="utf-8").write(h); avisa(f"Pronto: {os.path.abspath(saida)} ({os.path.getsize(saida) / 1e6:.1f} MB)"); return saida
