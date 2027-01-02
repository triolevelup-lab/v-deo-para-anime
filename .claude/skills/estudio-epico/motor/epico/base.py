"""Matemática e tempo. Metros, Z para cima, frente do personagem = +Y."""
import numpy as np, math, hashlib, json, os
PI = math.pi
def v3(*a): return np.array(a[0] if len(a) == 1 else a, float)
def pos3(p): p = list(p); return np.array(p + [0.0] * (3 - len(p)), float)
def lim(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def mix(a, b, t): return a + (b - a) * t
def suave(a, b, x): x = lim((x - a) / (b - a) if b != a else float(x >= a)); return x * x * (3 - 2 * x)
def norm(v): v = np.asarray(v, float); n = math.sqrt(float(v @ v)); return v / n if n > 1e-9 else v * 0
def dist(a, b): d = np.asarray(a, float) - np.asarray(b, float); return math.sqrt(float(d @ d))
def rng(*s): return np.random.default_rng(int(hashlib.md5(repr(s).encode()).hexdigest()[:12], 16))
def assinatura(*o): return hashlib.md5(json.dumps(o, sort_keys=True, default=str).encode()).hexdigest()[:16]
def cor(c):
    """'#rrggbb', nome ou (r,g,b) 0-1 -> tupla 0-1 (sRGB)."""
    if isinstance(c, str):
        c = CORES.get(c, c).lstrip("#"); c = "".join(x * 2 for x in c) if len(c) == 3 else c; return tuple(int(c[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return tuple(float(x) for x in c)
CORES = dict(preto="#16161c", branco="#f2f0ea", cinza="#8a8d94", grafite="#33363f", vermelho="#c8262b", vinho="#6d1628", laranja="#f0761f", amarelo="#f5bf2a", dourado="#d9a032",
    verde="#2f9e4f", musgo="#4d5b34", menta="#63d0ae", azul="#2760c8", marinho="#1b2547", ciano="#26c3e6", roxo="#6a35c0", lilas="#b39be8", rosa="#ef6fa6", marrom="#6a432a", bege="#d9c19a", creme="#efe0c0", jeans="#3d5a86",
    pele1="#ffe0c8", pele2="#f3c29c", pele3="#dda680", pele4="#b07a58", pele5="#7c5140", pele6="#563a30")
# ---- curvas de tempo
def _volta(t): c = 1.9; return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2
def _mola(t): return 1 - math.exp(-6.5 * t) * math.cos(13 * t) if t < 1 else 1.0
def _quica(t):
    for a, b, c in ((1 / 2.75, 0, 0), (2 / 2.75, 1.5 / 2.75, .75), (2.5 / 2.75, 2.25 / 2.75, .9375), (9, 2.625 / 2.75, .984375)):
        if t < a: return 7.5625 * (t - b) ** 2 + c
    return 1.0
FACIL = dict(lin=lambda t: t, suave=lambda t: t * t * (3 - 2 * t), entra=lambda t: t * t * t, sai=lambda t: 1 - (1 - t) ** 3, estala=lambda t: 1 - (1 - t) ** 6, arranca=lambda t: t ** 5,
    volta=_volta, puxa=lambda t: t * t * (2.9 * t - 1.9), mola=_mola, quica=_quica, seco=lambda t: 0.0 if t < 1 else 1.0, dois=lambda t: 4 * t ** 3 if t < .5 else 1 - (2 - 2 * t) ** 3 / 2)
def chave(t, ks, modo="suave"):
    """Valor em t de [(tempo, valor[, curva que CHEGA nele])]. Valor pode ser número ou vetor."""
    if t <= ks[0][0]: return _v(ks[0][1])
    for a, b in zip(ks, ks[1:]):
        if t < b[0]: return mix(_v(a[1]), _v(b[1]), FACIL[b[2] if len(b) > 2 else modo]((t - a[0]) / max(1e-9, b[0] - a[0])))
    return _v(ks[-1][1])
def _v(x): return np.asarray(x, float) if isinstance(x, (tuple, list, np.ndarray)) else float(x)
def spline(t, ks):
    """Catmull-Rom por [(tempo, vetor)]: caminho que passa por todos os pontos sem quina."""
    n = len(ks)
    if t <= ks[0][0]: return _v(ks[0][1])
    if t >= ks[-1][0]: return _v(ks[-1][1])
    i = next(k for k in range(n - 1) if t < ks[k + 1][0]); p0, p1, p2, p3 = (_v(ks[lim(j, 0, n - 1)][1]) for j in (i - 1, i, i + 1, i + 2)); u = (t - ks[i][0]) / (ks[i + 1][0] - ks[i][0])
    return .5 * (2 * p1 + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (3 * p1 - p0 - 3 * p2 + p3) * u ** 3)
def ruido1(t, s=0):
    i = math.floor(t); f = t - i; f = f * f * (3 - 2 * f); h = lambda k: (math.sin((k + s * 57.31) * 127.1) * 43758.5453) % 1 * 2 - 1
    return h(i) * (1 - f) + h(i + 1) * f
def ruido3(t, s=0): return np.array([ruido1(t, s), ruido1(t, s + 11), ruido1(t, s + 23)])
# ---- rotações (matrizes 3x3, colunas = eixos)
def rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def eixo(k, a):
    x, y, z = norm(k); c, s = math.cos(a), math.sin(a); C = 1 - c
    return np.array([[c + x * x * C, x * y * C - z * s, x * z * C + y * s], [y * x * C + z * s, c + y * y * C, y * z * C - x * s], [z * x * C - y * s, z * y * C + x * s, c + z * z * C]])
def euler(p=0, l=0, g=0):
    """p = inclina para a frente (+), l = inclina para a direita (+), g = gira para a esquerda (+). Radianos."""
    return rz(g) @ rx(-p) @ ry(l)
def rumo(d): return math.atan2(-d[0], d[1])   # ângulo g que faz +Y apontar para d
def base_y(y, z=(0, 0, 1)):
    """Matriz com a coluna Y em y e Z o mais perto possível de z."""
    y = norm(y); x = np.cross(y, z); n = np.linalg.norm(x); x = x / n if n > 1e-6 else norm(np.cross(y, (1, 0, 0) if abs(y[0]) < .9 else (0, 1, 0))); return np.stack([x, y, np.cross(x, y)], 1)
def base_z(z, y=(0, 1, 0)):
    z = norm(z); x = np.cross(y, z); n = np.linalg.norm(x); x = x / n if n > 1e-6 else norm(np.cross((1, 0, 0), z)); return np.stack([x, np.cross(z, x), z], 1)
def quat(R):
    R = np.asarray(R); t = R[0, 0] + R[1, 1] + R[2, 2]
    if t > 0: s = math.sqrt(t + 1) * 2; q = (s / 4, (R[2, 1] - R[1, 2]) / s, (R[0, 2] - R[2, 0]) / s, (R[1, 0] - R[0, 1]) / s)
    else:
        i = int(np.argmax(np.diag(R))); j, k = (i + 1) % 3, (i + 2) % 3; s = math.sqrt(max(1e-12, 1 + R[i, i] - R[j, j] - R[k, k])) * 2; q = [0] * 4; q[0] = (R[k, j] - R[j, k]) / s; q[1 + i] = s / 4; q[1 + j] = (R[j, i] + R[i, j]) / s; q[1 + k] = (R[k, i] + R[i, k]) / s
    return np.array(q)
def de_quat(q):
    """(...,4) wxyz -> (...,3,3)"""
    q = np.asarray(q, float); q = q / np.maximum(np.linalg.norm(q, axis=-1, keepdims=True), 1e-9); w, x, y, z = np.moveaxis(q, -1, 0)
    return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], -1), np.stack([2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], -1), np.stack([2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)], -1)], -2)
def qmix(a, b, t):
    b = np.where((a * b).sum(-1, keepdims=True) < 0, -b, b); q = a + (b - a) * t; return q / np.maximum(np.linalg.norm(q, axis=-1, keepdims=True), 1e-9)
def rmix(A, B, t): return de_quat(qmix(quat(A), quat(B), t))
def m4(R=np.eye(3), p=(0, 0, 0), s=1.0): M = np.eye(4); M[:3, :3] = np.asarray(R) * s; M[:3, 3] = p; return M
