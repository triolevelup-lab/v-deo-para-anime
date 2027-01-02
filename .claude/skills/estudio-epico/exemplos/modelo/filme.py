"""NOME_DO_FILME"""
from epico.filme import *
f = Filme("NOME_DO_FILME", "FORMATO"); V = f.falas(None)          # V[0], V[1]... são as linhas de falas.txt (com .dur do áudio real)

# ---------- elenco (ou ficha("nome") para um personagem guardado)
LEO = dict(nome="leo", molde="rapaz", altura=1.76, corpo="heroi", pele="pele3", energia="#35b8ff", cor_olho="#22b8ff", cabelo=dict(cor="#20202e", cor2="#3566ff"),
           roupa=dict(cima=dict(cor="#d8342c"), baixo=dict(cor="#2c3348"), extras=["cinto"]), pinta=[dict(tipo="emblema", forma="raio", cor="#f4f0e6")])
BIA = dict(nome="bia", molde="longa", altura=1.65, pele="pele1", energia="#ff6ad0", cor_olho="#3ec27a", cabelo=dict(cor="#c8452e", cor2="#ff9a4a"),
           roupa=dict(cima=dict(cor="#ffd24a"), baixo=dict(cor="#3a5a8c"), acess=dict(cor="#ff5a4a")))

# ---------- cena 1
c = f.cena("campo", "dia"); c.campo()
l, b = c.ator(LEO, (-.7, 0), olha=(-.7, 9)), c.ator(BIA, (.7, 0), olha=(.7, 9))
t = c.conversa([(l, V[0]), (b, V[1])], t=.4); fim = t + .8
c.plano(c.cam.junto([l, b], 15, chega=.15), ate=V[0].dur + .55)
c.plano(c.cam.rosto(b, -32, chega=.1), ate=fim)                # ang para o lado de quem ela olha: o rosto aparece

f.texto("NOME_DO_FILME", .1, 1.6, "titulo", "#ffd23a", y=.20)
f.musica("aventura", 0, None, .8)
