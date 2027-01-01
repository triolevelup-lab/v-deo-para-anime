"""Monta movimentos.npz a partir da captura livre da CMU (mocap.cs.cmu.edu, financiada pela NSF EIA-0196217; conversão BVH de Bruce Hahne). Só é preciso rodar para mudar o banco:
python -m epico.banco <pasta com data/NNN/NNN_MM.bvh>"""
import sys
from concurrent.futures import ProcessPoolExecutor
from .captura import *
from .clipes import ARQ
# golpe: nome, arquivo, início, recolhe (fim da preparação), bate, fim, arma, alvo padrão, força natural
GOLPES_C = [
 ("direto", "14_02", 22.98, 23.38, 23.52, 24.15, "maoD", "cabeca"), ("jab", "79_08", 1.72, 1.94, 2.07, 2.36, "maoE", "cabeca"), ("cruzado", "14_01", 36.80, 37.16, 37.38, 37.95, "maoD", "cabeca"), ("gancho", "14_01", 23.20, 23.58, 23.80, 24.25, "maoD", "cabeca"),
 ("gancho_baixo", "14_03", 20.25, 20.55, 20.72, 21.20, "maoD", "barriga"), ("uppercut", "14_02", 14.30, 14.78, 15.03, 15.55, "maoD", "queixo"), ("mergulho", "17_10", 17.48, 17.84, 18.09, 18.66, "maoD", "cabeca"), ("direto_longo", "135_09", 2.05, 2.32, 2.56, 3.05, "maoD", "peito"),
 ("chute_alto", "135_07", 5.86, 6.20, 6.45, 7.10, "peD", "cabeca"), ("chute_frontal", "135_04", 6.26, 6.62, 6.78, 7.25, "peD", "barriga"), ("chute_lateral", "135_11", 4.48, 4.90, 5.08, 5.75, "peD", "peito"), ("chute_baixo", "141_14", 3.28, 3.45, 3.62, 4.00, "peD", "coxa"),
 ("voadora", "75_16", 1.55, 1.86, 2.07, 2.45, "peD", "peito"), ("giratorio", "90_07", 5.20, 5.66, 5.88, 6.50, "peE", "cabeca"), ("martelo", "86_06", 49.65, 49.99, 50.15, 50.55, "maoD", "cabeca"),
 ("corte", "124_07", 2.00, 2.62, 2.98, 3.75, "maoD", "peito"), ("corte_alto", "86_06", 49.65, 49.99, 50.15, 50.55, "maoD", "peito"), ("estocada", "135_09", 2.05, 2.32, 2.56, 3.05, "maoD", "peito")]
# solto: nome, arquivo, início, fim, opções (lento = gravado acelerado; punho = mãos fechadas; fixo = fica no lugar; loop = emenda o fim no começo)
SOLTOS = [
 ("queda_costas", "90_18", .50, 1.60, {}), ("queda_frente", "90_16", 3.05, 4.30, {}), ("queda_girando", "90_12", 3.85, 5.05, {}), ("levanta_costas", "140_08", 1.35, 5.35, {}), ("levanta_brucos", "140_01", .95, 4.75, {}), ("levanta_lado", "139_17", 1.3, 5.3, {}),
 ("mortal_tras", "87_03", .90, 1.95, {}), ("mortal_lado", "90_08", 1.30, 2.45, {}), ("mortal_mao", "90_14", 3.30, 5.60, {}), ("estrela", "90_02", 2.75, 4.50, {}), ("estrela_mortal", "88_05", .03, 1.20, dict(lento=.52)), ("parafuso", "85_02", 3.45, 6.0, {}), ("giro_360", "75_09", 1.0, 2.1, {}), ("pulo_longo", "127_21", .35, 1.75, {}), ("pulo_alto", "118_05", 1.1, 3.0, {}), ("pulo_frente", "16_05", .55, 1.95, {}), ("rolamento", "127_23", .25, 1.95, {}), ("rolamento_luta", "128_10", .30, 2.55, {}), ("desliza_baixo", "127_29", .2, 1.45, {}), ("chute_no_ar", "88_06", .15, 1.10, dict(lento=.55)), ("mortal_chute", "87_01", 1.35, 2.95, {}),
 ("esquiva", "76_03", 6.45, 8.1, dict(punho=1)), ("abaixa", "77_09", 1.45, 4.2, {}), ("guarda_recua", "76_03", 1.0, 5.0, dict(punho=1)), ("defesa", "135_05", .45, 1.45, dict(punho=1)), ("mao_faca", "135_10", 1.55, 2.75, {}), ("kata", "135_01", 4.55, 10.2, dict(punho=1)),
 ("arremessa", "124_01", 1.9, 4.75, {}), ("conjura", "120_03", 1.75, 4.9, {}),
 ("combo_boxe", "79_08", 1.35, 3.1, dict(punho=1)), ("espadachim", "02_08", .3, 7.0, dict(punho=1)),
 ("explica", "19_08", 1.9, 10.5, {}), ("discute", "19_10", 1.9, 7.3, {}), ("briga_fala", "18_10", 1.9, 5.6, {}), ("ri", "13_14", 0.3, 7.5, {}), ("gargalha", "13_15", .3, 7.8, {}), ("surpresa", "120_15", 3.0, 7.3, {}), ("acena", "141_16", .05, 2.3, {}), ("da_de_ombros", "141_21", .45, 1.35, {}), ("comemora", "142_09", 1.6, 6.2, {}), ("medo", "142_16", 8.0, 11.0, {}), ("procura", "139_01", 1.0, 8.5, {}), ("boceja", "141_13", .2, 6.0, {}), ("gorila", "120_02", 1.5, 6.0, {}), ("danca", "141_12", .7, 4.5, {}), ("danca_rua", "85_14", 2.9, 9.5, {}), ("empurra", "81_06", .5, 5.0, {}), ("senta", "143_18", 0.3, 4.0, {}), ("toca_aqui", "141_22", 0, 2.5, {}), ("aperta_mao", "141_23", 0, 3.0, {}),
 ("b_guarda", "13_17", 33.5, 36.95, dict(loop=1, min=2.3, fixo=1, punho=1)), ("b_guarda2", "14_02", 10.1, 13.15, dict(loop=1, min=2.0, fixo=1, punho=1)), ("b_parado", "139_02", 1.0, 7.5, dict(loop=1, fixo=1)), ("b_forte", "137_41", 18.0, 26.0, dict(loop=1, fixo=1)), ("b_escuta", "18_08", 2.6, 9.8, dict(loop=1, fixo=1)), ("b_calmo", "113_16", .2, 5.7, dict(loop=1, fixo=1, min=2.6))]
