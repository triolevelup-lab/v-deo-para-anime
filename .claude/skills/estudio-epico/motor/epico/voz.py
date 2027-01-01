"""Falas: o roteiro (falas.txt) vira blocos para copiar; o áudio que a pessoa manda vira cortes por fala, tempo de cada palavra e boca que mexe certo."""
import ctypes, json, re, subprocess, sys, tarfile, unicodedata
from .base import *
CACHE = os.path.join(os.path.expanduser("~"), ".cache", "estudio-epico"); MOD = "sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8"
URL = f"https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/{MOD}.tar.bz2"
AUD = (".mp3", ".wav", ".m4a", ".ogg", ".opus", ".aac", ".flac", ".mp4", ".webm", ".mpeg", ".mpga", ".3gp", ".amr", ".mov")
# jeito de falar -> (rosto, gesto, pressa, marca em inglês que as IAs de voz entendem)
JEITOS = {"normal": (None, None, 1, ""), "bravo": ("raiva", "aponta", 1.08, "angry"), "gritando": ("grito", None, 1.05, "shouting"), "furioso": ("furia", None, 1.05, "furious, shouting"), "sussurrando": ("serio", None, .92, "whispering"), "triste": ("triste", None, .85, "sad"), "chorando": ("choro", None, .82, "crying"), "feliz": ("feliz", "explica", 1.08, "happy"), "animado": ("feliz", "comemora", 1.15, "excited"), "rindo": ("riso", None, 1.0, "laughing"), "com medo": ("medo", "recua", 1.1, "scared"), "assustado": ("susto", None, 1.12, "startled"), "confiante": ("sorriso", None, .98, "confident"), "debochado": ("deboche", "da_ombros", .98, "sarcastic"), "sério": ("serio", None, .92, "serious"), "determinado": ("determinado", None, .96, "determined"), "sombrio": ("sombrio", None, .84, "dark, menacing"), "malvado": ("maldade", None, .88, "evil, villainous"), "cansado": ("cansado", None, .84, "exhausted, panting"), "com dor": ("dor", None, .84, "in pain"), "surpreso": ("surpreso", None, 1.05, "surprised"), "pensativo": ("pensando", None, .9, "thoughtful"), "calmo": ("sorriso", None, .9, "calm"), "com vergonha": ("vergonha", None, .95, "shy"), "narrador": (None, None, .95, "")}
def _sem(s): return unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode()
def norma(p): return re.sub(r"[^a-z0-9]", "", _sem(p))
def jeito_de(j): k = _sem(j or "normal"); return next((v for n, v in JEITOS.items() if _sem(n) == k), None) or next((v for n, v in JEITOS.items() if n != "normal" and (_sem(n)[:5] in k)), JEITOS["normal"])
def silabas(p): return max(1, len(re.findall(r"[aeiouy]+", _sem(p))))
def _bocas(p):
    """Letras de uma palavra -> [(peso, abertura, largura, bico)]."""
    q, L, i = _sem(p), [], 0
    V = dict(a=(1.0, .95, 1.0, 0), e=(.9, .62, 1.12, 0), i=(.8, .34, 1.2, 0), o=(1.0, .68, .8, .55), u=(.9, .34, .6, 1.0), y=(.8, .34, 1.2, 0))
    while i < len(q):
        c = q[i]; i += 1
        if c in V: L.append(V[c])
        elif c in "mbp": L.append((.55, 0.0, 1.0, 0))
        elif c in "fv": L.append((.45, .10, 1.0, 0))
        elif c in "szxcjgtdnlrkqh" and (not L or L[-1][1] > .3): L.append((.4, .26, 1.05, 0))
        elif c == "w": L.append((.6, .3, .6, 1.0))
        elif c.isdigit(): L += [(1, .7, 1, 0), (.8, .3, 1.1, 0)]
    return L or [(1, .5, 1, 0)]
