"""A FENDA: passeio de dia, portal, luta que atravessa um prédio, desabamento, outra dimensão e final leve."""
from epico.filme import *
f = Filme("A Fenda", "vertical", cores=dict(RAVI="#ffb52e", NINA="#ff7ac8", MORVO="#b98aff")); V = f.falas(None)

# ---------- elenco
RAVI = dict(nome="ravi", corpo="heroi", pele="pele3", energia="#ffb52e", rosto=dict(olho="heroi", cor_olho="#ff9a1e"), cabelo=dict(tipo="espetado", cor="#2a1c1a", ponta="#ff7a1e"),
            roupa=dict(tronco=dict(tipo="jaqueta", cor="#1f6fd0", cor2="#f4f0e6", camisa="#f4f0e6"), pernas=dict(tipo="cargo", cor="#33384a"), pes=dict(tipo="bota", cor="#3a2a24", cor2="#ffb52e"), maos=dict(tipo="luva", cor="#1e1e26", meio=1), extras=["cinto", dict(tipo="cachecol", cor="#ff8a1e")]))
NINA = dict(nome="nina", corpo="heroina", pele="pele1", energia="#ff6ad0", rosto=dict(olho="doce", cor_olho="#d0409a"), cabelo=dict(tipo="rabo", cor="#e8508c", ponta="#ffb0d8"),
            roupa=dict(tronco=dict(tipo="moletom", cor="#f6f2f8", cor2="#ff6ad0"), pernas=dict(tipo="calca", cor="#2c2a44"), pes=dict(tipo="tenis", cor="#ff6ad0", cor2="#ffffff"), maos=dict(tipo="luva", cor="#2c2a44", meio=1)))
MORVO = dict(nome="morvo", corpo="atleta", altura=2.12, pele="#9a8ac0", energia="#a03cff", rosto=dict(olho="severo", cor_olho="#ff2f6a", presas=1, brilha=1), cabelo=dict(tipo="longo", cor="#e9e4f6", ponta="#8a5ad8"),
             roupa=dict(tronco=dict(tipo="casaco", cor="#1a1626", cor2="#8a2fd0", camisa="#2c1440", couro=1), pernas=dict(tipo="calca", cor="#15121e"), pes=dict(tipo="botona", cor="#1b1620", cor2="#8a2fd0"), maos=dict(tipo="luva", cor="#3a1a5a"), extras=[dict(tipo="ombreira", cor="#5a2a8a")]))

