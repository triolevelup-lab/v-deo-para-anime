"""Vitrine: vê um modelo do Sculta ou um movimento do banco antes de pôr no filme."""
from .filme import *
from .camera import Cam
from . import render as R, clipes as CL, captura as CP, sculta as SC
from PIL import Image, ImageDraw
def _folha(f, L, lg, colunas, sai):
    P = R.Pintor(f, lg, 1, letras=False); o = Image.new("RGB", (P.W * colunas, P.H * math.ceil(len(L) / colunas))); D = ImageDraw.Draw(o)
    for i, (t, tx) in enumerate(L): x, y = i % colunas * P.W, i // colunas * P.H; o.paste(Image.fromarray(P(t, sub=2, limpo=True)), (x, y)); D.text((x + 8, y + 6), tx, fill="white", stroke_width=2, stroke_fill="black")
    o.save(sai, quality=92); return sai
def modelo(nome, sai=None, cores=None):
    """Quatro ângulos do modelo no visual do estúdio. Corpo inteiro (robo_*) e armadura aparecem vestidos."""
    f = Filme("vitrine", "quadrado", legenda=False); c = f.cena("v", "dia", peso=False); q = nome.split("/")[-1]; osso = {n.split("_")[0] for n in SC.pecas(nome)}; gente = osso <= {"peito", "barriga", "quadril", "cabeca", "pescoco", *SC.OSSOS_LADO}
    if gente: fi = dict(nome=q, modelo=dict(modelo=nome)) if "canela" in osso and "coxa" in osso and "pescoco" in osso else dict(nome=q, cabelo=dict(tipo="curto", cor="#3a2f2a"), roupa=dict(tronco=dict(tipo="colante", cor="#2a2c36"), pernas=dict(tipo="colante", cor="#2a2c36"), pes=dict(tipo="bota", cor="#2a2c36")), armadura=dict(modelo=nome)); a = c.ator(fi, (0, 0), olha=(0, 9), base="parado"); C, r = np.array([0, 0, a.md.topo * a.esc * .52]), a.md.topo * a.esc * .60
    else: m = SC.modelo(nome, cores); lo, hi = m.v.min(0), m.v.max(0); m = m.move((0, 0, -lo[2])); c.movel(m, lambda t: (np.eye(3), np.zeros(3))); C, r = np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (hi[2] - lo[2]) / 2]), np.linalg.norm(hi - lo) * .5
    V = [(32, .25), (90, .12), (205, .35), (-20, .9)]; c.plano(lambda t: (lambda g, h: Cam(C + np.array([math.sin(math.radians(g)) * math.cos(h), math.cos(math.radians(g)) * math.cos(h), math.sin(h)]) * r * 4.0, C, 30))(*V[min(3, int(t))]), ate=4); f.prepara(); return _folha(f, [(i + .5, "") for i in range(4)], 620, 2, sai or f"modelo-{q}.jpg")
def movimento(nomes, sai="movimentos.jpg", ficha=None, n=8, angulo=55):
    """Tira de quadros de cada movimento (nome do banco ou arquivo .bvh, com :inicio:fim se quiser um trecho)."""
    f = Filme("vitrine", "vertical", legenda=False); f.W, f.H = 900, 1000; L = []; fi = ficha or dict(nome="modelo", cabelo=dict(tipo="espetado", cor="#2a1c1a"), roupa=dict(tronco=dict(tipo="regata", cor="#1f6fd0"), pernas=dict(tipo="cargo", cor="#33384a"), pes=dict(tipo="bota", cor="#3a2a24")))
    for q in nomes:
        p = q.split(":"); c = f.cena(q, "dia", peso=False); k = CL.clipe(p[0]); a = c.ator(fi, (0, 0), olha=(0, 9)); de = float(p[1]) if len(p) > 1 else 0.0; ate = min(k.dur, float(p[2]) if len(p) > 2 else k.dur, de + 12); a.faz(k, 0, de=de, ate=ate, entra=0); g = math.radians(angulo); c.plano(lambda t, a=a: Cam(a.pos(t) * [1, 1, 0] + np.array([math.sin(g) * 5, math.cos(g) * 5, 1.3]), a.pos(t) * [1, 1, 0] + [0, 0, .92], 27), ate=ate - de); L.append((q, ate - de))
    f.prepara(); return _folha(f, [(c.ini + d * i / (n - 1) * .999, f"{q}  {d * i / (n - 1):.2f}s") for c, (q, d) in zip(f.cenas, L) for i in range(n)], 300, n, sai)
