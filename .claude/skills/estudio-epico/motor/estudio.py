#!/usr/bin/env python3
"""Estúdio Épico: um comando só. Rode sem nada para ver a lista."""
import argparse, os, shutil, subprocess, sys
AQ = os.path.dirname(os.path.abspath(__file__)); SK = os.path.dirname(AQ); CASA = os.path.join(os.path.expanduser("~"), ".cache", "estudio-epico"); VE = os.path.join(CASA, "venv"); PY = os.path.join(VE, "Scripts" if os.name == "nt" else "bin", "python.exe" if os.name == "nt" else "python")
PAC = ["numpy<2", "scipy", "pillow", "numba", "moderngl", "skia-python", "panda3d", "sherpa-onnx", "espeakng-loader"]; GLX = ["libegl1", "libgl1", "libgl1-mesa-dri", "libgles2", "libgbm1", "ffmpeg", "libfontconfig1"]
def roda(*c, **k): return subprocess.run(list(c), **k)
def preparar(blender=False):
    """Instala tudo (1 a 3 minutos, só na primeira vez)."""
    os.makedirs(CASA, exist_ok=True); uv = shutil.which("uv")
    if not os.path.exists(PY):
        print("Montando o estúdio (só na primeira vez)...", flush=True)
        if not uv: roda(sys.executable, "-m", "pip", "install", "-q", "--break-system-packages", "uv", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); uv = shutil.which("uv")
        if uv: roda(uv, "venv", "-q", "--python", "3.11", VE, check=True)
        else: roda(next((p for p in ("python3.11", "python3.12", sys.executable) if shutil.which(p)), sys.executable), "-m", "venv", VE, check=True)
    def pip(*p): return roda(uv, "pip", "install", "-q", "--python", PY, *p) if uv else roda(PY, "-m", "pip", "install", "-q", *p)
    if roda(PY, "-I", "-c", "import numpy,scipy,PIL,numba,moderngl,skia,panda3d.bullet,sherpa_onnx", stderr=subprocess.DEVNULL).returncode and pip(*PAC).returncode: raise SystemExit("Não consegui baixar os pacotes. A rede precisa liberar pypi.org e files.pythonhosted.org.")
    if blender and roda(PY, "-I", "-c", "import bpy;bpy.app.version", stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL).returncode:
        print("Baixando o Blender (uns 350 MB)...", flush=True)
        if pip("bpy<5").returncode: raise SystemExit("Não consegui baixar o Blender pelo pypi.org. O resto do estúdio funciona sem ele.")
    t = f"import sys;sys.path.insert(0,{AQ!r});from epico.tela import contexto;c=contexto();print(c.info['GL_RENDERER'])"; r = roda(PY, "-c", t, capture_output=True, text=True)
    if (r.returncode or not shutil.which("ffmpeg")) and shutil.which("apt-get"): su = [] if os.geteuid() == 0 else ["sudo"]; roda(*su, "apt-get", "update", "-qq", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); roda(*su, "apt-get", "install", "-y", "-qq", *GLX, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); r = roda(PY, "-c", t, capture_output=True, text=True)
    if r.returncode: raise SystemExit("O desenhista 3D não abriu: " + r.stderr[-400:])
    if not shutil.which("ffmpeg"): raise SystemExit("Falta o ffmpeg. Instale com o gerenciador do sistema.")
    sc = roda(PY, "-c", f"import sys;sys.path.insert(0,{AQ!r});from epico import sculta;print(sculta.instala() or '')", capture_output=True, text=True).stdout.strip()
    print("Estúdio pronto. Desenhando com:", r.stdout.strip()); print(f"Modelador 3D: {sc}" if sc else "Sculta não instalado (precisa do Node). Os modelos prontos funcionam; só criar modelo novo que não.")