# andar em ciclo: nome do jeito, arquivo, início, fim
CICLOS = [("andar", "136_20", .5, 8), ("confiante", "132_42", 1.8, 5), ("normal", "137_29", 2, 9), ("triste", "142_05", 4, 12), ("cansado", "142_07", 4, 12), ("furtivo", "142_22", 3, 9), ("crianca", "142_06", 3, 5.4), ("pesado", "137_42", 2.5, 6), ("legal", "142_04", 3, 8), ("timido", "142_19", 3, 8), ("apressado", "142_14", 2.5, 4.0), ("trote", "35_17", 0, 99), ("correr", "143_01", 0, 99), ("correr_inclinado", "127_03", 0, 99), ("machucado", "139_19", 1.5, 6), ("recuar", "111_01", 1, 6), ("zumbi", "120_22", 2, 8)]
def _abre(pasta, a): return le_bvh(os.path.join(pasta, "data", f"{int(a.split('_')[0]):03d}", a + ".bvh"), 1)
def _ext(k, arma, esc=True):
    X = k["X"]; l = arma[-1].lower(); return np.linalg.norm(X[:, S["m" + l]], axis=1) if arma[:3] == "mao" else np.linalg.norm(X[:, S["f" + l]] - X[:, S["q"]] + [0, 0, -1], axis=1)
def um(q):
    tipo, pasta, d = q
    try:
        if tipo == "g":
            n, a, t0, tc, tb, t1, arma, alvo = d; B = _abre(pasta, a); k = converte(*B, t0=t0, t1=t1); hz = k["hz"]; X = k["X"]; e = _ext(k, arma); i, j = int((tb - t0 - .07) * hz), int((tb - t0 + .07) * hz); b = (i + int(np.argmax(e[i:j + 1]))) / hz; X[:, S["de"]] = X[:, S["dd"]] = PUNHO; return n, k, dict(tipo="golpe", recolhe=round(tc - t0, 3), bate=round(b, 3), arma=arma, alvo=alvo, fonte=a, ext=round(float(e[i:j + 1].max()), 2))
        if tipo == "s":
            n, a, t0, t1, o = d; B = list(_abre(pasta, a)); B[3] = B[3] * o.get("lento", 1.0); e = o.get("lento", 1.0); k = converte(*B, t0=t0 / e, t1=t1 / e, fixo=bool(o.get("fixo"))); X = k["X"]
            if o.get("punho"): X[:, S["de"]] = X[:, S["dd"]] = PUNHO
            if o.get("loop"): k = emenda(k, o.get("min", 3.4))
            return n, k, dict(tipo="base" if o.get("loop") else "solto", fonte=a)
        n, a, t0, t1 = d; k = converte(*_abre(pasta, a), t0=t0, t1=t1); k, p = ciclo_de(k, n == "recuar"); return "c_" + n, k, dict(tipo="ciclo", passo=round(p, 4), dur=round((len(k["X"]) - 1) / k["hz"], 3), fonte=a)
    except Exception as e: return d[0], None, f"{type(e).__name__}: {e}"