class Fala:
    """Uma linha do roteiro. dur = segundos; palavras = [(palavra, começo, fim)]; em("palavra") = quando ela é dita."""
    def __init__(s, i, quem, texto, jeito="", cortes=None):
        s.i, s.quem, s.texto, s.jeito = i, quem, texto.strip(), jeito or "normal"; r = jeito_de(s.jeito); s.cara, s.gesto = r[0], r[1]; s.cara2 = None; s.quem_ator = None; s.arquivo = None; s.env = None; s.real = False; s.chave = assinatura(quem, s.texto)
        t = .04; P = []
        for p in s.texto.split():
            d = silabas(p) * .158 / r[2] + .045; P.append((p, t, t + d)); t += d + (.30 if re.search(r"[.!?…]$", p) else .17 if re.search(r"[,;:]$", p) else .015)
        s.palavras, s.dur = P, max(.45, P[-1][2] + .08) if P else .5
        if cortes: s.palavras = [tuple(x) for x in cortes["palavras"]]; s.dur = cortes["dur"]; s.arquivo = cortes["arquivo"]; s.env = np.asarray(cortes["env"], float); s.real = True
        s._tab()
    def _tab(s):
        """Curva da boca a cada 1/60 s, com o volume da voz de verdade mandando na abertura."""
        n = int(s.dur * 60) + 2; T = np.zeros((n, 3)); T[:, 1] = 1
        for p, a, b in s.palavras:
            L = _bocas(p); w = np.cumsum([0] + [x[0] for x in L]); w = a + (b - a) * w / w[-1]
            for (x, ab, la, bi), u, v in zip(L, w, w[1:]): i, j = int(u * 60), max(int(v * 60), int(u * 60) + 1); T[i:j] = (ab, la, bi)
        if s.env is not None and len(s.env): e = np.interp(np.arange(n) / 60, np.arange(len(s.env)) / 60, s.env); T[:, 0] *= np.clip(e * 1.5, 0, 1.12) ** .8; T[e < .06, 0] = 0
        k = np.array([.25, .5, .25]); s.tab = np.stack([np.convolve(np.pad(T[:, i], 1, "edge"), k, "valid") for i in range(3)], 1)
        s.forte = [a for p, a, b in s.palavras if p.isupper() and len(p) > 1 or p.endswith("!")] or [s.palavras[max(range(len(s.palavras)), key=lambda i: silabas(s.palavras[i][0]))][1]] if s.palavras else []
    def boca(s, t):
        """Anime: a boca troca de desenho 12 vezes por segundo."""
        if t < 0 or t > s.dur: return (0.0, 1.0, 0.0)
        i = min(len(s.tab) - 1, int((math.floor(t * 12 + .25) + .5) / 12 * 60)); g = 1.2 if "grit" in s.jeito or "furi" in s.jeito else .62 if "suss" in s.jeito else 1.0; return (float(min(1.15, s.tab[i, 0] * g)), float(s.tab[i, 1]), float(s.tab[i, 2]))
    def corpo(s, t):
        """Acentos da cabeça e do tronco nas palavras fortes, para ninguém falar parado."""
        if t < -.1 or t > s.dur + .3: return None
        from .pose import NP, S
        X = np.zeros(NP); k = suave(-.1, .15, t) * suave(s.dur + .3, s.dur - .05, t); f = 1.7 if "grit" in s.jeito or "furi" in s.jeito else .6 if "suss" in s.jeito or "sombr" in s.jeito else 1.0; x = y = 0.0
        for a in s.forte[:8]: u = t - a + .06; x += math.exp(-((u - .07) / .07) ** 2) * 8 - math.exp(-((u + .06) / .07) ** 2) * 3
        for j, (p, a, b) in enumerate(s.palavras): u = t - a; y += math.exp(-((u - .05) / .09) ** 2) * (2.2 if j % 2 else 1.2)
        X[S["c"]] = np.array([x + y, 3.5 * ruido1(t * 1.5, s.i + .3), 5 * ruido1(t * 1.1, s.i + 7.7)]) * f * k; X[S["t"]] = np.array([x * .35, 1.5 * ruido1(t * 1.2, s.i + 3), 2.5 * ruido1(t * .9, s.i + 5)]) * f * k; return X
    def em(s, p, fim=False):
        """Tempo (dentro da fala) em que a palavra p começa; p pode ser número (0, 1, -1)."""
        q = s.palavras[p] if isinstance(p, int) else next((x for x in s.palavras if norma(x[0]) == norma(p)), None)
        if q is None: raise SystemExit(f'A palavra "{p}" não existe na fala {s.i + 1}: "{s.texto}"')
        return q[2] if fim else q[1]
    def __repr__(s): return f"<fala {s.i + 1} {s.quem}: {s.texto[:30]} {s.dur:.2f}s{'' if s.real else ' (estimada)'}>"
