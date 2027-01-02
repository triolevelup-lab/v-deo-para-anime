"""Personagem: esqueleto, corpo esculpido, roupa em camadas, cabelo em mechas e correntes que balançam (capa, cachecol, rabo, cabelo longo)."""
from .malha import *
from . import rosto as RO, sculta as SC
from .relevo import *
FORCA = dict(heroi=1.0, atleta=1.3, gigante=1.5, heroina=.45, esguio=.6, crianca=.1, gordo=.12, bloco=0.0)   # quanto o músculo aparece
# ossos fixos. E = esquerda (-X), D = direita (+X). dedos: polegar, indicador, médio, anelar, mínimo x 2
OS = ["raiz", "quadril", "barriga", "peito", "pescoco", "cabeca", "cabelo"] + [n + l for l in "ED" for n in ("braco", "antebraco", "mao", "coxa", "canela", "pe", "ponta")] + [f"dedo{d}{j}{l}" for l in "ED" for d in range(5) for j in range(2)]
O = {n: i for i, n in enumerate(OS)}; NO = len(OS)
CABELOS = ("espetado", "chama", "curto", "chanel", "longo", "rabo", "marias", "coque", "moicano", "raspado", "black", "cachos", "dreads")
CORPOS = dict(heroi=dict(), robo=dict(ombro=1.6, bacia=1.3, braco_c=1.15, cabeca=.9, mao=1.55, pe=1.6), atleta=dict(ombro=1.16, braco=1.25, perna=1.12, tronco=1.1, pescoco=1.25, cabeca=.97), heroina=dict(ombro=.86, cintura=.84, bacia=1.07, braco=.80, perna=.95, tronco=.9, busto=.6, pescoco=.8, mao=.9), esguio=dict(ombro=.95, braco=.82, perna=.88, tronco=.86, cintura=.9, pescoco=.85), crianca=dict(cabeca=1.30, ombro=.9, braco=1.02, perna=1.08, tronco=1.02, perna_c=.84, braco_c=.90, mao=1.15), gordo=dict(ombro=1.08, braco=1.25, perna=1.3, tronco=1.28, cintura=1.75, bacia=1.35, barriga=.07, pescoco=1.3, perna_c=.92), gigante=dict(cabeca=.70, ombro=1.45, braco=1.65, perna=1.35, tronco=1.35, cintura=1.15, pescoco=1.6, mao=1.5, pe=1.3, braco_c=1.12, perna_c=.92), bloco=dict(cabeca=1.0, ombro=1.1, forma=6, braco=1.5, perna=1.5, tronco=1.1, cintura=1.3, bacia=1.15))
class Medidas:
    def __init__(s, f):
        k = dict(cabeca=1, ombro=1, cintura=1, bacia=1, braco=1, perna=1, tronco=1, pescoco=1, mao=1, pe=1, braco_c=1, perna_c=1, busto=0, barriga=0, forma=2.5); k.update(CORPOS.get(f.get("corpo", "heroi"), {})); k.update(f.get("medidas", {})); s.k = k; s.alt = f.get("altura", 1.75)
        Lp, Lb = .80 * k["perna_c"], .50 * k["braco_c"]; s.coxa, s.canela = Lp * .485, Lp * .515; s.torn = .085 * (1 + (k["pe"] - 1) * .5); s.z_coxa = s.torn + Lp; s.x_coxa = .083 * (k["bacia"] * .5 + k["perna"] * .5); z = s.z_coxa; s.z_quadril = z + .045; s.z_barriga = z + .15; s.z_peito = z + .28; s.z_ombro = z + .435; s.x_ombro = .172 * k["ombro"]; s.z_pesc = z + .485; s.cb = .97 * k["cabeca"]; s.z_cab = s.z_pesc + .065 + .155 * s.cb; s.bra, s.ante = Lb * .52, Lb * .48; s.topo = s.z_cab + .2 * s.cb; s.esc = s.alt / s.topo
        P = np.zeros((NO, 3)); P[O["quadril"]] = (0, 0, s.z_quadril); P[O["barriga"]] = (0, -.005, s.z_barriga); P[O["peito"]] = (0, -.005, s.z_peito); P[O["pescoco"]] = (0, -.012, s.z_pesc); P[O["cabeca"]] = P[O["cabelo"]] = (0, .0, s.z_cab - .10 * s.cb)
        for l, x in (("E", -1), ("D", 1)):
            P[O["braco" + l]] = (x * s.x_ombro, -.005, s.z_ombro); P[O["antebraco" + l]] = (x * (s.x_ombro + s.bra), -.005, s.z_ombro); P[O["mao" + l]] = (x * (s.x_ombro + s.bra + s.ante), -.005, s.z_ombro); P[O["coxa" + l]] = (x * s.x_coxa, 0, s.z_coxa); P[O["canela" + l]] = (x * s.x_coxa, 0, s.z_coxa - s.coxa); P[O["pe" + l]] = (x * s.x_coxa, 0, s.torn); P[O["ponta" + l]] = (x * s.x_coxa, .095 * k["pe"], .03); m = P[O["mao" + l]]; h = k["mao"]
            for d, (dx, dy, dz, L) in enumerate(DEDOS): P[O[f"dedo{d}0{l}"]] = m + np.array([x * dx, dy, dz]) * h; v = np.array([x * (.55 if d == 0 else 1), .82 if d == 0 else 0, -.1 if d == 0 else 0]); P[O[f"dedo{d}1{l}"]] = P[O[f"dedo{d}0{l}"]] + norm(v) * L * .5 * h
        s.P = P