def _peso(): w = np.ones(NP); w[S["qr"]] = w[S["b"]] = w[S["t"]] = w[S["c"]] = 1 / 40; w[S["he"]] = w[S["hd"]] = w[S["ae"]] = w[S["ad"]] = 1 / 90; w[S["ce"]] = w[S["cd"]] = 0; return w
def emenda(k, minimo=3.4, cruza=.45):
    """Acha o melhor ponto para repetir e dissolve o fim no começo."""
    X, hz = k["X"], k["hz"]; w = _peso(); V = np.gradient(X, axis=0) * 6; Z = np.concatenate([X * w, V * w], 1); m, c = int(minimo * hz), int(cruza * hz); I = range(0, max(1, len(X) - m - c), 4); best = min(((np.linalg.norm(Z[i] - Z[j]) - .0006 * (j - i), i, j) for i in I for j in range(i + m, len(X) - c, 4)))
    _, i, j = best; Y = X[i:j + 1].copy(); u = np.linspace(0, 1, c)[:, None]; u = u * u * (3 - 2 * u); Y[:c] = X[j:j + c] * (1 - u) + X[i:i + c] * u; Y[-1] = Y[0]; return dict(X=Y, r=np.zeros((len(Y), 3)), hz=hz)
def ciclo_de(k, tras=False):
    """Um ciclo de dois passos que fecha certinho: começa com o pé esquerdo pousando na frente."""
    from scipy.signal import find_peaks
    X, r, hz = k["X"], k["r"], k["hz"]; y = X[:, S["fe"].start + 1] * (-1 if tras else 1); pk, _ = find_peaks(y, distance=int(.35 * hz), prominence=.12); w = _peso(); L = [(np.linalg.norm((X[a] - X[b]) * w) + .6 * abs(r[b, 2] - r[a, 2]), a, b) for a, b in zip(pk, pk[1:])]
    if not L: raise ValueError(f"sem ciclo {len(pk)}")
    _, a, b = min(L); n = b - a; Y = X[a:b + 1].copy(); d = Y[-1] - Y[0]; u = np.linspace(-.5, .5, n + 1)[:, None]; Y = Y - d * u; Y[-1] = Y[0]; p = float(np.linalg.norm(r[b, :2] - r[a, :2])); rr = r[a:b + 1] - r[a]; di = (rr[-1, :2]) / max(p, 1e-6); v = rr[:, :2] @ di - np.linspace(0, p, n + 1); ang = math.atan2(-di[0], di[1]) - (PI if tras else 0)
    Y[:, S["q"].start + 1] += v * (-1 if tras else 1); [Y.__setitem__((slice(None), S[f].start + 1), Y[:, S[f].start + 1] + v * (-1 if tras else 1)) for f in ("fe", "fd")]; return dict(X=Y, r=np.zeros((n + 1, 3)), hz=hz), p
def monta(pasta):
    T = [("g", pasta, x) for x in GOLPES_C] + [("s", pasta, x) for x in SOLTOS] + [("c", pasta, x) for x in CICLOS]; O_ = {}; M = {}; mx = np.zeros(NP)
    with ProcessPoolExecutor(min(8, os.cpu_count() or 2)) as ex: R = list(ex.map(um, T))
    for n, k, m in R:
        if k is None: print("FALHOU", n, m); continue
        M[n] = {**m, "hz": k["hz"]}; O_[n] = k; mx = np.maximum(mx, np.abs(k["X"]).max(0))
    esc = np.maximum(mx, 1e-3) / 32000; D = {"esc": esc.astype("f8"), "meta": json.dumps(M)}
    for n, k in O_.items(): D[n + "_X"] = np.round(k["X"] / esc).astype("i2"); D[n + "_r"] = k["r"].astype("f4")
    np.savez_compressed(ARQ, **D); print(f"{len(M)} movimentos, {sum(len(k['X']) for k in O_.values()) / 60:.0f} s, {os.path.getsize(ARQ) / 2 ** 20:.1f} MB")
    for n, m in M.items(): print(n, {a: b for a, b in m.items() if a not in ("hz", "tipo")}, round((len(O_[n]["X"]) - 1) / 60, 2), end=" | ")
if __name__ == "__main__": monta(sys.argv[1])
