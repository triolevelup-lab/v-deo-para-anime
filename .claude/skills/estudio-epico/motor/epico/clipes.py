"""Movimentos de gente de verdade (captura), prontos para qualquer personagem. a.faz("chute_alto", t) toca um; golpe, anda e as bases já usam sozinhos."""
import glob
from .pose import *
ARQ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "movimentos.npz")
class Clipe:
    def __init__(s, nome, X, r, hz, m=None): s.nome, s.X, s.r, s.hz, s.m = nome, np.asarray(X, float), np.asarray(r, float), hz, dict(m or {}); s.dur = (len(s.X) - 1) / hz
    def _em(s, A, u): x = lim(u * s.hz, 0, len(A) - 1.0001); i = int(x); return A[i] + (A[i + 1] - A[i]) * (x - i)
    def pose(s, u, esq=False, exagero=1.0):
        X = s._em(s.X, u); q = X[S["qr"]]; X[S["qr"]] = q - 360 * np.round(q / 360)
        if exagero != 1.0: X = exagera(X, s.media, exagero)
        return espelha(X) if esq else X
    def raiz(s, u, esq=False): x, y, g = s._em(s.r, u); return np.array([-x if esq else x, y, 0.0]), (-g if esq else g)
    @property
    def media(s):
        if getattr(s, "_m", None) is None: s._m = s.X.mean(0)
        return s._m
def exagera(X, M, k):
    """Exagero de anime: tronco e bacia giram mais, o corpo afunda mais; mão e pé ficam onde o movimento real pôs."""
    Y = X.copy()
    for n, f in (("t", 1.0), ("b", 1.0), ("c", .4)): Y[S[n]] = M[S[n]] + (X[S[n]] - M[S[n]]) * (1 + (k - 1) * f)
    q = S["q"].start; Y[q + 2] = X[q + 2] + (X[q + 2] - M[q + 2]) * (k - 1) * .5; return Y
# a captura não gravou os dedos: cada tipo de movimento ganha a mão certa
_FECHADA = ("b_guarda", "b_guarda2", "combo_boxe", "guarda_recua", "kata", "esquiva", "rolamento_luta", "chute_no_ar", "mortal_chute", "espadachim", "gorila", "comemora", "c_correr", "c_correr_inclinado", "c_trote", "c_apressado"); _ABERTA = ("mao_faca", "defesa", "conjura", "empurra", "acena", "toca_aqui", "surpresa", "medo", "mortal_mao", "estrela", "estrela_mortal", "parafuso", "voadora", "levanta_costas", "levanta_brucos", "levanta_lado", "queda_frente", "queda_costas")
def _maos(c):
    k = (1, 1, 1) if c.nome in _FECHADA or c.m.get("tipo") == "golpe" else (.10, .16, .05) if c.nome in _ABERTA else None
    if c.nome in _ABERTA: k = (.10, .16, .05)
    t = np.arange(len(c.X)) / c.hz
    for n, f in (("de", 0.0), ("dd", 1.9)):
        if k: c.X[:, S[n]] = k
        else: c.X[:, S[n]] = np.stack([.20 + .07 * np.sin(t * 1.3 + f), .40 + .09 * np.sin(t * 1.1 + f + .8), .18 + .05 * np.sin(t * .9 + f)], 1)   # mão solta: nunca dois dedos iguais nem parada
_B = {}
def banco():
    if not _B:
        z = np.load(ARQ, allow_pickle=False); M = json.loads(str(z["meta"])); esc = z["esc"].astype(float)
        for n, m in M.items(): _B[n] = Clipe(n, z[n + "_X"].astype(float) * esc, z[n + "_r"].astype(float), m["hz"], m); _maos(_B[n])
    return _B
def clipe(n):
    if isinstance(n, Clipe): return n
    B = banco()
    if n not in B:
        if n.endswith(".bvh"):
            from .captura import le_bvh, converte
            k = converte(*le_bvh(n)); _B[n] = Clipe(n, k["X"], k["r"], k["hz"]); return _B[n]
        raise SystemExit(f'Não tenho o movimento "{n}". Os que existem: {", ".join(sorted(B))}')
    return B[n]
def tempo(ks):
    """[(tempo do filme, tempo do clipe)] -> função suave que nunca anda para trás (é aqui que mora a batida: prende, dispara, segura)."""
    from scipy.interpolate import PchipInterpolator
    a, b = zip(*ks); f = PchipInterpolator(a, b); return lambda t: float(f(lim(t, a[0], a[-1])))