DEDOS = [(.022, .034, -.006, .068), (.084, .031, 0, .068), (.088, .0105, .002, .074), (.085, -.0105, .001, .068), (.079, -.030, -.002, .056)]   # no eixo da mão
def _bl(t, a, b): return np.clip((t - a) / (b - a), 0, 1)
def _perto(z, *c): z = np.asarray(z, float); return z * z * (3 - 2 * z)
class Personagem:
    """ficha -> malha única (m) com ossos locais, medidas (md) e correntes."""
    boneco = False
    def __init__(s, ficha, g=10):
        for onde, nomes in (("tronco", ("nu", "camiseta", "regata", "top", "colante", "gola", "jaqueta", "casaco", "moletom", "quimono", "traje", "armadura", "terno")), ("pernas", ("calca", "larga", "colante", "cargo", "bermuda", "short", "saia", "nenhuma")), ("pes", ("tenis", "bota", "botona", "sapato", "descalco", "sandalia", "espacial", "canoalto"))):
            v = ((ficha.get("roupa") or {}).get(onde) or {}).get("tipo")
            if v and v not in nomes: raise SystemExit(f'{ficha.get("nome")}: não existe {onde} "{v}". Use: {", ".join(nomes)}')
        ficha = dict(ficha); [ficha.__setitem__(k, dict(modelo=ficha[k])) for k in ("modelo", "armadura") if isinstance(ficha.get(k), str)]; s.robo = bool(ficha.get("modelo")); (ficha.setdefault("corpo", "robo") if s.robo else None)
        s.f = f = dict(ficha); s.md = md = Medidas(f); s.nome = f.get("nome", "x"); s.g = g; s.partes = []; s.correntes = []; s.nos = NO; s.cam_rosto = None; r = f.get("roupa", {}); s.pele = f.get("pele", "pele2"); k = md.k
        cache = os.path.join(os.path.expanduser("~"), ".cache", "estudio-epico"); os.makedirs(cache, exist_ok=True); fonte = assinatura(*[open(os.path.join(os.path.dirname(os.path.abspath(__file__)), q), encoding="utf-8").read() for q in ("corpo.py", "malha.py", "relevo.py", "sculta.py")], *[open(SC._arquivo(q["modelo"]), encoding="utf-8").read() for q in (f.get("modelo"), f.get("armadura")) if isinstance(q, dict)]); arq = os.path.join(cache, f"p_{assinatura(f, fonte)}.npz")
        if os.path.exists(arq):
            try: z = np.load(arq, allow_pickle=True); m = Malha.__new__(Malha); [setattr(m, a, z[a]) for a in Malha.CAMPOS + ("f",)]; m.g = m.g + (m.g > 0) * g; s.m = m; s.correntes = list(z["cor"]); s.nos = int(z["nos"]); return
            except Exception: pass
        s.rel = f.get("detalhe", 1.0) >= .8 and f.get("relevo", True) is not False; s.mus = float(f.get("musculo", FORCA.get(f.get("corpo", "heroi"), 1.0))) if s.rel else 0.0
        from . import malha as MM; MM.GROSSO[0] = 1 / f.get("detalhe", 1.0)
        if s.robo:   # corpo inteiro modelado no Sculta
            q = f["modelo"]; c = {k: q[v] for k, v in (("c1", "cor"), ("c2", "cor2"), ("c3", "cor3"), ("luz", "luz")) if q.get(v)}; s.partes += [m for m, _ in SC.no_corpo(q["modelo"], md, c, q.get("sem", ()))] + SC.dedos(md, q.get("cor_mao", "#3a3f4c"))
        else: s._tronco(r.get("tronco", {}), r.get("pernas", {})); s._bracos(r.get("tronco", {}), r.get("maos", {})); s._pernas(r.get("pernas", {}), r.get("pes", {})); s._cabeca(); Cabelo(s, f.get("cabelo", {})); [s._extra(e) for e in r.get("extras", [])]
        if f.get("armadura"): q = f["armadura"]; c = {k: q[v] for k, v in (("c1", "cor"), ("c2", "cor2"), ("c3", "cor3"), ("luz", "luz")) if q.get(v)}; pl = SC.no_corpo(q["modelo"], md, c, q.get("sem", ())); SC.acomoda(s.partes, pl, md); s.partes += [m for m, _ in pl]
        MM.GROSSO[0] = 1.0; m = junta(s.partes); s.m = m; c = np.empty(len(s.correntes), object); c[:] = s.correntes; np.savez(arq, cor=c, nos=s.nos, **{a: getattr(m, a) for a in Malha.CAMPOS + ("f",)}); m.g = m.g + (m.g > 0) * g
    def por(s, m, grupo): m.g[:] = grupo; s.partes.append(m); return m
    # ---- tronco
    def _aneis(s, fol=0.0, z0=None, z1=None, abre=0.0):
        md, k = s.md, s.md.k; z = md.z_coxa; T = k["tronco"]; w = .75 + .25 * T; R = [(-.055, .088 * k["bacia"], .078), (.0, .128 * k["bacia"], .098), (.06, .134 * k["bacia"], .1), (.15, .110 * k["cintura"] * w, .084 + k["barriga"] * .9), (.24, .126 * (.5 + .5 * k["ombro"]) * w, .094 + k["barriga"] * .35), (.33, .150 * k["ombro"] * w, .106), (.40, .158 * k["ombro"] * w, .100), (.45, .132 * k["ombro"], .082), (.487, .066 * k["pescoco"], .060), (.50, .05 * k["pescoco"], .052)]
        R = [(a, b + fol + (abre * suave(.2, -.1, a)), (c * (1 if a > .3 else 1) * (T * .5 + .5)) + fol + abre * suave(.2, -.1, a)) for a, b, c in R]; a0 = -.055 if z0 is None else z0; a1 = .50 if z1 is None else z1; zs = [a0] + [q[0] for q in R if a0 < q[0] < a1] + [a1]; it = lambda j: np.interp(zs, [q[0] for q in R], [q[j] for q in R]); W, D = it(1), it(2); cy = np.interp(zs, [0, .15, .33, .5], [-.004, .008 + k["barriga"] * .55, -.004, -.014]); return [(0, c, z + q) for q, c in zip(zs, cy)], list(zip(W, D))
    def _pesos_tronco(s, m):
        z = m.v[:, 2]; md = s.md; a = _perto(_bl(z, md.z_barriga - .06, md.z_barriga + .05)); b = _perto(_bl(z, md.z_peito - .07, md.z_peito + .05)); c = _perto(_bl(z, md.z_pesc - .02, md.z_pesc + .05)) * (np.abs(m.v[:, 0]) < .1); m.pesos([O["quadril"], O["barriga"], O["peito"], O["pescoco"]], np.stack([1 - a, a * (1 - b), a * b * (1 - c), a * b * c], 1)); return m
    def _sdf_tronco(s, fol=0.0, z0=None, z1=None, abre=0.0, ombro=True):
        md, k = s.md, s.md.k; S = SDF(.045); C, R = s._aneis(fol, z0, z1, abre); S.aneis(C, R, forma=k["forma"])
        if k["busto"] and (z1 is None or z1 > .3): [S.elipse((x * .058 * k["ombro"] / .86, .072 + fol * .6, md.z_coxa + .325), (.058 + fol * .5, .05 + fol * .5, .055 + fol * .5), k=.06) for x in (-1, 1)]
        if ombro: [S.capsula((x * .07, -.006, md.z_ombro + .012), (x * (md.x_ombro - .012), -.006, md.z_ombro - .004), .050 * k["pescoco"] ** .5 + fol, .052 * (k["braco"] * .6 + .4) + fol, k=.05) for x in (-1, 1)]
        return S
    def _tronco(s, t, p):
        md, k = s.md, s.md.k; tipo = t.get("tipo", "camiseta"); c1, c2, c3 = t.get("cor", "#e9e4da"), t.get("cor2"), t.get("cor3", "#d9a032"); cp = p.get("cor", "#2b3350"); z = md.z_coxa; h = .009
        base = s._sdf_tronco(.0).capsula((0, -.012, md.z_pesc - .03), (0, -.006, md.z_pesc + .10), .047 * k["pescoco"], .043 * k["pescoco"], k=.03).malha(h, c=s.pele, mat="pele"); nu = tipo in ("nu", "regata", "top"); s._pesos_tronco(base); v = base.v
        if not nu:   # a pele só aparece no pescoço
            base = s._recorta(base, v[:, 2] > md.z_ombro - .02)
        elif s.mus: s._esculpe_tronco(base, musculos_tronco(base.v, md, s.mus, k["busto"]))
        if nu and p.get("tipo", "calca") not in ("saia", "nenhuma"): base = s._recorta(base, base.v[:, 2] > z + .030)   # por baixo da calça não tem pele para furar
        s.por(base, 1)
        if tipo == "nu": pass
        elif tipo in ("camiseta", "regata", "top", "colante", "gola"):
            a0 = t.get("z0", .24 if tipo == "top" else .022 if tipo in ("camiseta", "regata") else -.03); fol = .006 if tipo == "colante" else .012; m = s._sdf_tronco(fol, z0=a0, z1=.475 if tipo != "gola" else .50, abre=0 if tipo == "colante" else .012, ombro=tipo not in ("regata", "top")); 
            if tipo in ("regata", "top"): m.L += s._sdf_tronco(fol).L[:0]; [m.capsula((x * .085 * k["ombro"], y, z + .38), (x * .075 * k["ombro"], y * .6, md.z_ombro + .045), .030, k=.03) for x in (-1, 1) for y in (-.05, .055)]
            if tipo != "gola": m.capsula((0, .03, md.z_pesc + .06), (0, .0, md.z_pesc + .005), .062 * k["pescoco"], k=.01, tipo="-")
            if tipo == "gola": m.capsula((0, -.012, md.z_pesc - .02), (0, -.004, md.z_pesc + .045), .058 * k["pescoco"], k=.02)
            m = m.malha(h, c=c1, mat="couro" if t.get("couro") else "tecido"); s._pesos_tronco(m); just = tipo in ("colante", "top")
            if s.rel: s._esculpe_tronco(m, musculos_tronco(m.v, md, s.mus * (.8 if just else .42), k["busto"]) + (0 if just else dobras_tronco(m.v, md, .0042, 1)))
            if c2:
                fx = t.get("faixas", "lado"); reg = {"lado": lambda P: np.abs(P[:, 0]) - .105 * k["ombro"], "meio": lambda P: .035 - np.abs(P[:, 0]), "baixo": lambda P: z + .12 - P[:, 2], "peito": lambda P: P[:, 2] - z - .33, "listras": lambda P: np.sin((P[:, 2] - z) / .045 * PI)}[fx]; m = cores(m, reg, c2)
            s.por(m, 2)
            if s.rel and tipo in ("camiseta", "regata", "top", "colante"):
                e0, e1 = np.array([0, .03, md.z_pesc + .06]), np.array([0, .0, md.z_pesc + .005]); gola = lambda P: .016 + .062 * k["pescoco"] - np.linalg.norm(P - e0 - np.clip((P - e0) @ (e1 - e0) / ((e1 - e0) @ (e1 - e0)), 0, 1)[:, None] * (e1 - e0), axis=1)
                if tipo in ("camiseta", "colante"): s._peca(m, gola, .0035, c2 or t.get("cor_gola"), 12)
                s._peca(m, lambda P: z + a0 + .020 - P[:, 2], .0022, None, 12)
        elif tipo in ("jaqueta", "casaco", "moletom", "quimono", "traje", "armadura", "terno"):
            s._tronco(dict(tipo="camiseta", cor=t.get("camisa", "#f2f0ea"), cor2=t.get("camisa2"), faixas=t.get("camisa_faixas", "meio"), z0=.055), p) if tipo in ("jaqueta", "casaco", "terno", "quimono") else None
            fol = dict(jaqueta=.030, casaco=.032, moletom=.030, quimono=.026, traje=.014, armadura=.020, terno=.024)[tipo]; a0 = dict(jaqueta=.03, casaco=-.055, moletom=-.01, quimono=-.035, traje=.030, armadura=.035, terno=-.012)[tipo]; ab = dict(casaco=.014, quimono=.016, terno=.022, moletom=.012).get(tipo, -.002)
            S = s._sdf_tronco(fol, z0=a0, z1=.47, abre=ab); al = {"jaqueta": .050, "casaco": .060, "terno": .0, "quimono": .0}.get(tipo, None); zp = md.z_pesc
            vao = lambda P: al + (np.clip((P[:, 2] - z - .22) * .36, 0, .2) if tipo in ("terno", "quimono") else np.clip((P[:, 2] - z - .33) * .5, 0, .1) if tipo == "casaco" else np.clip((P[:, 2] - z - .36) * .5, 0, .2))
            def abre(P, d):
                q = np.sqrt((P[:, 0]) ** 2 + (P[:, 1] + .005) ** 2) - .060 * k["pescoco"]; return np.maximum(d, np.where(P[:, 2] > md.z_ombro, -q, -9))
            m = S.malha(h, extra=abre, c=c1, mat="couro" if t.get("couro") else ("liso" if tipo in ("traje", "armadura") else "tecido")); s._pesos_tronco(m)
            if s.rel: s._esculpe_tronco(m, musculos_tronco(m.v, md, s.mus * (.85 if tipo == "traje" else .25), k["busto"]) + (0 if tipo in ("traje", "armadura") else dobras_tronco(m.v, md, dict(moletom=.0062, terno=.0026).get(tipo, .0050), 2)))
            if al is not None:   # abertura da frente cortada à tesoura: borda lisa, com a espessura do pano
                m, _f = corta(m, np.maximum(np.abs(m.v[:, 0]) - vao(m.v), .02 - m.v[:, 1])); m = fecha(m, 0, .016, .2, so=lambda q: (q[:, 1] > .025) & (np.abs(np.abs(q[:, 0]) - vao(q)) < .004))
            if c2:
                barra = lambda P: a0 + .045 - (P[:, 2] - z); beira = lambda P: np.minimum(vao(P) + .016 - np.abs(P[:, 0]), P[:, 1] - .03) if al else -np.ones(len(P))
                if tipo in ("jaqueta", "casaco"): m = cores(m, lambda P: np.maximum(barra(P), beira(P)), c2)
                elif tipo in ("traje", "armadura"): m = cores(m, lambda P: np.maximum(np.abs(P[:, 0]) - (.088 + .045 * np.clip((P[:, 2] - z) / .4, 0, 1)) * k["ombro"], .0 - np.ones(len(P))) if tipo == "traje" else np.maximum(np.abs(P[:, 0]) - .105 * k["ombro"], .105 - (P[:, 2] - z)), c2, 13)
            s.por(m, 3)
            if s.rel: s._costura(tipo, m, t, c1, c2, c3, vao, a0)
            elif c2 and tipo == "quimono": s._peca(m, lambda P: np.minimum(.03 + np.clip((P[:, 2] - z - .22) * .36, 0, .2) - np.abs(P[:, 0]), P[:, 1]), .004, c2, 12)
            if tipo in ("jaqueta", "casaco"):   # gola alta aberta na frente
                a = np.linspace(-2.25, 2.25, 15) - PI / 2; R = .078 * k["pescoco"]; L = []
                for q, zq, e in ((R, -.035, 0), (R * 1.10, .0, 0), (R * 1.24, .04, 1), (R * 1.30, .062, 1), (R * 1.16, .058, 0), (R * 1.02, .01, 0)): L.append(np.stack([np.cos(a) * q, np.sin(a) * q - .006 + .0 * e, np.full(15, zp + zq) - .012 * np.sin(a)], 1))
                V = np.concatenate(L); i, j = np.meshgrid(np.arange(5), np.arange(14), indexing="ij"); q = i * 15 + j; G = Malha(V, np.concatenate([np.stack([q, q + 1, q + 16], -1).reshape(-1, 3), np.stack([q, q + 16, q + 15], -1).reshape(-1, 3)]), c=c2 or c1, mat="couro" if t.get("couro") else "tecido", osso=O["peito"]); s.por(G, 4)
            if tipo == "moletom": a = np.linspace(0, 2 * PI, 17); C = np.stack([np.cos(a) * .088, np.sin(a) * .080 - .012, zp + .008 + .022 * -np.sin(a)], 1)[:-1]; s.por(_rosca(C, .030, c=c2 or c1, mat="tecido", osso=O["peito"]), 4); s.por(SDF(.04).elipse((0, -.108, zp - .035), (.112, .048, .088)).elipse((0, -.075, zp + .01), (.108, .055, .045)).elipse((0, -.060, zp + .050), (.074, .070, .060), k=.02, tipo="-").malha(.009, c=c1, mat="tecido", osso=O["peito"]), 5); [s.por(tubo([(x * .03, .083, zp - .03), (x * .034, .125, zp - .07), (x * .036, .139, zp - .14)], .0045, 6, c="#f4f4f4", osso=O["peito"]), 6) for x in (-1, 1)]
            if tipo == "terno": s.por(loft([(0, .092, zp - .035), (0, .108, zp - .055), (0, .131, zp - .17), (0, .128, zp - .215)], [(.012, .009), (.010, .008), (.022, .006), (.002, .003)], 6, c=c3, osso=O["peito"]), 6)
            if tipo == "traje" and c3: s.por(cilindro(.027, .018, seg=20, chanfro=.005, c=c3, mat="luz", aux=.35).move((0, .117 + fol + k["busto"] * .035, z + .375), rx(-PI / 2)).pinta(osso=O["peito"]), 9)
            if tipo in ("casaco", "quimono") and t.get("cauda", True): s._painel("cauda", [(x * .145 * k["bacia"], y, z - .02) for x, y in ((-1, .06), (-1.02, -.03), (-.62, -.105), (0, -.125), (.62, -.105), (1.02, -.03), (1, .06))], t.get("comprimento", .50), 5, c1, 7, "quadril", abre=.16, c2=c2, couro=t.get("couro"))
        # quadril: calça continua no tronco
        if p.get("tipo") != "nenhuma": m = s._sdf_tronco(.007, z0=-.055, z1=.11, ombro=False); [m.capsula((x * md.x_coxa, 0, z - .0), (x * md.x_coxa * 1.02, 0, z - .07), .086 * k["perna"] * .97 + .004, k=.03) for x in (-1, 1)]; m = m.malha(h, c=cp, mat="tecido"); v = m.v; a = _perto(_bl(v[:, 2], z - .0, z - .09)); a = np.clip(a, 0, 1) * .85; e = _perto(_bl(v[:, 0], -.02, .02)); m.pesos([O["quadril"], O["coxaE"], O["coxaD"]], np.stack([1 - a, a * (1 - e), a * e], 1)); s.por(m, 11); s._bolsos(m, p, cp)
        if t.get("emblema"): s._placa(t["emblema"], t.get("cor_emblema", "#ffffff"), t.get("tam_emblema", .13), z + .335, t.get("lado_emblema", "frente"))
    def _esculpe_tronco(s, m, d): _, c = esculpe(m, d); sombreia(m, c)
    def _peca(s, m, gs, alt=.005, c=None, g=12, mat=None, aux=None):
        """Camada costurada por cima de uma roupa já pronta."""
        q = remendo(m, gs, alt, c, mat, aux, g)
        if q is not None: s.por(q, g)
        return q
    def _costura(s, tipo, m, t, c1, c2, c3, al, a0):
        """O que o alfaiate faz: bolsos, zíper, botões, lapela, punhos e placas, cada um com altura própria."""
        md, k = s.md, s.md.k; z = md.z_coxa; o = k["ombro"]; fr = lambda P: P[:, 1]; co = lambda P: -P[:, 1]; X = lambda P: np.abs(P[:, 0]); H = lambda P: P[:, 2] - z; esc = lambda c, q=.84: tuple(np.asarray(cor(c)) * q); ret = lambda cx, ch, w, h_: [lambda P: w / 2 - np.abs(X(P) - cx), lambda P: h_ / 2 - np.abs(H(P) - ch)]; bola = lambda cx, ch, r: [fr, lambda P: r - np.hypot(X(P) - cx, H(P) - ch)]; ou = "#d9b45a"
        if tipo == "jaqueta":
            s._peca(m, lambda P: a0 + .042 - H(P), .006, c2 or esc(c1), 12); s._peca(m, [fr, *faixa(lambda P: X(P) - al(P) - .006, .009)], .0035, "#c9ccd4", 13, "metal", .25)
            s._peca(m, [fr, *ret(.098 * o, .292, .062, .070)], .0045, None, 14); s._peca(m, [fr, *ret(.098 * o, .325, .070, .024)], .0095, None, 15); s._peca(m, bola(.098 * o, .320, .0055), .0135, ou, 16, "metal", .2)
            s._peca(m, [fr, *faixa(lambda P: (X(P) - .105 * o) * .82 + (H(P) - .135) * .57, .012), lambda P: .036 - np.abs(H(P) - .135)], .005, c2 or esc(c1), 17); s._peca(m, [co, *faixa(lambda P: H(P) - .345 - .25 * X(P), .006)], .0025, esc(c1), 18)
        elif tipo == "casaco":
            s._peca(m, [fr, *faixa(lambda P: X(P) - al(P) - .013, .024)], .005, c2 or esc(c1), 12); [s._peca(m, bola(.106, ch, .0085), .008, c3 or ou, 16, "metal", .2) for ch in (.30, .22, .14)]
            s._peca(m, [fr, *ret(.112 * o, .045, .070, .026)], .008, None, 14); s._peca(m, [co, *faixa(lambda P: X(P) - .004 - .02 * H(P), .005)], .0022, esc(c1), 18); s._peca(m, [co, *faixa(lambda P: H(P) - .345 - .25 * X(P), .006)], .0025, esc(c1), 18); s._peca(m, [co, *ret(.0, .10, .15, .028)], .006, c2, 19)
        elif tipo == "moletom":
            s._peca(m, lambda P: a0 + .05 - H(P), .006, c2, 12); s._peca(m, poligono([(-.118 * k["cintura"], .045), (.118 * k["cintura"], .045), (.072, .165), (-.072, .165)], y=1), .010, None, 14); s._peca(m, [fr, *faixa(lambda P: X(P) - .072 - (.165 - H(P)) * .36, .007), lambda P: .055 - np.abs(H(P) - .107)], .0125, c2 or esc(c1), 15)
        elif tipo == "quimono":
            s._peca(m, [fr, lambda P: .032 + np.clip((H(P) - .22) * .36, 0, .2) - X(P)], .006, c2 or esc(c1), 12); s._peca(m, [fr, *faixa(lambda P: X(P) - .034 - np.clip((H(P) - .22) * .36, 0, .2), .005)], .008, esc(c2 or c1, .7), 13)
        elif tipo == "traje":
            s._peca(m, [fr, lambda P: .118 * o - X(P), lambda P: H(P) - .292 - .30 * X(P), lambda P: .425 + .05 - .55 * X(P) - H(P), lambda P: X(P) - .006], .0055, None, 14)
            s._peca(m, lambda P: a0 + .034 - H(P), .007, c2, 12); s._peca(m, [fr, *ret(0, a0 + .017, .052, .030)], .012, c3, 16, "metal", .2)
            for i, ch in enumerate((.245, .197, .149)): s._peca(m, [fr, lambda P: X(P) - .004, lambda P, i=i: .058 - .006 * i - X(P), *faixa(lambda P, ch=ch: H(P) - ch - .12 * X(P), .038)], .004, None, 15 + i % 2)
            s._peca(m, [*faixa(lambda P: X(P) - (.086 + .045 * np.clip(H(P) / .4, 0, 1)) * o, .0055), lambda P: H(P) - .10, lambda P: .43 - H(P)], .003, c3, 17, "luz", .12); [s._peca(m, [co, *ret(0, ch, .05 - .004 * i, .036)], .006, c2, 18) for i, ch in enumerate((.38, .33, .28, .23, .18))]
        elif tipo == "armadura":
            me = dict(mat="metal", aux=.35); s._peca(m, lambda P: .085 - H(P), .007, c2, 12); s._peca(m, [fr, *ret(0, .062, .07, .040)], .014, c3, 16, "metal", .2)
            s._peca(m, [fr, lambda P: .135 * o - X(P), lambda P: H(P) - .285 - .22 * X(P), lambda P: .455 - .35 * X(P) - H(P)], .013, c1, 14, **me); s._peca(m, [fr, *faixa(lambda P: H(P) - .292 - .22 * X(P), .014), lambda P: .135 * o - X(P)], .017, c3, 17, "metal", .2); s._peca(m, [fr, *faixa(lambda P: X(P), .010), lambda P: H(P) - .30, lambda P: .44 - H(P)], .018, c3, 17, "metal", .2)
            [s._peca(m, [fr, *faixa(lambda P, ch=ch: H(P) - ch - .10 * X(P), .046), lambda P: .105 * k["cintura"] * (.6 + .4 * o) - X(P)], .011 - .002 * i, c1, 15 + 4 * (i % 2), **me) for i, ch in enumerate((.250, .200, .150, .105))]
            s._peca(m, [co, lambda P: .135 * o - X(P), lambda P: H(P) - .26, lambda P: .455 - .2 * X(P) - H(P)], .012, c1, 18, **me); [s._peca(m, [co, *faixa(lambda P, ch=ch: H(P) - ch, .050), lambda P: .10 * o - X(P)], .010, c1, 19 - 4 * (i % 2), **me) for i, ch in enumerate((.222, .168, .114))]; s._peca(m, [co, *faixa(lambda P: X(P), .016), lambda P: H(P) - .10, lambda P: .43 - H(P)], .018, c3, 17, "metal", .2)
            for l, x in (("E", -1), ("D", 1)): q = md.P[O["braco" + l]]; [s.por(SDF(.01).elipse(q + np.array([x * (.012 + .030 * i), 0, .006 - .004 * i]), np.array([.052, .072, .066]) * (k["braco"] ** .8) * (1.05 - .10 * i)).bloco(q + np.array([x * .03, 0, -.12]), (.4, .4, .2), .002, tipo="-", k=.004).malha(.010, c=c1 if i != 1 else c3, mat="metal", aux=.3, osso=O["braco" + l]), 20 - i) for i in range(2)]
        elif tipo == "terno":
            lp = lambda P: np.clip((H(P) - .22) * .36, 0, .2); s._peca(m, [fr, lambda P: X(P) - lp(P) + .004, lambda P: lp(P) + .012 + .030 * np.clip((H(P) - .21) / .12, 0, 1) - X(P), lambda P: H(P) - .205], .006, t.get("cor_lapela") or esc(c1, .8), 14); [s._peca(m, [*bola(.014, ch, .0065), lambda P: P[:, 0]], .006, c3 or "#1a1a20", 16) for ch in (.17, .115)]
            s._peca(m, [fr, lambda P: P[:, 0], *ret(.095 * o, .318, .040, .010)], .004, c2 or "#f2f0ea", 15); s._peca(m, [fr, *ret(.100, .065, .062, .018)], .006, None, 15); s._peca(m, [co, *faixa(lambda P: X(P), .004), lambda P: .12 - H(P)], .002, esc(c1), 18)
    def _bolsos(s, m, p, cp):
        """Cós, passantes, vista e bolsos da calça."""
        if not s.rel or p.get("tipo") in ("saia", "nenhuma"): return
        md, k = s.md, s.md.k; z = md.z_coxa; X = lambda P: np.abs(P[:, 0]); H = lambda P: P[:, 2] - z; fr, co = (lambda P: P[:, 1]), (lambda P: -P[:, 1]); e = tuple(np.asarray(cor(cp)) * .78)
        if (s.f.get("roupa", {}).get("tronco", {}) or {}).get("tipo", "camiseta") in ("nu", "top"): s._peca(m, lambda P: H(P) - .078, .0035, None, 41); [s._peca(m, [fr if q > 0 else co, *faixa(lambda P, c=c: X(P) - c, .010), lambda P: H(P) - .074], .0075, e, 42) for q, c in ((1, .062), (1, .118), (-1, .075))]
        if p.get("tipo") == "colante": return
        s._peca(m, [fr, *faixa(lambda P: (X(P) - .092 * k["bacia"]) * .62 + (H(P) - .045) * .78, .006), lambda P: .036 - np.abs(H(P) - .045)], .003, e, 43); s._peca(m, [fr, *faixa(lambda P: P[:, 0] - .020, .005), lambda P: .078 - H(P)], .002, e, 43)
        s._peca(m, [co, lambda P: .034 - np.abs(X(P) - .064 * k["bacia"]), lambda P: .036 - np.abs(H(P) - .018)], .005, None, 44)
    def _placa(s, nome, co, tam, z, lado):
        k = s.md.k; n = 9; a = np.linspace(-.5, .5, n); x, y = np.meshgrid(a * tam, a * tam); W, D = .158 * k["ombro"], .100 + .034 + k["busto"] * .03; sy = 1 if lado != "costas" else -1; Y = sy * D * np.sqrt(np.clip(1 - (np.abs(x) / (W * 1.25)) ** 2.4, .1, 1)) + sy * .006; V = np.stack([x * sy * -1 * -1, Y, y + z], -1).reshape(-1, 3); uv = np.stack([(x * (1 if sy > 0 else -1)) / tam + .5, y / tam + .5], -1).reshape(-1, 2)
        if sy > 0: uv[:, 0] = 1 - uv[:, 0]; 
        i, j = np.meshgrid(np.arange(n - 1), np.arange(n - 1), indexing="ij"); q = i * n + j; F = np.concatenate([np.stack([q, q + 1, q + n + 1], -1).reshape(-1, 3), np.stack([q, q + n + 1, q + n], -1).reshape(-1, 3)]); uv[:, 0] = 1 - uv[:, 0] if sy > 0 else uv[:, 0]; m = Malha(V, F, np.tile([0, sy, .05], (n * n, 1)), np.c_[uv, np.full(n * n, 900)], c=co, mat="imagem", osso=O["peito"]); s.emblema = (nome, co); s.por(m, 3)
    def _recorta(s, m, ok):
        f = m.f[ok[m.f].all(1)]; u, inv = np.unique(f, return_inverse=True); o = m.copia(); [setattr(o, a, getattr(m, a)[u]) for a in Malha.CAMPOS]; o.f = inv.reshape(-1, 3).astype("i4"); return o
    # ---- braços e mãos
    def _bracos(s, t, mao):
        md, k = s.md, s.md.k; b = k["braco"]; tipo = t.get("tipo", "camiseta"); man = t.get("manga", dict(nu=0, regata=0, top=0, camiseta=.42, colante=1, gola=1).get(tipo, 1)); mt = "couro" if t.get("couro") else ("liso" if tipo in ("traje", "armadura") else "tecido"); cm = t.get("cor_manga", t.get("cor", "#e9e4da")); L = md.bra + md.ante; forma = 2.2 if k["forma"] < 4 else 5
        for l, x in (("E", -1), ("D", 1)):
            o = md.P[O["braco" + l]]; pr = [(-.045, .030), (-.03, .046), (0, .056), (.05, .056), (.3 * L, .050), (md.bra - .05, .042), (md.bra, .040), (md.bra + .05, .043), (md.bra + .08, .043), (L - .06, .032), (L - .005, .029)]; R = base_z((x, 0, 0), (0, 0, 1))
            def manga(ts, rs, c, mat, g, aux=.0, rel=None):
                ts, rs = np.asarray(ts, float), np.asarray(rs, float); seg = 14
                if rel and s.rel: q = np.unique(np.round(np.concatenate([ts, np.arange(ts[0] + .006, ts[-1] - .004, .0095)]), 5)); rs = np.interp(q, ts, rs); ts = q; seg = 26
                m = loft([o + np.array([x * q, 0, 0]) for q in ts], [(r, r * .95) for r in rs], seg, forma, [R] * len(ts), c=c, mat=mat, aux=aux)
                if rel and s.rel: y, w_ = m.v[:, 1] - o[1], m.v[:, 2] - o[2]; d = rel((m.v[:, 0] - o[0]) * x, np.arctan2(y, w_)) * np.clip(np.hypot(y, w_) / .012, 0, 1); _, ca = esculpe(m, d); sombreia(m, ca)
                w = _perto(_bl(np.abs(m.v[:, 0]) - abs(o[0]), md.bra - .035, md.bra + .035)); m.pesos([O["braco" + l], O["antebraco" + l]], np.stack([1 - w, w], 1)); return s.por(m, g)
            T = np.array([p[0] for p in pr]); Ra = np.array([p[1] for p in pr]) * b; f = lambda q: float(np.interp(q, T, Ra)); manga(T, Ra, s.pele, "pele", 21, rel=(lambda q, a: musculos_braco(q, a, md, s.mus * .85)) if s.mus else None)
            if man > 0:
                fim = man * L * (.985 if man >= 1 else 1); folg = dict(jaqueta=.016, casaco=.018, moletom=.018, quimono=.02, traje=.006, armadura=.008, terno=.011, colante=.004, gola=.006).get(tipo, .013); qs = np.unique(np.concatenate([[-.05, -.035, -.01, .03], np.linspace(.07, fim - .03, 9 if man > .6 else 4), [fim - .018, fim]])); al = (lambda q: .05 * suave(.1, L, q)) if tipo == "quimono" else (lambda q: 0.0); dob = (lambda q: .0045 * math.sin(q * 70)) if folg > .012 else (lambda q: 0); rs = [max(.02, f(q) + folg + al(q) + (0 if s.rel else dob(q))) for q in qs]; sm = 3 + (x > 0); rl = (lambda q, a: musculos_braco(q, a, md, s.mus * .8)) if folg < .009 else (lambda q, a: musculos_braco(q, a, md, s.mus * .3) + dobras(q, a, [(md.bra, .055, 1.0), (L - .05, .05, .8), (.02, .05, .55)] if man > .6 else [(.05, .05, .5)], sm, .0052 if folg < .017 else .0068) * np.clip((fim - .012 - q) / .02, 0, 1)); M_ = manga(qs, rs, cm, mt, 22, rel=rl)
                if s.rel and man < .6: s._peca(M_, lambda P: (P[:, 0] - o[0]) * x - fim + .016, .0028, t.get("cor2") if tipo == "camiseta" and t.get("faixas") is None else None, 45)
                if s.rel and tipo == "traje": s._peca(M_, [lambda P: (P[:, 0] - o[0]) * x - md.bra - .03, lambda P: L - .035 - (P[:, 0] - o[0]) * x, lambda P: P[:, 2] - o[2] - .012], .006, t.get("cor2"), 46); s._peca(M_, faixa(lambda P: (P[:, 0] - o[0]) * x - md.bra * .62, .008), .003, t.get("cor3", "#d9a032"), 47, "luz", .12)
                if man > .9 and tipo in ("jaqueta", "moletom", "casaco") : manga([L - .045, L - .04, L - .012, L - .006], [f(L) + .012, f(L) + .017, f(L) + .017, f(L) + .008], t.get("cor2") or cm, mt, 23, rel=(lambda q, a: canelado(a, 26, .0016)) if tipo == "moletom" or not t.get("couro") else None)
                if t.get("listra_manga"): manga([.10, .104, .136, .14], [f(.1) + folg + .002, f(.1) + folg + .006, f(.13) + folg + .006, f(.14) + folg + .002], t["listra_manga"], mt, 24)
            if tipo == "armadura" or mao.get("bracal"): cb = mao.get("bracal") if isinstance(mao.get("bracal"), str) else t.get("cor", "#8a8d98"); manga([md.bra + .045, md.bra + .05, L - .03, L - .022], [.058 * b, .064 * b, .048 * b, .042 * b], cb, "metal", 25, .3)
            # mão
            tp = mao.get("tipo", "nua"); cl = mao.get("cor", s.pele); luv = tp in ("luva", "faixa"); cd = cl if tp == "luva" else s.pele; mtm = "pele" if not luv else "couro" if tp == "luva" else "tecido"; h = k["mao"]; m0 = md.P[O["mao" + l]]; S = SDF(.018); e = .004 if luv else 0
            S.capsula((0, 0, 0), (.03 * h, 0, 0), .026 * h * (.6 + .4 * b) + e, .031 * h + e, achata=(1, 1.05, .78)).bloco((.052 * h, 0, .0), (.075 * h + e, .078 * h + e, .032 * h + e), .014 * h); M = S.malha(.0072, c=cl if luv else s.pele, mat=mtm); M.v[:, 0] *= x; M.n[:, 0] *= x
            if x < 0: M.f = M.f[:, ::-1].copy()
            M.v += m0.astype("f4"); M.pinta(osso=O["mao" + l]); s.por(M, 26)
            if s.rel and tp == "luva": s._peca(M, [lambda P: P[:, 2] - m0[2] - .008 * h, *faixa(lambda P: (P[:, 0] - m0[0]) * x - .066 * h, .022 * h)], .005, mao.get("cor2") or tuple(np.asarray(cor(cl)) * 1.25 + .05), 48)
            for d, (_, _, _, Ld) in enumerate(DEDOS):
                a, c = md.P[O[f"dedo{d}0{l}"]], md.P[O[f"dedo{d}1{l}"]]; fi = c + (c - a) * 1.0; r = (.0135 if d == 0 else .0118 - .0008 * (d == 4)) * h; co_ = cl if (tp == "luva" and not mao.get("meio")) else s.pele; m = loft([a - (c - a) * .15, a, a + (c - a) * .5, c, c + (fi - c) * .55, c + (fi - c) * .9, fi], [r * .8 + e * .5, r + e * .5, r + e * .5, r * .98 + e * .5, r * .95 + e * .5, r * .8 + e * .5, r * .35], 8, c=co_, mat=mtm if co_ != s.pele else "pele"); w = _perto(_bl((m.v - a) @ norm(c - a), dist(a, c) * .75, dist(a, c) * 1.25)); m.pesos([O[f"dedo{d}0{l}"], O[f"dedo{d}1{l}"]], np.stack([1 - w, w], 1)); s.por(m, 27 + (d == 0))
            if tp == "luva": manga([L - .05, L - .045, L - .005, L], [f(L) + .014, f(L) + .019, f(L) + .012, f(L) + .004], mao.get("cor2", cl), "couro", 29)
    # ---- pernas e pés
    def _pernas(s, p, pes):
        md, k = s.md, s.md.k; b = k["perna"]; tipo = p.get("tipo", "calca"); cp = p.get("cor", "#2b3350"); L = md.coxa + md.canela; forma = 2.2 if k["forma"] < 4 else 5; ct = p.get("curta", dict(short=.42, saia=0.0, bermuda=.52, nenhuma=0).get(tipo, 1.0)); fl = dict(calca=.008, cargo=.016, larga=.022, colante=.001, short=.014, bermuda=.018).get(tipo, .008)
        for l, x in (("E", -1), ("D", 1)):
            o = md.P[O["coxa" + l]]; pr = [(-.02, .062), (.02, .082), (.08, .083), (.2, .072), (md.coxa - .05, .057), (md.coxa, .055), (md.coxa + .06, .056), (md.coxa + .12, .057), (L - .1, .040), (L - .02, .034), (L + .02, .034)]; T = np.array([q[0] for q in pr]); Ra = np.array([q[1] for q in pr]) * b; f = lambda q: float(np.interp(q, T, Ra)); R = base_z((0, 0, -1), (0, 1, 0))
            def perna(ts, rs, c, mat, g, aux=0., dy=0., rel=None):
                ts, rs = np.asarray(ts, float), np.asarray(rs, float); seg = 14; ey = lambda q: dy + .008 * np.sin(np.clip(q / L, 0, 1) * PI) - .012 * _perto(_bl(q, md.coxa, md.coxa + .1)) * _perto(_bl(-q, -L, -L + .1))
                if rel and s.rel: q = np.unique(np.round(np.concatenate([ts, np.arange(ts[0] + .006, ts[-1] - .004, .0115)]), 5)); rs = np.interp(q, ts, rs); ts = q; seg = 28
                m = loft([o + np.array([0, float(ey(q)), -q]) for q in ts], [(r, r * 1.04) for r in rs], seg, forma, [R] * len(ts), c=c, mat=mat, aux=aux); z = o[2] - m.v[:, 2]
                if rel and s.rel: a_, b_ = (m.v[:, 0] - o[0]) * x, m.v[:, 1] - o[1] - ey(z); d = rel(z, np.arctan2(a_, b_)) * np.clip(np.hypot(a_, b_) / .012, 0, 1); _, ca = esculpe(m, d); sombreia(m, ca)
                w = _perto(_bl(z, md.coxa - .045, md.coxa + .045)); m.pesos([O["coxa" + l], O["canela" + l]], np.stack([1 - w, w], 1)); return s.por(m, g)
            if ct < 1: perna(T, Ra, p.get("meia", s.pele), "pele" if "meia" not in p else "tecido", 31, rel=(lambda q, a: musculos_perna(q, a, md, max(.3, s.mus) * .8)) if k["forma"] < 4 else None)
            tb = pes.get("tipo", "tenis"); cb = pes.get("cor", "#e8e6e0"); c2 = pes.get("cor2", "#26262e"); cano = dict(bota=.17, botona=.30, tenis=.02, sapato=.0, descalco=0, sandalia=0, espacial=.2, canoalto=.07).get(tb, .02)
            if ct > 0 and tipo not in ("saia", "nenhuma"):
                fim = ct * L - (cano * .75 if ct >= 1 and cano > .1 else 0) + (.012 if ct >= 1 and cano < .1 else 0); qs = np.unique(np.concatenate([[.0, .04], np.linspace(.09, fim - .025, 9 if ct > .6 else 4), [fim - .012, fim]])); ba = (lambda q: .012 * suave(md.coxa + .05, L, q)) if tipo == "larga" else (lambda q: 0); dob = (lambda q: .0045 * math.sin(q * 60) * suave(.1, .3, q)) if fl > .005 else (lambda q: 0); rs = [f(q) + fl + ba(q) + (0 if s.rel else dob(q)) for q in qs]; sp = 7 + (x > 0); rl = (lambda q, a: musculos_perna(q, a, md, s.mus * .8)) if fl < .005 else (lambda q, a: musculos_perna(q, a, md, s.mus * .3) + dobras(q, a, [(md.coxa + .01, .06, .9), (L - .09, .075, 1.1), (.05, .05, .6)] if ct > .6 else [(.08, .07, .6)], sp, .0062 if fl < .012 else .0085) * np.clip((fim - .015 - q) / .025, 0, 1)); M_ = perna(qs, rs, cp, "couro" if p.get("couro") else "tecido", 32, rel=rl); ec = tuple(np.asarray(cor(cp)) * .78)
                if s.rel and tipo != "colante": s._peca(M_, lambda P: o[2] - P[:, 2] - fim + .020, .0032, None, 49); s._peca(M_, [lambda P: (P[:, 0] - o[0]) * x, *faixa(lambda P: P[:, 1] - o[1] - .004, .005), lambda P: o[2] - P[:, 2] - .03], .0018, ec, 50)
                if s.rel and tipo == "cargo": s._peca(M_, [lambda P: P[:, 1] - o[1], lambda P: .040 * b - np.abs(P[:, 0] - o[0]), lambda P: .062 - np.abs(o[2] - P[:, 2] - md.coxa - .004)], .0060, None, 51)
                if p.get("listra"): m = loft([o + np.array([x * (f(q) + fl + .001), .0, -q]) for q in np.linspace(.03, fim - .01, 9)], [(.012, .006)] * 9, 6, c=p["listra"]); w = _perto(_bl(o[2] - m.v[:, 2], md.coxa - .045, md.coxa + .045)); m.pesos([O["coxa" + l], O["canela" + l]], np.stack([1 - w, w], 1)); s.por(m, 33)
                if tipo == "cargo": s.por(caixa((.03, .10, .11), o + np.array([x * (f(.2) + .016), 0, -.24]), .012, c=cp, mat="tecido", osso=O["coxa" + l]), 34); s.rel and (s.por(caixa((.038, .108, .032), o + np.array([x * (f(.2) + .017), 0, -.198]), .010, c=cp, mat="tecido", osso=O["coxa" + l]), 35), s.por(caixa((.008, .012, .012), o + np.array([x * (f(.2) + .037), 0, -.203]), .003, c="#d9b45a", mat="metal", osso=O["coxa" + l]), 36))
                if p.get("joelheira"): s.por(SDF(.02).elipse(o + np.array([0, .045 * b + .012, -md.coxa]), (.045, .026, .06)).malha(.009, c=p["joelheira"], mat="metal", aux=.3, osso=O["canela" + l]), 35)
            # pé: biqueira para +Y
            h = k["pe"]; z0 = .018 if tb != "descalco" else .004; ox = o[0]; pel = tb in ("descalco", "sandalia"); S = SDF(.03); q = 0 if pel else .008
            S.capsula((ox, -.022, .062), (ox, .02, .050), .036 * h + q, .038 * h + q).capsula((ox, -.028, .040), (ox, .09 * h, .030), .033 * h + q, .034 * h + q, k=.03).elipse((ox + x * .004, .105 * h, .034), (.045 * h + q, .055 * h + q, .030 * h + q), k=.03); S.bloco((ox, .05, -.10 + z0 - .002), (.4, .6, .2), .002, tipo="-", k=.006); S.capsula((ox, -.005, .06), (ox, -.004, .10), .034 * h + q, k=.02)
            m = S.malha(.0085, c=s.pele if pel else cb, mat="pele" if pel else ("couro" if tb != "tenis" else "liso")); v = m.v; w = _perto(_bl(v[:, 1], .055 * h, .10 * h)); m.pesos([O["pe" + l], O["ponta" + l]], np.stack([1 - w, w], 1))
            if tb == "tenis": m = cores(m, lambda P: np.maximum(P[:, 1] - .10 * h, np.minimum(np.abs(P[:, 0] - ox) - .028, .027 - np.abs(P[:, 1] - .025))), c2)
            s.por(m, 36)
            if s.rel and tb in ("tenis", "bota", "botona"): [s._peca(m, [lambda P: P[:, 2] - .045, lambda P: .024 * h - np.abs(P[:, 0] - ox), *faixa(lambda P, c=c: P[:, 1] - c * h - .25 * np.abs(P[:, 0] - ox), .0075)], .0045, pes.get("cadarco", "#f6f4ee" if tb == "tenis" else c2), 52) for c in (.028, .046, .064)]
            if s.rel and tb in ("bota", "botona"): s._peca(m, lambda P: P[:, 1] - .105 * h, .004, None, 53)
            if not pel or tb == "sandalia": a = np.linspace(0, 2 * PI, 18, endpoint=False); so = np.stack([ox + np.cos(a) * (.046 * h + q) * (1 + .12 * np.sin(a)), .043 * h + np.sin(a) * (.113 * h + q)], 1); m = prisma(so, .024, *[dict(c=pes.get("sola", "#f4f2ec" if tb == "tenis" else "#1d1a1c"), mat="borracha")] * 3); w = _perto(_bl(m.v[:, 1], .055 * h, .10 * h)); m.pesos([O["pe" + l], O["ponta" + l]], np.stack([1 - w, w], 1)); s.por(m, 37)
            if cano > .05: z = L - .015; perna([z - cano, z - cano + .006, z - cano * .5, z + .0, z + .03], [f(L - cano) + .020 + .004 * (tb == "botona"), f(L - cano) + .024 + .004 * (tb == "botona"), f(L - cano * .5) + .017, .050 * h, .046 * h], cb, "couro", 38); perna([z - cano + .004, z - cano + .010, z - cano + .032, z - cano + .038], [f(L - cano) + .024, f(L - cano) + .031, f(L - cano) + .029, f(L - cano) + .02], c2, "couro", 39)
            elif tb == "tenis": perna([L - .03, L - .025, L - .008, L], [.047 * h, .052 * h, .054 * h, .049 * h], c2, "tecido", 38)
        if tipo == "saia" or p.get("saia"): s._painel("saia", [(math.sin(a) * .140 * k["bacia"], -math.cos(a) * .112, md.z_coxa + .075) for a in np.linspace(0, 2 * PI, 11)[:-1]], p.get("comprimento", .27), 3, p.get("saia", cp), 40, "quadril", abre=.36, fechado=True, c2=p.get("cor2"), pregas=True)
    # ---- cabeça
    def _cabeca(s):
        md = s.md; c = md.cb; f = s.f.get("rosto", {}); o = np.array([0, 0, md.z_cab]); S = SDF(.07); bl = md.k["forma"] > 4; qx = f.get("queixo", 1.0)
        if bl: S.bloco((0, 0, 0), (.30, .28, .30), .055)
        else: S.elipse((0, -.012, .035), (.152, .168, .148)).elipse((0, .026, -.055), (.112, .116, .100), k=.08).capsula((-.010, .084, -.128), (.010, .084, -.128), .030 * qx, k=.06).capsula((0, .136, -.052), (0, .150, -.072), .009, .010, k=.028)
        for x in (-1, 1):
            if f.get("orelha") == "elfo": S.capsula((x * .145, -.01, -.03), (x * .235, -.045, .03), .026, .006, k=.02)
            elif f.get("orelha") != "nenhuma": S.elipse((x * .150, -.008, -.035), (.017, .032, .042), rz(x * .35), k=.015)
        m = S.malha(.0085, c=s.pele, mat="pele"); v = m.v; rost = v[:, 1] > .035; nf = m.n.copy(); al = np.clip((v[:, 1] - .03) / .06, 0, 1)[:, None] * .72; e = v - np.array([0, -.10, -.02]); e = e / np.linalg.norm(e, axis=1, keepdims=True); m.n = nf * (1 - al) + e.astype("f4") * al; m.n /= np.linalg.norm(m.n, axis=1, keepdims=True); A = s._recorta(m, rost); sel = np.zeros(len(v), bool); fr = rost[m.f].all(1); B = m.copia(); g = m.f[~fr]; u, inv = np.unique(g, return_inverse=True); [setattr(B, a, getattr(m, a)[u]) for a in Malha.CAMPOS]; B.f = inv.reshape(-1, 3).astype("i4")
        A.r = np.stack([A.v[:, 0] / .34 + .5, A.v[:, 2] / .34 + .53, np.full(len(A.v), 800.0)], 1).astype("f4"); A.pinta(mat="imagem", aux=1.0)
        for q in (A, B): q.v = (q.v * c + o).astype("f4"); q.pinta(osso=O["cabeca"]); s.por(q, 41)
        if f.get("chifres"): [s.por(tubo([o + c * np.array(p) * (x, 1, 1) for p in ((.075, .06, .115), (.105, .075, .17), (.125, .06, .225), (.118, .025, .275))], np.array([.024, .020, .013, .002]) * c, 9, c=f["chifres"], mat="liso", osso=O["cabeca"]), 42) for x in (-1, 1)]
    # ---- pano que balança: linha de cima (pontos), comprimento, fileiras de ossos
    def _painel(s, nome, topo, comp, fil, c, g, pai, abre=.0, fechado=False, c2=None, couro=None, pregas=False, eixo=None, larg=None):
        T = np.array(topo, float); n = len(T); cen = T.mean(0); out = T - cen; out[:, 2] = 0; out /= np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-6); d = np.array([0, 0, -1.0]) if eixo is None else np.array(eixo, float); u = np.linspace(0, 1, fil + 1); Q = np.stack([T + d * comp * q + out * abre * comp * q for q in u]); i0 = s.nos; s.nos += n * (fil + 1); s.correntes.append(dict(nome=nome, P=Q.copy(), pai=O[pai], i0=i0, fechado=fechado))
        sm, sf = 3, 3; nu, nv = (n * sm if fechado else (n - 1) * sm + 1), fil * sf + 1; V, W, I = [], [], []
        for b in range(nv):
            y = b / sf; j = min(int(y), fil - 1); fy = y - j
            for a in range(nu):
                x = a / sm; i = int(x) if fechado else min(int(x), n - 2); fx = x - i; i2 = (i + 1) % n; cs = [(i, j, (1 - fx) * (1 - fy)), (i2, j, fx * (1 - fy)), (i, j + 1, (1 - fx) * fy), (i2, j + 1, fx * fy)]; p = sum(Q[q, k] * w for k, q, w in cs); pr = .012 * (1 if a % 2 else -1) * (.35 + y / fil) if pregas else 0; V.append(p + out[i] * pr); I.append([i0 + q * n + k for k, q, w in cs]); W.append([w for _, _, w in cs])
        V = np.array(V); F = []
        for b in range(nv - 1):
            for a in range(nu if fechado else nu - 1): p, q = b * nu + a, b * nu + (a + 1) % nu; F += [(p, q, q + nu), (p, q + nu, p + nu)]
        F = np.array(F); m = Malha(V, F, c=c, mat="couro" if couro else "tecido"); e = (m.n * (V - cen)).sum(1).mean(); ot = m if e > 0 else Malha(V, F[:, ::-1], c=c, mat="couro" if couro else "tecido")
        if c2: ot.c[np.arange(len(V)) >= (nv - 2) * nu, :3] = cor(c2)
        de = Malha(V - ot.n * .008, ot.f[:, ::-1], c=tuple(x * .6 for x in cor(c2 or c)), mat="tecido"); W, I = np.array(W, "f4"), np.array(I, "u2")
        for m in (ot, de): m.b = I.copy(); m.w = W.copy(); s.por(m, g)
    def _extra(s, e):
        e = dict(tipo=e) if isinstance(e, str) else dict(e); t, c, md, k = e["tipo"], e.get("cor", "vermelho"), s.md, s.md.k; z = md.z_coxa; zp = md.z_pesc; c2 = e.get("cor2"); cb = md.cb; o = np.array([0, 0, md.z_cab]); cab = O["cabeca"]
        def elo(r1, r2, zz, esp, cc, mat, g, osso, alt=.02, aux=0.): a = np.linspace(0, 2 * PI, 25)[:-1]; C = np.stack([np.cos(a) * r1, np.sin(a) * r2, np.full(24, zz)], 1); return s.por(_rosca(C, esp, alt, c=cc, mat=mat, aux=aux, osso=osso), g)
        if t == "cinto": elo(.140 * k["bacia"], .113 + k["barriga"] * .5, z + .075, .010, c, "couro", 43, O["quadril"], .022); s.por(caixa((.05, .018, .045), (0, .119 + k["barriga"] * .5, z + .075), .006, c=c2 or "dourado", mat="metal", aux=.2, osso=O["quadril"]), 44)
        elif t == "faixa": elo(.136 * k["bacia"], .110 + k["barriga"] * .5, z + .09, .014, c, "tecido", 43, O["quadril"], .035); s._painel("faixa", [(.05, .125, z + .08), (.09, .115, z + .08)], .33, 4, c, 44, "quadril")
        elif t == "capa": w = .165 * k["ombro"]; s._painel("capa", [(-w, .035, md.z_ombro + .05), (-w * 1.05, -.05, md.z_ombro + .055), (-w * .5, -.115, md.z_ombro + .06), (0, -.125, md.z_ombro + .062), (w * .5, -.115, md.z_ombro + .06), (w * 1.05, -.05, md.z_ombro + .055), (w, .035, md.z_ombro + .05)], e.get("comprimento", .95), 7, c, 45, "peito", abre=.12, c2=c2); elo(.085 * k["pescoco"], .080, zp + .0, .020, c, "tecido", 46, O["peito"], .026)
        elif t == "cachecol": a = np.linspace(0, 2 * PI, 25)[:-1]; C = np.stack([np.cos(a) * .078, np.sin(a) * .075 - .005, zp + .025 - .014 * np.sin(a)], 1); s.por(_rosca(C, .030, .036, c=c, mat="tecido", osso=O["peito"]), 46); [s._painel(f"cachecol{i}", [(x - .035, -.095, zp + .02), (x + .035, -.10, zp + .02)], e.get("comprimento", .62) * (1 - .18 * i), 6, c, 47 + i, "peito", c2=c2, eixo=(x * .5, -.4, -1)) for i, x in enumerate((-.045, .05))]
        elif t == "ombreira": [s.por(SDF(.02).elipse((x * (md.x_ombro + .022), -.005, md.z_ombro + .022), (.078 * k["braco"] ** .5, .076, .060)).bloco((x * (md.x_ombro + .02), 0, md.z_ombro - .075), (.3, .3, .1), .003, tipo="-", k=.005).malha(.01, c=c, mat="metal", aux=.3, osso=O["braco" + l]), 48) for l, x in (("E", -1), ("D", 1))] if e.get("lado") is None else s.por(SDF(.02).elipse(((1 if e["lado"] == "d" else -1) * (md.x_ombro + .022), -.005, md.z_ombro + .022), (.08, .078, .062)).malha(.01, c=c, mat="metal", aux=.3, osso=O["braco" + e["lado"].upper()]), 48)
        elif t == "bandana": elo(.160 * cb, .178 * cb, o[2] + .062 * cb, .008, c, "tecido", 49, cab, .019); s._painel("bandana", [(-.02, -.175 * cb, o[2] + .06 * cb), (.03, -.175 * cb, o[2] + .06 * cb)], .30, 5, c, 50, "cabeca", eixo=(.25, -.9, -.5))
        elif t == "oculos":
            for x in (-1, 1): a = np.linspace(0, 2 * PI, 19)[:-1]; C = np.stack([x * .067 + np.cos(a) * .050, np.full(18, .158), -.022 + np.sin(a) * (.040 if not e.get("redondo") else .048)], 1) * cb + o; s.por(_rosca(C, .0055, .0055, c=c, mat="liso", osso=cab, n=(0, 1, 0)), 51); s.por(tubo(np.array([(x * .115, .15, -.01), (x * .15, .08, -.01), (x * .157, -.01, -.015)]) * cb + o, .005 * cb, 6, c=c, osso=cab), 51); (s.por(cilindro(.048 * cb, .003, seg=18, c=e["lente"], mat="liso").move(o + np.array([x * .067, .157, -.022]) * cb, rx(-PI / 2)).pinta(osso=cab), 52) if e.get("lente") else None)
            s.por(tubo(np.array([(-.018, .165, -.015), (0, .17, -.01), (.018, .165, -.015)]) * cb + o, .005 * cb, 6, c=c, osso=cab), 51)
        elif t == "visor": a = np.linspace(-1.35, 1.35, 15); V = np.stack([np.sin(a) * .172, np.cos(a) * .176 - .005, 0 * a], 1); m = loft(V * cb + o + [0, 0, -.02 * cb], [(.036 * cb, .007 * cb)] * 15, 8, 3.5, R=[base_z((math.cos(q), -math.sin(q), 0), (0, 0, 1)) @ rz(PI / 2) for q in a], c=c, mat="luz", aux=.25, osso=cab); s.por(m, 51)
        elif t == "mascara": S = SDF(.05).elipse((0, .030, -.066), (.118, .128, .070)).capsula((0, .095, -.13), (0, .1, -.13), .037, k=.05); m = S.malha(.009, extra=lambda P, d: np.maximum(d, .02 - P[:, 1]), c=c, mat="tecido", osso=cab); m.v = (m.v * cb + o).astype("f4"); s.por(m, 52)
        elif t == "bone": S = SDF(.02).elipse((0, -.012, .050), (.166, .182, .140)); m = S.malha(.011, extra=lambda P, d: np.maximum(d, .055 - P[:, 2] + .12 * np.clip(-P[:, 1], 0, .2) * 0), c=c, mat="tecido", osso=cab); m.v = (m.v * cb + o).astype("f4"); s.por(m, 53); a = np.linspace(-1.1, 1.1, 11); V = np.stack([np.sin(a) * .15, np.cos(a) * .15 + .04 + .07 * np.cos(a), .062 - .01 * np.cos(a)], 1); sy = -1 if e.get("tras") else 1; m = Malha(np.concatenate([V, V * [1.0, .62, 1]]) * [1, sy, 1] * cb + o, np.concatenate([[(i, i + 1, i + 12), (i, i + 12, i + 11)] for i in range(10)]), c=c2 or c, mat="tecido", osso=cab); s.por(junta([m, m.move((0, 0, -.006)).move()]), 54); s.partes[-1].n[:] = (0, 0, 1)
        elif t == "chapeu": s.por(cilindro(.30 * cb, .012, seg=28, chanfro=.004, c=c, mat="couro").move(o + [0, 0, .085 * cb]).pinta(osso=cab), 53); s.por(cilindro(.168 * cb, .16 * cb, r2=.142 * cb, seg=24, chanfro=.02, c=c, mat="couro").move(o + [0, 0, .088 * cb]).pinta(osso=cab), 54); s.por(cilindro(.174 * cb, .03 * cb, seg=24, c=c2 or "preto").move(o + [0, 0, .1 * cb]).pinta(osso=cab), 55)
        elif t == "coroa": elo(.155 * cb, .168 * cb, o[2] + .125 * cb, .009, c if "cor" in e else "dourado", "metal", 53, cab, .018, .15); [s.por(tubo([o + cb * np.array([math.cos(a) * .156, math.sin(a) * .169, .13]), o + cb * np.array([math.cos(a) * .172, math.sin(a) * .185, .205])], [.019 * cb, .002], 6, c=c if "cor" in e else "dourado", mat="metal", aux=.15, osso=cab), 54) for a in np.linspace(0, 2 * PI, 8)[:-1]]
        elif t == "fones": s.por(tubo([o + cb * np.array([math.cos(a) * .172, -.01, math.sin(a) * .172 + .01]) for a in np.linspace(.1, PI - .1, 13)], .011 * cb, 8, c=c, osso=cab), 53); [s.por(cilindro(.048 * cb, .035 * cb, seg=18, chanfro=.01, c=c2 or c).move(o + cb * np.array([x * .15, -.008, -.03]), ry(x * PI / 2)).pinta(osso=cab), 54) for x in (-1, 1)]
        elif t == "orelhas": [s.por(tubo([o + cb * np.array([x * .075, .0, .12]), o + cb * np.array([x * .10, .004, .19]), o + cb * np.array([x * .112, .0, .255])], [(.045 * cb, .02 * cb), (.034 * cb, .016 * cb), (.002, .002)], 8, c=c, mat="cabelo", aux=.6, osso=cab), 53) for x in (-1, 1)]
        elif t == "capacete": s.por(esfera(.235 * cb, det=3, c=c2 or "#9fd8ff", mat="vidro").move(o + [0, .005, .01]).pinta(osso=cab), 56); elo(.135, .135, zp + .035, .022, c, "metal", 57, O["peito"], .026, .3)
        elif t == "mochila": [s.por(SDF(.02).bloco((0, -.155, z + .34), (.22, .10, .28), .03).malha(.012, c=c, mat="liso", osso=O["peito"]), 58)]; [s.por(cilindro(.035, .10, r2=.026, seg=14, chanfro=.008, c=c2 or "grafite", mat="metal", aux=.3).move((x * .07, -.16, z + .13)).pinta(osso=O["peito"]), 59) for x in (-1, 1)]
        elif t == "espada_costas": R = ry(.75); s.por(junta(espada(c=c, c2=c2)).move((.10, -.135, z + .44), R @ rx(PI)).pinta(osso=O["peito"]), 58)
        elif t == "asas":
            for x in (-1, 1): s._painel(f"asa{x}", [(x * .05, -.105, z + .40), (x * .25, -.16, z + .52), (x * .50, -.20, z + .60), (x * .78, -.24, z + .56)], .52, 3, c, 60, "peito", eixo=(x * .1, -.1, -1), c2=c2)
        elif t == "rabo_animal": s._painel("rabo", [(-.022, -.10, z + .03), (.022, -.10, z + .03)], .62, 6, c, 61, "quadril", eixo=(0, -1, -.25), c2=c2)
        elif t == "brinco": [s.por(esfera(.011, o + cb * np.array([x * .158, -.004, -.082]), 1, c=c, mat="metal", aux=.1, osso=cab), 62) for x in (-1, 1)]