# ---- roteiro
def le_roteiro(pasta):
    """falas.txt: uma fala por linha, NOME (jeito): texto. Linhas com # ou [ são anotações e não são faladas."""
    a = os.path.join(pasta, "falas.txt")
    if not os.path.exists(a): return []
    L = []
    for l in open(a, encoding="utf-8"):
        l = l.strip()
        if not l or l[0] in "#[": continue
        m = re.match(r"^([^:(]{1,40}?)\s*(?:\(([^)]*)\))?\s*:\s*(.+)$", l)
        if not m: raise SystemExit(f'Não entendi esta linha do falas.txt: "{l}". Use: NOME (jeito): texto')
        L.append((m[1].strip(), m[3].strip(), (m[2] or "").strip()))
    return L
def carrega_falas(L, pasta):
    L = le_roteiro(pasta) if L is None else L; j = os.path.join(pasta, "audio", "tempos.json"); T = json.load(open(j, encoding="utf-8")) if os.path.exists(j) else {}; V = []; n = {}
    for i, q in enumerate(L):
        f = Fala(i, *q); k = f.chave; n[k] = n.get(k, 0) + 1; c = T.get(f"{k}-{n[k]}")
        if c and os.path.exists(os.path.join(pasta, "audio", c["arquivo"])): c = dict(c, arquivo=os.path.join(pasta, "audio", c["arquivo"])); f = Fala(i, *q, cortes=c)
        V.append(f)
    return V
def blocos(L, vozes=None, marcas=False):
    """Texto pronto para copiar: um bloco por personagem, na ordem em que aparecem."""
    vozes = vozes or {}; O_ = list(dict.fromkeys(q for q, *_ in L)); S = []
    for q in O_:
        ls = [(t, j) for p, t, j in L if p == q]; cab = f"{q.upper()}" + (f"  (voz: {vozes[q]})" if vozes.get(q) else ""); m = lambda j: (f"[{jeito_de(j)[3]}] " if marcas and j and jeito_de(j)[3] else ""); S.append((q, cab, "\n\n".join(m(j) + t for t, j in ls)))
    return S
# ---- ouvir
def carregar(c, sr=48000, canais=1):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", c, "-vn", "-ac", str(canais), "-ar", str(sr), "-f", "f32le", "-"], capture_output=True)
    if r.returncode or not r.stdout: raise SystemExit(f"Não consegui abrir o áudio {os.path.basename(c)}: {r.stderr.decode()[-300:]}")
    x = np.frombuffer(r.stdout, np.float32).astype(float); return x if canais == 1 else x.reshape(-1, canais)
def salvar(c, x, sr=48000):
    x = np.asarray(x); k = 1 if x.ndim == 1 else x.shape[1]; subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", str(k), "-i", "-", "-c:a", "pcm_s16le", c], input=np.clip(x, -1, 1).astype(np.float32).tobytes(), check=True)
