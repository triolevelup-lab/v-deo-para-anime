"""NOME_DO_FILME"""
from epico.filme import *
f = Filme("NOME_DO_FILME", "FORMATO"); V = f.falas(None)          # V[0], V[1]... são as linhas de falas.txt (com .dur do áudio real)

# ---------- elenco (ou ficha("nome") para um personagem guardado)
LEO = dict(nome="leo", corpo="heroi", pele="pele3", energia="#35b8ff", rosto=dict(olho="heroi", cor_olho="#22b8ff"), cabelo=dict(tipo="espetado", cor="#20202e", ponta="#3566ff"),
           roupa=dict(tronco=dict(tipo="jaqueta", cor="#d8342c", cor2="#f4f0e6", camisa="#22242e"), pernas=dict(tipo="cargo", cor="#2c3348"), pes=dict(tipo="bota", cor="#3a2a24", cor2="#d9a032"), maos=dict(tipo="luva", cor="#1e1e26", meio=1), extras=["cinto"]))
BIA = dict(nome="bia", corpo="heroina", pele="pele1", energia="#ff6ad0", rosto=dict(olho="doce", cor_olho="#3ec27a"), cabelo=dict(tipo="longo", cor="#c8452e", ponta="#ff9a4a"),
           roupa=dict(tronco=dict(tipo="moletom", cor="#ffd24a", cor2="#ffffff"), pernas=dict(tipo="calca", cor="#3a5a8c"), pes=dict(tipo="tenis", cor="#f4f4f4", cor2="#ff5a4a")))

# ---------- cena 1
c = f.cena("campo", "dia"); c.campo()
l, b = c.ator(LEO, (-.7, 0), olha=(-.7, 9)), c.ator(BIA, (.7, 0), olha=(.7, 9))
t = c.conversa([(l, V[0]), (b, V[1])], t=.4); fim = t + .8
c.plano(c.cam.junto([l, b], 15, chega=.15), ate=V[0].dur + .55)
c.plano(c.cam.rosto(b, -32, chega=.1), ate=fim)                # ang para o lado de quem ela olha: o rosto aparece

f.texto("NOME_DO_FILME", .1, 1.6, "titulo", "#ffd23a", y=.20)
f.musica("aventura", 0, None, .8)
