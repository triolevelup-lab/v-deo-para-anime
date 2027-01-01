"""Poses, ciclos (andar, correr, voar) e golpes. Uma pose é um vetor de números; mão e pé são ALVOS (o cotovelo e o joelho se resolvem sozinhos).
Eixos do personagem: x = direita dele, y = frente, z = cima. Ângulos em graus.
q (3) desloca a bacia, em pernas | qr bacia, b barriga, t peito, c cabeça: (inclina p/ frente, tomba p/ direita, gira p/ esquerda) | corpo: gira o corpo inteiro (mortal, deitado, voo)
me/md mão esquerda/direita a partir do ombro, em braços (1 = esticado) | ce/cd cotovelo (0 baixo, 90 p/ fora, 180 p/ cima) | he/hd mão (dobra, desvia, gira)
fe/fd pé a partir do lugar de descanso, em pernas | ae/ad pé (ponta p/ baixo, gira p/ fora, dedos) | ke/kd joelho p/ fora | de/dd dedos (indicador, outros, polegar: 0 aberto, 1 fechado) | oe/od ombro (sobe, avança) | ar 0 = pés no chão, 1 = solto no ar"""
from .base import *
CAMPOS = [("q", 3), ("qr", 3), ("b", 3), ("t", 3), ("c", 3), ("me", 3), ("ce", 1), ("he", 3), ("md", 3), ("cd", 1), ("hd", 3), ("fe", 3), ("ae", 3), ("ke", 1), ("fd", 3), ("ad", 3), ("kd", 1), ("de", 3), ("dd", 3), ("oe", 2), ("od", 2), ("corpo", 3), ("ar", 1), ("xe", 3), ("xd", 3), ("ye", 3), ("yd", 3), ("Pe", 6), ("Pd", 6)]   # x = para onde o cotovelo aponta, y = joelho, P = pé (direção e sola): só a captura usa; zero = automático
S, _i = {}, 0
for _n, _k in CAMPOS: S[_n] = slice(_i, _i + _k); _i += _k
NP = _i
def pose(base="neutro", **k):
    X = (np.zeros(NP) if base is None else POSES[base] if isinstance(base, str) else base).copy()
    for n, v in k.items(): X[S[n]] = v
    return X
_TR = [("me", "md"), ("ce", "cd"), ("he", "hd"), ("fe", "fd"), ("ae", "ad"), ("ke", "kd"), ("de", "dd"), ("oe", "od"), ("xe", "xd"), ("ye", "yd"), ("Pe", "Pd")]
def espelha(X):
    Y = X.copy()
    for a, b in _TR: Y[S[a]], Y[S[b]] = X[S[b]], X[S[a]]
    for n in ("me", "md", "fe", "fd", "q", "xe", "xd", "ye", "yd", "Pe", "Pd"): Y[S[n].start] *= -1
    for n in ("Pe", "Pd"): Y[S[n].start + 3] *= -1
    for n in ("qr", "b", "t", "c", "corpo"): Y[S[n].start + 1] *= -1; Y[S[n].start + 2] *= -1
    return Y
