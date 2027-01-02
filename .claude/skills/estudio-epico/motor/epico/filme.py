"""Filme = cenas; Cena = um mundo contínuo com atores, construções e efeitos; Plano = uma câmera olhando um trecho do tempo, em qualquer velocidade."""
import json, subprocess, sys, time
from .base import *
from .malha import *
from . import predio as PR, rosto as RO, mundo as MU, sculta as SC, boneco as BO
from .ator import Ator, pose, POSES, S as CP_
from .fisica import Mundo, TIPOS
from .fx import Fx, POEIRA
from .camera import Cams
from .corpo import O, MAT, espada
from . import hitbox as HB
from .voz import Fala, carrega_falas
from .timbre import existe
TAM = dict(vertical=(1080, 1920), horizontal=(1920, 1080), quadrado=(1080, 1080))
def ficha(nome, pasta=None, **muda):
    """Personagem guardado (estudio.py guardar). Procura em ../personagens, ./personagens e nos exemplos da skill. muda: troca partes, ex. roupa=..."""
    import json
    b = os.path.dirname(os.path.abspath(sys.argv[0])) if pasta is None else pasta; aq = os.path.dirname(os.path.abspath(__file__)); L = [os.environ.get("EPICO_PASTA") or b, b, os.getcwd()]
    for d in [os.path.join(x, y) for x in L for y in ("personagens", "../personagens")] + [os.path.join(aq, "..", "..", "exemplos", "personagens")]:
        a = os.path.join(d, nome.lower() + ".json")
        if os.path.exists(a): return {**json.load(open(a, encoding="utf-8")), **muda}
    raise SystemExit(f'Não achei o personagem guardado "{nome}".')
class Filme:
    def __init__(s, nome="filme", formato="vertical", fps=24, pasta=None, legenda=True, cores=None, fonte="Anton"):
        s.partes = PARTES_COR[0]; s.nome, s.formato, s.fps = nome, formato, fps; s.W, s.H = TAM[formato]; s.cenas = []; s.V = []; s.pasta = os.path.abspath(pasta or os.path.dirname(os.path.abspath(sys.argv[0])) or "."); s.leg = legenda; s.fonte = fonte; s.textos = []; s.cores = cores or {}; s.musicas = []; s.sons = []; s.pronto = False; s.narra = []
    def falas(s, L):
        """[(quem, texto[, jeito])] na ordem. Com o áudio já ouvido (audio/tempos.json), usa o tempo real de cada palavra."""
        s.V = carrega_falas(L, s.pasta); return s.V
    def cena(s, nome="", clima="dia", **k): c = Cena(s, nome, clima, **k); s.cenas.append(c); return c
    def texto(s, txt, t, dur=2.0, estilo="titulo", cor_="#ffffff", y=None): s.textos.append((t, dur, txt, estilo, cor_, y)); return s
    def musica(s, estilo, t=0.0, ate=None, volume=1.0, **k): s.musicas.append(dict(estilo=estilo, t=t, ate=ate, vol=volume, **k)); return s
    def som(s, nome, t, volume=1.0, **k): s.sons.append((t, existe(nome), volume, k)); return s
    def narracao(s, v, t):
        """Voz sem personagem na tela (tempo do filme)."""
        s.narra.append((v, t)); return t + v.dur
    def prepara(s, avisa=None):
        if s.pronto: return s
        t = 0.0
        for c in s.cenas: c._planos(); c.ini = t; t += c.dur
        s.dur = t
        for c in s.cenas: c.prepara(avisa)
        s.pronto = True; return s
    def onde(s, tf):
        for c in s.cenas:
            if tf < c.ini + c.dur - 1e-6: return c, max(0.0, tf - c.ini)
        c = s.cenas[-1]; return c, c.dur - 1e-4
PARTES_COR = [False]   # estudio.py quadros --partes
class Plano:
    def __init__(s, c, cam, w0, w1, vel, lento, para, k): s.c, s.cam, s.w0, s.w1, s.vel, s.lento, s.para, s.k = c, cam, w0, w1, vel, list(lento), list(para), k
    def monta(s):
        """Tabela tempo do filme <-> tempo do mundo."""
        n = max(4, int((s.w1 - s.w0) * 480)); W = np.linspace(s.w0, s.w1, n + 1); v = np.full(n + 1, float(s.vel))
        for a, b, f in s.lento: r = min(.07, (b - a) * .3); m = np.clip((W - a + r) / r, 0, 1) * np.clip((b + r - W) / r, 0, 1); m = m * m * (3 - 2 * m); v = v * (1 - m) + f * m
        v = np.maximum(v, .012); T = np.r_[0, np.cumsum(np.diff(W) / ((v[1:] + v[:-1]) / 2))]
        for w, d in sorted(s.para):
            if s.w0 <= w <= s.w1: i = np.searchsorted(W, w); tt = np.interp(w, W, T); W = np.r_[W[:i], w, w + 1e-7, W[i:]]; T = np.r_[T[:i], tt, tt + d, T[i:] + d]
        s.W, s.T = W, T; s.dur = float(T[-1]); return s
    def mundo(s, tf): return float(np.interp(tf, s.T, s.W))
    def filme(s, w): return float(np.interp(w, s.W, s.T))
def _forca(L, f):
    """Roda f(a) para cada um num processo (um por núcleo) e devolve os resultados na ordem."""
    import pickle
    if len(L) < 2 or not hasattr(os, "fork") or (os.cpu_count() or 1) < 2: return [f(a) for a in L]
    nc = min(os.cpu_count(), 4); R = [None] * len(L); fila = list(range(len(L))); vai = {}
    def solta(i):
        r, w = os.pipe(); pid = os.fork()
        if pid == 0:
            try:
                os.close(r)
                with os.fdopen(w, "wb") as q: pickle.dump(f(L[i]), q, 4)
                os._exit(0)
            except BaseException: import traceback; traceback.print_exc(); os._exit(1)
        os.close(w); vai[i] = (pid, os.fdopen(r, "rb"))
    while fila or vai:
        while fila and len(vai) < nc: solta(fila.pop(0))
        i = next(iter(vai)); pid, q = vai.pop(i); d = q.read(); q.close(); e = os.waitpid(pid, 0)[1]; R[i] = pickle.loads(d) if d and e == 0 else f(L[i])
    return R
def _atores(L, fim):
    """Pé no chão, cabelo e pano de todo mundo: guardado em disco, e o que falta é calculado ao mesmo tempo."""
    import pickle; cam = os.path.join(os.path.expanduser("~"), ".cache", "estudio-epico", "atores"); os.makedirs(cam, exist_ok=True)
    def poe(a, d): a.__dict__.update(d); a.corr_rt = list(a.P.correntes); a.corr = a.corr_rt or [dict(nome=None)]; a.rt.clear()
    for a in L: a.pes_ = None; a.rt.clear()
    arq = [os.path.join(cam, k + ".pkl") for k in _forca(L, lambda a: a._chave(fim))]; falta = []
    for a, q in zip(L, arq):
        try: poe(a, pickle.load(open(q, "rb"))); os.utime(q)
        except Exception: falta.append((a, q))
    if not falta: return
    def um(x): x[0]._planta(fim); return {k: getattr(x[0], k, None) for k in ("pes_", "t_pes", "hz_pes", "apoio")}
    for (a, _), d in zip(falta, _forca(falta, um)): a.__dict__.update(d); a.rt.clear()
    def dois(x): x[0].prepara(fim); return {k: getattr(x[0], k, None) for k in x[0]._CALC}
    for (a, q), d in zip(falta, _forca(falta, dois)): poe(a, d); tmp = q + f".{os.getpid()}"; pickle.dump(d, open(tmp, "wb"), 4); os.replace(tmp, q)
    V = []
    for x in os.listdir(cam):   # outro processo pode estar mexendo aqui agora
        try: q = os.stat(os.path.join(cam, x)); V.append((q.st_mtime, q.st_size, os.path.join(cam, x)))
        except OSError: pass
    tot = sum(x[1] for x in V)
    for _, z, x in sorted(V):
        if tot <= 6e8: break
        tot -= z
        try: os.remove(x)
        except OSError: pass