def envelope(x, sr, hz=60, janela=.03):
    n = max(1, int(janela * sr)); c = np.cumsum(np.r_[0, x * x]); i = (np.arange(int(len(x) / sr * hz) + 1) / hz * sr).astype(int); a, b = np.clip(i - n // 2, 0, len(x)), np.clip(i + n // 2, 0, len(x)); return np.sqrt((c[b] - c[a]) / np.maximum(b - a, 1))
def modelo():
    d = os.path.join(CACHE, MOD)
    if not os.path.exists(os.path.join(d, "ok")):
        os.makedirs(CACHE, exist_ok=True); print("Baixando o ouvido (modelo de fala, uns 480 MB, só na primeira vez)...", flush=True); tar = os.path.join(CACHE, "modelo.tar.bz2")
        if subprocess.run(["curl", "-fsSL", "--retry", "3", "-m", "900", "-o", tar, URL]).returncode: raise OSError("não consegui baixar o modelo de fala")
        with tarfile.open(tar) as t: t.extractall(CACHE, filter="data")
        os.remove(tar); open(os.path.join(d, "ok"), "w").close()
    return d
_rec = None
def transcrever(x):
    """x: áudio em 16 kHz -> [dict(p, t, fim)]"""
    global _rec; x = np.asarray(x, np.float32)
    if _rec is None: import sherpa_onnx; d = modelo() + "/"; _rec = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=d + "encoder.int8.onnx", decoder=d + "decoder.int8.onnx", joiner=d + "joiner.int8.onnx", tokens=d + "tokens.txt", num_threads=min(4, os.cpu_count() or 2), model_type="nemo_transducer")
    dur = len(x) / 16000; out = []; i = 0; J = 30 * 16000; e = np.convolve(np.abs(x), np.ones(4000) / 4000, "same") if len(x) > J else None
    while i < len(x):
        j = min(len(x), i + J)
        if j < len(x): a = i + int(J * .55); j = a + int(np.argmin(e[a:j]))
        s = _rec.create_stream(); s.accept_waveform(16000, np.concatenate([x[i:j], np.zeros(8000, np.float32)])); _rec.decode_stream(s); R = s.result; ds = getattr(R, "durations", None) or [.16] * len(R.tokens)
        for t, a, b in zip(R.tokens, R.timestamps, ds):
            a += i / 16000
            if t.startswith((" ", "▁")) or not out: out.append([t.strip(" ▁"), a, a + b])
            else: out[-1][0] += t; out[-1][2] = a + b if norma(t) else out[-1][2]
        i = j
    out = [dict(p=p, t=a, fim=min(b, dur)) for p, a, b in out if norma(p)]
    for a, b in zip(out, out[1:]): a["fim"] = max(a["t"] + .05, min(a["fim"], b["t"]))
    return out
def casar(rot, ouv):
    """Alinha letra por letra o roteiro com o que foi ouvido. Devolve [(t, fim, certeza)] por palavra e a semelhança geral (0 a 1)."""
    A = [(c, i) for i, p in enumerate(rot) for c in norma(p)]; B = []
    for o in ouv: q = norma(o["p"]); B += [(c, o["t"] + (o["fim"] - o["t"]) * k / len(q), o["t"] + (o["fim"] - o["t"]) * (k + 1) / len(q)) for k, c in enumerate(q)]
    if not A or not B: return [(0, .1, 0)] * len(rot), 0.0
    a, b = np.array([ord(c) for c, _ in A]), np.array([ord(c) for c, _, _ in B]); n, m = len(a), len(b); V = np.array([ord(c) for c in "aeiou"]); C = np.where(a[:, None] == b[None], 0.0, np.where(np.isin(a, V)[:, None] & np.isin(b, V)[None], .6, 1.1)); G = .62; D = np.zeros((n + 1, m + 1)); D[0] = np.arange(m + 1) * G; D[:, 0] = np.arange(n + 1) * G
    for d in range(2, n + m + 1): i = np.arange(max(1, d - m), min(n, d - 1) + 1); j = d - i; D[i, j] = np.minimum(np.minimum(D[i - 1, j], D[i, j - 1]) + G, D[i - 1, j - 1] + C[i - 1, j - 1])
    T, ok, i, j, c_ = [None] * n, 0, n, m, np.zeros(n)
    while i and j:
        if D[i, j] == D[i - 1, j - 1] + C[i - 1, j - 1]: T[i - 1] = B[j - 1][1:]; c_[i - 1] = C[i - 1, j - 1] == 0; ok += c_[i - 1]; i -= 1; j -= 1
        elif D[i, j] == D[i - 1, j] + G: i -= 1
        else: j -= 1
    P = [None] * len(rot); N = np.zeros(len(rot)); K = np.zeros(len(rot))
    for k, ((c, w), t) in enumerate(zip(A, T)):
        K[w] += 1; N[w] += c_[k]
        if t and c_[k]: P[w] = (min(t[0], P[w][0]), max(t[1], P[w][1])) if P[w] else t
    fim = ouv[-1]["fim"]; i = 0
    while i < len(P):
        if P[i]: i += 1; continue
        j = i
        while j < len(P) and not P[j]: j += 1
        x = P[i - 1][1] if i else 0.0; y = max(P[j][0] if j < len(P) else fim, x + .06 * (j - i))
        for k in range(i, j): P[k] = (x + (y - x) * (k - i) / (j - i), x + (y - x) * (k - i + 1) / (j - i))
        i = j
    out, ant = [], 0.0
    for k, (x, y) in enumerate(P): x = max(x, ant); y = max(y, x + .05); out.append((x, y, N[k] / max(K[k], 1))); ant = x + .05
    return out, 2 * ok / max(1, n + m)