PUNHO, MOLE, ABERTA, GARRA, APONTA = (1, 1, 1), (.3, .38, .2), (0.02, .02, 0), (.45, .45, .2), (0, 1, .9)
POSES = {}
def _p(nome, base="neutro", **k): POSES[nome] = pose(base, **k)
_p("neutro", None, me=(-.16, .05, -.95), md=(.16, .05, -.95), ce=10, cd=10, de=MOLE, dd=MOLE, ae=(0, 9, 0), ad=(0, 9, 0), fe=(-.03, 0, 0), fd=(.03, 0, 0), ke=4, kd=4, q=(0, 0, -.008))
_p("confiante", fe=(-.10, .02, 0), fd=(.12, -.03, 0), q=(.03, 0, -.02), qr=(0, 3, 4), t=(-5, -3, -3), c=(-3, 2, 0), me=(-.30, .0, -.80), ce=75, he=(40, 0, 0), md=(.17, .03, -.95))
_p("bracos_cruzados", t=(-4, 0, 0), c=(-2, 0, 0), me=(.36, .48, -.24), ce=42, he=(10, 0, 40), md=(-.34, .42, -.30), cd=42, hd=(10, 0, 40), fe=(-.08, 0, 0), fd=(.08, 0, 0), de=(.5, .5, .3), dd=(.5, .5, .3))
_p("maos_cintura", t=(-4, 0, 0), me=(-.16, .10, -.56), ce=88, he=(-38, 0, 30), md=(.16, .10, -.56), cd=88, hd=(-38, 0, 30), fe=(-.10, 0, 0), fd=(.10, 0, 0), de=(.5, .6, .2), dd=(.5, .6, .2))
_p("triste", b=(7, 0, 0), t=(12, 0, 0), c=(22, 0, 0), me=(-.10, .12, -.94), md=(.10, .12, -.94), oe=(-.5, .4), od=(-.5, .4), q=(0, -.01, -.02))
_p("cansado", qr=(18, 0, 0), b=(12, 0, 0), t=(16, 0, 0), c=(-4, 0, 0), q=(0, -.13, -.16), me=(-.02, .30, -.72), ce=70, md=(.02, .30, -.72), cd=70, he=(-30, 0, 0), hd=(-30, 0, 0), fe=(-.14, .02, 0), fd=(.14, .02, 0), ke=14, kd=14)
_p("guarda", q=(0, -.02, -.12), qr=(6, 0, -24), b=(4, 0, -4), t=(8, 0, -6), c=(-8, 0, 30), fe=(-.10, .24, 0), fd=(.13, -.26, 0), ae=(0, 4, 0), ad=(14, 34, 0), ke=6, kd=22, me=(.05, .60, .12), ce=24, he=(0, 0, 20), md=(-.14, .36, .10), cd=16, hd=(0, 0, 20), de=PUNHO, dd=PUNHO, oe=(.5, .3), od=(.5, .2))
_p("guarda_baixa", "guarda", q=(0, -.04, -.26), qr=(12, 0, -30), fe=(-.20, .36, 0), fd=(.22, -.36, 0), ke=16, kd=34, me=(-.05, .62, -.20), md=(.06, .30, -.34), dd=GARRA, de=GARRA)
_p("guarda_vilao", "confiante", me=(-.34, .16, -.78), md=(.34, .16, -.78), ce=60, cd=60, de=GARRA, dd=GARRA, c=(6, 3, 0), t=(-8, 0, 0), fe=(-.14, .06, 0), fd=(.14, -.06, 0), he=(20, 0, 0), hd=(20, 0, 0))
_p("poder", "neutro", q=(0, -.03, -.24), qr=(6, 0, 0), t=(-12, 0, 0), c=(-14, 0, 0), fe=(-.30, 0, 0), fd=(.30, 0, 0), ae=(0, 26, 0), ad=(0, 26, 0), ke=32, kd=32, me=(-.44, .22, -.46), ce=64, md=(.44, .22, -.46), cd=64, he=(25, 0, 30), hd=(25, 0, 30), de=PUNHO, dd=PUNHO, oe=(.8, 0), od=(.8, 0))
_p("carrega_lado", "guarda_baixa", t=(6, 0, -42), c=(-4, 0, 62), me=(.52, .18, -.34), ce=40, md=(.18, -.02, -.44), cd=70, de=GARRA, dd=GARRA, he=(-35, 0, -40), hd=(-35, 0, 60))
_p("dispara_frente", "guarda_baixa", q=(0, .10, -.24), t=(4, 0, 0), c=(-4, 0, 18), qr=(10, 0, -12), me=(.14, .92, .02), md=(-.14, .92, .02), ce=70, cd=70, he=(-72, 0, 0), hd=(-72, 0, 0), de=ABERTA, dd=ABERTA)
_p("aponta", t=(0, 0, 10), c=(0, 0, 0), md=(.06, .98, .10), cd=30, dd=APONTA, od=(.3, .6), fd=(.05, .10, 0), fe=(-.06, -.08, 0))
_p("ergue_mao", md=(.20, .20, .92), cd=60, dd=ABERTA, c=(-14, 0, 0), t=(-6, 0, 0))
_p("maos_cabeca", me=(-.03, .17, .40), ce=96, he=(38, 0, 20), md=(.03, .17, .40), cd=96, hd=(38, 0, 20), de=(.3, .3, 0), dd=(.3, .3, 0), c=(-4, 0, 0), t=(4, 0, 0), q=(0, -.02, -.06), ke=10, kd=10)
_p("comemora", me=(-.42, .10, .88), md=(.42, .10, .88), ce=70, cd=70, de=PUNHO, dd=PUNHO, t=(-10, 0, 0), c=(-16, 0, 0), fe=(-.10, 0, 0), fd=(.10, 0, 0))
_p("da_ombros", me=(-.42, .36, -.34), md=(.42, .36, -.34), ce=6, cd=6, he=(-30, 0, -70), hd=(-30, 0, -70), de=ABERTA, dd=ABERTA, oe=(1.3, 0), od=(1.3, 0), c=(0, 9, 0))
_p("explica", me=(-.20, .50, -.24), md=(.24, .56, -.10), ce=10, cd=10, he=(-10, 0, -60), hd=(-10, 0, -60), de=(.1, .2, 0), dd=(.1, .2, 0), t=(2, 0, 0))
_p("pensa", md=(-.14, .36, .18), cd=20, hd=(30, 0, 20), dd=(.1, .8, .2), me=(.30, .36, -.36), ce=40, c=(6, 5, 0), de=(.5, .6, .3))
_p("recua_medo", q=(0, -.10, -.10), qr=(-8, 0, 0), t=(6, 0, 0), c=(2, 0, 0), me=(-.14, .56, .08), md=(.14, .56, .08), ce=50, cd=50, he=(-60, 0, 0), hd=(-60, 0, 0), de=ABERTA, dd=ABERTA, fe=(-.08, .18, 0), fd=(.08, -.24, 0), oe=(1, 0), od=(1, 0))
_p("ajoelhado", q=(0, -.06, -.50), qr=(4, 0, 0), t=(6, 0, 0), c=(4, 0, 0), fe=(-.06, .30, 0), fd=(.05, -.50, .03), ad=(62, 0, 0), ke=8, kd=6, me=(-.10, .38, -.66), md=(.10, .20, -.86), ce=40)
_p("pouso", q=(0, -.10, -.58), qr=(30, 0, 0), b=(8, 0, 0), t=(16, 0, 0), c=(-38, 0, 0), fe=(-.20, .34, 0), fd=(.30, -.44, .02), ae=(0, 10, 0), ad=(60, 20, 0), ke=22, kd=30, md=(.06, .20, -.93), cd=40, hd=(0, 0, 40), dd=PUNHO, me=(-.64, -.52, .30), ce=50, de=ABERTA)
_p("agachado", q=(0, -.06, -.52), qr=(26, 0, 0), t=(12, 0, 0), c=(-26, 0, 0), fe=(-.14, .04, 0), fd=(.14, .04, 0), ae=(18, 16, 0), ad=(18, 16, 0), ke=24, kd=24, me=(-.16, .40, -.66), md=(.16, .40, -.66))
_p("impulso", "agachado", q=(0, -.08, -.42), me=(-.34, -.72, -.34), md=(.34, -.72, -.34), c=(-30, 0, 0))
_p("salto", ar=1, q=(0, 0, .02), t=(-8, 0, 0), c=(-16, 0, 0), me=(-.40, .22, .70), md=(.40, .22, .70), ce=50, cd=50, fe=(0, -.06, .02), fd=(0, -.16, .14), ae=(40, 0, 0), ad=(46, 0, 0), de=ABERTA, dd=ABERTA)
_p("no_ar", ar=1, t=(6, 0, 0), c=(-4, 0, 0), me=(-.60, .14, .20), md=(.60, .14, .20), ce=60, cd=60, fe=(-.04, .20, .36), fd=(.04, -.10, .18), ae=(25, 0, 0), ad=(35, 0, 0), ke=12, kd=12)
_p("caindo", ar=1, t=(-4, 0, 0), c=(6, 0, 0), me=(-.58, .10, .60), md=(.58, .10, .60), ce=80, cd=80, fe=(-.08, .10, .14), fd=(.08, -.16, .24), ae=(20, 0, 0), ad=(30, 0, 0), de=ABERTA, dd=ABERTA)
_p("flutua", ar=1, t=(-4, 0, 0), c=(6, 0, 0), me=(-.34, .12, -.80), md=(.34, .12, -.80), ce=50, cd=50, fe=(-.02, .03, .02), fd=(.03, -.10, .10), ae=(48, 0, 0), ad=(56, 0, 0), ke=5, kd=10)
_p("voo", ar=1, corpo=(76, 0, 0), c=(-58, 0, 0), t=(-10, 0, 0), me=(-.12, .10, .97), md=(.18, -.10, -.94), ce=60, cd=30, de=PUNHO, dd=PUNHO, fe=(.02, -.04, .0), fd=(-.02, -.10, .06), ae=(62, 0, 0), ad=(62, 0, 0))
_p("voo_rapido", "voo", corpo=(84, 0, 0), me=(-.20, -.26, -.90), md=(.20, -.26, -.90), c=(-62, 0, 0), de=ABERTA, dd=ABERTA)
_p("arremesso", ar=1, qr=(14, 0, 0), b=(10, 0, 0), t=(12, 0, 0), c=(18, 0, 0), me=(-.28, .74, .30), md=(.28, .74, .20), ce=60, cd=60, fe=(-.05, .58, .34), fd=(.06, .46, .22), ae=(30, 0, 0), ad=(20, 0, 0), de=ABERTA, dd=ABERTA)   # dobrado: barriga atrás, braços e pernas ficam
_p("arremesso_aberto", ar=1, t=(-22, 0, 0), b=(-10, 0, 0), c=(-26, 0, 0), me=(-.66, -.30, .52), md=(.70, -.20, .44), ce=70, cd=70, fe=(-.16, -.12, .10), fd=(.14, .20, .18), ae=(30, 0, 0), ad=(36, 0, 0), de=ABERTA, dd=ABERTA)
_p("deitado", ar=1, corpo=(-88, 0, 0), q=(0, 0, -.97), t=(2, 0, 0), c=(4, 0, 18), me=(-.72, -.10, -.50), md=(.60, -.10, .46), ce=60, cd=60, fe=(-.10, .02, .0), fd=(.12, .22, .22), ae=(38, 20, 0), ad=(20, 24, 0), de=MOLE, dd=MOLE)
_p("brucos", ar=1, corpo=(88, 0, 0), q=(0, 0, -.97), c=(-24, 0, 40), me=(-.50, .20, .56), md=(.44, .24, .60), ce=90, cd=90, fe=(-.08, .02, 0), fd=(.10, .0, .08), ae=(58, 0, 0), ad=(58, 0, 0))
_p("levanta1", ar=1, corpo=(56, 0, 0), q=(0, .0, -.72), t=(6, 0, 0), c=(-30, 0, 0), me=(-.10, .70, .02), md=(.10, .66, .0), ce=70, cd=70, he=(-60, 0, 0), hd=(-60, 0, 0), fe=(-.06, .40, .30), fd=(.06, -.06, .04), ae=(10, 0, 0), ad=(50, 0, 0), de=ABERTA, dd=ABERTA)
_p("sentado", q=(0, -.10, -.52), fe=(-.02, .46, 0), fd=(.02, .46, 0), me=(-.06, .52, -.56), md=(.06, .52, -.56), ce=40, cd=40, t=(4, 0, 0), ke=6, kd=6)
_p("cravado", "arremesso_aberto", ar=1, c=(20, 0, 14), t=(4, 0, 0), b=(0, 0, 0), me=(-.80, -.10, .24), md=(.76, -.10, .36), fe=(-.16, .06, .02), fd=(.14, .14, .12))
_p("garganta", "neutro", q=(0, .04, -.04), t=(0, 0, 22), md=(-.02, .94, .30), cd=30, dd=GARRA, hd=(0, 0, 30), c=(0, 0, -14), od=(.4, .8), fe=(-.10, -.16, 0), fd=(.10, .16, 0))
_p("enforcado", ar=1, c=(-26, 0, 0), me=(.10, .36, .30), md=(-.10, .36, .30), ce=50, cd=50, de=GARRA, dd=GARRA, fe=(-.02, -.06, .02), fd=(.04, .10, .14), ae=(50, 0, 0), ad=(50, 0, 0))
# ---- golpes: [(tempo, pose, curva)], instante do contato, parte que acerta, distância ao alvo (m, para 1,75 m), altura do alvo
G0 = POSES["guarda"]; def_ = {}
def _g(nome, ks, bate, arma, dist, alvo="cabeca", **k): def_[nome] = dict(ks=ks, bate=bate, arma=arma, dist=dist, alvo=alvo, **k)
_g("direto", [(0, G0), (.13, pose("guarda", q=(0, -.10, -.15), qr=(4, 0, -38), t=(6, 0, -28), c=(-6, 0, 62), md=(.16, -.16, .06), cd=70, me=(.02, .70, .14)), "suave"), (.205, pose("guarda", q=(0, .16, -.16), qr=(10, 0, 26), b=(4, 0, 12), t=(10, 0, 26), c=(-6, 0, -46), md=(-.10, 1.0, .10), cd=84, hd=(0, 0, 70), od=(.3, 1.2), me=(-.12, .28, .04), ad=(44, 10, 0), fd=(.10, -.34, 0)), "arranca"), (.30, pose("guarda", q=(0, .19, -.17), qr=(11, 0, 30), b=(4, 0, 14), t=(11, 0, 30), c=(-6, 0, -52), md=(-.12, 1.02, .10), cd=84, hd=(0, 0, 70), od=(.3, 1.3), me=(-.12, .24, .0), ad=(48, 10, 0), fd=(.10, -.34, 0)), "sai"), (.55, G0)], .205, "maoD", .86)
_g("jab", [(0, G0), (.07, pose("guarda", t=(8, 0, 2), me=(-.02, .40, .08)), "suave"), (.12, pose("guarda", q=(0, .06, -.12), t=(8, 0, -24), me=(.10, 1.0, .10), ce=80, he=(0, 0, 70), oe=(.3, 1.2), c=(-8, 0, 46)), "arranca"), (.19, pose("guarda", q=(0, .07, -.12), t=(8, 0, -26), me=(.10, 1.0, .10), ce=80, he=(0, 0, 70), oe=(.3, 1.2), c=(-8, 0, 48)), "lin"), (.34, G0)], .12, "maoE", .90)
_g("gancho", [(0, G0), (.16, pose("guarda", q=(.03, -.05, -.22), qr=(8, 8, -44), t=(10, 8, -34), c=(-6, -8, 70), md=(.56, -.20, -.10), cd=96), "suave"), (.24, pose("guarda", q=(-.02, .12, -.14), qr=(6, -6, 38), b=(0, 0, 14), t=(4, -8, 36), c=(-4, 6, -62), md=(-.26, .70, .20), cd=100, hd=(20, 0, 60), od=(.8, .8), ad=(50, -20, 0), me=(-.10, .30, .10)), "arranca"), (.36, pose("guarda", q=(-.03, .13, -.13), qr=(6, -8, 62), b=(0, 0, 18), t=(4, -10, 50), c=(-4, 6, -60), md=(-.66, .42, .16), cd=100, hd=(20, 0, 60), ad=(50, -30, 0), me=(-.10, .30, .10)), "sai"), (.64, G0)], .24, "maoD", .74)
_g("uppercut", [(0, G0), (.17, pose("guarda", q=(.04, -.02, -.40), qr=(22, 6, -34), t=(20, 8, -26), c=(-20, -4, 50), md=(.16, .10, -.66), cd=30, ke=14, kd=30), "suave"), (.25, pose("guarda", q=(0, .14, .04), qr=(-6, -4, 24), b=(-6, 0, 10), t=(-16, -6, 22), c=(-16, 0, -30), md=(-.06, .62, .62), cd=10, hd=(0, 0, 150), od=(1.4, .8), ad=(54, 0, 0), ae=(20, 0, 0), me=(-.16, .26, -.14)), "arranca"), (.40, pose("guarda", q=(0, .15, .07), qr=(-8, -4, 32), b=(-8, 0, 12), t=(-20, -8, 28), c=(-26, 0, -34), md=(-.04, .24, .98), cd=20, hd=(0, 0, 150), od=(1.6, .4), ad=(58, 0, 0), ae=(26, 0, 0), me=(-.20, .16, -.30)), "sai"), (.70, G0)], .25, "maoD", .64, "queixo")
_g("martelo", [(0, G0), (.20, pose("salto", ar=0, q=(0, -.04, .03), t=(-20, 0, 0), b=(-6, 0, 0), c=(-4, 0, 0), me=(-.06, -.10, .96), md=(.06, -.10, .96), ce=70, cd=70, de=PUNHO, dd=PUNHO, fe=(-.08, .12, 0), fd=(.08, -.16, 0), ae=(30, 0, 0), ad=(40, 0, 0)), "suave"), (.29, pose("guarda_baixa", q=(0, .06, -.34), qr=(30, 0, 0), b=(14, 0, 0), t=(26, 0, 0), c=(-30, 0, 0), me=(.10, .80, -.44), md=(-.10, .80, -.44), ce=60, cd=60), "arranca"), (.48, pose("guarda_baixa", q=(0, .06, -.38), qr=(32, 0, 0), b=(14, 0, 0), t=(28, 0, 0), c=(-28, 0, 0), me=(.08, .62, -.68), md=(-.08, .62, -.68), ce=60, cd=60), "sai"), (.85, G0)], .29, "maoD", .72)
_g("chute_alto", [(0, G0), (.17, pose("guarda", q=(-.05, -.04, -.08), qr=(0, -10, -20), t=(4, 6, -20), c=(-4, 0, 50), fd=(.16, .02, .46), ad=(40, 0, 0), kd=40, ae=(0, 30, 0), me=(-.20, .52, .10), md=(.40, .10, -.10)), "suave"), (.26, pose("guarda", q=(-.10, .06, .0), qr=(-14, -40, 64), b=(0, 12, 0), t=(0, 22, -24), c=(0, 16, -30), fd=(-.34, .76, 1.34), ad=(46, 0, 0), kd=70, ae=(26, 80, 0), me=(-.30, .30, .0), md=(.62, -.30, -.30), ce=60, cd=60), "arranca"), (.40, pose("guarda", q=(-.10, .07, .0), qr=(-14, -42, 96), b=(0, 12, 0), t=(0, 22, -20), c=(0, 16, -40), fd=(-.80, .46, 1.16), ad=(46, 0, 0), kd=70, ae=(26, 100, 0), me=(-.30, .30, .0), md=(.62, -.30, -.30), ce=60, cd=60), "sai"), (.72, G0)], .26, "peD", .90)
_g("chute_frontal", [(0, G0), (.16, pose("guarda", q=(0, -.06, -.04), t=(6, 0, -10), fd=(.02, .34, .66), ad=(0, 0, 0), kd=5, c=(-4, 0, 34)), "suave"), (.24, pose("guarda", q=(0, .10, -.02), qr=(-22, 0, 6), t=(10, 0, 0), b=(4, 0, 0), c=(4, 0, 0), fd=(-.02, 1.10, .86), ad=(-10, 0, 0), kd=5, ae=(10, 10, 0), me=(-.26, .30, .06), md=(.36, .0, -.20)), "arranca"), (.38, pose("guarda", q=(0, .12, -.02), qr=(-24, 0, 8), t=(10, 0, 0), b=(4, 0, 0), fd=(-.02, 1.12, .84), ad=(-10, 0, 0), kd=5, ae=(12, 10, 0), me=(-.26, .30, .06), md=(.36, .0, -.20)), "sai"), (.66, G0)], .24, "peD", 1.02, "barriga")
_g("joelhada", [(0, G0), (.13, pose("guarda", me=(-.08, .72, .22), md=(.08, .72, .22), q=(0, -.04, -.10)), "suave"), (.21, pose("guarda", q=(0, .18, .04), qr=(-10, 0, 10), t=(14, 0, 0), c=(-10, 0, 0), fd=(-.02, .26, .72), ad=(50, 0, 0), me=(-.06, .46, -.08), md=(.06, .46, -.08), ae=(34, 0, 0)), "arranca"), (.34, pose("guarda", q=(0, .19, .05), qr=(-12, 0, 10), t=(14, 0, 0), fd=(-.02, .28, .76), ad=(50, 0, 0), me=(-.06, .44, -.10), md=(.06, .44, -.10), ae=(36, 0, 0)), "sai"), (.6, G0)], .21, "joelhoD", .46, "barriga")
_g("giratorio", [(0, G0), (.16, pose("guarda", q=(0, -.02, -.20), qr=(8, 0, 70), t=(6, 0, 50), c=(0, 0, 30), md=(-.3, .4, .0), me=(.3, .3, 0)), "suave"), (.30, pose("guarda", ar=0, q=(0, .04, .02), corpo=(0, 0, 200), qr=(-10, 34, 0), t=(0, -16, 0), c=(0, -10, 60), fd=(.10, -.86, .98), ad=(-4, 0, 0), kd=20, fe=(0, 0, 0), ae=(30, 0, 0), me=(-.5, .2, 0), md=(.5, .2, -.1)), "entra"), (.42, pose("guarda", corpo=(0, 0, 290), q=(0, .02, .0), qr=(-4, 20, 0), fd=(.30, -.60, .60), fe=(0, 0, 0), me=(-.5, .2, 0), md=(.5, .2, -.1)), "sai"), (.70, pose("guarda", corpo=(0, 0, 360)))], .30, "peD", .95, "peito")
_g("voadora", [(0, pose("no_ar")), (.10, pose("no_ar", fd=(.0, .2, .6), corpo=(-10, 0, 0)), "suave"), (.20, pose("no_ar", corpo=(-46, 0, 0), t=(20, 0, 0), c=(30, 0, 0), fd=(-.02, .30, .0), ad=(-10, 0, 0), fe=(-.04, .20, .46), me=(-.50, .10, -.20), md=(.56, -.10, .10)), "arranca"), (.55, pose("no_ar", corpo=(-46, 0, 0), t=(20, 0, 0), c=(30, 0, 0), fd=(-.02, .30, .0), ad=(-10, 0, 0), fe=(-.04, .20, .46), me=(-.50, .10, -.20), md=(.56, -.10, .10)), "lin"), (.8, POSES["no_ar"])], .20, "peD", .95, "peito", ar=1)
_g("corte", [(0, G0), (.17, pose("guarda_baixa", t=(0, 10, -46), c=(0, -6, 66), md=(.36, -.34, .76), cd=100, me=(.30, .30, .30), dd=PUNHO), "suave"), (.25, pose("guarda_baixa", q=(0, .14, -.28), t=(16, -8, 34), b=(4, 0, 14), c=(-6, 4, -40), md=(-.20, .90, -.10), cd=70, me=(-.50, -.20, .0), dd=PUNHO), "arranca"), (.38, pose("guarda_baixa", q=(0, .15, -.30), t=(18, -10, 52), b=(4, 0, 18), c=(-6, 4, -56), md=(-.72, .30, -.50), cd=60, me=(-.55, -.25, .05), dd=PUNHO), "sai"), (.72, G0)], .25, "maoD", 1.35, "peito")
GOLPES = def_
def toca(ks, t):
    """Sequência de poses no tempo t."""
    if t <= ks[0][0]: return ks[0][1]
    for a, b in zip(ks, ks[1:]):
        if t < b[0]: return mix(a[1], b[1], FACIL[b[2] if len(b) > 2 else "suave"]((t - a[0]) / (b[0] - a[0])))
    return ks[-1][1]