def main():
    p = argparse.ArgumentParser(description="Estúdio Épico"); s = p.add_subparsers(dest="c", metavar="comando"); A = lambda n, h: s.add_parser(n, help=h)
    a = A("preparar", "instala tudo (uma vez por máquina)"); a.add_argument("--blender", action="store_true")
    a = A("novo", "cria a pasta de um filme"); a.add_argument("pasta"); a.add_argument("--formato", default="vertical", choices=("vertical", "horizontal", "quadrado"))
    a = A("falas", "mostra as falas por personagem, prontas para copiar"); a.add_argument("pasta"); a.add_argument("--marcas", action="store_true", help="com marcas de emoção em inglês, [angry]")
    a = A("ouvir", "entende os áudios que a pessoa mandou e casa com as falas"); a.add_argument("pasta"); a.add_argument("arquivos", nargs="*"); a.add_argument("--sem-apertar", action="store_true")
    a = A("elenco", "ficha de cada personagem (elenco.jpg)"); a.add_argument("pasta")
    a = A("partes", "corpo colorido por partes, com nomes e hitbox (partes.jpg)"); a.add_argument("pasta"); a.add_argument("nomes", nargs="*")
    a = A("quadros", "folha de quadros (quadros.jpg)"); a.add_argument("pasta"); a.add_argument("-t", help="tempos em segundos: 1.2,3,4.5"); a.add_argument("-n", type=int); a.add_argument("--de", type=float); a.add_argument("--ate", type=float); a.add_argument("--altura", type=int); a.add_argument("-o", default=None); a.add_argument("--partes", action="store_true", help="corpo colorido por partes e hitbox, para conferir o movimento de cada braço e perna"); a.add_argument("--sem-fisica", action="store_true", help="não calcula a destruição: folha bem mais rápida para acertar câmera e atuação")
    a = A("quadro", "um quadro grande (quadro.png)"); a.add_argument("pasta"); a.add_argument("t", type=float); a.add_argument("--altura", type=int, default=1920)
    a = A("conferir", "confere rosto, enquadramento, cortes e falas (e o MP4, com --video)"); a.add_argument("pasta"); a.add_argument("--video", nargs="?", const="", help="confere também o vídeo pronto")
    a = A("guardar", "guarda os personagens do filme para os próximos (personagens/nome.json)"); a.add_argument("pasta"); a.add_argument("nomes", nargs="*")
    for n, h in (("rascunho", "vídeo bem rápido e feio, para ver o ritmo"), ("previa", "vídeo pequeno com som"), ("filme", "vídeo final em alta")): a = A(n, h); a.add_argument("pasta"); a.add_argument("--tempo-max", type=float, default=None, help="para em N segundos e guarda o que fez"); a.add_argument("--de", type=float); a.add_argument("--ate", type=float); a.add_argument("--obreiros", type=int); a.add_argument("--media", action="store_true", help="1280 de altura em vez de 1920"); a.add_argument("--sem-musica", action="store_true", help="outra versão só com falas e efeitos (rápida, depois do vídeo pronto)")
    a = A("som", "só o som (som.mp3) e a lista do que toca; ajusta volumes"); a.add_argument("pasta"); a.add_argument("--volumes", help="voz=100,efeitos=90,ambiente=80,musica=60")
    a = A("molde", "personagens de anime: sem nome mostra todos (moldes.jpg); com um arquivo.vrm do VRoid Studio guarda na pasta do filme"); a.add_argument("arquivo", nargs="?"); a.add_argument("nome", nargs="?"); a.add_argument("--filme", default=".", help="pasta do filme que vai usar o personagem"); a.add_argument("-o")
    a = A("criador", "página única para a pessoa criar personagens no celular ou no computador (criador-de-personagens.html)"); a.add_argument("-o", default="criador-de-personagens.html"); a.add_argument("--manequim", action="store_true", help="põe ao lado o manequim branco em 3D, com ossos (manequim-branco.glb)")
    a = A("modelo", "modelos do Sculta: sem nome lista; com nome faz a foto (modelo-nome.jpg)"); a.add_argument("nome", nargs="?"); a.add_argument("-o")
    a = A("movimento", "movimentos reais: sem nome lista; com nome do banco ou arquivo.bvh[:de:ate] faz a tira de quadros"); a.add_argument("nomes", nargs="*"); a.add_argument("-o", default="movimentos.jpg")
    a = A("musica", "acha as explosões de uma música"); a.add_argument("arquivo")
    a = A("pagina", "página do estúdio para a pessoa assistir e pedir mudanças (estudio.html)"); a.add_argument("pasta")
    a = A("blend", "abre a cena no Blender (cena.blend, tudo animado)"); a.add_argument("pasta"); a.add_argument("--cena", type=int, default=1); a.add_argument("--glb", action="store_true")
    a = A("cinema", "um quadro com luz de cinema pelo Blender Cycles (capa.png)"); a.add_argument("pasta"); a.add_argument("t", type=float); a.add_argument("--amostras", type=int, default=48); a.add_argument("--altura", type=int, default=1920)
    o = p.parse_args()
    if not o.c: p.print_help(); return
    if o.c == "preparar": return preparar(o.blender)
    if o.c == "novo":
        d = o.pasta
        if os.path.exists(os.path.join(d, "filme.py")): raise SystemExit(f"{d} já tem um filme. Escolha outro nome.")
        os.makedirs(os.path.join(d, "audio"), exist_ok=True); m = os.path.join(SK, "exemplos", "modelo")
        for n in ("filme.py", "falas.txt"): x = open(os.path.join(m, n), encoding="utf-8").read().replace("NOME_DO_FILME", os.path.basename(os.path.abspath(d))).replace("FORMATO", o.formato); open(os.path.join(d, n), "w", encoding="utf-8").write(x)
        print(f"Pasta pronta: {os.path.abspath(d)} (falas.txt, filme.py e audio/)"); return
    if os.path.realpath(sys.prefix) != os.path.realpath(VE) and not os.environ.get("EPICO_AQUI"):
        if not os.path.exists(PY): preparar()
        if o.c in ("blend", "cinema"): preparar(True)
        raise SystemExit(subprocess.call([PY, os.path.abspath(__file__), *sys.argv[1:]]))
    sys.path.insert(0, AQ); d = getattr(o, "pasta", "."); J = lambda n: os.path.join(d, n)
    if o.c == "falas":
        from epico.voz import le_roteiro, blocos; L = le_roteiro(d)
        if not L: raise SystemExit("Escreva as falas em falas.txt primeiro. Cada linha: NOME (jeito): texto")
        B = blocos(L, marcas=o.marcas); T = "\n\n\n".join(f"=== {c} ===\n\n{t}" for q, c, t in B); open(J("falas-para-copiar.txt"), "w", encoding="utf-8").write(T + "\n"); print(T); print(f"\n({len(L)} falas de {len(B)} personagens, uns {sum(len(t) for _, t, _ in L) / 15:.0f} s de voz. Salvo em {os.path.abspath(J('falas-para-copiar.txt'))})")
    elif o.c == "ouvir":
        from epico.voz import ouvir; os.makedirs(J("audio"), exist_ok=True); [shutil.copy(a, J("audio")) for a in o.arquivos if os.path.abspath(os.path.dirname(a)) != os.path.abspath(J("audio"))]; ouvir(d, [os.path.join(d, "audio", os.path.basename(a)) for a in o.arquivos] or None, not o.sem_apertar)
    elif o.c == "molde":
        from epico import boneco as BO; from epico.vitrine import moldes
        if o.arquivo and o.arquivo.lower().endswith((".vrm", ".glb")):
            n = o.nome or os.path.splitext(os.path.basename(o.arquivo))[0].lower().replace(" ", "_"); a, i = BO.importa(o.arquivo, n, os.path.join(o.filme, "moldes")); BO.LUGARES.insert(0, os.path.join(o.filme, "moldes")); print(f"Guardado: {os.path.abspath(a)} ({os.path.getsize(a) // 1024} KB)\nLicença escrita no arquivo: {i.get('licenca', '?')}\nNa ficha: dict(nome=..., molde=\"{n}\")"); o.arquivo = n
        L = [o.arquivo] if o.arquivo else BO.moldes(); print("Moldes:", ", ".join(BO.moldes())); print("Pronto:", os.path.abspath(moldes(L, o.o or "moldes.jpg")))
    elif o.c == "criador":
        from epico.criador import pagina; pagina(o.o)
        if o.manequim: m = os.path.join(os.path.dirname(os.path.abspath(o.o)), "manequim-branco.glb"); shutil.copy(os.path.join(AQ, "criador", "manequim.glb"), m); print("Pronto:", m)
    elif o.c == "modelo":
        from epico import sculta as SC
        if not o.nome: print("Modelos prontos:", ", ".join(SC.lista())); return
        from epico.vitrine import modelo; print("Pronto:", os.path.abspath(modelo(o.nome, o.o)))
    elif o.c == "movimento":
        from epico import clipes as CL
        if not o.nomes:
            T = {}; [T.setdefault(c.m.get("tipo", "solto"), []).append(n) for n, c in CL.banco().items()]; [print(f"{t}: {', '.join(sorted(n))}\n") for t, n in T.items()]; return
        from epico.vitrine import movimento; print("Pronto:", os.path.abspath(movimento(o.nomes, o.o)))
    elif o.c == "musica": from epico.musica import explosoes; from epico.voz import carregar; x = carregar(o.arquivo, 48000, 2).T; print(f"{x.shape[1] / 48000:.1f} s. Explosões (da mais forte para a mais fraca): {explosoes(x, 4)}")
    else:
        from epico import render as R
        if o.c in ("rascunho", "previa", "filme"): q = "media" if o.c == "filme" and o.media else dict(rascunho="rascunho", previa="previa", filme="final")[o.c]; r = R.mp4(d, J(o.c + ("-sem-musica" if o.sem_musica else "") + ".mp4"), q, volumes=dict(musica=0) if o.sem_musica else None, tempo_max=o.tempo_max, de=o.de, ate=o.ate, obreiros=o.obreiros); print("Pronto:", os.path.abspath(r)) if r else sys.exit(3); return
        if getattr(o, "partes", False): from epico import filme as FI; FI.PARTES_COR[0] = True
        if getattr(o, "sem_fisica", False): os.environ["EPICO_SEM_FISICA"] = "1"
        f = R.abre(d)
        if o.c == "elenco": print("Pronto:", os.path.abspath(R.elenco(f, J("elenco.jpg"))))
        elif o.c == "partes": print("Pronto:", os.path.abspath(R.partes(f, J("partes.jpg"), nomes=[n.lower() for n in o.nomes])))
        elif o.c == "quadros":
            f.prepara(print); ts = [float(x) for x in o.t.split(",")] if o.t else None
            if ts is None and (o.de is not None or o.ate is not None): import numpy as np; ts = list(np.linspace(o.de or 0, min(o.ate or f.dur, f.dur - .03), o.n or 16))
            print("Pronto:", os.path.abspath(R.folha(f, o.o or J("quadros-partes.jpg" if o.partes else "quadros.jpg"), o.n, ts, o.altura)))
        elif o.c == "quadro": R._png(R.Pintor(f, o.altura if f.H > f.W else o.altura * 9 // 16, 8)(o.t), J("quadro.png")); print("Pronto:", os.path.abspath(J("quadro.png")))
        elif o.c == "conferir":
            from epico.conferir import confere, confere_video
            if o.video is None: confere(f)
            else: f.prepara(); confere_video(o.video or next(J(n) for n in ("filme.mp4", "previa.mp4", "rascunho.mp4") if os.path.exists(J(n))), f)
        elif o.c == "guardar":
            import json; P = os.path.join(os.path.dirname(os.path.abspath(d)), "personagens"); os.makedirs(P, exist_ok=True)
            for a_ in {a.nome: a for c in f.cenas for a in c.atores}.values():
                if not o.nomes or a_.nome in o.nomes: json.dump(a_.f, open(os.path.join(P, a_.nome.lower() + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("Guardado:", os.path.join(P, a_.nome.lower() + ".json"))
        elif o.c == "som":
            import json; from epico.som import mistura, sonoridade; from epico.voz import salvar; vj = J("volumes.json")
            if o.volumes: json.dump({**(json.load(open(vj)) if os.path.exists(vj) else {}), **{k.strip(): float(v) for k, v in (x.split("=") for x in o.volumes.split(","))}}, open(vj, "w"))
            Y, E, L = mistura(f, volumes=json.load(open(vj)) if os.path.exists(vj) else None, avisa=print); salvar(J("som.wav"), Y.T); roda("ffmpeg", "-y", "-v", "error", "-i", J("som.wav"), "-b:a", "192k", J("som.mp3")); os.remove(J("som.wav")); [print(f"  {t:7.2f}s  {c:9s} {n}") for t, c, n, v in L]; print(f"Pronto: {os.path.abspath(J('som.mp3'))} ({sonoridade(Y):.1f} LUFS)")
        elif o.c == "pagina":
            import json; from epico.pagina import pagina; v = next((J(n) for n in ("filme.mp4", "previa.mp4", "rascunho.mp4") if os.path.exists(J(n))), None); vj = J("volumes.json")
            if not v: raise SystemExit("Faça a prévia primeiro: previa <pasta>")
            print("Pronto:", os.path.abspath(pagina(f, v, J("estudio.html"), json.load(open(vj)) if os.path.exists(vj) else None)))
        elif o.c == "blend": from epico.blender import exporta; print("Pronto:", os.path.abspath(exporta(f, o.cena - 1, J(f"cena{o.cena}.blend"), glb=J(f"cena{o.cena}.glb") if o.glb else None)))
        elif o.c == "cinema": from epico.blender import cinema; print("Pronto:", os.path.abspath(cinema(f, o.t, J("capa.png"), o.amostras, o.altura)))
if __name__ == "__main__": main()
