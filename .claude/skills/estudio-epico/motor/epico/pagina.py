"""A página do estúdio: um arquivo só, com o filme, a mesa de som, os planos e as falas clicáveis, e um bloco de pedidos para copiar."""
import base64, json, subprocess
from .base import *
def _b(a): return base64.b64encode(open(a, "rb").read()).decode()
def pagina(f, video, saida, volumes=None, avisa=print):
    from .som import mistura, CANAIS, SR; from .voz import salvar; from .render import Pintor, _png
    f.prepara(); td = os.path.join(f.pasta, ".trechos"); os.makedirs(td, exist_ok=True); Y, E, L = mistura(f, avisa=avisa); pico = max(float(np.abs(x).max()) for x in E.values()) or 1; k = .95 / max(pico, .95); pistas = {}
    for c in CANAIS:
        if np.abs(E[c]).max() < 1e-4: continue
        w, m = os.path.join(td, c + ".wav"), os.path.join(td, c + ".m4a"); salvar(w, (E[c] * k).T); subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", w, "-c:a", "aac", "-b:a", "96k" if c != "musica" else "128k", m], check=True); pistas[c] = "data:audio/mp4;base64," + _b(m)
    v = os.path.join(td, "pagina.mp4"); lado = "scale=-2:960" if f.H > f.W else "scale=-2:720"; subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", video, "-an", "-vf", f"{lado}:flags=lanczos", "-c:v", "libx264", "-preset", "slow", "-crf", "25", "-pix_fmt", "yuv420p", "-movflags", "+faststart", v], check=True)
    P = Pintor(f, 300 if f.H > f.W else 170, 2, letras=False); PL = []; i = 0
    for ci, c in enumerate(f.cenas):
        for p in c.planos:
            i += 1; t = c.ini + p.f0; a = os.path.join(td, "mini.jpg"); _png(P(t + p.dur * .5), a, 80); PL.append(dict(n=i, t=round(t, 2), d=round(p.dur, 2), cena=c.nome or f"cena {ci + 1}", img="data:image/jpeg;base64," + _b(a)))
    FA = sorted([dict(n=v_.i + 1, t=round(c.ini + r, 2), d=round(v_.dur, 2), quem=v_.quem, texto=v_.texto, real=v_.real) for c in f.cenas for a, v_, w, r in c.falas if r is not None] + [dict(n=v_.i + 1, t=round(t, 2), d=round(v_.dur, 2), quem=v_.quem, texto=v_.texto, real=v_.real) for v_, t in f.narra], key=lambda q: q["t"])
    D = dict(nome=f.nome, dur=f.dur, vert=f.H > f.W, pistas=pistas, planos=PL, falas=FA, volumes=volumes or {}, sons=[[t, c, n] for t, c, n, _ in L if c == "efeitos"]); h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "pagina.html"), encoding="utf-8").read(); h = h.replace("__FONTE__", _b(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "fontes", "Anton-Regular.ttf"))).replace("__VIDEO__", "data:video/mp4;base64," + _b(v)).replace("__NOME__", f.nome).replace("__DADOS__", json.dumps(D, ensure_ascii=False).replace("</", "<\\/")); open(saida, "w", encoding="utf-8").write(h); return saida