# ---------- 1. a rua: de um passeio até um prédio no chão
c = f.cena("rua", "dia"); c.cidade(vazio=(-8.5, 20), lados=(1, -1))
A = c.predio((-1.5, 13.2), larg=13, andares=4, estilo="tijolo", frente=180); B = c.predio((13, 13.4), larg=11, andares=6, estilo="concreto", frente=180)
c.carro((-5.5, 2.6), 90, cor_="#3fa8d8"); c.carro((9.5, 2.7), 90, cor_="#e0a030"); c.poste((-8.6, 5.6)); c.arvore((-7.6, 6.2))
r, n, m = c.ator(RAVI, (-7.2, .5), olha=(5, .5)), c.ator(NINA, (-7.0, -.5), olha=(5, -.5)), c.ator(MORVO, (9.2, 0), olha=(-5, 0), base="confiante")
# passeio
t = .5; a1 = c.fala(n, V[0], t, olha=lambda u: n.pos(u) + [3, -2, 4.5], gesto="aponta"); n.olha(r, a1 - .5); a2 = c.fala(r, V[1], a1 + .15, olha=n, gesto="da_ombros"); ab = a2 + .15
r.anda((-7.2 + 1.35 * ab, .5), 0, ab); n.anda((-7.0 + 1.35 * ab, -.5), 0, ab)
# a fenda abre
PT = np.array([8.6, 0, 1.75]); c.fx.portal(ab + .25, ab + 13, PT, (-1, 0, 0), 1.75, "roxo", "rosa"); c.muda_clima(ab + .2, 1.6, "apocalipse"); c.fx.relampago(ab + .3, (8.6, 3, 0), "roxo"); c.fx.relampago(ab + 1.3, (12, 9, 17), "roxo"); c.rajada(ab + .3, PT, 14, 12, .7)
for q in (r, n): q.olha(PT, ab + .2); q.base("guarda_baixa", ab + .5); q.rosto("susto", ab + .25)
a3 = c.fala(n, V[2], ab + .7, olha=PT); m.materializa(a3 - .1, .5); m.anda((5.4, 0), a3, jeito="confiante", dur=2.2); m.rosto("maldade", a3)
a4 = c.fala(m, V[3], a3 + 1.5, olha=r, gesto="ergue_mao"); r.rosto("determinado", a4 - .4); a5 = c.fala(r, V[4], a4 + .2, olha=m); r.aura(a5 - .5, a5 + 2.6, "#ffb52e"); r.base("luta", a5 - .2); n.base("luta", a5); m.base("guarda_vilao", a5 + .3)
# a luta
b = a5 + .75; r.golpe("direto", m, b, 5, reage=None); m.posa("bracos_cruzados", b - .2, 1.2, .1, .2); a6 = c.fala(m, V[5], b + .55, olha=r, gesto=""); h = a6 + .55
m.golpe("chute_frontal", r, h, 9, reage=None); r.rosto("dor", h); pa = r.arremessado((-3.5, 25, 3.5), h + .01, grav=.5, ate=.52); c.atravessa(r, h, h + .6, .75, .9)
a7 = c.fala(n, V[6], h + .35, olha=r); n.rosto("furia", a7)
esp = c.espada(n, "#ffd0ec", "#ff6ad0", t0=a7 - .1, comp=1.05, brilho=1); k = a7 + .55; n.golpe("corte", m, k, 5); n.golpe("giratorio", m, k + .75, 6); m.golpe("martelo", n, k + 1.65, 6)
# de dentro do prédio para fora
lv = k + 1.9; r.levanta(max(pa + .2, lv - .2), .8); g = lv + 1.0; r.aura(g - .4, g + 9, "#ffb52e", 1.3); a8 = c.fala(r, V[7], g, olha=m); so = a8 + .15
c.explode(so + .12, (r.pos(so)[0], 9.3, 1.3), 1.7, cor_="laranja"); r.pula((-1.6, .6), so, .75, 2.2); c.atravessa(r, so, so + .5, .7); pz = so + .75; c.cratera(pz, (-1.6, .6, 0), 1.3)
m.anda((7.5, 1.2), lv, 1.0, "recuar"); m.vira(r, lv + 1.1); m.olha(r, lv); n.anda((2.6, -1.9), lv + .2, .9, "trote"); n.vira(m, lv + 1.2); n.base("luta", lv)
# energia, e o prédio vem abaixo
e = pz + .5; r.posa("carrega_lado", e, 1.25, .2, .1); c.fx.esfera(e, e + 1.25, lambda u: (r.osso("maoD", u) + r.osso("maoE", u)) / 2, .20, "laranja"); r.rosto("grito", e + 1.1); x = e + 1.25; r.posa("dispara_frente", x, 1.3, .07, .3); r.vira(m, e, .2)
c.rajada_energia(r, lambda u: m.peito(x) + [2.6, 9.5, 2.2] if u > x + .18 else m.peito(u), x, x + 1.15, "laranja", .62); m.rosto("dor", x + .1); m.arremessado((6.5, 22, 6), x + .16, grav=.4, ate=.5); c.atravessa(m, x + .1, x + .7, .9); c.explode(x + .75, (11.5, 9.5, 2.5), 3.0); c.derruba(B, x + .95, (0, -1, 0)); fim = x + 6.4
# câmeras
lado = c.cam.segue(r, tras=-2.6, lado=-1.1, alto=1.45)
c.plano(c.cam.junto([r, n], 24), ate=a1 - .5); c.plano(c.cam.meio(r, 28), ate=ab + .22)
c.plano(c.cam.fixa((-3.5, -2.6, 1.5), lambda u: (PT + [0, 0, .8]), 56), ate=ab + .75); c.plano(c.cam.rosto(n, 22), ate=a3 + .15)
c.plano(c.cam.fixa((3.0, -1.3, .45), lambda u: m.peito(u) + [0, 0, .1], 50), ate=a3 + 1.45); c.plano(c.cam.rosto(m, -20, chega=.12), ate=a4 + .12); c.plano(c.cam.rosto(r, 18, chega=.15), ate=a5 + .25)
c.plano(c.cam.dois(r, m, gira=16), ate=b + .5, lento=(b - .04, b + .12, .25)); c.plano(c.cam.rosto(m, 24), ate=a6 + .1)
c.plano(c.cam.fixa((1.6, -5.4, .9), lambda u: (r.peito(u) + m.peito(u)) / 2 if u < h else r.peito(u), 58), ate=h + .42, lento=(h - .05, h + .10, .15))
c.plano(c.cam.rosto(n, -15, chega=.2), de=h + .28, ate=a7 + .1); c.plano(c.cam.dentro(r, 30, 3.4, 66), de=h + .30, ate=h + 1.25, lento=(h + .34, h + .6, .35))
c.plano(c.cam.dois(n, m, gira=-20), de=a7 + .05, ate=k + .45, lento=(k - .03, k + .1, .2)); c.plano(c.cam.dois(m, n, alt=1.2), ate=k + 1.9, lento=(k + 1.62, k + 1.74, .25))
c.plano(c.cam.rosto(r, -18, alt=-10), de=g - .5, ate=a8 + .1); c.plano(c.cam.fixa((-5.6, -5.2, 1.0), lambda u: r.peito(u), 58), ate=pz + .35, lento=(so + .15, so + .42, .3))
c.plano(c.cam.corpo(r, 35, alt=-8, gira=18, folga=1.7), ate=e + .55); c.plano(c.cam.fixa((2.1, -1.9, .75), lambda u: r.peito(u) + [.2, 0, .1], 52), ate=x + .32); c.plano(c.cam.fixa((-3.0, -7.0, 1.3), lambda u: (9.5, 9, 4.5), 62), ate=x + .95, lento=(x + .70, x + .85, .35))
c.plano(c.cam.na_mao(c.cam.fixa((6.0, -11.0, 1.5), (12.5, 12, 7.0), 66)), ate=fim - 1.3); c.plano(c.cam.fixa((-4.6, -4.4, .6), lambda u: (r.peito(u) + [1.6, 2, .7]), 58), ate=fim)