# ---- ligação com o resto do motor
JEITOS = dict(andar="c_normal", normal="c_normal", confiante="c_confiante", triste="c_triste", cansado="c_triste", furtivo="c_furtivo", crianca="c_crianca", pesado="c_pesado", trote="c_trote", correr="c_correr", recuar="c_recuar", legal="c_legal", timido="c_timido", apressado="c_apressado", machucado="c_machucado", idoso="c_cansado", zumbi="c_zumbi", calmo="c_andar")
VEL = dict(andar=1.45, confiante=1.5, triste=.9, cansado=.8, furtivo=1.0, crianca=1.9, pesado=1.3, trote=2.9, correr=5.6, disparada=11.0, ninja=11.0, recuar=1.1, legal=1.35, timido=.75, apressado=2.0, machucado=.6, idoso=.5, zumbi=.8, calmo=1.1)
BASES = dict(luta=("b_guarda", "b_guarda2"), guarda="b_guarda", parado=("b_forte", "b_escuta", "b_parado", "b_calmo"), neutro="b_parado", espera="b_escuta", atento="b_parado", impaciente="b_forte")
def golpe(n):
    c = banco().get(n); return c if c is not None and c.m.get("tipo") == "golpe" else None
def passo(jeito, v, perna):
    """(clipe, metros por ciclo, esticada da passada) para andar a v m/s com uma perna desse tamanho."""
    c = banco()[JEITOS[jeito]]; p0 = c.m["passo"] * perna; d = c.dur if c.dur > .45 else c.dur * 1.7; k = lim((v / (p0 / d)) ** .5, .72, 1.34); return c, p0 * k, k
def passada(c, f, k=1.0):
    X = c.pose((f % 1) * c.dur)
    for n in ("fe", "fd"): X[S[n].start + 1] *= k
    for n in ("me", "md"): X[S[n].start + 1] *= 1 + (k - 1) * .5
    return X
_FIXOS = [S[n] for n in ("fe", "fd", "ae", "ad", "ke", "kd", "xe", "xd", "ye", "yd", "Pe", "Pd", "de", "dd", "corpo", "ar", "he", "hd", "ce", "cd")]
def viva(u, k=1.0, nome="b_forte"):
    """O balanço de uma pessoa de verdade parada (respira, troca o peso), para somar em qualquer pose e ela não virar estátua."""
    c = banco()[nome]; X = (c.pose(u % c.dur) - c.media) * k
    for q in _FIXOS: X[q] = 0
    return X
def voo(c):
    """Salto do clipe: (sai do chão, pousa, altura da bacia acima da corda em pernas)."""
    if "voo" not in c.m:
        z = np.minimum(c.X[:, S["fe"].start + 2], c.X[:, S["fd"].start + 2]); a = z > .045; best = (0, 0); i = 0
        while i < len(a):
            if a[i]:
                j = i
                while j + 1 < len(a) and a[j + 1]: j += 1
                best = max(best, (j - i, i)); i = j
            i += 1
        n, i = best; i0, i1 = max(0, i - 1), min(len(a) - 1, i + n + 1); q = c.X[i0:i1 + 1, S["q"].start + 2]; c.m["voo"] = (i0 / c.hz, i1 / c.hz, float(max(0.0, (q - np.linspace(q[0], q[-1], len(q))).max())))
    return c.m["voo"]
def no_ar(c, u):
    """Pose do clipe sem a altura do salto (quem dá a altura é o arco do pulo)."""
    a, b, h = voo(c); X = c.pose(u)
    if a < u < b: q = (u - a) / (b - a); z = 4 * h * q * (1 - q); X[S["q"].start + 2] -= z; X[S["fe"].start + 2] -= z; X[S["fd"].start + 2] -= z
    return X
# conversa: trechos em que as mãos falam (clipe, começo, fim), do mais calmo ao mais bravo
FALANDO = [("explica", 2.0, 5.2), ("explica", 4.0, 7.9), ("discute", .6, 3.2), ("explica", .3, 3.0), ("discute", 2.2, 5.3), ("briga_fala", .2, 3.6)]
ALTO = ("me", "md", "ce", "cd", "he", "hd", "oe", "od", "t", "b", "c")
