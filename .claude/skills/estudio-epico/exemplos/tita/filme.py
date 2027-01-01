"""TITÃ: fuga de moto na cidade, espada contra drones e dois robôs gigantes quebrando tudo. Sem fala: ação pura."""
from epico.filme import *
from epico import clipes as CL
from epico.camera import Cam
f = Filme("Titã", "vertical", cores=dict(KAEN="#5be7ff"))
# ---------- elenco: armadura, espadas, moto, drones e robôs foram modelados no Sculta
KAEN = dict(nome="kaen", altura=1.80, corpo="atleta", pele="pele4", energia="#5be7ff", rosto=dict(olho="heroi", cor_olho="#4fd2ff"), cabelo=dict(tipo="espetado", cor="#f2f0ea", ponta="#8fe6ff"),
            roupa=dict(tronco=dict(tipo="colante", cor="#23242e"), pernas=dict(tipo="colante", cor="#23242e"), pes=dict(tipo="bota", cor="#2b2d38")), armadura=dict(modelo="armadura_falcao", cor="#2a4a8f", cor2="#c9d0de", cor3="#e6b13a", luz="#5be7ff"))
TITA = dict(nome="titã", altura=12.5, energia="#3fe9ff", modelo=dict(modelo="robo_tita", cor="#c62f2a", cor2="#e9ebf2", cor3="#f0b429", luz="#3fe9ff"))
VULTO = dict(nome="vulto", altura=13.2, energia="#c04cff", modelo=dict(modelo="robo_tita", cor="#2c2440", cor2="#59506e", cor3="#8f3fd6", luz="#ff3b5c", cor_mao="#201c2c"))
ROXO = dict(c1="#2c2440", c3="#8f3fd6", luz="#ff3b5c")
# ---------- a rua
c = f.cena("rua", "tarde"); c.cidade(vazio=(7, 52), lados=(1, -1))
A = c.predio((14, 13.6), larg=12, andares=4, estilo="tijolo", frente=180); B = c.predio((28.5, 13.8), larg=13, andares=6, estilo="concreto", frente=180); C_ = c.predio((42, 13.6), larg=11, andares=5, estilo="reboco", frente=180)
c.carro((11, 2.7), 90, cor_="#e0a030"); c.carro((19.5, -2.7), -90, cor_="#3fa8d8"); c.carro((31, 2.5), 90, cor_="#d8d4cc"); c.poste((36.5, 5.6))
k, v, h = c.ator(KAEN, (0, 0)), c.ator(VULTO, (20, 0, 60), olha=(0, 0, 60), base="confiante"), c.ator(TITA, (-36, .5), olha=(0, .5))
# 1. a fuga
moto = c.veiculo("moto_raio", [(0, (-52, -1.2)), (1.1, (-38, -1.0)), (1.8, (-27, 2.2)), (2.5, (-16, -2.0)), (3.2, (-5.5, .2)), (3.9, (3.0, 2.0)), (4.6, (6.0, 3.6))], cores=dict(c1="#1f3f86", c3="#e6b13a"), empina=[(26, .05, .9)])
k.monta(moto, 0, 2.98); k.rosto("determinado", 0); c.espada(k, c="#dfe8f6", c2="#e6b13a", luz="#5be7ff", t0=2.95)
# 2. a espada: um corte no ar, dois no chão
m = CL.golpe("corte_alto").m; k.pula((-.4, 0), 3.0, dur=.90, altura=2.4, prepara=.02); k.faz("corte_alto", 3.02, tempo=[(3.02, m["recolhe"] - .2), (3.14, m["recolhe"]), (3.38, m["recolhe"] + .02), (3.46, m["bate"]), (3.85, m["bate"] + .35)], partes=CL.ALTO, anda=False, entra=.10)
k.vira((-9, 0), 4.05, .22); k.base("luta", 4.0); a1, a2 = 4.85, 5.55
p0 = k.pos(3.46) + [1.1, -.1, 1.7]; p1, p2 = np.array([-1.75, .1, 1.35]), np.array([-1.9, -.25, 1.45]); k.golpe("corte", p1, a1, 6, avanca=False, fx=False); k.golpe("corte_alto", p2, a2, 7, avanca=False, fx=False)
fim = [[(3.0, (-10.5, .8, 3.2)), (3.46, p0)], [(3.2, (-12, -2.2, 3.4)), (4.3, (-6, -1.2, 2.6)), (a1, p1)], [(3.2, (-13, 2.6, 3.2)), (4.7, (-8, 1.4, 3.0)), (5.2, (-4.2, .2, 2.2)), (a2, p2)]]
D = [c.veiculo("drone_vespa", [(0, (-60, y, z + 1)), (1.1, (-45, y, z)), (1.8, (-34, y + .8, z)), (2.5, (-22, y - .8, z))] + q, cores=ROXO, escala=1.2, t1=q[-1][0]) for (y, z), q in zip(((.6, 2.9), (-2.4, 3.6), (2.6, 3.3)), fim)]
for d, t, p in ((0, 1.35, (-37.5, 1.2)), (1, 1.95, (-28, -1.8)), (2, 2.5, (-20, 1.9))): c.fx.raio(t, t + .13, lambda u, d=d: D[d].ponto((0, .2, 0), u), lambda u, p=p: np.array([*p, .05]), "vermelho", 2, .05, .06); c.fx.explosao(t + .05, (*p, .3), .9, "laranja"); c.som("feixe", t, .3)
for t, p in ((3.46, p0), (a1, p1), (a2, p2)): c.fx.corte(t, p, (.35, .2, 1), 1.5, "ciano"); c.fx.explosao(t + .05, p, .85, "laranja"); c.fx.cacos(t + .04, p, 24, 8, "#2c2440"); c.fx.faiscas(t, p, 40, 9, "#7fe9ff"); c.fx.onda(t + .04, p, 2.5, .6); c.som("metal", t, .6)
# 3. cai o inimigo
E = 7.0; v.cam_.append((E - .9, E, np.array([20, 0, 60.]), np.array([20, 0, 0.]), "entra", 0)); v.base("agachado", E - .12, .1); v.base("vilao", E + .9, .7); v.marcas.append((E, "pouso", v.esc)); c.cratera(E, (20, 0, 0), 4.2, .6); c.quebra(E + .04, (20, 9.3, 3), (0, 1, 0), 2.6, 9); c.rajada(E, (20, 0, 1), 30, 16, .7); k.vira((20, 0), E + .1, .25); k.olha(lambda u: v.cabeca(u), E); k.rosto("susto", E + .05); v.olha(k, E + .8)
# 4. a marreta e o mortal para trás
M = E + 3.5; v.golpe("martelo", (4.0, 0, .2), M, 9, reage=None); c.cratera(M, (4.0, 0, 0), 3.4, .5); c.fx.explosao(M, (4.0, 0, .3), 1.8, "#c9b8a0"); k.pula((-7.5, 0), M - .42, dur=.95, altura=2.3, giro=-1); k.rosto("raiva", M + .3); k.base("luta", M + .5)
# 5. a chamada, e a voadora de doze metros
R_ = M + 1.3; k.posa("ergue_mao", R_, 2.0, .16, .3); c.fx.relampago(R_ + .45, k.pos(R_) + [0, 0, 2.6], "ciano"); k.aura(R_ + .3, R_ + 2.6, "#5be7ff", 1.0); k.rosto("grito", R_ + .2); V_ = R_ + 2.35; h.some(-8.0); h.aparece(V_ - 1.6)
h.golpe("voadora", v, V_, 9, reage=None); q1 = v.arremessado((12, 2.6, 7), V_ + .02, grav=.9); c.atravessa(v, V_ + .5, q1, 5.2, .9); c.derruba(C_, V_ + 1.5, (1, -.4, 0)); k.rosto("determinado", V_ + .2)
# 6. a troca
L = q1 + .5; v.levanta(L, 2.2); g1 = L + 3.9; h.anda((h.pos(L)[0] + 4, 0), L + .2, jeito="pesado"); h.base("luta", L); v.olha(h, L + 1.4); h.olha(v, L)
v.golpe("direto_longo", h, g1, 6, reage="bloqueia"); h.golpe("gancho_baixo", v, g1 + 1.15, 6); h.golpe("uppercut", v, g1 + 2.3, 6, reage="recua"); g2 = g1 + 3.7; v.golpe("chute_lateral", h, g2, 8, reage=None); q2 = h.arremessado((-9, 2.2, 5), g2 + .02, grav=.9); c.atravessa(h, g2 + .3, q2, 5.0, .9); c.derruba(A, g2 + 1.3, (-1, -.6, 0))
# 7. o espadão
S_ = q2 + .1; h.levanta(S_, 2.0); Z = S_ + 1.5; c.espada(h, modelo="espadao_trovao", t0=Z, comp=1.55, luz="#ffd24a"); c.fx.relampago(Z, h.pos(Z) + [0, 0, 12], "ciano"); h.aura(Z, Z + 4, "#3fe9ff", .45); v.anda((h.pos(Z)[0] + 15, 0), Z - 1.2, jeito="pesado", dur=2.4); X = Z + 2.6
h.golpe("corte_alto", v, X, 10, reage=None); v.posa("arremesso", X + .02, 1.0, .05, .1); PV = v.pos(X); c.fx.corte(X, v.peito(X), (.3, .3, 1), 11, "ciano"); c.fx.explosao(X + .9, PV + [0, 0, 6], 6.5, "laranja"); c.explode(X + .92, PV + [0, 2, 4], 6.0); v.some(X + .98); c.fx.onda(X + .9, PV + [0, 0, 6], 34, 1.5); c.derruba(B, X + 1.2, (0, -1, 0)); c.rajada(X + .9, PV, 50, 18, .9); c.tela(X + .9, .08, clarao=.8)
T = X + 7.6; h.base("parado", X + 2.2, .8); h.vira((-20, -2), X + 2.9); h.posa("ajoelhado", X + 5.0, 4, .7); k.gesto("ergue_mao", X + 6.0, 2.5); k.base("confiante", X - 1, .4); k.rosto("feliz", X + 4.6); k.anda((-3.0, -1.0), X + 2.6, jeito="confiante")
# ---------- câmeras
mp = lambda u: moto.quadro(u)[1]
c.plano(lambda t: (lambda p: Cam(p + [5.2, -1.5, .5], p + [0, 0, .85], 46))(mp(t)), ate=.95); c.plano(lambda t: (lambda p: Cam(p + [-.6, -4.6, .9], p + [-.3, 0, 1.0], 50))(mp(t)), ate=1.75)
c.plano(lambda t: (lambda p: Cam(p + [-5.4, .3, 1.7], p + [5, 0, 1.2], 62))(mp(t)), ate=2.5); c.plano(c.cam.fixa((-3.2, -3.4, .6), lambda u: k.peito(u), 54), ate=3.98, lento=(3.34, 3.56, .18))
c.plano(c.cam.fixa((1.9, -2.7, 1.0), lambda u: k.peito(u) + [-.7, 0, .1], 56), ate=5.18, lento=(a1 - .05, a1 + .12, .25)); c.plano(c.cam.fixa((-2.6, -3.3, .55), lambda u: k.peito(u) + [-.55, 0, .05], 56), ate=a2 + .95, lento=(a2 - .05, a2 + .12, .25))
c.plano(c.cam.fixa((1.5, -7.0, 1.2), lambda u: (20, 0, 6.5) if u < E else (20, 0, 5.5), 66), ate=E + .85); c.plano(c.cam.rosto(k, 24, chega=.12), ate=E + 1.5)
c.plano(c.cam.fixa((-3.6, -.9, .7), lambda u: v.osso("peito", u) + [0, 0, 1.0], 58), ate=M - 1.0); c.plano(c.cam.fixa((-11.5, -4.4, 1.0), lambda u: (1.5, .4, 3.8), 68), ate=M + .85, lento=(M - .05, M + .16, .3))
c.plano(c.cam.heroi(k, 16, fov=40), ate=R_ + 1.15); c.plano(c.cam.fixa((-3.4, -4.6, .5), lambda u: h.peito(u) * .86 + np.array([-9, 0, 4.5]) * .14, 72), ate=V_ - .42)
par = lambda u: (v.peito(u) + h.peito(u)) / 2 * [1, .7, 1]; sul = lambda t, dx, y, z, fov=60, sobe=0.0: c.cam.fixa((par(t)[0] + dx, y, z), lambda u: par(u) * [1, 1, .9] + [0, 0, sobe], fov)
c.plano(c.cam.fixa((v.pos(V_)[0] - 4, -22, 2.4), lambda u: (v.pos(V_)[0] - 2.5, 0, 7.6), 62), ate=V_ + .55, lento=(V_ - .07, V_ + .15, .14)); c.plano(c.cam.fixa((v.pos(V_)[0] + 1, -14, .8), lambda u: v.peito(min(u, q1)) * [1, .8, .5] + [0, 0, 5.2], 64), ate=L + .1)
c.plano(c.cam.fixa((v.pos(L)[0] - 8, -11, .8), lambda u: v.peito(u) * [1, .9, .8] + [0, 0, 2.4], 62), ate=L + 2.0); c.plano(c.cam.heroi(h, 22, fov=48), ate=g1 - .72)
c.plano(sul(g1, -1, -21, 2.0, 62), ate=g1 + .65, lento=(g1 - .05, g1 + .14, .25)); c.plano(c.cam.fixa((par(g1 + 1.1)[0] + 6, -18, 1.6), lambda u: par(u) * [1, 1, .95], 62), ate=g1 + 1.75, lento=(g1 + 1.10, g1 + 1.25, .3)); c.plano(c.cam.fixa((par(g1 + 2.3)[0] - 7, -16, 1.2), lambda u: par(u) * [1, 1, 1] + [0, 0, 1], 64), ate=g1 + 3.0, lento=(g1 + 2.24, g1 + 2.44, .25))
c.plano(sul(g2, -1, -21, 2.0, 62), ate=g2 + .5, lento=(g2 - .06, g2 + .14, .16)); c.plano(c.cam.fixa((h.pos(q2)[0] + 1.5, -16, .8), lambda u: h.peito(u) * [1, .8, .5] + [2.6, 0, 4.6], 62), ate=S_ + .3)
c.plano(c.cam.heroi(h, 20, fov=46), ate=Z + .95); c.plano(c.cam.rosto(h, 24, perto=.55, chega=.2), ate=Z + 1.55); c.plano(c.cam.fixa((PV[0] - 5, -22, 2.0), lambda u: (PV[0] - 3.8, 0, 6.8), 62), ate=X + 1.9, lento=(X - .07, X + .2, .12))
c.plano(c.cam.na_mao(c.cam.fixa((PV[0] - 12, -23, 2.4), (PV[0] + 2, 8, 7), 66)), ate=X + 4.4); c.plano(lambda t: (lambda q, u: Cam(q + [-4.0, -2.3, 1.15 + .5 * u], mix(q + [2.2, 1.0, 2.3], h.peito(t), .22), 60))(k.pos(t), lim((t - X - 4.4) / 3)), ate=T)
c.funde(.2, .6)
# ---------- letras e música
f.prepara(print); F_ = f.cenas[0].filme; f.texto("TITÃ", F_(V_ + .10), 1.5, "titulo", "#ffb52e", y=.20); f.texto("FIM", f.dur - 1.5, 1.5, "titulo", "#ffb52e", y=.22)
f.musica("batalha", 0, F_(E - .5), .8); f.musica("misterio", F_(E - .5), F_(R_ + .4), .8); f.musica("batalha", F_(R_ + .4), F_(Z), 1.2, drop=F_(V_)); f.musica("epica", F_(Z), F_(X + 2.4), 1.35, drop=F_(X)); f.musica("alegre", F_(X + 2.4), None, .75)