def espada(c="#cfd6e4", c2=None, comp=.95):
    """Lâmina ao longo de +Z, punho na origem."""
    return [loft([(0, 0, .09), (0, 0, .1), (0, 0, comp * .85), (0, 0, comp)], [(.018, .004), (.030, .0065), (.026, .006), (.002, .001)], 6, 1.4, c=c, mat="metal", aux=.05), caixa((.15, .03, .025), (0, 0, .085), .008, c=c2 or "dourado", mat="metal", aux=.3), cilindro(.0135, .19, (0, 0, -.11), 10, c="#2a1c22", mat="couro"), esfera(.021, (0, 0, -.12), 1, c=c2 or "dourado", mat="metal", aux=.3)]
def _rosca(C, r, alt=None, n=(0, 0, 1), **k):
    """Anel fechado pelos pontos C com seção r x alt."""
    C = np.array(C, float); m = len(C); alt = r if alt is None else alt; a = np.linspace(0, 2 * PI, 9)[:-1]; T = np.roll(C, -1, 0) - np.roll(C, 1, 0); T /= np.linalg.norm(T, axis=1, keepdims=True); n = norm(n); L = np.cross(T, n); V = (C[:, None] + L[:, None] * (np.cos(a) * r)[None, :, None] + n * (np.sin(a) * alt)[None, :, None]).reshape(-1, 3); i, j = np.meshgrid(np.arange(m), np.arange(8), indexing="ij"); p = i * 8 + j; q = i * 8 + (j + 1) % 8; p2 = ((i + 1) % m) * 8 + j; q2 = ((i + 1) % m) * 8 + (j + 1) % 8; F = np.concatenate([np.stack([p, p2, q2], -1).reshape(-1, 3), np.stack([p, q2, q], -1).reshape(-1, 3)]); o = Malha(V, F, **k)
    if ((o.v - np.repeat(C, 8, 0)) * o.n).sum() < 0: o.f = o.f[:, ::-1].copy(); o.n = -o.n
    return o