# ---------- 2. a dimensão
d = f.cena("dimensão", "dimensao"); d.dimensao(); R, M = d.ator(RAVI, (-5, 0, 5.6), olha=(7, 0), base="flutuar"), d.ator(MORVO, (5, 0, 6), olha=(-7, 0), base="flutuar")
R.aura(0, 9, "#ffb52e", .8); M.aura(0, 9, "#a03cff", .7); R.rosto("furia", 0); M.rosto("furia", 0); z = 1.75; R.voa((-.5, 0, 6), .95, z - .95, curva="entra"); M.voa((.5, 0, 6.1), .95, z - .95, curva="entra")
R.golpe("direto", M, z + .05, 7, avanca=False, reage=None); M.golpe("direto", R, z + .05, 7, avanca=False, reage=None); d.fx.onda(z + .05, (0, 0, 6.6), 12, 1.6); d.fx.explosao(z + .05, (0, 0, 6.6), 1.0, "branco", brilho=5); d.tela(z + .05, .09, clarao=1)
y = z + .75; [R.golpe(g_, M, y + .24 * i, 4, reage=None, esq=bool(i % 2)) for i, g_ in enumerate(("direto", "jab", "gancho"))]; M.rosto("dor", y)
q = d.fala(R, V[8], y + .85, olha=M); w = q + .30; R.golpe("martelo", M, w, 10, reage=None); pc = M.arremessado((1.5, 0, -30), w + .01, grav=1.0); pi_ = w + .19; d.cratera(pi_, (1.2, 0, 0), 4.5, 1.2); d.fx.explosao(pi_, (1.2, 0, .4), 2.6, "roxo"); d.fx.onda(pi_, (1.2, 0, 0), 18, 1.5); R.voa((-2.2, -.6, 0), pi_ + .9, 1.0, chega="confiante")
d.plano(d.cam.fixa((-.5, -19, 3.4), (0, 0, 7.4), 64), ate=.95); d.plano(d.cam.segue(R, tras=3.0, lado=1.1, alto=.9), ate=z - .12); d.plano(d.cam.fixa((0, -6.4, 5.7), (0, 0, 6.5), 54), ate=y - .2, lento=(z, z + .22, .2))
d.plano(d.cam.orbita(lambda u: (R.peito(u) + M.peito(u)) / 2, 3.7, 200, 150, .5, 50), ate=y + .75); d.plano(d.cam.rosto(R, 62), ate=q + .05); d.plano(d.cam.fixa((-2.6, -5.6, 3.4), lambda u: M.peito(min(u, pi_)), 60), ate=pi_ + .9, lento=(w - .06, w + .09, .15)); d.plano(d.cam.fixa((-7.5, -12.5, 2.6), (0, 0, 2.6), 54), ate=pi_ + 2.3)

# ---------- 3. fim de tarde
s = f.cena("fim de tarde", "tarde"); s.campo(); r3, n3 = s.ator(RAVI, (-.6, 0), olha=(-.6, 9)), s.ator(NINA, (.6, 0), olha=(.6, 9)); u1 = s.fala(n3, V[9], .35, olha=r3, gesto="comemora"); u2 = s.fala(r3, V[10], u1 + .25, olha=n3); u3 = u2 + 1.5; n3.rosto("riso", u2 + .1); n3.posa("da_ombros", u2 + .2, 1.0, partes=None) if 0 else None; r3.rosto("vergonha", u2 + .35)
r3.anda((-.6, 1.3 * u3), 0, u3, "andar"); n3.anda((.6, 1.3 * u3), 0, u3, "andar")
s.plano(s.cam.grupo([n3, r3], 0), ate=u1 + .1); s.plano(s.cam.meio(r3, 30), ate=u2 + .15); s.plano(s.cam.fixa((0, 1.3 * u2 - 4.5, 1.2), lambda u: (0, 1.3 * u, 1.5), 44), ate=u3); s.funde(.25, .5)

# ---------- letras e música
f.prepara(); T1 = f.cenas[0].filme(ab + .2); D0 = f.cenas[1].ini; D1 = f.cenas[2].ini; Tb = f.cenas[0].filme(b)
f.texto("A FENDA", .15, 2.0, "titulo", "#ffb52e", y=.20); f.texto("FIM", f.dur - 1.3, 1.3, "titulo", "#ffb52e", y=.30)
f.musica("passeio", 0, T1, .8); f.musica("batalha", T1, D1, .9, drop=Tb); f.musica("alegre", D1, None, .8)
