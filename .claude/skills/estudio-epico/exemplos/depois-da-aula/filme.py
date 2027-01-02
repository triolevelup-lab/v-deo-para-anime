"""DEPOIS DA AULA: volta para casa, um inimigo que cai do céu, uma loja atravessada, uma armadura e um prédio no chão. Sem fala."""
from epico.filme import *
from epico.camera import Cam
f = Filme("Depois da aula", "vertical")
# ---------- elenco
KAIO = dict(nome="kaio", molde="rapaz", altura=1.77, corpo="heroi", pele="pele3", energia="#ffb52e", cor_olho="#ff9a1e", cabelo=dict(cor="#2a2030", cor2="#ff7a1e"), roupa=dict(cima=dict(cor="#d8342c"), baixo=dict(cor="#2b2f45"), extras=[dict(tipo="cachecol", cor="#ffcf3a", cor2="#ff8a1e")]), pinta=[dict(tipo="bandeide"), dict(tipo="emblema", forma="raio", cor="#ffcf3a")])
ARMA = dict(KAIO, armadura=dict(modelo="armadura_falcao", cor="#c9262b", cor2="#f2f0ea", cor3="#ffb52e", luz="#ffd24a"))
LIA = dict(nome="lia", molde="longa", altura=1.66, pele="pele1", energia="#5be7ff", cor_olho="#22b8ff", cabelo=dict(cor="#3a6fd8", cor2="#8fe6ff"), roupa=dict(baixo=dict(cor="#33406a"), extras=["fones"]))
VESP = dict(nome="vésper", molde="elegante", altura=1.96, corpo="atleta", pele="#cbbfe6", energia="#a03cff", cor_olho="#ff2f6a", cabelo=dict(cor="#efeaf8", cor2="#a880e8"), roupa=dict(cima=dict(cor="#2a1c40"), baixo=dict(cor="#15121e"), acess=dict(cor="#8a2fd0"), extras=[dict(tipo="capa", cor="#2a1440", cor2="#8a2fd0"), dict(tipo="ombreira", cor="#5a3a8a"), dict(tipo="coroa", cor="#8f6ad8")]), pinta=[dict(tipo="cicatriz", onde="olho"), dict(tipo="faixas", onde="antebraco", cor="#3a2260"), dict(tipo="faixas", onde="punho", cor="#3a2260")])
# ---------- a rua
c = f.cena("rua", "tarde"); c.cidade(vazio=(-9, 21), lados=(1, -1))
A = c.predio((-1.5, 13.2), larg=13, andares=3, estilo="tijolo", frente=180); B = c.predio((13.2, 13.4), larg=11, andares=6, estilo="concreto", frente=180)
c.carro((-6.2, 2.7), 90, cor_="#3fa8d8"); c.carro((9.8, 2.6), 90, cor_="#e0a030"); c.poste((5.9, 5.7)); c.arvore((-8.2, 6.4))
k, l = c.ator(KAIO, (-9.2, .45), olha=(9, .45)), c.ator(LIA, (-9.0, -.5), olha=(9, -.5)); v = c.ator(VESP, (3.6, 0, 40), olha=(-9, 0), base="voo_rapido")
# 1. a volta para casa: ela conta uma história, ele ri
E = 4.3; g0 = E - .35
k.anda((-9.2 + 1.45 * g0, .45), 0, g0, "legal"); l.anda((-9.0 + 1.45 * g0, -.5), 0, g0, "andar"); l.olha(k, .2); l.rosto("feliz", 0); l.gesto("explica", .5, 1.9); k.olha(l, .7); k.rosto("feliz", .5); k.rosto("riso", 1.7); l.rosto("riso", 2.0); l.gesto("comemora", 2.3, .9)
# 2. a queda
ROXA = dict(sol=(-.80, -.17, .46), sol_cor="#ffc79a", sol_forca=1.45, zenite="#17123c", horizonte="#6a4fb0", nuvem="#8f7ad0", nuvem_s="#1f1840", amb="#8f92dc", nevoa="#4f4488", nevoa_dens=.006, molhado=0, noite=.35, raios=.7, ar="energia", rim="#b8c8ff", rim_forca=1.1, cheia_forca=.42)
c.muda_clima(E - 1.1, 1.6, "tempestade", **ROXA); c.fx.relampago(E - .9, (3.6, 2, 0), "roxo"); ceu = lambda u: v.pos(u) + [0, 0, 1]
for a_ in (k, l): a_.olha((3.6, 0, 14), E - .75); a_.rosto("susto", E - .7)
v.cam_.append((E - .7, E, np.array([3.6, 0, 40.]), np.array([3.6, 0, 0.]), "entra", 0)); v.aura(E - .8, E + .8, "#a03cff", 1.3); c.fx.rastro(E - .7, E, ceu, "roxo"); v.base("agachado", E - .1, .08); v.marcas.append((E, "pouso", 2.2)); c.cratera(E, (3.6, 0, 0), 2.5, .5); c.fx.explosao(E, (3.6, 0, .3), 1.3, "roxo"); c.fx.onda(E, (3.6, 0, .2), 11, 1.1); c.rajada(E, (3.6, 0, .5), 15, 15, .6); c.fx.cacos(E, (3.6, 0, .2), 40, 9, "#8f8a90")
for a_, dx in ((k, -.7), (l, -.95)): a_.posa("bracos_cruzados", E + .04, .75, .08, .3); a_.anda(tuple(a_.pos(E)[:2] + [dx, 0]), E + .05, .55, "recuar")
v.base("vilao", E + 1.35, .8); v.olha(k, E + 1.5); v.rosto("maldade", E + 1.2); k.base("luta", E + .9); l.base("guarda_baixa", E + .9); k.olha(v, E + .6); l.olha(v, E + .6); k.rosto("determinado", E + 1.9); l.rosto("medo", E + 1.2)
# 3. ele mira nela; o Kaio entra na frente
b = E + 3.9; v.posa("aponta", E + 2.2, .9, .18, .2); v.olha(l, E + 2.2); pk = l.pos(b)[:2] + [.55, .12]; k.anda(tuple(pk), b - .62, .5, "disparada"); k.vira(v, b - .2, .12); v.olha(k, b - .1)
v.golpe("direto_longo", k, b, 7, reage=None); k.posa("bracos_cruzados", b - .16, .75, .1, .25); k.rosto("furia", b - .1); k.anda(tuple(pk + [-.75, .1]), b + .03, .4, "recuar"); c.fx.onda(b, (*(pk + [.5, 0]), 1.3), 6, .9); c.fx.poeira(b + .05, (*pk, 0), 16, .5, 3, "concreto"); l.anda(tuple(l.pos(b)[:2] + [-1.5, -1.3]), b + .05, .6, "recuar")
# 4. a resposta: dois entram, um não entra, e ele atravessa a loja
h = b + 1.15; k.golpe("jab", v, h, 4); k.golpe("gancho_baixo", v, h + .36, 6, parte="barriga"); k.golpe("chute_alto", v, h + .98, 6, reage=None); v.posa("bracos_cruzados", h + .84, .5, .1, .2); z = h + 2.0; v.rosto("maldade", h + 1.3)
v.golpe("chute_frontal", k, z, 9, reage=None); k.rosto("dor", z); pa = k.arremessado((.6, 25, 3.3), z + .01, grav=.5, ate=.41); c.atravessa(k, z, z + .6, .75, .9); l.rosto("susto", z + .1); l.olha(k, z + .05)
# 5. ela não fica parada
s = z + 1.55; l.rosto("furia", z + .8); c.espada(l, "#dff6ff", "#5be7ff", t0=z + .85, comp=1.05, brilho=1); l.aura(z + .8, s + 1.5, "#5be7ff", .16); v.vira(l, z + .9, .3); v.olha(l, z + .8)
l.golpe("corte", v, s, 5); l.golpe("giratorio", v, s + .8, 6, parte="peito"); w = s + 1.95; v.golpe("cruzado", l, w, 7, reage="recua"); l.base("cansado", w + .9); l.anda((-2.9, -2.0), w + .8, 1.2, "machucado"); l.vira((0, 9), w + 2.1, .3); l.rosto("dor", w)
# 6. lá dentro, ele levanta, e a armadura vem
u = w + .35; k.levanta(u, 1.35); k.rosto("raiva", u + .5); k.rosto("grito", u + 1.5); k.aura(u + .8, u + 2.0, "#ffb52e", 1.3); T = u + 2.0; PK = k.pos(T); k.posa("poder", u + 1.35, .9, .2, .1); k.some(T)
q = c.ator(ARMA, tuple(PK[:2]), olha=(PK[0], -9), base="poder"); q.some(-8.0); q.aparece(T); q.rosto("grito", T); q.rosto("furia", T + .5); q.aura(T - .05, T + 1.3, "#ffb52e", .6); q.aura(T + 1.3, T + 12, "#ffb52e", .14); c.fx.explosao(T, PK + [0, 0, 1.1], .9, "laranja"); c.fx.onda(T, PK + [0, 0, 1.1], 7, 1.0); c.tela(T, .08, clarao=.6); c.rajada(T, PK, 6, 9, .5); q.olha(lambda t: v.peito(t), T + .3); q.base("luta", T + .7, .3)
so = T + 1.25; PZ = np.array([.2, .2]); c.explode(so + .10, (PK[0], 9.1, 1.5), 2.0, cor_="laranja"); q.pula(tuple(PZ), so, .78, 2.5); c.atravessa(q, so, so + .5, .75); pz = so + .78; c.cratera(pz, (*PZ, 0), 1.5); v.anda((3.9, -.1), w + .5, .8, "recuar"); v.vira(q, so + .2, .25); v.olha(q, so); v.rosto("susto", so + .25); l.olha(q, so + .2); l.rosto("surpreso", so + .3)
# 7. a troca
x = pz + 1.25; q.rosto("determinado", pz + .1); v.rosto("raiva", pz + .6); v.base("luta", pz + .3)
q.golpe("direto", v, x, 5, avanca=True, reage=None); v.golpe("direto", q, x, 5, reage=None, avanca=False); pm = (q.peito(x) + v.peito(x)) / 2 + [0, 0, .12]; c.fx.onda(x, pm, 16, 1.5); c.fx.explosao(x, pm, .5, "branco", brilho=3); c.rajada(x, pm, 14, 15, .5); c.quebra(x + .05, (-1.5, 9.1, 2.4), (0, 1, 0), .7, 5, vidros=9); c.quebra(x + .05, (10.5, 9.3, 2.4), (0, 1, 0), .6, 4, vidros=9)
y = x + .85; v.golpe("gancho", q, y, 5, reage="bloqueia"); q.golpe("joelhada", v, y + .5, 6); q.golpe("cruzado", v, y + .95, 6, esq=True); q.golpe("chute_lateral", v, y + 1.55, 6, reage="recua")
# 8. para cima, e para dentro do prédio
up = y + 2.6; q.golpe("uppercut", v, up, 9, reage=None); v.rosto("dor", up); alto = np.array([v.pos(up)[0] + 1.3, .6, 9.5]); v.cam_.append((up + .02, up + .95, v.pos(up), alto, "sai", 0)); v.posa("arremesso", up + .02, 1.3, .06, .1)
q.pula(tuple(alto + [-1.0, -.2, .2]), up + .25, .85, 1.2); m = up + 1.22; q.cam_.append((up + 1.10, m + .30, alto + [-1.0, -.2, .2], alto + [-.9, -.1, .1], "lin", 0)); q.golpe("martelo", v, m, 10, avanca=False, reage=None)
AL = (np.array([12.6, 10.2, 3.6]) - v.pos(m)) / .72 + [0, 0, .5 * 4.9 * .72]; f1 = v.arremessado(AL, m + .01, grav=.5, ate=.72); c.atravessa(v, m + .2, f1 + .1, 1.3, 1.0); c.explode(f1 - .05, tuple(v.pos(f1)), 3.4, cor_="roxo"); c.derruba(B, f1 + .35, None, 1.0); v.some(f1 + .6); q.pula((3.7, -2.6, 0), m + .32, .85, .3); de = m + 1.17; c.cratera(de, (3.7, -2.6, 0), 1.2); fim = f1 + 6.9
q.vira((2.4, -9), de + .1, .4); q.base("confiante", de + .5, .5); q.olha((2.3, -8.3, 1.3), de + .2); q.rosto("serio", de + .2); q.anda((3.1, -5.0), de + 1.0, 2.9, "confiante"); q.rosto("deboche", de + 3.0)
l.anda((2.15, -4.75), fim - 3.2, 1.5, "trote"); l.vira(q, fim - 1.7, .3); l.rosto("feliz", fim - 3.0); l.olha(q, fim - 3.2); q.olha(l, fim - 2.2); q.vira(l, fim - 2.0, .4); q.rosto("feliz", fim - 1.7); l.gesto("comemora", fim - 1.6, 1.2); l.rosto("riso", fim - 1.5)
# ---------- câmeras: quem age manda no quadro
c.plano(c.cam.junto([l, k], 20, folga=.92), ate=1.9); c.plano(c.cam.meio(k, 30, chega=.12), ate=E - .95)
c.plano(c.cam.fixa((-6.6, -1.6, .8), lambda u: (k.peito(u) + l.peito(u)) / 2 * [1, 1, 1] + [1.0, 0, 1.6 if u < E - .1 else .9], 60), ate=E - .25); c.plano(c.cam.fixa((-3.0, -4.6, .7), lambda u: v.peito(u) * [1, 1, .55] + [0, 0, .7] if u < E else (3.6, 0, 1.3), 60), ate=E + 1.1, lento=(E, E + .2, .35))
c.plano(c.cam.dois(l, k, folga=.8), ate=E + 1.75); c.plano(c.cam.fixa((1.5, -1.4, .55), lambda u: v.peito(u) + [0, 0, .12], 54), ate=E + 2.3); c.plano(c.cam.rosto(v, 20, chega=.15), ate=E + 2.95); c.plano(c.cam.rosto(k, -22, chega=.15), ate=b - .55)
c.plano(c.cam.fixa((pk[0] + 1.3, -3.9, .95), lambda u: [pk[0] + .2, 0, 1.15], 54), ate=b + .62, lento=(b - .04, b + .14, .2)); c.plano(c.cam.dois(k, v, gira=14, folga=.92), ate=h + 1.25, lento=(h + .33, h + .45, .3))
c.plano(c.cam.fixa((k.pos(z)[0] + .9, -4.3, .85), lambda u: (k.peito(u) + v.peito(u)) / 2 if u < z else k.peito(u), 54), ate=z + .30, lento=(z - .05, z + .1, .16)); c.plano(c.cam.fixa((1.3, 11.9, 1.15), k, 62), de=z + .26, ate=z + 1.0, lento=(z + .32, z + .54, .35))
c.plano(c.cam.rosto(l, 18, chega=.2), de=z + .5, ate=s - .42); c.plano(c.cam.dois(l, v, gira=-18, folga=.95), ate=s + 1.15, lento=(s - .03, s + .1, .25)); c.plano(c.cam.fixa((v.pos(w)[0] - 1.2, -3.9, .9), lambda u: (l.peito(u) + v.peito(u)) / 2, 54), ate=w + .42, lento=(w - .03, w + .1, .25))
c.plano(c.cam.dentro(k, 15, 2.1, 50), ate=u + 1.45); c.plano(c.cam.rosto(k, 12, chega=.3), ate=T - .02); c.plano(c.cam.dentro(q, 0, 2.5, 52), ate=so - .35); c.plano(c.cam.rosto(q, 20, chega=.2), ate=so + .02)
c.plano(c.cam.fixa((1.2, -4.9, .8), lambda t: q.peito(t), 56), ate=pz + .45, lento=(so + .12, so + .42, .3)); c.plano(c.cam.heroi(q, 24, chega=.3), ate=pz + .95)
c.plano(c.cam.fixa((1.6, -4.4, .8), lambda t: (q.peito(t) + v.peito(t)) / 2, 54), ate=x + .5, lento=(x - .03, x + .18, .16)); c.plano(c.cam.orbita(lambda t: (q.peito(t) + v.peito(t)) / 2, 3.5, 205, 150, .15, 52), ate=y + 1.9, lento=(y + 1.52, y + 1.66, .25))
pu = v.pos(up); c.plano(c.cam.fixa((pu[0] - .9, pu[1] - 4.6, .55), lambda t: mix((v.peito(t) + q.peito(t)) / 2, v.peito(t) * [1, 1, .8] + [-.3, 0, .3], suave(up - .05, up + .35, t)), 58), ate=up + .75, lento=(up - .05, up + .14, .15)); c.plano(c.cam.fixa(tuple(alto + [-3.4, -4.2, .6]), lambda t: (q.peito(t) + v.peito(t)) / 2 if t < m else mix(q.peito(t), v.peito(t), .6), 58), ate=m + .30, lento=(m - .1, m + .1, .15))
al_ = lambda t: mix(v.peito(min(t, f1)) * [.9, 1, .9], np.array([12.2, 9, 7.0]), suave(f1 - .25, f1 + .7, t)); c.plano(c.cam.fixa((1.0, -9.5, 1.4), al_, 64), ate=f1 + 1.15, lento=(f1 - .08, f1 + .1, .3))
c.plano(c.cam.fixa((2.2, -8.4, .6), lambda t: q.peito(t) * .62 + np.array([12.5, 9, 9.5]) * .38, 60), ate=fim - 1.9); c.plano(c.cam.grupo([l, q], 190, alt=1, fov=40, folga=.82), ate=fim)
c.funde(.3, .3)
# ---------- 9. para casa
e = f.cena("fim de tarde", "tarde"); e.cidade(vazio=(-6, 6), lados=(1,)); k3, l3 = e.ator(KAIO, (-8, .42), olha=(9, .42)), e.ator(LIA, (-7.9, -.5), olha=(9, -.5)); d = 6.0
k3.anda((-8 + 1.3 * d, .42), 0, d, "legal"); l3.anda((-7.9 + 1.3 * d, -.5), 0, d, "andar"); l3.olha(k3, .3); k3.rosto("cansado", 0); k3.olha(l3, 1.0); l3.rosto("riso", .8); l3.gesto("aponta", .7, 1.1); k3.rosto("vergonha", 1.5); k3.gesto("maos_cabeca", 1.7, 1.5); k3.rosto("riso", 3.0)
e.plano(e.cam.junto([l3, k3], 18, folga=.88), ate=3.1); e.plano(e.cam.fixa((-10.5, -.1, 1.0), lambda t: (k3.peito(t) + l3.peito(t)) / 2 + [0, 0, .5], 42), ate=d); e.funde(.35, .7)
# ---------- letras e música
f.prepara(print); F_ = f.cenas[0].filme; D = f.cenas[1].ini
f.texto("DEPOIS DA AULA", .2, 2.0, "titulo", "#ffcf3a", y=.16); f.texto("FIM", f.dur - 1.7, 1.7, "titulo", "#ffcf3a", y=.20)
f.musica("passeio", 0, F_(E - .9), .8); f.musica("misterio", F_(E - .9), F_(b - .3), .8); f.musica("batalha", F_(b - .3), F_(z + .3), 1.0, drop=F_(b)); f.musica("misterio", F_(w + .3), F_(T - .1), .8); f.musica("epica", F_(T - .1), D, 1.2, drop=F_(x)); f.musica("alegre", D, None, .8)