class Cena(MU.Cenario):
    def __init__(s, f, nome, clima, chao=0.0, grav=9.8, sem=None, vento=(.5, .2, 0), peso=True, legenda=None, ar=None, sombra_mole=.005, **k):
        s.f, s.nome = f, nome; s.clima = MU.clima(clima, **k); s.clima_nome = clima; s.ambiente = None; s.natureza = False; s.climas = []; s.abertas = []; s.luz_dentro = 1.5; s.chao, s.grav = chao, grav; s.sem = sem if sem is not None else len(f.cenas) + 1; s.atores = []; s.golpes = []; s.fixos = []; s.moveis = []; s.veiculos = []; s.fis = Mundo(chao, grav); s.fx = Fx(chao, grav, s.sem); s.planos = []; s.cam = Cams(s); s.predios = []; s.falas = []; s.peso = peso; s.ve = vento; s.rajadas = []; s.enfeites = []; s.trilha = 0.0; s.luz_fixa = []; s.altura = lambda x, y: 0.0; s.mat_chao = "concreto"; s._ag = None; s.leg = f.leg if legenda is None else legenda; s.ini = 0.0; s.arp = ar; s.sons = []; s.trans = None; s.imgs = []; s.esc_tela = []; s.blocos = []; s.grv = None; s._cx = {}
    # ---- montar
    def ator(s, ficha, pos=(0, 0), olha=None, base="parado"): a = Ator(s, ficha, pos, olha, base); s.atores.append(a); return a
    def fixo(s, m): s.fixos.append(m); return s
    def movel(s, m, f, t0=-1e9, t1=1e9): s.moveis.append((m, f, t0, t1)); return s
    def imagem(s, rgba): s.imgs.append(rgba); return -len(s.imgs)   # camada definida depois
    def _letra(s, le):
        """Letreiro com o texto que a pessoa quiser: "NOME" ou ("NOME", cor da letra, cor do fundo)."""
        t, a, b = (le, "#ffffff", "#22304e") if isinstance(le, str) else le; k = s.imagem(RO.texto(t, a, b, "Anton", prop=4.0)); g = RO.texto(t, a, None, "Anton", prop=4.0); s.imagem(g); return k
    def placa(s, txt, p, larg=2.0, alt=.8, g=0.0, cor_="#ffffff", fundo="#22304e", fonte="Anton", luz=0.0):
        """Letreiro com texto."""
        k = s.imagem(RO.texto(txt, cor_, fundo, fonte, prop=larg / alt)); V = np.array([(-1, 0, -1), (1, 0, -1), (1, 0, 1), (-1, 0, 1)], float) * (larg / 2, 0, alt / 2); m = Malha(V, [(0, 1, 2), (0, 2, 3)], r=[(1, 0, k), (0, 0, k), (0, 1, k), (1, 1, k)], c=fundo, mat="pintura", aux=luz); m.n[:] = (0, 1, 0); m.f = m.f[:, ::-1].copy(); cx = caixa((larg + .1, .08, alt + .1), (0, -.05, 0), c="#2a2c32"); R = rz(math.radians(g)); s.fixo(m.move(p, R)); m2 = s.fixos[-1]; m2.r = m.r; s.fixo(cx.move(p, R)); return s
    def predio(s, p=(0, 0), **k): s.predios.append([p, k, None]); s.bloco(p, k.get('larg', 11), k.get('fundo', 8.5), k.get('andares', 3) * k.get('pe', 3.0), k.get('frente', 0), len(s.predios)); return len(s.predios) - 1
    def porta(s, k):
        """A porta da frente do prédio k: .p (no batente), .rua (1,6 m para fora), .dentro (1,9 m para dentro), .n (direção da rua)."""
        from types import SimpleNamespace as NS
        p, q, _ = s.predios[k]; P, n, _x = PR.lugar_porta(p, **{"larg": 11.0, "fundo": 8.5, **{a: b for a, b in q.items() if a in ("larg", "fundo", "frente", "estilo")}}); return NS(p=P, n=n, rua=P + n * 1.6, dentro=P - n * 1.9)
    def entra(s, a, k, t, jeito="andar", ate=None):
        """O ator vai até a porta do prédio k e entra (a porta abre e fecha sozinha). ate=(x, y): continua andando lá dentro. Devolve quando parou; c.passou = instante em que cruzou o batente (bom lugar para cortar)."""
        d = s.porta(k); s._rua1 = True; return s._passa(a, [d.rua, d.dentro], t, jeito, ate)
    def sai(s, a, k, t, jeito="andar", ate=None):
        """De dentro do prédio k para a rua, pela porta."""
        d = s.porta(k); s._rua1 = False; return s._passa(a, [d.dentro, d.rua], t, jeito, ate)
    def _passa(s, a, L, t, jeito, ate):
        for i, q in enumerate(L + ([pos3(ate)] if ate is not None else [])):
            if dist(a.pos(t)[:2], q[:2]) > .25:
                t0 = t; t = a.anda((q[0], q[1]), t, jeito=jeito, curva="lin")
                if i == 1: s.passou = mix(t0, t, 1.6 / 3.5 if s._rua1 else 1.9 / 3.5)
        return t
    def abre_porta(s, k, t0, t1):
        """Deixa a porta do prédio k aberta de t0 a t1 (quem passa por ela já a abre sozinho)."""
        s.abertas.append((k, t0, t1)); return s
    def _caminhos(s, p, k, fim):
        """Trechos andados dentro do prédio, no desenho dele: ali não entra móvel e a divisória ganha vão. Voo e arremesso não contam: esses quebram."""
        R = rz(math.radians(k.get("frente", 0.0))); X, Y = k.get("larg", 11.0) / 2 + .3, k.get("fundo", 8.5) / 2 + .3; L = []; T = np.arange(0, fim, 1 / 15); v = [(e["t"] - .1, e["t1"] + .1) for e in s.fis.ev if e["k"] == "varre"]
        for a in s.atores:
            P = (np.array([a.pos(t) for t in T]) - pos3(p)) @ R; d = np.linalg.norm(np.diff(P, axis=0), axis=1) * 15
            L += [(P[i], P[i + 1]) for i in range(len(T) - 1) if d[i] < 8 and abs(P[i, 0]) < X and abs(P[i, 1]) < Y and not any(x < T[i] < y for x, y in v)]
        return L
    def atravessados(s, fim=None):
        """Quem passa andando por dentro de parede inteira: [(t, ator)]."""
        F = s.fis; R = []
        if not F.malhas: return R
        pt = {d["i"] for d in F.portas}; ok = np.array([F.tipo[i] in ("tijolo", "concreto", "pedra", "metal") and not F.fantasma[i] and i not in pt and not F.solta[F.est[i]] for i in range(len(F.malhas))]); T = np.arange(0, fim or s.fim, 1 / 12)
        for a in s.atores:
            P = np.array([a.pos(t) for t in T]) + [0, 0, 1.0 * a.esc]; u = -9
            for i in range(1, len(T)):
                if not a.visivel(T[i]) or dist(P[i], P[i - 1]) < .02 or T[i] - u < 1.5: continue
                for q in np.linspace(0, 1, 2 + int(dist(P[i], P[i - 1]) / .12)):
                    x = mix(P[i - 1], P[i], q); k = np.where(ok & np.all((F.lo < x) & (F.hi > x), 1))[0]; k = [j for j in k if (F.pl[j][:, :3] @ x + F.pl[j][:, 3]).max() < 0 and (s.grv is None or s.grv.t_sol[j] > T[i] + .2)]
                    if k: R.append((T[i], a)); u = T[i]; break
        return R
    def _portas(s, fim):
        """Quando cada porta abre: só para quem realmente cruza o batente andando (quem é arremessado arrebenta)."""
        T = np.arange(0, fim + 1 / 30, 1 / 30); N_ = {q[2]: i for i, q in enumerate(s.predios)}
        for d in s.fis.portas:
            J = [(a, b, 1.0) for k, a, b in s.abertas if k == N_.get(d["e"])]
            for a in s.atores:
                P = np.array([a.pos(t) for t in T]) - d["c"]; n = P @ d["n"]; u = P @ d["u"]; cr = np.where((n[:-1] * n[1:] <= 0) & (np.abs(n[1:] - n[:-1]) > 1e-4) & (np.abs(u[1:]) < .75) & (np.abs(P[1:, 2] + 1.1) < 1.0))[0]
                for i in cr:
                    if np.linalg.norm(P[i + 1] - P[i]) * 30 > 8: continue
                    j = i
                    while j > 0 and abs(n[j]) < 1.05 and i - j < 75: j -= 1
                    m = i + 1
                    while m < len(T) - 1 and abs(n[m]) < 1.15 and m - i < 75: m += 1
                    J.append((T[j] - .12, T[m], 1.0 if n[i] > 0 else -1.0))
            d["ab"] = J; [s.fx.sons.extend([(a, "porta", d["c"], 0), (b + .42, "bate_porta", d["c"], 0)]) for a, b, _ in J]
    def _gira_portas(s, B, w):
        for d in s.fis.portas:
            x = sum(q * suave(0, 1, (w - a) / .38) * (1 - suave(0, 1, (w - b) / .5)) for a, b, q in d.get("ab", ()) if a < w < b + .5)
            if s.grv is None: B[d["osso"], :3, :3] = np.eye(3)
            if not x: continue
            R = np.eye(4); q = lim(x, -1, 1) * 1.75 * (1 if np.cross(d["u"], -d["n"])[2] > 0 else -1); R[:3, :3] = rz(q); R[:3, 3] = d["dob"] - R[:3, :3] @ d["dob"]; k = d["osso"]; B[k] = np.vstack([B[k, :3] @ R, B[k, 3:]])
    def bloco(s, p, larg, fundo, alt, g=0.0, k=0):
        """Volume que a câmera não atravessa."""
        (larg, fundo) = (fundo, larg) if abs(math.sin(math.radians(g))) > .7 else (larg, fundo); s.blocos.append((np.array([p[0] - larg / 2, p[1] - fundo / 2, -1.0]), np.array([p[0] + larg / 2, p[1] + fundo / 2, alt]), k))
    def carro(s, p, g=0.0, **k): return PR.carro(s.fis, (*p, 0) if len(p) == 2 else p, g, **k)
    def luz(s, p, cor_="#ffc27a", raio=7.0, forca=1.2, ate=1e9):
        """Luz parada do cenário: abajur, poste, vitrine, fogueira."""
        s.luz_fixa.append((*pos3(p), raio, *(np.array(cor(cor_)[:3]) ** 2.2 * forca), ate)); return s
    def poste(s, p, g=0.0, **k):
        n = s.clima.get("noite", 0) > .5; q = pos3((*p, 0) if len(p) == 2 else p); (s.luz(q + rz(math.radians(g)) @ np.array([0, 1.15, k.get("alt", 5.5) - .5]), "#ffc27a", 9.0, 2.4) if n else None); return PR.poste(s.fis, q, g, acesa=n, **k)
    def arvore(s, p, **k): return PR.arvore(s.fis, (*p, 0) if len(p) == 2 else p, **k)
    def muro(s, a, b, **k): return PR.muro(s.fis, a, b, **k)
    def torre(s, p, **k): return PR.torre(s.fis, (*p, 0) if len(p) == 2 else p, **k)
    def objeto(s, malhas, p=(0, 0, 0), g=0.0, **k): return PR.objeto(s.fis, malhas if isinstance(malhas, list) else [malhas], p, g, **k)
    def modelo(s, arquivo, p=(0, 0, 0), g=0.0, alt=None, solta=False, quebra=False, mat="liso", **k):
        """Modelo 3D de fora (GLB, GLTF, FBX, OBJ, STL ou .blend). alt = altura em metros. solta: objeto que voa quando leva pancada; quebra: entra na física parado."""
        from .blender import importa
        m = importa(os.path.join(s.f.pasta, arquivo) if not os.path.isabs(arquivo) else arquivo, alt, mat)
        if solta or quebra: return s.objeto(m, p if len(p) == 3 else (*p, 0), g, solta=solta, fixa=not solta, nome=os.path.basename(arquivo), **k)
        s.fixo(m.move(p if len(p) == 3 else (*p, 0), rz(math.radians(g)))); return m
    def espada(s, a, c=None, c2=None, t0=-9, t1=1e9, comp=None, mao="D", brilho=None, modelo="espada_aurora", luz=None):
        """Espada na mão. modelo: "espada_aurora", "espadao_trovao", um .sculta seu (lâmina em +Z, punho na origem) ou "simples"."""
        if modelo == "simples": comp = comp or .95; m = junta(espada(c or "#cfd6e4", c2, comp))
        else: m = SC.modelo(modelo, dict(c1=c, c3=c2, luz=luz)); alto = float(m.v[:, 2].max()); m = m.move(e=(comp or alto) / alto); comp = comp or alto
        (m.pinta(mat="luz", aux=.35) if brilho else None); k = 1 if mao == "D" else -1; a.leva(m, mao, t0, t1, rx(0) @ base_z((k * .25, 1, .15)) , (k * .07, .0, 0)); a.lamina = comp; return m
    def veiculo(s, nome, pontos, escala=1.0, cores=None, t0=-1e9, t1=1e9, **k):
        """Moto, drone ou modelo seu andando: pontos = [(segundo, (x, y[, z]))]. empina=[(graus, t0, t1)] levanta a frente; olha=(x, y) fixa o rumo (drone). Peças roda* e helice* giram sozinhas."""
        from .veiculo import Veiculo
        v = Veiculo(s, nome, pontos, escala, cores, t0, t1, **k); s.veiculos.append(v); return v
    def sculta(s, nome, p=(0, 0, 0), g=0.0, escala=1.0, cores=None, solta=False, quebra=False, **k):
        """Modelo do Sculta no cenário (pronto ou o seu .sculta). cores: dict(c1=, c2=, c3=, luz=). solta: voa quando leva pancada; quebra: entra na física parado."""
        m = SC.modelo(nome, cores, escala); p = p if len(p) == 3 else (*p, 0)
        if solta or quebra: return s.objeto(m, p, g, solta=solta, fixa=not solta, nome=nome, **k)
        s.fixo(m.move(p, rz(math.radians(g)))); return m
    # ---- acontecimentos que mexem em tudo
    def atravessa(s, a, t0, t1, raio=.62, forca=.7):
        """O corpo do ator abre caminho pela construção entre t0 e t1."""
        s.fis.atravessa(lambda t: a.peito(t), t0, t1, raio, forca); return s
    def quebra(s, t, p, d=(0, 1, 0), raio=1.0, forca=9.0, vidros=None): s.fis.golpe(t, p, d, raio, forca, vidros if vidros is not None else raio * 2.2); s.fx.tremor(t, p, .25 * raio + forca * .03); return s
    def explode(s, t, p, raio=2.5, forca=None, cor_="laranja", **k): s.fis.explode(t, p, raio, forca or 7 + raio * 2.6); s.fx.explosao(t, p, raio, cor_, **k); return s
    def derruba(s, k, t, lado=None, parte=.8):
        s.fis.ev.append(dict(k="derruba", t=t, est=("p", k), lado=None if lado is None else norm(pos3(lado)), q=parte)); s.fx.tremor(t, (*s.predios[k][0][:2], 1), .5)
        if parte >= 1:   # desaba andar por andar: as lajes vão cedendo enquanto o resto desce em cima delas
            o = s.predios[k][1]; pe = o.get("pe", 3.0); g = np.random.default_rng(k + 5)
            for i in range(1, o.get("andares", 3) + 1): s.fis.ev.append(dict(k="racha", t=t + .38 + .24 * i, est=("p", k), z=(i * pe - .4, i * pe + pe - .2), d=g.uniform(0, 2.7, 3)))
            s.fis.ev.append(dict(k="racha", t=t + .9 + .24 * o.get("andares", 3), est=("p", k), z=(-1, 1e3), d=g.uniform(0, 2.7, 3), miudo=.22))
        return s
    def cratera(s, t, p, raio=1.8, brilho=0.0, quebra=True): s.fx.cratera(t, p, raio, brilho, cor_=s.mat_chao if s.mat_chao in POEIRA else "concreto"); (s.fis.golpe(t, pos3(p) + [0, 0, .3], (0, 0, 1), raio * 1.1, 6 + raio, raio * 3) if quebra else None); return s
    def rajada_energia(s, a, alvo, t0, t1, cor_="azul", raio=.5, maos="duas", destroi=True, alcance=None, forca=1.0):
        """Feixe saindo das mãos do ator até o alvo (ator, ponto ou função)."""
        ori = (lambda t: (a.osso("maoD", t, d=(.09, 0, 0)) + a.osso("maoE", t, d=(-.09, 0, 0))) / 2 + a.frente(t) * .12 * a.esc) if maos == "duas" else (lambda t: a.osso("maoD", t, d=(.12, 0, 0))); al = (lambda t: alvo.peito(t)) if isinstance(alvo, Ator) else alvo if callable(alvo) else (lambda t, p=pos3(alvo): p); ate = al if alcance is None else (lambda t: ori(t) + norm(al(t) - ori(t)) * alcance); s.fx.feixe(t0, t1, ori, ate, raio, cor_, forca); (s.fis.raio(ori, ate, t0 + .05, t1, raio * 1.5, 15 * forca) if destroi else None); return s
    def vento(s, t, p=None):
        v = np.asarray(s.ve, float) * (1 + .5 * ruido1(t * .7, 3))
        for t0, d, p0, r, f in s.rajadas:
            if t0 <= t < t0 + d * 3: e = math.exp(-(t - t0) / d); D = (np.zeros(3) if p is None else np.asarray(p) - p0); l = np.linalg.norm(D); v = v + (D / l if l > .01 else 0) * f * e * math.exp(-l / max(r, .1))
        for g in s.golpes:
            if g["fx"] and 0 <= t - g["t"] < .5 and g["forca"] >= 5 and p is not None: D = np.asarray(p) - g["p"]; l = np.linalg.norm(D); v = v + D / max(l, .2) * g["forca"] * 1.1 * math.exp(-(t - g["t"]) * 9) * math.exp(-l / 3)
        return v
    def rajada(s, t, p, raio=6.0, forca=14.0, dur=.35): s.rajadas.append((t, dur, pos3(p), raio, forca)); return s
    def fala(s, a, v, t, olha=None, gesto=None, rosto=None):
        """O ator fala a linha v no tempo t do mundo. Devolve quando termina."""
        s.falas.append([a, v, t, None]); v.quem_ator = a; a.falas.append((t, t + v.dur, v)); a.adic.append(lambda u: v.corpo(u - t))
        if olha is not None: a.olha(olha, t - .15)
        if rosto or v.cara: a.rosto(rosto or v.cara, t - .1, .18)
        g = gesto if gesto is not None else v.gesto
        if not g and a._nome_base(t) in ("luta", "guarda", "guarda_vilao"): a.posa("guarda_baixa", t - .12, v.dur + .2, .2, .25, ("me", "md", "ce", "cd", "he", "hd", "oe", "od"))   # o punho não tapa a boca
        if g: a.gesto(g, t + .05, max(.7, min(v.dur * .8, 2.2)))
        elif a.real and gesto is None and v.dur > .8 and a._nome_base(t) in ("parado", "espera", "atento", "confiante", "maos_cintura", "neutro", "impaciente"): a.fala_mao(t + .04, v.dur - .05, 5 if (rosto or v.cara or "") in ("raiva", "furia", "grito") else None)   # quem fala mexe as mãos como gente
        return t + v.dur
    def conversa(s, L, t=.4, pausa=.22):
        """[(ator, V[i]), ...]: um fala, os outros olham. Devolve o tempo do fim."""
        at = list({id(a): a for a, *_ in L}.values())
        for a, v, *r in L:
            for o in at:
                if o is not a: o.olha(a, t + .12)
            al = next((o for o in at if o is not a), None); t = s.fala(a, v, t, olha=al, **(r[0] if r else {})) + pausa
        return t - pausa
    def muda_clima(s, t, dur, nome, **k): s.climas.append((t, dur, MU.clima(nome, **k))); return s
    def tela(s, t, dur, **k): s.esc_tela.append((t, dur, k)); return s   # linhas, clarao, impacto, zoom, preto, aberra (tempo do mundo)
    # ---- planos
    def plano(s, cam, ate=None, dur=None, de=None, vel=1.0, lento=(), para=(), foco=None, **k):
        """Próxima câmera. Vai do fim do plano anterior (ou de=) até ate= (tempo do mundo) ou por dur= segundos do mundo.
        lento=[(a, b, 0.2)]: câmera lenta entre a e b; para=[(t, 0.3)]: congela em t por 0,3 s de filme (a câmera continua viva)."""
        w0 = de if de is not None else (s.planos[-1].w1 if s.planos else 0.0); w1 = ate if ate is not None else w0 + (dur or 2.0); 
        if w1 <= w0: raise SystemExit(f'Cena "{s.nome}": o plano {len(s.planos) + 1} termina ({w1:.2f}) antes de começar ({w0:.2f}).')
        p = Plano(s, cam, w0, w1, vel, [lento] if lento and np.isscalar(lento[0]) else lento, [para] if para and np.isscalar(para[0]) else para, dict(k, foco=foco)); s.planos.append(p); return p
    def _planos(s):
        if not s.planos: raise SystemExit(f'A cena "{s.nome}" não tem nenhum plano (c.plano(...)).')
        t = 0.0
        for p in s.planos:
            if s.peso and not p.k.get("seco"):
                for g in s.golpes:
                    if g["fx"] and g["forca"] >= 4 and p.w0 + .02 < g["t"] < p.w1 and not any(abs(g["t"] - w) < .1 for w, _ in p.para): p.para.append((g["t"] + .008, .022 + .011 * g["forca"]))
            p.monta(); p.f0 = t; t += p.dur
        s.dur = t
        for x in s.falas:
            r = s.filme(x[2]); x[3] = r
            if r is None: print(f'AVISO: a fala "{x[1].texto[:40]}" começa em {x[2]:.2f} s da cena "{s.nome}", mas nenhum plano mostra esse momento.')
    def filme(s, w):
        for p in s.planos:
            if p.w0 - 1e-6 <= w <= p.w1 + 1e-6: return p.f0 + p.filme(w)
        return None
    def _p(s, tf):
        for p in s.planos:
            if tf < p.f0 + p.dur - 1e-7: return p
        return s.planos[-1]
    def _t0(s, t): return s._ag[0].w0 if s._ag else 0.0
    def _faixa(s, t): return (s._ag[0].w0, s._ag[0].w1) if s._ag else (0.0, 1.0)
    def _tf(s): return s._ag[1] if s._ag else 0.0
    def _u(s): return lim(s._ag[1] / max(s._ag[0].dur, 1e-3)) if s._ag else 0.0
    # ---- preparar: física, panos, malhas
    def _arruma(s, fim):
        """Põe os enfeites, tirando os que ficariam no caminho de alguém ou na frente da câmera."""
        A = np.array([(*a.pos(t)[:2], max(.3, .3 * a.esc)) for a in s.atores for t in np.arange(0, fim, .12) if a.visivel(t) and a.pos(t)[2] < 2.6] or [(1e6, 1e6, 0)]); Cm = []
        for p in s.planos:
            for u in (.02, .25, .5, .75, .98):
                try: s._ag = (p, u * p.dur); w = p.mundo(u * p.dur); C = p.cam(w); al = [C.alvo] + [a.peito(w) for a in s.atores if a.visivel(w)]; Cm += [(C.p, q) for q in al if dist(q, C.p) < 40 and (q - C.p) @ C.R[:, 1] > .5]
                except Exception: pass
        s._ag = None
        for a in s.atores: a.rt.clear()
        C0 = np.array([c for c, _ in Cm] or [(1e6, 0, 0)]); C1 = np.array([c for _, c in Cm] or [(1e6, 1, 0)]); D = C1 - C0; L2 = np.maximum((D[:, :2] ** 2).sum(1), 1e-6); L = {}; fora = 0
        for e in s.enfeites:
            q, r = e["p"], e["r"]
            if "fio" in e:
                a, b = e["fio"]; k = np.clip(((C0 - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
                if (np.linalg.norm(C0 - a - k[:, None] * (b - a), axis=1) < 5.5).any(): fora += 1; continue
                L.setdefault((int(q[0] // 16), q[1] > 0), []).append(e["m"]); continue
            if not e["fica"]:
                if (np.hypot(A[:, 0] - q[0], A[:, 1] - q[1]) < r + A[:, 2]).any() or (np.hypot(C0[:, 0] - q[0], C0[:, 1] - q[1]) < r + .7).any(): fora += 1; continue
                v = q[:2] - C0[:, :2]; fr = (v * D[:, :2]).sum(1) / np.sqrt(L2); dv = np.hypot(v[:, 0], v[:, 1])
                if ((fr > dv * .55) & (((dv < r + 2.6) & (q[2] + e["h"] > C0[:, 2] - 1.4)) | ((dv < 5.0) & (max(2 * r, e["h"]) > dv * .24) & (q[2] + e["h"] > C0[:, 2] - dv * .5)))).any(): fora += 1; continue   # colado na lente
                u = ((q[:2] - C0[:, :2]) * D[:, :2]).sum(1) / L2; d = np.hypot(*(C0[:, :2] + D[:, :2] * u[:, None] - q[:2]).T); z = C0[:, 2] + D[:, 2] * u
                if ((u > .03) & (u < .94) & (d < min(r, .9) + .28) & (z < q[2] + e["h"] + .15)).any(): fora += 1; continue
            if e["solto"]: PR.objeto(s.fis, [e["m"]], e["p"], e["g"], tipo="metal")
            else: L.setdefault((int(q[0] // 16), q[1] > 0), []).append(e["m"])
        [s.fixos.append(junta(x)) for x in L.values()]; s.enfeites = []
    def prepara(s, avisa=None):
        fim = s.fim = max(p.w1 for p in s.planos); F = s.fis; fo = []
        for e in F.ev:
            if e["k"] in ("golpe", "explode"): fo.append((e["p"], e["r"] * 1.15))
            elif e["k"] == "varre": ks = np.linspace(e["t"], e["t1"], max(3, int((e["t1"] - e["t"]) * 60))); P = [e["f"](t) for t in ks]; u = P[0]; fo.append((u, e["r"] * 1.7)); [fo.append((q, e["r"] * 1.7)) or (u := q) for q in P if dist(q, u) > .9]
            elif e["k"] == "feixe": a, b = np.asarray(e["f0"](e["t"]), float), np.asarray(e["f1"]((e["t"] + e["t1"]) / 2), float); n = int(dist(a, b) / .9) + 2; fo += [(a + (b - a) * q, e["r"] * 1.5) for q in np.linspace(0, 1, n)]
        if s.enfeites: s._arruma(fim)
        grande = any(a.esc > 2.5 for a in s.atores); fo = [(c_, r_) for c_, r_ in fo if r_ < 2.9] if grande else fo   # briga de gigante: blocos maiores, sem caco miúdo
        for q in s.predios:
            p, k, _ = q; (k.setdefault("tam", 1.9) if grande else None); L = max(k.get("larg", 11), k.get("fundo", 8.5)) * .8 + 3; perto = [(c, r) for c, r in fo if math.hypot(c[0] - p[0], c[1] - p[1]) < L]; k = dict(k); k["cor_"] = k.pop("cor", k.get("cor_")); k.setdefault("atl", s._atlas()); k.setdefault("luz", 1.0 if s.clima.get("noite", 0) > .3 else 0.0); le = k.get("letreiro"); k["letreiro"] = s._letra(le) if isinstance(le, (str, tuple)) else le; (s.luz(pos3(p) + rz(math.radians(k.get("frente", 0))) @ np.array([0, k.get("fundo", 8.5) / 2 + 1.0, 2.5]), "#ffc88a", 6.5, 1.5, min([e["t"] + .5 for e in F.ev if e["k"] == "derruba" and e["est"] == ("p", s.predios.index(q))] or [1e9])) if k["luz"] > .5 else None); q[2] = PR.predio(F, p, cam=s._caminhos(p, k, fim), focos=perto[:60], sem=k.pop("sem", s.sem + len(fo) % 7), **k)
        if F.malhas: F.lo = np.array([q.min(0) for q in F.pts]); F.hi = np.array([q.max(0) for q in F.pts])
        for e in F.ev:
            if e["k"] in ("derruba", "racha") and isinstance(e["est"], tuple): e["est"] = s.predios[e["est"][1]][2]
        if F.ev or F.nest:
            [F.ator(lambda t, a=a: a.pos(t) if a.visivel(t) else np.array([0, 0, -60.0]), .26 * a.esc, 1.0 * a.esc) for a in s.atores if F.nest]   # quem sumiu não segura entulho
        t = time.time(); s.grv = F.simula(fim + .3, avisa=avisa) if F.malhas and F.ev and not os.environ.get("EPICO_SEM_FISICA") else None
        if avisa and s.grv: avisa(f'  física da cena "{s.nome}": {len(F.malhas)} pedaços, {len(s.grv.mv)} se mexeram ({time.time() - t:.1f} s)')
        if s.grv: s.fx.da_fisica(s.grv, list(TIPOS))
        t = time.time(); _atores(s.atores, fim)
        if avisa and s.atores: avisa(f"  atores: {len(s.atores)} ({time.time() - t:.1f} s)")
        if F.portas: s._portas(fim)
        ul = -9.0
        for g in sorted(s.golpes, key=lambda g: g["t"]):
            if isinstance(g["em"], Ator) and g.get("arma"): g["p"] = g["de"].contato(g)
            if not g["fx"]: continue
            s.fx.impacto(g["t"], g["p"], g["dir"], g["forca"])
            if g["de"].esc > 2.5: e = g["de"].esc; s.fx.faiscas(g["t"], g["p"], 70, 4.5 * e, "#ffc46a", -g["dir"], 1.2, (.35, 1.1), 6, .018 * e); s.fx.onda(g["t"], g["p"], 1.6 * e, .9); s.fx.clarao_luz(g["t"], g["p"], "#ffe0a8", 4 * e, 7, .3); s.fx.cacos(g["t"], g["p"], 16, 2.2 * e, "#50545e", -g["dir"], 1.1, (.02 * e, .05 * e), (1.0, 2.0), .1 * e); s.fx.tremor(g["t"], g["p"] * [1, 1, 0], .06 * e)
            if g["forca"] >= 6: s.fx.tela.append((g["t"], .22, dict(linhas=.55, aberra=.02)))
            if g["forca"] >= 8 and g["t"] - ul > 1.0: s.fx.tela.append((g["t"] - .004, .016, dict(impacto=2))); s.fx.tela.append((g["t"] + .0125, .03, dict(clarao=.35))); ul = g["t"]
        for a in s.atores:
            for t0, k, f in a.marcas:
                if k == "passo":
                    if a.esc > 2.5 and a.pos(t0)[2] - s.chao < .5: p_ = a.pos(t0); s.fx.anel_poeira(t0, p_, .18 * a.esc, 1.1 * a.esc, 20, s.mat_chao if s.mat_chao in POEIRA else "concreto", (.10 * a.esc, .30 * a.esc), .42, (.8, 1.8)); s.fx.tremor(t0, p_, .045 * a.esc)
                elif k == "pouso" and a.esc > 2.5: s.fx.anel_poeira(t0, a.pos(t0), .3 * a.esc, 2.4 * a.esc, 60, s.mat_chao if s.mat_chao in POEIRA else "concreto", (.16 * a.esc, .5 * a.esc), .6, (1.2, 2.8)); s.fx.tremor(t0, a.pos(t0), .16 * a.esc)
                elif k == "pouso": s.fx.anel_poeira(t0, a.pos(t0), .2, 3.5 * f, int(12 * f), s.mat_chao if s.mat_chao in POEIRA else "concreto", (.15, .55 * f), .45, (.5, 1.1)); s.fx.tremor(t0, a.pos(t0), .12 * f)
                elif k == "salto": s.fx.poeira(t0, a.pos(t0), 6, .3, 1.6, s.mat_chao if s.mat_chao in POEIRA else "concreto", tam=(.12, .5), a=.4, vida=(.5, 1.0))
                elif k == "tombo" and a.esc > 2.5: s.fx.anel_poeira(t0, a.pos(t0), .5 * a.esc, 2.0 * a.esc, 60, s.mat_chao if s.mat_chao in POEIRA else "concreto", (.18 * a.esc, .5 * a.esc), .6, (1.2, 2.8)); s.fx.tremor(t0, a.pos(t0), .14 * a.esc)
                elif k == "tombo": s.fx.anel_poeira(t0, a.pos(t0), .4, 5, 22, s.mat_chao if s.mat_chao in POEIRA else "concreto", (.25, .9), .55, (.7, 1.6)); s.fx.tremor(t0, a.pos(t0), .35)
                elif k == "arranque": s.fx.poeira(t0, a.pos(t0), 10, .3, 4, s.mat_chao if s.mat_chao in POEIRA else "concreto", d=-a.frente(t0), abre=.5, tam=(.15, .8), a=.5, vida=(.5, 1.1)); s.fx.rastro(t0, t0 + .22, lambda t, a=a: a.peito(t), "branco", .30 * a.esc, .12, 8, .25)
                elif k == "arrasta" and f > .25: s.fx.poeira(t0, a.pos(t0), 8, .3, 2, s.mat_chao if s.mat_chao in POEIRA else "concreto", tam=(.12, .6), a=.45, vida=(.5, 1.2), ao_longo=.25)
            for x in a.aura_:
                if x[2] == "rastro": s.fx.rastro(x[0], x[1] + .3, lambda t, a=a: a.osso("peE", t), a.f.get("energia", "branco"), .07, .35, 16, .6); s.fx.rastro(x[0], x[1] + .3, lambda t, a=a: a.osso("peD", t), a.f.get("energia", "branco"), .07, .35, 16, .6)
                else: s.fx.aura(x[0], x[1], lambda t, a=a: a.pos(t) + [0, 0, .02], a.h, x[2], x[3])
        # malhas: 0 = mundo parado, depois pedaços, atores, objetos
        s.nb = 1; L = []; im = []; s.lote_f = []
        if F.malhas:
            P = []
            for i, m in enumerate(F.malhas): m.b[:] = 0; m.b[:, 0] = s.nb + i if s.grv else 0; P.append(m)
            s.b_fis = s.nb; s.nb += len(F.malhas) if s.grv else 0; est = np.array(F.est)
            pt = {d["i"] for d in F.portas}
            for d in F.portas: d["osso"] = s.b_fis + d["i"]
            if not s.grv:   # sem física: as portas ganham osso próprio, o resto fica parado
                for d in F.portas: d["osso"] = s.nb; P[d["i"]].b[:, 0] = s.nb; s.nb += 1; L.append((P[d["i"]], True))
                P = [m for i, m in enumerate(P) if i not in pt]
            s.cachos = []
            if s.grv:   # em blocos de um cômodo: a câmera desenha só os que enxerga, mesmo depois que voam
                C_ = np.array([q.mean(0) for q in F.pts]); s.raio_p = np.array([np.linalg.norm(q - c_, axis=1).max() for q, c_ in zip(F.pts, C_)]) + .45; ch = np.c_[est, np.floor(C_ / (5.5, 5.5, 5.0))].astype(int); _, gr = np.unique(ch, axis=0, return_inverse=True); gr = np.ravel(gr)
                for k in range(gr.max() + 1): q = np.where(gr == k)[0]; s.cachos.append((len(L), q)); L.append((junta([P[i] for i in q]), True))
            else: L += [(junta([P[i] for i in range(a, min(a + 300, len(P)))]), False) for a in range(0, len(P), 300)]
        L += [(m, False) for m in s.fixos]; lay = 0; s.folhas_, s.fk = [], {}
        for a in s.atores:
            m = a.P.m.copia() if not s.f.partes else HB.colore_boneco(a.P) if a.P.boneco else HB.colore(a.P.m); m.b = (m.b + s.nb).astype("u2"); a.b0 = s.nb; s.nb += a.P.nos; q = m.m == MAT["imagem"]; m.r[q, 2] = lay; a.lay = lay; lay += 0 if a.P.boneco else 2; a.emb = None; em = a.f.get("roupa", {}).get("tronco", {}).get("emblema") or a.P.f.get("emblema"); q = m.m == MAT["pintura"]
            if q.any() and em: m.r[q, 2] = lay; im.append((lay, RO.emblema(em, a.f["roupa"]["tronco"].get("cor_emblema", "#ffffff")))); lay += 1
            L.append((m, True)); a.ult = None
            if a.P.boneco: m.r[m.m == MAT["boneco"], 2] = s._folha(a); a.im = len(L) - 1
            for it in a.itens: m2 = it[0].copia(); m2.b[:] = 0; m2.b[:, 0] = s.nb; L.append((m2, True)); it_b = s.nb; s.nb += 1; a.__dict__.setdefault("it_b", []).append((it_b, it))
        s.b_mov = s.nb
        for m, f, t0, t1 in s.moveis: m2 = m.copia(); m2.b[:] = 0; m2.b[:, 0] = s.nb; s.nb += 1; L.append((m2, True))
        for m, _ in L:
            q = (m.m == MAT["pintura"]) & (m.r[:, 2] < 0)
            if q.any(): m.r[q, 2] = lay + (-m.r[q, 2] - 1)
        im += [(lay + i, x) for i, x in enumerate(s.imgs)]; lay += len(s.imgs)
        # buracos das crateras
        s.b_cr = s.nb
        for t0, p, r, b in s.fx.crat[:8]:
            co = {"asfalto": "#4a4038", "grama": "#6a4a30", "terra": "#7a4a30", "areia": "#b8945a", "neve": "#b8c8d8"}.get(s.mat_chao, "#6a6058"); n, k = 30, 8; V = [(0, 0, -.42 * r)]; g = rng("crat", r, p[0]); h = lambda q: -.42 * r * (1 - q * q) + .03
            for i in range(1, k + 1): q = i / k * 1.28; V += [(math.cos(a) * r * q, math.sin(a) * r * q, min(h(q), -.02) + g.uniform(-.05, .05) * r * (i < k)) for a in np.linspace(0, 2 * PI, n, endpoint=False)]
            Fc = [(0, 1 + j, 1 + (j + 1) % n) for j in range(n)] + [t for i in range(k - 1) for j in range(n) for t in ((1 + i * n + j, 1 + (i + 1) * n + j, 1 + (i + 1) * n + (j + 1) % n), (1 + i * n + j, 1 + (i + 1) * n + (j + 1) % n, 1 + i * n + (j + 1) % n))]; L.append((Malha(V, Fc, c=co, mat="terra", duro=True).move(p), False)); R = []
            for j in range(int(9 + 5 * r)): a = j / int(9 + 5 * r) * 2 * PI + g.uniform(-.1, .1); w = r * g.uniform(.30, .5); R.append(caixa((w, w * g.uniform(.6, 1.0), .14 + .05 * r), chanfro=.01, c=dict(asfalto="#50535c", grama="#6fae4a", areia="#e0c088", terra="#a06844", neve="#eef4fa").get(s.mat_chao, "#9a9894"), mat=s.mat_chao if s.mat_chao in MAT else "concreto").move((math.cos(a) * r * 1.03, math.sin(a) * r * 1.03, .05), rz(a + PI / 2) @ rx(g.uniform(.35, .75)) @ rz(g.uniform(-.3, .3)))); 
            m = junta(R).move(p); m.b[:, 0] = s.nb; L.append((m, True)); s.nb += 1
        s.malhas = L; s.imgs_ = im; s.ncam = lay; return s
    def _folha(s, a):
        """Folha de textura do boneco (personagens iguais dividem a mesma)."""
        k = json.dumps({x: a.f.get(x) for x in ("molde", "cabelo", "roupa", "pele", "cor_olho", "cor_cilio", "pinta", "manequim")}, sort_keys=True, default=str)
        if k not in s.fk: s.fk[k] = len(s.folhas_); s.folhas_.append(BO.folha(a.P))
        return s.fk[k]
    def carrega(s, T):
        T.limpa(); T.folhas(s.folhas_); s.lotes = [T.carrega(m, mv) for m, mv in s.malhas]; [T.imagem(k, x) for k, x in s.imgs_]
        for a in s.atores: a.ult = None
    def ossos(s, w, quem=None, esconde=None, fora=None):
        B = np.zeros((s.nb, 4, 4), "f4"); B[0] = np.eye(4); B[:, 3] = (1, 0, 0, 0)
        if s.grv: k = s.b_fis; B[k:k + s.grv.n, :3] = s.grv.matrizes(w); B[k:k + s.grv.n, 3, 0] = s.grv.visivel(w)
        if s.grv and fora is not None and len(fora): B[s.b_fis + fora, 3, 0] = 0
        if s.fis.portas: s._gira_portas(B, w)
        for a in s.atores:
            vi = a.visivel(w) and a is not esconde; q = slice(a.b0, a.b0 + a.P.nos)
            if vi: B[q, :3] = a.matrizes(w); B[q, 3, 1] = a.brilha(w); B[q, 3, 3] = a.dissolve(w)
            else: B[q, 3, 0] = 0
            for b, (m, osso, t0, t1, R, p) in a.__dict__.get("it_b", []):
                if vi and t0 <= w < t1: Ra, pa = a.esqueleto(w); i = O[osso]; B[b, :3, :3] = Ra[i] @ R * a.esc; B[b, :3, 3] = (pa[i] + Ra[i] @ p) * a.esc
                else: B[b, 3, 0] = 0
        for i, (m, f, t0, t1) in enumerate(s.moveis):
            k = s.b_mov + i
            if t0 <= w < t1: r = f(w); B[k, :3, :3] = np.asarray(r[0]) * (r[2] if len(r) > 2 else 1); B[k, :3, 3] = r[1]
            else: B[k, 3, 0] = 0
        for i, (t0, p, r, b) in enumerate(s.fx.crat[:8]): u = lim((w - t0) / .10); B[s.b_cr + i, 3, 0] = w >= t0; B[s.b_cr + i, 2, 3] = (u - 1) * .3
        return B
    def clima_em(s, w):
        c = s.clima
        for t, d, k in s.climas:
            if w >= t: c = MU.mistura_clima(c, k, suave(0, 1, (w - t) / max(d, 1e-3))) if w < t + d else k
        return c
    def _pela_porta(s, a, p):
        for d in s.fis.portas:
            x, y = (a - d["c"]) @ d["n"], (p - d["c"]) @ d["n"]
            if x * y < 0: q = a + (p - a) * (x / (x - y)) - d["c"]; return abs(q @ d["u"]) < .6 and -1.1 < q[2] < 1.15
        return False
    def _luz_dentro(s, C):
        """Câmera dentro de um prédio: acende o teto da sala, como num set de cinema."""
        for lo, hi, _ in s.blocos:
            if np.all(C.p > lo) and np.all(C.p < hi): m = C.p + (C.alvo - C.p) * .55; return [(m[0], m[1], C.alvo[2] + 1.15, 7.5, *(np.array([1.0, .84, .62]) * s.luz_dentro))]
        return []
    def _desvia(s, C):
        """Nenhuma câmera automática fica atrás ou dentro de um prédio: ela chega mais perto e abre a lente para enquadrar igual."""
        from .tela import Cam as K_
        a, v = C.alvo, C.p - C.alvo; L = np.linalg.norm(v); d = v / max(L, 1e-6); m = L; dv = np.where(np.abs(d) < 1e-6, 1e-6, d)
        for lo, hi, _ in s.blocos:
            lo, hi = lo - .25, hi + .25; t0, t1 = (lo - a) / dv, (hi - a) / dv; en, sa = np.minimum(t0, t1).max(), np.maximum(t0, t1).min()
            if np.all(a > lo + .25) and np.all(a < hi - .25) and s._pela_porta(a, C.p): continue   # vê pela porta aberta
            if np.all(a > lo + .25) and np.all(a < hi - .25): m = min(m, max(sa - .55, .8))   # o alvo está dentro: a câmera também fica
            elif en < sa and 0 < en < m: m = max(en, .7)
        if m >= L - 1e-3: return C
        f = math.degrees(2 * math.atan(math.tan(math.radians(C.fov) / 2) * L / m)); return K_(a + d * m, a, min(f, 88))
    def caixas(s, t, fixas=False):
        """Onde está cada pedaço do cenário neste instante (cantos mínimo e máximo), já com o que quebrou e voou. fixas=True: sem o entulho miúdo, que a câmera pode tirar da frente."""
        F = s.fis; k = round(t, 1)
        if k not in s._cx:
            lo, hi = getattr(F, "lo", np.zeros((0, 3))), getattr(F, "hi", np.zeros((0, 3))); ok = np.ones(len(lo), bool); ok[[d["i"] for d in F.portas]] = False; mi = np.zeros(len(lo), bool)
            if len(lo): ms = np.array([bool(F.solta[e]) for e in F.est]); mi = ms & ((hi - lo).max(1) < 2.3); c0 = (lo + hi) / 2
            if s.grv is not None and len(lo): M = s.grv.matrizes(t); c, h = (lo + hi) / 2, (hi - lo) / 2; c = np.einsum("nij,nj->ni", M[:, :, :3], c) + M[:, :, 3]; h = np.einsum("nij,nj->ni", np.abs(M[:, :, :3]), h); ok &= s.grv.visivel(t); lo, hi = c - h, c + h; d0 = np.sort(F.hi - F.lo, axis=1); mi |= (np.linalg.norm(c - c0, axis=1) > .15) & ((d0[:, 2] < 2.6) | (d0[:, 1] < .55) & (d0[:, 2] < 4.5))
            s._cx[k] = (lo[ok], hi[ok], np.where(ok)[0], mi[ok])
        lo, hi, i, mi = s._cx[k]; return (lo[~mi], hi[~mi]) if fixas else (lo, hi)
    def _limpa(s, p):
        """Truque de set de cinema: o entulho solto que fica entre a câmera e quem está em cena sai do quadro, só neste plano e durante o plano inteiro."""
        p.oc = np.zeros(0, int); Q = [a for a in getattr(p.cam, "quem", []) if hasattr(a, "osso")]
        if s.grv is None or not Q or p.k.get("atravessa") or p.k.get("limpa") is False: return
        N = {}; U = np.linspace(.03, .97, 9)
        for u in U:
            tf = p.dur * u; w = p.mundo(tf); s._ag = (p, tf); C = s._crua(p, tf); s.caixas(w); lo, hi, I, mi = s._cx[round(w, 1)]; lo, hi, I = lo[mi], hi[mi], I[mi]
            if not len(lo): continue
            lat = C.R[:, 0]; tapa = np.zeros(len(lo), int); tot = 0
            for a in Q:
                if not a.visivel(w): continue
                c, b, q = a.cabeca(w), a.peito(w), a.osso("quadril", w)
                for x in (c, c + lat * .09, c - lat * .09, b, b + lat * .2, b - lat * .2, (b + q) / 2, q): d = x - C.p; d = np.where(np.abs(d) < 1e-6, 1e-6, d); u0, u1 = (lo - C.p) / d, (hi - C.p) / d; en, sa = np.minimum(u0, u1).max(1), np.maximum(u0, u1).min(1); tapa += (en < sa) & (sa > 0) & (en < .93); tot += 1
            if not tot: continue
            perto = np.linalg.norm(np.clip(C.p, lo, hi) - C.p, axis=1) < .45
            for i in I[(tapa >= 2) | perto]: N[i] = N.get(i, 0) + 1
        p.oc = np.array(sorted(i for i, n in N.items() if n >= 2), int); s._ag = None
    @staticmethod
    def _tapado(q, P, lo, hi):
        """Fração dos pontos P que a câmera em q não enxerga."""
        if not len(lo): return 0.0
        n = 0
        for p in P: d = p - q; d = np.where(np.abs(d) < 1e-6, 1e-6, d); u0, u1 = (lo - q) / d, (hi - q) / d; en, sa = np.minimum(u0, u1).max(1), np.maximum(u0, u1).min(1); n += bool(np.any((en < sa) & (sa > 0) & (en < .94)))
        return n / len(P)
    def _vista(s, p):
        """Entulho na frente de quem está em cena? Gira, sobe ou chega mais perto, uma vez por plano, até a vista ficar limpa."""
        p.aj = (0.0, 1.0, 0.0); Q = [a for a in getattr(p.cam, "quem", []) if hasattr(a, "osso")]
        if s.grv is None or not Q or p.k.get("atravessa"): return
        T = [p.dur * u for u in (.12, .5, .88)]; A = []
        for tf in T:
            w = p.mundo(tf); s._ag = (p, tf); C = p.cam(w); C = s._desvia(C) if s.blocos and not getattr(p.cam, "livre", False) else C; lo, hi = s.caixas(w, p.k.get("limpa") is not False); R = dist(C.p, C.alvo) + 1; k = np.all((lo < C.alvo + R) & (hi > C.alvo - R), 1); A.append((C, [x for a in Q for x in (a.cabeca(w), a.osso("cabeca", w, d=(0, .10, .0)), a.peito(w) + [0, 0, .1 * a.esc])], lo[k] - .03, hi[k] + .03))
        def nota(an, es, so):
            n = 0.0
            for C, P, lo, hi in A: q = C.alvo + rz(math.radians(an)) @ (C.p - C.alvo) * es + [0, 0, so]; n += 1.6 if len(lo) and np.any(np.all((q > lo - .1) & (q < hi + .1), 1)) else s._tapado(q, P, lo, hi)
            return n / len(A)
        if nota(0, 1, 0) < .25: return
        V = sorted(((nota(an, es, so) * 3 + abs(an) / 90 + (1 - es) * .8 + so * .5, (an, es, so)) for an in (0, 20, -20, 40, -40, 65, -65, 95, -95) for es in (1, .78, .58, .42) for so in (0, .3, .7, 1.5)), key=lambda x: x[0]); p.aj = tuple(map(float, V[0][1]))
    def _crua(s, p, tf):
        """A câmera do plano sem tremida."""
        s._ag = (p, tf); C = p.cam(p.mundo(tf))
        if s.blocos and not getattr(p.cam, "livre", False) and not p.k.get("atravessa"): C = s._desvia(C)
        if p.aj != (0.0, 1.0, 0.0): from .tela import Cam as K_; an, es, so = p.aj; C = K_(C.alvo + rz(math.radians(an)) @ (C.p - C.alvo) * es + [0, 0, so], C.alvo, min(85, math.degrees(2 * math.atan(math.tan(math.radians(C.fov) / 2) / es))))
        return C
    def camera(s, p, tf):
        """Câmera do plano p em tf (segundos de filme dentro do plano), já com a tremida dos impactos."""
        s._ag = (p, tf); w = p.mundo(tf); C = p.cam(w); T = 0.0
        for t, q, f in s.fx.treme:
            if 0 <= w - t < 1.2: T += f * math.exp(-(w - t) * 6.5) / (1 + dist(C.p, q) / 14)
        if s.blocos and not getattr(p.cam, "livre", False) and not p.k.get("atravessa"): C = s._desvia(C)
        if not hasattr(p, "aj"): s._vista(p); s._limpa(p); s._ag = (p, tf)
        if p.aj != (0.0, 1.0, 0.0): from .tela import Cam as K_; an, es, so = p.aj; C = K_(C.alvo + rz(math.radians(an)) @ (C.p - C.alvo) * es + [0, 0, so], C.alvo, min(85, math.degrees(2 * math.atan(math.tan(math.radians(C.fov) / 2) / es))))
        T = min(T, 1.6) * p.k.get("treme", 1.0)
        if T > .01: k = tf * 15; D = min(dist(C.p, C.alvo), 14); j = np.array([ruido1(k, 1), ruido1(k, 2), ruido1(k, 3)]); from .tela import Cam as K_; fv = C.fov; C = K_(C.p + j * .035 * T, C.alvo + C.R[:, 0] * ruido1(k, 4) * .030 * T * D ** .9 + C.R[:, 2] * ruido1(k, 5) * .036 * T * D ** .9, fv, 0.0); C.R = C.R @ ry(.018 * T * ruido1(k * .8, 6))
        return C
    def _enxuga(s, T, w):
        """Onde está agora cada bloco de prédio e entulho: o que ficou fora do quadro não é desenhado."""
        if not s.grv or not getattr(s, "cachos", None): return
        M = s.grv.matrizes(w); P = np.einsum("nab,nb->na", M[:, :, :3], s.grv.C.astype(float)) + M[:, :, 3]; vi = s.grv.visivel(w); r = s.raio_p[:, None]; lo, hi = P - r, P + r
        for k, q in s.cachos:
            l = s.lotes[k]; q = q[vi[q]]; l["vis"] = len(q) > 0; l["movel"] = False
            if len(q): a, b = lo[q].min(0), hi[q].max(0); l["c"] = (a + b) / 2; l["r"] = float(np.linalg.norm(b - a) / 2) + .5
    def desenha(s, T, tf, q=0, sub=None, limpo=False):
        """Um quadro da cena em tf (segundos de filme desde o começo da cena)."""
        p = s._p(tf); tl = lim(tf - p.f0, 0, p.dur); w = p.mundo(tl); esc = getattr(p.cam, "esconde", None); cam = s.camera(p, tl); cam.asp = T.W / T.H; cl = dict(s.clima_em(w)); ff = s.f.fps
        s._enxuga(T, w)
        for a in s.atores:
            if not a.visivel(w): continue
            c = a.cabeca(w); X = cam.tela(c)
            if X[2] < .15 or X[2] > 38 or abs(X[0] - .5) > .5 + .4 / X[2] + .1 or abs(X[1] - .5) > .5 + .4 / X[2] + .1: continue
            b = None
            for at, v, t0, r in s.falas:
                if at is a and r is not None and r - .05 <= tf < r + v.dur + .1: b = v.boca(tf - r + .045)
            e = a.expressao(w, b); k = repr([(x, np.round(y, 2)) for x, y in e.items()])
            if a.P.boneco:
                if k != a.ult: a.ult = k; T.muda(s.lotes[a.im], 0, *a.P.rosto(e, w))
            elif k != a.ult: a.ult = k; im, gl = RO.rosto(dict(a.f.get("rosto", {}), pele=a.f.get("pele", "pele2"), cor_cabelo=(a.f.get("cabelo") or {}).get("cor")), e, w); T.imagem(a.lay, im); tem = gl is not None; (T.imagem(a.lay + 1, gl if tem else im * 0) if tem or getattr(a, "tg", True) else None); a.tg = tem
        lz = s.fx.luz_em(w); d = lambda x: dist(x[:3], cam.p); lz = sorted(lz, key=lambda x: d(x) - x[3] * 2)[:12]; lz += s._luz_dentro(cam) if s.blocos else []; lz += [x[:7] for x in sorted((x for x in s.luz_fixa if w < x[7] and d(x) < 60), key=lambda x: d(x) - (4 if (np.array(x[:3]) - cam.p) @ cam.R[:, 1] > 0 else 0))[:min(8, 16 - len(lz))]]; memo = {}
        def estado(t):
            t = lim(t, 0, p.dur); u = p.mundo(t)
            if t not in memo: memo[t] = (s.ossos(u, esconde=esc, fora=getattr(p, "oc", None)), s.camera(p, t), lz)
            return memo[t]
        fx = s.fx.em(w); ar = s.arp or cl.get("ar")
        if ar:
            for n in ([ar] if isinstance(ar, str) else ar): fx = np.concatenate([fx, s.fx.ar(n, w, cam, vento=s.vento(w))])
        tl_ = p.filme(w); cla = [(tl_ - p.filme(t0), v_) for t0, dd, K in s.fx.tela + s.esc_tela if "clarao" in K and t0 <= w < t0 + max(dd, .2) for v_ in (K["clarao"],)]; e = s.fx.escreve_tela(w); [e.update({k: v}) for t0, dd, K in s.esc_tela if t0 <= w < t0 + dd for k, v in K.items()]; e.pop("clarao", 0); e.update(clarao=max(v_ * (1 - q_ / .13) for q_, v_ in cla)) if any(q_ < .13 for q_, _ in cla) else None; e["crateras"] = [(q_[0], q_[1], r, b * math.exp(-(w - t0) * .5)) for t0, q_, r, b in s.fx.crat[:8] if w >= t0]; e["ondas"] = [(q_, R * FACIL["sai"](lim((w - t0) / dd)), f * (1 - (w - t0) / dd)) for t0, dd, q_, R, f in s.fx.ondas if t0 <= w < t0 + dd]
        if "linhas" in e and "centro" not in e: gp = [g for g in s.golpes if abs(w - g["t"]) < .4]; e["centro"] = tuple(lim(x, .1, .9) for x in cam.tela(gp[-1]["p"])[:2]) if gp else (.5, .45)
        if limpo: e = {k: e[k] for k in ("crateras",)}
        if s.f.partes: fx = fx[:0]; ab_ = 0
        if s.trans: a_, b_ = s.trans; e["preto"] = max(e.get("preto", 0), 1 - lim(tf / a_) if a_ else 0, 1 - lim((s.dur - tf) / b_) if b_ else 0)
        fo = p.k.get("foco"); ff_ = 1.0
        if fo is None and hasattr(p.cam, "foco"): fo, ff_ = p.cam.foco, .55   # close: o fundo sai de foco sozinho
        if fo is False: fo = None
        if fo is not None: P_ = fo.cabeca(w) if isinstance(fo, Ator) else fo(w) if callable(fo) else pos3(fo); Df = float((P_ - cam.p) @ cam.R[:, 1]); fo = (Df, ff_ * p.k.get("desfoque", 1.0))
        n = sub or T.sub
        if n >= 4: n = int(lim(math.ceil(s._mexe(p, tl, .5 / ff, T) / (11 * T.H / 1920)), n, 2 * n))   # gesto rápido ganha mais poses no borrão: vira risco liso, não leque
        return T.quadro(tl, estado, cl, fx, e, q=q, abertura=.5 / ff, foco=fo, sub=n, rel=w)
    def _mexe(s, p, tl, ab, T):
        """Quantos pixels o que mais corre na tela anda enquanto o obturador está aberto."""
        t = [lim(tl - ab / 2, 0, p.dur), lim(tl + ab / 2, 0, p.dur)]; w = [p.mundo(x) for x in t]; C = [s.camera(p, x) for x in t]; m = 0.0; W = T.W / T.H
        for c in C: c.asp = W
        def d(a, b):
            x, y = C[0].tela(a), C[1].tela(b)
            if min(x[2], y[2]) < .2 or min(x[0], y[0]) > 1.05 or max(x[0], y[0]) < -.05 or min(x[1], y[1]) > 1.05 or max(x[1], y[1]) < -.05: return 0.0
            return math.hypot((x[0] - y[0]) * T.W, (x[1] - y[1]) * T.H)
        for a in s.atores:
            if a.visivel(w[0]) and a.visivel(w[1]): m = max([m] + [d(a.osso(o, w[0]), a.osso(o, w[1])) for o in ("cabeca", "maoD", "maoE", "peD", "peE", "quadril", "antebracoD", "antebracoE")])
        q = np.asarray(C[0].alvo, float); return max(m, .6 * d(q, q))
    def som(s, nome, t, volume=.6, p=None, **k): s.sons.append((t, existe(nome), volume, dict(k, p=p))); return s   # no tempo do mundo
    def funde(s, abre=.0, fecha=.0): s.trans = (abre, fecha); return s
