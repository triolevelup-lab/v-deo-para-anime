"""Olho crítico automático: confere quadro a quadro o que um diretor reclamaria. Não substitui OLHAR os quadros."""
from .base import *
from .render import Pintor
def confere(f, avisa=print, altura=300):
    f.prepara(); P = Pintor(f, altura, 1, letras=False); R = []; nota = 100; n = 0
    def falha(peso, t, m): nonlocal nota; nota -= peso; R.append((t, m))
    for c in f.cenas:
        for z, (a, v, w, r) in enumerate(c.falas):
            if r is None: falha(8, c.ini, f'fala {v.i + 1} ("{v.texto[:30]}") não aparece em nenhum plano'); continue
            bons = tot = 0; por = ""
            for u in (.15, .5, .85):
                t = r + v.dur * u; p = c._p(t); tl = lim(t - p.f0, 0, p.dur); wt = p.mundo(tl); C = c.camera(p, tl); C.asp = P.W / P.H; h = a.cabeca(wt); X = C.tela(h); fr = a.frente(wt); RH, pH = a.esqueleto(wt); fr = RH[a.OS_cab][:, 1]; ang = math.degrees(math.acos(lim(float(norm(C.p - h) @ fr), -1, 1))); tam = .30 * a.esc / max(X[2], .1) / (2 * math.tan(math.radians(C.fov) / 2)); tot += 1
                if not (.03 < X[0] < .97 and .03 < X[1] < .95 and X[2] > .2): por = "a cabeça está fora do quadro"; continue
                if ang > 100: por = "está de costas para a câmera"; continue
                if tam < .035: por = "está muito longe (boca invisível)"; continue
                P(c.ini + t); G = P.T.grupos(); i = c.atores.index(a); y, x = int(X[1] * P.H), int(X[0] * P.W); k = max(2, int(tam * P.H * .25)); q = G[max(0, y - k):y + k + 1, max(0, x - k):x + k + 1]; vi = ((q >= 10 + 80 * i) & (q < 90 + 80 * i)).mean() if q.size else 0
                if vi < .45: por = "tem algo na frente do rosto"; continue
                bons += 1
            n += 1
            if bons == 0: falha(6, c.ini + r, f'fala {v.i + 1} ({v.quem}: "{v.texto[:28]}"): {por}')
        fs = sorted([(r, r + v.dur, v) for a, v, w, r in c.falas if r is not None], key=lambda q: q[0])
        for (a0, b0, v0), (a1, b1, v1) in zip(fs, fs[1:]):
            if a1 < b0 - .12: falha(3, c.ini + a1, f"falas {v0.i + 1} e {v1.i + 1} se atropelam ({b0 - a1:.1f} s)")
            if a1 - b0 > 4 and not any(b0 < (c.filme(g["t"]) or -1) < a1 for g in c.golpes): falha(2, c.ini + b0, f"{a1 - b0:.1f} s sem fala nem golpe")
        for i, p in enumerate(c.planos):
            t = c.ini + p.f0
            if p.dur > 6.5: falha(2, t, f"plano {i + 1} da cena {c.nome or f.cenas.index(c) + 1} dura {p.dur:.1f} s: corte ou mova a câmera")
            if p.dur < .22: falha(1, t, f"plano {i + 1} dura só {p.dur:.2f} s: quase não dá para ver")
            im = P(t + p.dur * .5); L = im.astype(float) @ (.3, .59, .11)
            if L.mean() < 14: falha(4, t, f"plano {i + 1}: quadro quase preto")
            if L.std() < 9 and p.dur > .4: falha(4, t, f"plano {i + 1}: quadro chapado (câmera dentro de parede, no céu vazio ou coberta de fumaça?)")
            G = P.T.grupos(); q = getattr(p.cam, "quem", []) or []; tl = p.dur * .5; w = p.mundo(tl)
            for a in q:
                if a in c.atores and a.visivel(w): j = c.atores.index(a); fr = ((G >= 10 + 80 * j) & (G < 90 + 80 * j)).mean(); (falha(4, t, f"plano {i + 1}: {a.nome} devia aparecer e não aparece") if fr < .0015 else None)
        W = np.arange(0, c.fim, .25)
        for i, a in enumerate(c.atores):
            for b in c.atores[i + 1:]:
                col = [w for w in W if a.visivel(w) and b.visivel(w) and dist(a.pos(w), b.pos(w)) < .22 * (a.esc + b.esc) / 2 * 1.2 and not any(abs(w - g["t"]) < .5 for g in c.golpes) and c.filme(w) is not None]
                if len(col) > 2: falha(3, c.ini + (c.filme(col[0]) or 0), f"{a.nome} e {b.nome} estão um dentro do outro por {len(col) * .25:.1f} s")
    R.sort(key=lambda q: q[0]); [avisa(f"  {t:6.1f}s  {m}") for t, m in R]; avisa(f"  nota técnica: {max(0, nota)}/100 ({n} falas e {sum(len(c.planos) for c in f.cenas)} planos conferidos)"); return max(0, nota), R