def _mfcc(x, sr, passo=.02):
    n, h = int(.04 * sr), int(passo * sr); q = max(1, (len(x) - n) // h); F = np.abs(np.fft.rfft(np.stack([x[i * h:i * h + n] for i in range(q)]) * np.hanning(n), 1024)) ** 2; f = np.fft.rfftfreq(1024, 1 / sr); m = np.linspace(2595 * np.log10(1 + 100 / 700), 2595 * np.log10(1 + min(7000, sr / 2) / 700), 28); hz = 700 * (10 ** (m / 2595) - 1)
    L = np.log(F @ np.stack([np.clip(np.minimum((f - hz[i]) / (hz[i + 1] - hz[i]), (hz[i + 2] - f) / (hz[i + 2] - hz[i + 1])), 0, None) for i in range(26)]).T + 1e-8); L = (L - L.mean(0)) / (L.std(0) + 1e-6); return np.concatenate([L, L.mean(1, keepdims=True) * 3], 1)
def alinhar_sem_modelo(x, rot):
    """Plano B sem o modelo: compara com uma leitura robótica do roteiro (espeak-ng). Precisa saber quais falas estão no arquivo."""
    import espeakng_loader; E = ctypes.CDLL(espeakng_loader.get_library_path()); sr = E.espeak_Initialize(2, 400, str(espeakng_loader.get_data_path()).encode(), 0); E.espeak_SetVoiceByName(b"pt-br"); buf = []; CB = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.POINTER(ctypes.c_short), ctypes.c_int, ctypes.c_void_p)
    def ouve(w, n, ev):
        if w and n: buf.append(np.ctypeslib.as_array(w, (n,)).copy())
        return 0
    cb = CB(ouve); E.espeak_SetSynthCallback(cb); M, tam = [], 0
    for p in rot:
        buf.clear(); t = p.encode() + b"\0"; E.espeak_Synth(t, ctypes.c_size_t(len(t)), 0, 1, 0, 1, None, None); E.espeak_Synchronize(); w = np.concatenate(buf) if buf else np.zeros(sr // 10, np.int16); g = np.nonzero(np.abs(w) > 250)[0]; w = w[g[0]:g[-1]] if len(g) else w; n0 = len(w); w = np.concatenate([w, np.zeros(int(sr * (.28 if p[-1] in ".!?…" else .14 if p[-1] in ",;:" else 0)), np.int16)]); M.append((tam, n0, w)); tam += len(w)
    s = np.concatenate([w for *_, w in M]).astype(float) / 32768; s += np.random.default_rng(0).standard_normal(len(s)) * 1e-4; A, B = _mfcc(s, sr), _mfcc(x, 16000); C = np.sqrt(np.maximum(0, (A ** 2).sum(1)[:, None] + (B ** 2).sum(1)[None] - 2 * A @ B.T)); n, m = C.shape; D = np.full((n + 1, m + 1), 1e18); D[0, 0] = 0
    for d in range(2, n + m + 1): i = np.arange(max(1, d - m), min(n, d - 1) + 1); j = d - i; D[i, j] = C[i - 1, j - 1] + np.minimum(np.minimum(D[i - 1, j] + .6, D[i, j - 1] + .25), D[i - 1, j - 1])
    i, j, cam = n, m, np.zeros(n + 1, int)
    while i > 0 and j > 0: cam[i] = j; o = (D[i - 1, j - 1], D[i - 1, j] + .6, D[i, j - 1] + .25); k = int(np.argmin(o)); i, j = (i - 1, j - 1) if k == 0 else (i - 1, j) if k == 1 else (i, j - 1)
    pos = lambda a: float(cam[min(n, max(1, int(a / sr / .02) + 1))]) * .02; R = [[pos(a), pos(a + k), .9] for a, k, _ in M]
    for a, b in zip(R, R[1:]): b[0] = max(b[0], a[0] + .05); a[1] = min(max(a[1], a[0] + .04), b[0])
    return [tuple(r) for r in R]
def ouvir(pasta, arquivos=None, aperta=True, avisa=print):
    """Entende sozinho o que veio: tudo num arquivo só, um arquivo por personagem ou um por fala. Corta, nivela e grava audio/tempos.json."""
    L = le_roteiro(pasta); ad = os.path.join(pasta, "audio"); cd = os.path.join(ad, "cortes"); os.makedirs(cd, exist_ok=True)
    if not L: raise SystemExit("Ainda não há falas.txt nesta pasta.")
    arquivos = arquivos or [os.path.join(ad, a) for a in sorted(os.listdir(ad)) if a.lower().endswith(AUD)]
    if not arquivos: raise SystemExit(f"Nenhum áudio em {ad}. Coloque lá os arquivos que a pessoa mandou.")
    V = [Fala(i, *q) for i, q in enumerate(L)]; cont, ch = {}, []
    for f in V: cont[f.chave] = cont.get(f.chave, 0) + 1; ch.append(f"{f.chave}-{cont[f.chave]}")
    gente = list(dict.fromkeys(f.quem for f in V)); tj = os.path.join(ad, "tempos.json"); T = json.load(open(tj, encoding="utf-8")) if os.path.exists(tj) else {}; melhor = {}
    cand = [("o filme todo", list(range(len(V))))] + [(q, [f.i for f in V if f.quem == q]) for q in gente]
    try: modelo(); tem = True
    except Exception as e: tem = False; avisa(f"  aviso: {e}; vou usar o plano B (menos preciso).")
    fila, sobrou, forca = list(arquivos), [], {}
    while fila or (len(sobrou) == 1 and len(V) - len([k for k in ch if k in T]) == 1):
        if not fila:   # sobrou um áudio e falta uma fala: só pode ser ela
            arq = sobrou.pop(); forca[arq] = next(i for i, k in enumerate(ch) if k not in T); fila = [arq]; avisa(f"  Sobrou um áudio e falta uma fala: {os.path.basename(arq)} deve ser a fala {forca[arq] + 1}. Peça para a pessoa conferir essa no vídeo.")
        arq = fila.pop(0); x = carregar(arq, 48000); x16 = carregar(arq, 16000); nome = _sem(os.path.splitext(os.path.basename(arq))[0]); num = re.findall(r"\d+", nome); pelo = [i for q, i in cand[1:] if norma(q) and norma(q) in norma(nome)]; pal = lambda I: [p for i in I for p in V[i].texto.split()]
        if arq in forca: I = [forca[arq]]; R = alinhar_sem_modelo(x16, pal(I)); sc = .5
        elif tem:
            o = transcrever(x16); ts = [(casar(pal(I), o), q, I) for q, I in cand + [(f'fala {f.i + 1}', [f.i]) for f in V]]
            # pedaços seguidos de um personagem (quando a pessoa grava em partes)
            for q, I in cand: ts += [(casar(pal(I[a:b]), o), f"{q}, falas {a + 1} a {b}", I[a:b]) for a in range(len(I)) for b in range(a + 2, len(I)) if abs(len("".join(map(norma, pal(I[a:b])))) - sum(len(norma(w["p"])) for w in o)) < 30][:60]
            (R, sc), q, I = max(ts, key=lambda c: c[0][1] + .02 * (c[2] in pelo) + 1e-4 * len(c[2])); avisa(f'  {os.path.basename(arq)}: {len(x) / 48000:.1f} s, parece ser "{q}" ({sc * 100:.0f}% igual ao roteiro)')
            if sc < .45: avisa(f'  ATENÇÃO: o que foi dito não bate com o roteiro. Ouvi: "{" ".join(w["p"] for w in o)[:160]}". Pulei este arquivo.'); sobrou.append(arq); continue
        else:
            I = pelo[0] if pelo else ([int(num[0]) - 1] if num and len(arquivos) >= len(V) and 0 < int(num[0]) <= len(V) else cand[0][1]); R = alinhar_sem_modelo(x16, pal(I)); sc = .8
        e = envelope(x, 48000, 200, .02); piso = max(.0025, np.percentile(e, 97) * .045); k = 0
        for z, i in enumerate(I):
            n = len(V[i].texto.split()); r = R[k:k + n]; k += n; cer = float(np.mean([c for *_, c in r]))
            if cer < .4: avisa(f'  ATENÇÃO: não achei a fala {i + 1} ("{V[i].texto[:50]}") em {os.path.basename(arq)}.'); continue
            lim0 = R[k - n - 1][1] if k > n else 0.0; lim1 = R[k][0] if k < len(R) else len(x) / 48000; a, b = int(r[0][0] * 200), int(r[-1][1] * 200); a0, b1 = int((lim0 + .3 * max(0, r[0][0] - lim0)) * 200), int((lim1 - .3 * max(0, lim1 - r[-1][1])) * 200)
            while a > max(a0, 0) and e[min(a, len(e) - 1)] > piso: a -= 1
            while b < min(b1, len(e) - 1) and (e[b] > piso or e[min(b + 12, len(e) - 1)] > piso): b += 1
            a, b = max(0, a / 200 - .03), min(len(x) / 48000, b / 200 + .06); y = x[int(a * 48000):int(b * 48000)].copy(); W = [[p, max(0.0, u - a), v - a] for p, (u, v, _) in zip(V[i].texto.split(), r)]
            if aperta:   # pausas longas demais dentro da fala (reticências ficam mais compridas)
                for j in range(len(W) - 2, -1, -1):
                    g0, g1 = W[j][2], W[j + 1][1]; quer = .55 if "..." in W[j][0] or "…" in W[j][0] else .30
                    if g1 - g0 > quer + .15:
                        ea = e[int((a + g0) * 200):int((a + g1) * 200)]
                        if len(ea) and np.mean(ea < piso * 1.6) > .7: c0, c1 = g0 + quer / 2, g1 - quer / 2; i0, i1 = int(c0 * 48000), int(c1 * 48000); w = np.linspace(0, 1, 480); y = np.r_[y[:i0], y[i0:i0 + 480] * (1 - w) + y[i1:i1 + 480] * w, y[i1 + 480:]]; [q_.__setitem__(slice(1, 3), [q_[1] - (c1 - c0), q_[2] - (c1 - c0)]) for q_ in W[j + 1:]]
            F = np.fft.rfft(y); fq = np.fft.rfftfreq(len(y), 1 / 48000); y = np.fft.irfft(F * (1 / (1 + (70 / np.maximum(fq, 1)) ** 4)), len(y)); ee = envelope(y, 48000); m = ee[ee > max(piso, ee.max() * .12)]; g = min(.11 / max(np.sqrt(np.mean(m ** 2)), 1e-4), 12) if len(m) else 1; y = y * g; y = np.tanh(y * 1.05) / 1.05 if np.abs(y).max() > .9 else y; h = min(len(y) // 4, 480); y[:h] *= np.linspace(0, 1, h); y[-h * 2:] *= np.linspace(1, 0, h * 2)
            ne = f"fala_{i + 1:02d}.wav"; ee = envelope(y, 48000); ee = ee / max(np.percentile(ee, 96), 1e-4); d = len(y) / 48000
            if i in melhor and melhor[i] >= cer * sc: continue
            melhor[i] = cer * sc; salvar(os.path.join(cd, ne), y); T[ch[i]] = dict(arquivo="cortes/" + ne, dur=round(d, 3), palavras=[[p, round(min(u, d - .04), 3), round(min(max(v, u + .04), d), 3)] for p, u, v in W], env=[round(float(q), 2) for q in ee], texto=V[i].texto)
    T = {k: T[k] for k in ch if k in T}; json.dump(T, open(tj, "w", encoding="utf-8"), ensure_ascii=False); fal = [f for f, k in zip(V, ch) if k not in T]
    avisa(f"  prontas: {len(V) - len(fal)} de {len(V)} falas ({sum(c['dur'] for c in T.values()):.1f} s de voz)"); [avisa(f'  falta a fala {f.i + 1}, {f.quem}: "{f.texto}"') for f in fal]; return fal