# ---- cabelo
class Cabelo:
    def __init__(s, P, h):
        s.P = P; s.h = h; s.o = np.array([0, 0, P.md.z_cab]); s.cb = P.md.cb; s.c = h.get("cor", "#22202c"); s.p = h.get("ponta"); s.g = rng("cabelo", h.get("tipo"), h.get("semente", 0)); t = h.get("tipo", "curto"); s.v = h.get("volume", 1.0); s.L = []
        if t != "careca" and t not in CABELOS: raise SystemExit(f'Não existe o cabelo "{t}". Use: careca, {", ".join(CABELOS)}')
        if t == "careca": return
        if t != "moicano": s.touca(.006 if t == "raspado" else .012)
        getattr(s, t if hasattr(s, t) else "curto")()
        if s.L: m = junta(s.L); s.pinta(m); P.por(m, 63); m.g = 63 + s.gi % 5
    def pinta(s, m):
        if s.p: a = np.clip((m.c[:, 3:4] - .58) / .42, 0, 1) ** 1.2; m.c[:, :3] = m.c[:, :3] * (1 - a) + np.asarray(cor(s.p), "f4") * a
    gi = np.zeros(0)
    def touca(s, e):
        tr = s.h.get("testa", .078); S = SDF(.05).elipse((0, -.014, .036), (.155 + e, .170 + e, .151 + e)).elipse((0, -.05, -.04), (.135 + e, .115 + e, .105), k=.06)
        def ex(P, d): x, y, z = P.T; lin_ = np.where(y > .02, tr - .05 * np.clip(np.abs(x) / .12, 0, 1) ** 3 * 1.6, np.where(y > -.05, -.055 + (y + .05) * .9, -.115)); return np.maximum(d, lin_ - z)
        m = S.malha(.0095, extra=ex, c=s.c, mat="cabelo", aux=.34, osso=O["cabeca"]); a = np.arctan2(m.v[:, 0], m.v[:, 1]); m.r = np.stack([a * .5, m.v[:, 2] * 2, m.v[:, 1]], 1).astype("f4"); m.v = (m.v * s.cb + s.o).astype("f4"); s.P.por(m, 62)
    def fio(s, B, w, out, esp=.45, peso=.55, fo=1.7, perfil=None):
        """Mecha esculpida ao longo de uma linha B (no espaço da cabeça). w = meia largura."""
        n = len(B); u = np.linspace(0, 1, n); C = np.array(B); W = np.interp(u, *(perfil or ([0, .16, .5, .8, 1], [.82, 1, .76, .38, .015]))) * w; T = np.gradient(C, axis=0); out = np.asarray(out, float); out = out if out.ndim == 2 else np.tile(out, (n, 1)); R = [base_z(t, o_) for t, o_ in zip(T, out)]
        m = loft(C * s.cb + s.o, np.stack([W, W * esp], 1) * s.cb, 8, fo, R, c=s.c, mat="cabelo"); uu = np.concatenate([np.repeat(u, 8), [0, 1]]); m.c[:, 3] = np.clip(.16 + .84 * uu, 0, 1); aa = np.concatenate([np.tile(np.linspace(0, 1, 8, endpoint=False), n), [0, 0]]); k = s.g.random(); m.r = np.stack([aa * .5 + k * 3, uu, np.full(len(uu), k)], 1).astype("f4")
        q = (uu ** 1.5 * peso)[:, None]; m.pesos([O["cabeca"], O["cabelo"]], np.c_[1 - q, q]); m.g[:] = 1; s.L.append(m); s.gi = np.concatenate([s.gi, np.full(len(m.v), int(k * 97))]); return m
    def sup(s, az, el, r=1.0):
        a, e = math.radians(az), math.radians(el); N = np.array([math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)]); return np.array([0, -.014, .036 - .035 * max(0, -math.sin(e))]) + N * np.array([.158, .172, .152]) * r, N
    def mecha(s, az, el, d0, d1, L, w, esp=.5, peso=.55, n=8, fo=1.7):
        """Espeto que sai da cabeça. az: 0 = testa, 90 = direita, 180 = nuca; el: altura em graus. d0 sai, d1 para onde cai."""
        p, N = s.sup(az, el, .90); d0, d1 = norm(d0) if d0 is not None else N, norm(d1); L *= s.v; u = np.linspace(0, 1, n); return s.fio([p + d0 * L * .42 * q * (2 - q) + d1 * L * .68 * q * q for q in u], w, norm(N * .8 + np.array([0, 0, .2])), esp, peso, fo)
    def casca(s, az0, el0, az1, el1, w, sai=.10, ponta=.10, cai=0.0, esp=.42, peso=.35, n=9):
        """Mecha que abraça a cabeça de (az0, el0) até (az1, el1). sai/ponta: quanto levanta no meio e na ponta (fração do raio); cai: metros que a ponta ainda desce reto."""
        B, Ns = [], []
        for q in np.linspace(0, 1, n): p, N = s.sup(mix(az0, az1, q ** 1.15), mix(el0, el1, q), .965 + sai * s.v * math.sin(PI * min(1, q * 1.1)) ** .8 * (1 - q * .4) + ponta * s.v * q ** 2.2); B.append(p - np.array([0, 0, cai * q * q])); Ns.append(N + np.array([0, 0, .25]))
        return s.fio(B, w, Ns, esp, peso)
    def r(s, a, b): return s.g.uniform(a, b)
    def franja(s, jeito="espeta"):
        if jeito == "espeta": [s.casca(a0, 62, a1, e1, w, .13, .10, esp=.5) for a0, a1, e1, w in ((-46, -66, -24, .044), (-30, -42, -8, .050), (-14, -20, -19, .052), (4, -2, -6, .044), (18, 20, -17, .056), (34, 44, -7, .050), (50, 68, -25, .044))]
        elif jeito == "lado": [s.casca(a0, 66, a1, e1, w, .15, .09, esp=.48) for a0, a1, e1, w in ((-34, -62, -16, .046), (-36, -34, -4, .048), (-32, -10, -5, .054), (-28, 14, -9, .056), (-20, 40, -14, .054), (0, 64, -22, .048))]
        elif jeito == "reta": [s.casca(az * .8, 64, az, -9 - 2.5 * (k % 2), .036, .11, .07, esp=.42) for k, az in enumerate(range(-60, 61, 12))]
        elif jeito == "aberta": [s.casca(x * a0, 70, x * a1, e1, w, .14, .07, esp=.45) for x in (-1, 1) for a0, a1, e1, w in ((3, 26, 4, .044), (8, 44, -10, .052), (20, 62, -22, .050), (36, 76, -32, .044))]
    def lados(s, c=.0, w=.034): [s.casca(x * 62, 46, x * 80, -26, w, .09, .03, c, esp=.5) for x in (-1, 1)]
    def fundo(s, e1=-34, w=.050, ponta=.06, passo=20, cai=0.0, de=78):
        """Camadas que cobrem a cabeça toda, da coroa até a nuca."""
        for k, az in enumerate(np.arange(de, 360 - de + 1, passo)): s.casca(180 + (az - 180) * .8, 70, az, e1 + s.r(-4, 4) + 12 * (abs(az - 180) > 75), w, .12, ponta * s.r(.7, 1.4), cai, .5)
        for k, az in enumerate(np.arange(de - 8, 368 - de, passo)): s.casca(180 + (az - 180) * .6, 84, az, e1 + 30 + s.r(-5, 5), w * 1.1, .18, ponta * 1.3 * s.r(.7, 1.4), cai * .7, .5)
    def _espetos(s, L):
        """(az, el, comprimento, meia largura, (x, y, z) para onde aponta) dos dois lados, com variação."""
        for az, el, c, w, d in L:
            for x in ((1, -1) if 4 < az < 176 else (1,)):
                j = np.array([s.r(-.12, .12), s.r(-.1, .1), s.r(-.1, .1)]); p, N = s.sup(az * x + s.r(-5, 5), el + s.r(-4, 4)); d_ = norm(np.array([d[0] * x, d[1], d[2]]) + j); s.mecha(az * x + s.r(-4, 4), el, norm(N + d_ * .55), d_, c * s.r(.88, 1.14), w, .60, .5)
    def espetado(s):
        s.franja("espeta"); s.lados(); s.fundo(-30, .046, .10, 22)
        s._espetos([(0, 72, 0.211, 0.069, (.25, .25, 1)), (34, 66, 0.229, 0.074, (.45, .05, 1)), (72, 54, 0.238, 0.076, (.8, -.25, .8)), (60, 78, 0.264, 0.078, (.3, -.35, 1)), (104, 34, 0.238, 0.074, (.9, -.6, .45)), (138, 50, 0.273, 0.081, (.55, -.9, .7)), (180, 62, 0.290, 0.083, (-.1, -.8, .9)), (126, 12, 0.220, 0.069, (.75, -.85, .05)), (160, 24, 0.264, 0.076, (.35, -1, .25)), (88, 14, 0.167, 0.058, (.9, -.55, -.1)), (150, -8, 0.185, 0.060, (.4, -1, -.35)), (180, -2, 0.194, 0.063, (.0, -1, -.25)), (112, -14, 0.132, 0.049, (.7, -.7, -.5))])
    def chama(s):
        s.franja("espeta"); s.lados(); s.fundo(-30, .046, .08, 22)
        s._espetos([(0, 74, .40, .074, (.12, .1, 1)), (40, 64, .40, .074, (.3, -.02, 1)), (78, 46, .38, .072, (.45, -.1, 1)), (64, 80, .50, .080, (.12, -.1, 1)), (108, 30, .34, .068, (.55, -.3, .9)), (140, 52, .46, .078, (.28, -.35, 1)), (180, 66, .52, .082, (0, -.25, 1)), (128, 8, .28, .060, (.6, -.55, .6)), (162, 24, .36, .070, (.2, -.6, .85)), (90, 10, .22, .052, (.7, -.3, .5)), (150, -10, .20, .052, (.35, -.9, .1)), (180, -4, .24, .056, (0, -.95, .25))])
    def curto(s):
        s.franja(s.h.get("franja", "lado")); s.lados(0, .032); s.fundo(-34, .056, .20, 25)
        for az in (-70, -25, 30, 80, 130, 180, 230): s.casca(az + 180, 76, az, 46 + s.r(-8, 8), .058, .22, .30, esp=.55)
    def chanel(s): s.franja(s.h.get("franja", "reta")); s.lados(.07, .036); s.fundo(-30, .050, .05, 17, .10, 72)
    def longo(s): s.franja(s.h.get("franja", "aberta")); s.lados(.20, .032); s.fundo(-34, .050, .03, 18, .05); s.cauda([(x * .135, -.085 - .065 * (1 - x * x), -.0) for x in np.linspace(-1, 1, 7)], s.h.get("comprimento", .60), 6, w=.048)
    def cauda(s, topo, comp, fil, eixo=(0, -.12, -1), nome="cabelo", w=.05):
        """Mechas presas em ossos que balançam."""
        P = s.P; T = np.array(topo) * s.cb + s.o; n = len(T); d = norm(eixo); i0 = P.nos; Q = np.stack([T + d * comp * q for q in np.linspace(0, 1, fil + 1)]); P.nos += n * (fil + 1); P.correntes.append(dict(nome=nome, P=Q.copy(), pai=O["cabeca"], i0=i0, fechado=False, leve=1)); nr = fil * 2 + 1
        for k in range(n * 2 - 1):
            x = k / 2; i = min(int(x), n - 2) if n > 1 else 0; fx = x - i; u = np.linspace(0, 1, nr); L = s.r(.82, 1.0); C = [(T[i] * (1 - fx) + T[min(i + 1, n - 1)] * fx) + d * comp * q * L - np.array([0, .012 * (k % 2), 0]) for q in u]; W = np.interp(u, [0, .12, .7, 1], [.7, 1, .8, .03]) * w * s.cb; m = loft(C, np.stack([W, W * .5], 1), 8, 1.8, c=s.c, mat="cabelo"); uu = np.concatenate([np.repeat(u, 8), [0, 1]]); m.c[:, 3] = .25 + .75 * uu; aa = np.concatenate([np.tile(np.linspace(0, 1, 8, endpoint=False), nr), [0, 0]]); m.r = np.stack([aa * .5 + k, uu * 2, np.full(len(uu), k)], 1).astype("f4"); y = np.clip(uu * L * fil, 0, fil - 1e-4); j = y.astype(int); fy = (y - j)[:, None]; i2 = min(i + 1, n - 1); m.b = np.stack([i0 + j * n + i, i0 + j * n + i2, i0 + (j + 1) * n + i, i0 + (j + 1) * n + i2], 1).astype("u2"); m.w = np.concatenate([(1 - fx) * (1 - fy), fx * (1 - fy), (1 - fx) * fy, fx * fy], 1).astype("f4"); s.L.append(m); s.gi = np.concatenate([s.gi, np.full(len(m.v), k * 3)])
    def puxado(s, alvo, lado=0):
        """Cabelo esticado até o laço."""
        alvo = np.array(alvo)
        for az, el in [(a, e) for e, ps in ((-30, 24), (-4, 26), (26, 30)) for a in np.arange(72, 289, ps)] + [(a, 58) for a in range(-60, 61, 24)]:
            a = (az + 180) % 360 - 180
            if lado and a * lado < -4: continue
            p, N = s.sup(az, el, 1.0); q = alvo - np.array([0, -.014, .036]); B = []; Ns = []
            for u in np.linspace(0, 1, 8): d = norm(mix(N, norm(q), u)); r_ = 1 / np.linalg.norm(d / np.array([.158, .172, .152])); B.append(np.array([0, -.014, .036]) + d * r_ * (.97 + .07 * math.sin(PI * u))); Ns.append(d)
            s.fio(B, .034, Ns, .36, .05, perfil=([0, .2, .7, 1], [.55, 1, .8, .5]))
    def rabo(s):
        s.franja(s.h.get("franja", "aberta")); z = s.h.get("alto", .10); s.lados(.10, .024); s.puxado((0, -.19, z)); s.P.por(_rosca([(math.cos(a) * .034 * s.cb, -.176 * s.cb + s.o[1], s.o[2] + (z + math.sin(a) * .034) * s.cb) for a in np.linspace(0, 2 * PI, 13)[:-1]], .012, n=(0, 1, 0), c=s.h.get("laco", "vermelho"), osso=O["cabeca"]), 61); s.cauda([(-.03, -.185, z), (.03, -.185, z)], s.h.get("comprimento", .52), 6, (0, -.75, -.7), "rabo", .058); s.cauda([(0, -.19, z + .02), (.001, -.175, z - .02)], s.h.get("comprimento", .52) * .85, 5, (0, -.85, -.5), "rabo2", .05)
    def marias(s):
        s.franja(s.h.get("franja", "reta")); s.puxado((.165, -.03, .07), 1); s.puxado((-.165, -.03, .07), -1)
        for x in (-1, 1): s.P.por(_rosca([(x * .165 * s.cb, math.cos(a) * .03 * s.cb - .03, s.o[2] + (.07 + math.sin(a) * .03) * s.cb) for a in np.linspace(0, 2 * PI, 13)[:-1]], .012, n=(1, 0, 0), c=s.h.get("laco", "rosa"), osso=O["cabeca"]), 61); s.cauda([(x * .175, -.055, .07), (x * .18, -.005, .07)], s.h.get("comprimento", .46), 5, (x * .55, -.1, -1), f"maria{x}", .056)
    def coque(s): s.franja(s.h.get("franja", "aberta")); s.lados(.06, .022); s.puxado((0, -.10, .17)); [s.L.append(esfera(.07 * s.cb, s.o + np.array([0, -.10, .175]) * s.cb, 2, c=s.c, mat="cabelo", aux=.6, osso=O["cabeca"]))]; s.gi = np.concatenate([s.gi, np.zeros(len(s.L[-1].v))])
    def moicano(s): s.touca(.004); [s.mecha(0 if y > 0 else 180, e, None, (0, -.35, 1), .26, .05, .55, .5) for y, e in ((1, 50), (1, 66), (1, 82), (0, 78), (0, 60), (0, 42), (0, 24))]
    def raspado(s): pass
    def black(s, r=.30, n=150, t=.055):
        for i in range(n):
            z = 1 - (i + .5) / n * 1.45; a = i * 2.39996; q = math.sqrt(max(0, 1 - z * z)); d = np.array([math.cos(a) * q, math.sin(a) * q, z])
            if d[1] > .25 and z < .52: continue
            e = .115 + .035 * s.v; p = np.array([0, -.03, .05]) + d * np.array([.15, .15, .145]) * (1 + .33 * s.v * (r / .3)); m = esfera(t * s.r(.8, 1.15) * s.cb, p * s.cb + s.o, 1, c=s.c, mat="cabelo", aux=s.r(.35, .8)); m.r = (m.v * 9).astype("f4"); m.pesos([O["cabeca"], O["cabelo"]], np.tile([.8, .2], (len(m.v), 1))); s.L.append(m); s.gi = np.concatenate([s.gi, np.full(len(m.v), 1)])
    def cachos(s): s.black(.22, 190, .040); s.franja_cacho()
    def franja_cacho(s):
        for az in range(-56, 57, 14): a = math.radians(az); m = esfera(.034 * s.cb, s.o + s.cb * np.array([math.sin(a) * .155, math.cos(a) * .165, .095 + .01 * math.cos(az)]), 1, c=s.c, mat="cabelo", aux=.6, osso=O["cabeca"]); s.L.append(m); s.gi = np.concatenate([s.gi, np.full(len(m.v), 1)])
    def dreads(s): [s.mecha(az, el, None, (math.sin(math.radians(az)) * .22, math.cos(math.radians(az)) * .2 - .1, -1.2), L, .019, .95, .6, 9, 2.0) for el, L, st in ((24, .26, 15), (48, .33, 17), (70, .38, 30)) for az in range(-50 if el > 40 else 60, 311 if el > 40 else 301, st)]
