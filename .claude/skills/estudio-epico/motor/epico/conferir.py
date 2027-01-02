"""Olho crítico automático: confere quadro a quadro o que um diretor reclamaria. Não substitui OLHAR os quadros."""
from .base import *
from .render import Pintor
from .hitbox import NOMES_PARTES
def confere(f, avisa=print, altura=300):
    f.prepara(); P = Pintor(f, altura, 1, letras=False); R = []; nota = 100; n = 0
    def falha(peso, t, m): nonlocal nota; nota -= peso; R.append((t, m))
    for c in f.cenas:
        for z, (a, v, w, r) in enumerate(c.falas):
            if r is None: falha(8, c.ini, f'fala {v.i + 1} ("{v.texto[:30]}") não aparece em nenhum plano'); continue
            bons = tot = 0; por = ""; per = 0
            for u in (.15, .5, .85):
                t = r + v.dur * u; p = c._p(t); tl = lim(t - p.f0, 0, p.dur); wt = p.mundo(tl); C = c.camera(p, tl); C.asp = P.W / P.H; h = a.cabeca(wt); X = C.tela(h); fr = a.frente(wt); RH, pH = a.esqueleto(wt); fr = RH[a.OS_cab][:, 1]; ang = math.degrees(math.acos(lim(float(norm(C.p - h) @ fr), -1, 1))); tam = .30 * a.esc / max(X[2], .1) / (2 * math.tan(math.radians(C.fov) / 2)); tot += 1
                if not (.03 < X[0] < .97 and .03 < X[1] < .95 and X[2] > .2): por = "a cabeça está fora do quadro"; continue
                if ang > 100: por = "está de costas para a câmera"; continue
                if tam < .035: por = "está muito longe (boca invisível)"; continue
                P(c.ini + t); G = P.T.grupos(); i = c.atores.index(a); y, x = int(X[1] * P.H), int(X[0] * P.W); k = max(2, int(tam * P.H * .25)); q = G[max(0, y - k):y + k + 1, max(0, x - k):x + k + 1]; vi = ((q >= 10 + 80 * i) & (q < 90 + 80 * i)).mean() if q.size else 0
                if vi < .45: por = "tem algo na frente do rosto"; continue
                bons += 1; per += ang > 62 and tam > .12
            n += 1
            if bons and per == bons: falha(2, c.ini + r, f'fala {v.i + 1} ({v.quem}): close muito de perfil, a boca quase some. Troque o sinal do ângulo da câmera')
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
        for e in (c.fis.ev if c.grv is not None else ()):   # prédio condenado tem de estar no chão alguns segundos depois
            if e["k"] != "derruba" or not isinstance(e["est"], (int, np.integer)): continue
            q = np.where(np.array(c.fis.est) == e["est"])[0]; w = min(e["t"] + 5, c.grv.F / 60 - .05)
            if w - e["t"] < 3.4 or not len(q): continue
            h0 = float(np.mean(c.grv.C[q, 2])); M = c.grv.matrizes(w)[q]; h1 = float(((M[:, 2, :3] * c.grv.C[q]).sum(1) + M[:, 2, 3]).mean())
            if h1 > .62 * h0: falha(5, c.ini + (c.filme(e["t"]) or 0), f"prédio mandado cair em {e['t']:.1f} s (relógio da cena) ainda está de pé {w - e['t']:.1f} s depois: use c.derruba(k, t, None, 1.0) ou bata mais forte antes")
        for w, a in c.atravessados():
            if c.filme(w) is not None: falha(3, c.ini + c.filme(w), f"{a.nome} atravessa uma parede inteira: use c.entra(...), c.sai(...) ou c.atravessa(...)")
        for g in c.golpes:   # hitbox: o golpe encosta mesmo na parte certa?
            a, b = g["de"], g["em"]
            if any(h["de"] is b and h["em"] is a and abs(h["t"] - g["t"]) < .08 for h in c.golpes): continue   # choque de punho com punho
            if b is None or not hasattr(b, "hitbox") or not g.get("arma") or g["arma"] == "lamina" or c.filme(g["t"]) is None: continue
            fu = a._fundo(g["arma"], b, g["parte"], g["dir"], g["t"]); na = NOMES_PARTES[g["parte"].rstrip("DE")].lower() if g["parte"].rstrip("DE") in NOMES_PARTES else g["parte"]
            if fu < -.05 * b.esc: falha(3, c.ini + c.filme(g["t"]), f"{a.nome} erra {b.nome} por {-fu * 100:.0f} cm ({g['nome']} em {na}): aproxime os dois ou use avanca=True")
            elif fu > .12 * b.esc: falha(2, c.ini + c.filme(g["t"]), f"o golpe de {a.nome} afunda {fu * 100:.0f} cm em {b.nome} ({g['nome']} em {na})")
        for g in c.golpes:   # o golpe tem de ser visto: ponto do toque e os dois rostos dentro do quadro
            tf = c.filme(g["t"]); b = g["em"]
            if tf is None: falha(4, c.ini, f"o golpe {g['nome']} de {g['de'].nome} acontece num tempo que nenhum plano mostra"); continue
            p = c._p(tf); tl = lim(tf - p.f0, 0, p.dur); w = p.mundo(tl); C = c.camera(p, tl); C.asp = P.W / P.H; fora = lambda q, m=.03: not (q[2] > .1 and m < q[0] < 1 - m and m < q[1] < 1 - m); X = C.tela(g["p"])
            if fora(X): falha(5, c.ini + tf, f"o golpe {g['nome']} de {g['de'].nome} acontece fora do quadro: use c.cam.dois(a, b)")
            else:
                for q in (g["de"], b):
                    if isinstance(q, type(g["de"])) and fora(C.tela(q.peito(w)), .0) and getattr(p.cam, "esconde", None) is not q: falha(2, c.ini + tf, f"no golpe {g['nome']} não se vê {q.nome}: abra o quadro ou use c.cam.dois(a, b)"); break
        W = np.arange(0, c.fim, .25)
        for i, a in enumerate(c.atores):
            for b in c.atores[i + 1:]:
                col = [w for w in W if a.visivel(w) and b.visivel(w) and dist(a.pos(w), b.pos(w)) < .22 * (a.esc + b.esc) / 2 * 1.2 and not any(abs(w - g["t"]) < .5 for g in c.golpes) and c.filme(w) is not None]
                if len(col) > 2: falha(3, c.ini + (c.filme(col[0]) or 0), f"{a.nome} e {b.nome} estão um dentro do outro por {len(col) * .25:.1f} s")
    R.sort(key=lambda q: q[0]); [avisa(f"  {t:6.1f}s  {m}") for t, m in R]; avisa(f"  nota técnica: {max(0, nota)}/100 ({n} falas e {sum(len(c.planos) for c in f.cenas)} planos conferidos)"); return max(0, nota), R