# ---- ciclos
PASSO = dict(andar=1.50, normal=1.50, confiante=1.62, triste=1.15, cansado=1.05, furtivo=1.1, crianca=1.3, pesado=1.5, correr=2.9, trote=2.1, disparada=3.6, ninja=3.6, recuar=.95)   # metros por ciclo de dois passos (perna de 0,8 m)
def ciclo(f, jeito="andar", k=1.0):
    """f: fase 0-1 do ciclo."""
    J = "andar" if jeito in ("normal",) else jeito; corre = J in ("correr", "trote", "disparada", "ninja"); S_ = PASSO.get(J, 1.5) / .8; st = .36 if J in ("disparada", "ninja") else .40 if J == "correr" else .46 if J == "trote" else .60; w = 2 * PI * f; X = pose("neutro"); alt = dict(andar=.10, confiante=.12, triste=.05, cansado=.05, furtivo=.20, crianca=.16, pesado=.15, correr=.52, trote=.30, disparada=.60, ninja=.56, recuar=.10).get(J, .1)
    def pe(u):
        u %= 1; a = st * S_ / 2
        if u < st: y = a - S_ * u; z = 0; q = u / st; p = mix(-16, 0, suave(0, .18, q)) * (.3 if corre else 1) + 46 * suave(.55, 1, q) * (1.2 if corre else 1)
        else: q = (u - st) / (1 - st); y = mix(-a, a, q * q * (3 - 2 * q) * .8 + q * .2) ; z = alt * (math.sin(PI * min(1, q * 1.12)) ** 1.2 if q < .89 else 0) * (1 if not corre else 1 - .35 * q) + (.0 if not corre else .06 * math.sin(PI * q)); p = mix(56 if corre else 46, -16, suave(0, .75, q)) if not corre else mix(70, -6, suave(.25, .95, q))
        return y, max(0, z), p
    for l, d, s in (("e", 0, -1), ("d", .5, 1)): y, z, p = pe(f + d); X[S["f" + l]] = (s * (-.045 if J in ("confiante", "ninja", "disparada") else -.02), y, z); X[S["a" + l]] = (p, 6, 0); X[S["k" + l]] = 3
    o = math.sin(w + PI * (.5 - st)); bal = -math.cos(2 * (w - PI * st)); cs = math.cos(w - PI * st * .0)
    if not corre:
        am = dict(confiante=1.35, triste=.45, cansado=.5, furtivo=.35, crianca=1.6, pesado=1.0).get(J, 1.0) * k; X[S["q"]] = (.022 * math.sin(w) * -1, 0, -.030 + .016 * bal * (1.6 if J in ("crianca", "pesado") else 1)); X[S["qr"]] = (3, 3.2 * math.sin(w), 7 * cs * am); X[S["t"]] = (2, -2.5 * math.sin(w), -11 * cs * am); X[S["c"]] = (-3, 0, 4 * cs * am); a = .40 * am
        for l, s, g in (("e", -1, -1), ("d", 1, 1)): q = cs * g; X[S["m" + l]] = (s * .17, a * q + .04, -.93 + .05 * q * q); X[S["h" + l]] = (8 * q, 0, 0); X[S["c" + l]] = 10
        if J == "confiante": X[S["t"]] += (-8, 0, 0); X[S["qr"]] += (0, 2 * math.sin(w), 0); X[S["me"]][0] = -.24; X[S["md"]][0] = .24
        if J in ("triste", "cansado"): X[S["b"]] += (8, 0, 0); X[S["t"]] += (12, 0, 0); X[S["c"]] += (16, 0, 0)
        if J == "furtivo": X[S["q"]] += (0, 0, -.16); X[S["t"]] += (18, 0, 0); X[S["c"]] += (-12, 0, 0); X[S["me"]] = (-.18, .46, -.28); X[S["md"]] = (.18, .46, -.28); X[S["de"]] = X[S["dd"]] = GARRA
        if J == "pesado": X[S["t"]] += (8, 4 * math.sin(w), 0); X[S["me"]][0] = -.36; X[S["md"]][0] = .36; X[S["fe"]][0] -= .10; X[S["fd"]][0] += .10; X[S["de"]] = X[S["dd"]] = PUNHO
        if J == "recuar": X[S["fe"]][1] *= -1; X[S["fd"]][1] *= -1; X[S["t"]] += (4, 0, 0)
    else:
        v = dict(trote=.6, correr=1.0, disparada=1.25, ninja=1.25)[J]; X[S["q"]] = (0, 0, -.07 + .045 * math.sin(2 * (w - PI * st) - PI / 2 + .5) * v); X[S["qr"]] = (10 * v, 4 * math.sin(w), 15 * cs); X[S["b"]] = (4 * v, 0, 0); X[S["t"]] = (10 * v, -3 * math.sin(w), -26 * cs); X[S["c"]] = (-17 * v, 0, 13 * cs)
        for l, s, g in (("e", -1, -1), ("d", 1, 1)):
            q = cs * g
            if J == "ninja": X[S["m" + l]] = (s * .24, -.82 + .04 * q, -.20); X[S["c" + l]] = 60; X[S["d" + l]] = ABERTA
            else: X[S["m" + l]] = (s * (.16 - .18 * max(0, q)), .16 + .42 * q, -.44 + .34 * max(0, q) - .06 * max(0, -q)); X[S["c" + l]] = 18 + 40 * max(0, -q); X[S["d" + l]] = (.75, .8, .7); X[S["h" + l]] = (0, 0, 20)
    return X
