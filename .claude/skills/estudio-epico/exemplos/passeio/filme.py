"""CAFÉ DA MANHÃ: cena leve e colorida, sem luta nenhuma."""
from epico.filme import *
f = Filme("Café da manhã", "vertical"); V = f.falas(None)
DUDA = dict(nome="duda", corpo="crianca", pele="pele4", energia="#ffd24a", rosto=dict(olho="doce", cor_olho="#8a4a1e"), cabelo=dict(tipo="cachos", cor="#3a221a", ponta="#8a4a2a"), roupa=dict(tronco=dict(tipo="camiseta", cor="#ffd24a", cor2="#ff6a4a"), pernas=dict(tipo="short", cor="#3f8ad0"), pes=dict(tipo="tenis", cor="#ff6a4a", cor2="#ffffff")))
TEO = dict(nome="teo", corpo="esguio", pele="pele2", energia="#63d6a0", rosto=dict(cor_olho="#3a8a5a"), cabelo=dict(tipo="curto", cor="#c8843a"), roupa=dict(tronco=dict(tipo="moletom", cor="#4ab08a", cor2="#ffffff"), pernas=dict(tipo="calca", cor="#3a3f5a"), pes=dict(tipo="tenis", cor="#ffffff", cor2="#4ab08a"), extras=["fones"]))
c = f.cena("rua", "manha"); c.cidade(vazio=(-4, 4), lados=(1,)); c.predio((0, 12.4), larg=7.4, fundo=7, andares=2, estilo="loja", frente=180, cor_="#e8a04a"); c.placa("PADARIA", (0, 8.66, 3.05), 3.4, .7, 180, "#fff2d0", "#a8402a"); [c.arvore((x, 6.3), alt=4.2) for x in (-9, 9, -16)]; c.carro((-10, 2.6), 90, cor_="#e86a8a")
d, t = c.ator(DUDA, (-9, -.5), olha=(9, -.5)), c.ator(TEO, (-9.2, .6), olha=(9, .6))
a1 = c.fala(d, V[0], .3, olha=t, gesto="aponta"); a2 = c.fala(t, V[1], a1 + .2, olha=d); a3 = c.fala(d, V[2], a2 + .2, olha=t, gesto="comemora"); v = 1.25
d.anda((-9 + v * a3, -.5), 0, a3); t.anda((-9.2 + v * a3, .6), 0, a3); g = a3 + .1
d.anda((1.5, 5.6), g, jeito="correr"); a4 = c.fala(t, V[3], g + .35, olha=d, gesto="maos_cabeca"); q = t.anda((.3, 5.4), a4 + .1, jeito="correr"); c.fx.poeira(g, d.pos(g), 8, .3, 2, "terra")
c.plano(c.cam.junto([d, t], 26), ate=a1 + .1); c.plano(c.cam.meio(t, 24), ate=a2 + .1); c.plano(c.cam.rosto(d, -18, chega=.1), ate=g + .05); c.plano(c.cam.meio(t, -20), ate=a4 + .1); c.plano(c.cam.fixa((-5.5, -5.5, 1.3), lambda u: (d.peito(u) + t.peito(u)) / 2 + [0, .6, .5], 50), ate=q + .7)
f.musica("passeio", 0, None, .8); f.texto("CAFÉ DA MANHÃ", .1, 1.7, "titulo", "#ffd24a", y=.17)