def confere_video(arq, f=None, avisa=print):
    """Lê o MP4 pronto: quadro piscando, pulo fora de corte, imagem congelada, preto, e volume."""
    import subprocess, re
    W, H = (90, 160) if f is None or f.H >= f.W else (160, 90); b = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", arq, "-vf", f"fps=24,scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout, "u1"); n = len(b) // (W * H); b = b[: n * W * H].reshape(n, H, W).astype("f4")
    if n < 3: avisa("  não há imagem nesse vídeo"); return
    d = np.abs(np.diff(b, axis=0)).mean((1, 2)); p2 = np.abs(b[2:] - b[:-2]).mean((1, 2)); cortes = [c.ini + p.f0 for c in f.cenas for p in c.planos] if f else []; golpes = [c.ini + (c.filme(g["t"]) or -9) for c in f.cenas for g in c.golpes] + [c.ini + (c.filme(t) or -9) for c in f.cenas for t, *_ in c.fx.tela] if f else []; perto = lambda t, L, e: any(abs(t - x) < e for x in L)
    pisca = [round(i / 24, 2) for i in range(1, n - 1) if min(d[i - 1], d[i]) > 2 and min(d[i - 1], d[i]) > 2.2 * max(p2[i - 1], .4) and not perto(i / 24, golpes, .3) and not perto(i / 24, cortes, .07)]; pula = [round((i + 1) / 24, 2) for i in range(1, len(d) - 1) if d[i] > 4 and d[i] > 3.2 * max(d[i - 1], d[i + 1], .5) and not perto((i + 1) / 24, cortes, .07) and not perto((i + 1) / 24, golpes, .3)]; cong = []; i = 0
    while i < len(d):
        j = i
        while j < len(d) and d[j] < .03: j += 1
        if j - i >= 10: cong.append((round(i / 24, 2), round((j - i) / 24, 1)))
        i = j + 1
    lz = (b / 255) ** 2.2; dl = np.diff(lz, axis=0); esc_ = np.minimum(lz[1:], lz[:-1]) < .8; ev = []   # clarões: um quarto da tela mudando muito de luz, indo e voltando (perigoso para quem tem epilepsia)
    for i in range(len(dl)):
        for sg in (1, -1):
            if ((dl[i] * sg > .10) & esc_[i]).mean() > .25 and not (cortes and perto((i + 1) / 24, cortes, .03)) and (not ev or ev[-1][1] != sg): ev.append((i / 24, sg))
    cl = [t for t, sg in ev if sg > 0]; muitos = sorted({round(t, 1) for t in cl if sum(t <= q < t + 1 for q in cl) > 3}); avisa(f"  clarões: {len(cl)} no vídeo, no máximo {max([sum(t <= q < t + 1 for q in cl) for t in cl] or [0])} por segundo" + (f". PASSA DO SEGURO (3 por segundo) em {muitos[:6]}: espace os golpes, baixe a `forca` ou troque clarão por onda" if muitos else " (seguro)"))
    m = b.mean((1, 2)); preto = [round(i / 24, 1) for i in range(12, n - 14) if m[i] < 5][:6]; r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", arq, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; lu, pk = re.findall(r"I:\s+(-?[\d.]+) LUFS", r), re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)
    avisa(f"  vídeo: {n} quadros ({n / 24:.1f} s), volume {lu[-1] if lu else '?'} LUFS, pico {pk[-1] if pk else '?'} dB"); avisa(f"  piscadas: {pisca[:12] or 'nenhuma'}\n  pulos fora de corte: {pula[:12] or 'nenhum'}\n  congelado: {cong or 'nunca'}\n  preto no meio: {preto or 'nunca'}"); return dict(pisca=pisca, pula=pula, congelado=cong, preto=preto, claroes=muitos)
