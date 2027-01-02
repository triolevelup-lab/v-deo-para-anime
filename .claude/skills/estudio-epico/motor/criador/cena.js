// ---- a cena viva: personagem montado, pose, expressão, olhar, piscada, cabelo e câmera
const Dtxt = id => document.getElementById(id).textContent;
/** Abre os moldes que faltam (cada um só uma vez). */
async function abreMolde(n) { if (MOLDES[n]) return MOLDES[n]; if (!document.getElementById("m-" + n)) throw Error("não existe o molde " + n); const m = new Molde(n, abre(await infla(Dtxt("m-" + n)))); m.b64 = JSON.parse(Dtxt("i-" + n)); return MOLDES[n] = m; }
async function carregaFicha(f) { for (const n of moldesDe(f)) await abreMolde(n); const F = fontes(f); for (const t in F) await carregaImagem(MOLDES[F[t]], t); }
/** Atuação em que a cabeça faz parte do gesto: o olhar segura menos. */
const OLHA_MENOS = { danca: .5, danca_rua: .4, gargalha: .4, kata: .6, espadachim: .6, conjura: .35, boceja: .35, medo: .6, surpresa: .6, triste: .25, pensa: .6, ajoelhado: .6, voo: .7, pouso: .7 };
const expr = n => ({ ...CFG.base, ...(CFG.expr[n] || {}) }), misturaE = (a, b, t) => { const o = {}; for (const k in CFG.base) o[k] = k === "olhar" ? mixv(a[k], b[k], t) : mix(a[k], b[k], t); return o; };
class Cena {
  constructor(tela) { this.tela = tela; this.t = 0; this.giro = -.42; this.vg = 0; this.cam = { alt: .5, zoom: 1, pit: .02 }; this.alvoCam = null; this.pose = "b_calmo"; this.tp = 0; this.X = null; this.de = null; this.e = expr("neutro"); this.exp = "neutro"; this.ex = expr("neutro"); this.pisca = 1.6; this.olhoV = null; this.q = 0; this.vento = .5; this.anda = true; }
  /** Monta o boneco da ficha. geo = false troca só as cores da folha (rápido). */
  monta(f, geo = true) {
    if (geo || !this.P) { const P = new Boneco(f); if (this.P && this.P.js.length === P.js.length && this.bal?.J) { const b = new Balanco(P); b.J = this.bal.J; b.t = this.bal.t; this.bal = b; } else this.bal = new Balanco(P); this.P = P; this.tela.malha("boneco", P.m); this.cores = null; this.novo = 3; } else { this.P.f = vale(f); }
    this.tela.folha(this.P);
  }
  vai(pose) { if (pose === this.pose) return; this.de = { X: this.X, t: 0 }; this.pose = pose; this.tp = 0; }
  sente(n) { this.exp = n; this.ex = expr(n); }
  passo(dt) {
    const P = this.P, md = P.md; this.t += dt; this.tp += dt; this.q++; let X = poseNoChao(P, this.pose, this.tp); if (this.de?.X) { this.de.t += dt; const w = suave(0, .45, this.de.t); if (w < 1) X = mixX(this.de.X, X, w); else this.de = null; } this.X = X; const e = md.esc, H = this.giro, sobe = [0, 0, 0];
    const C = this.camera(1), pt = this.olhoV, ol = pt ? soma(C.p, soma(vez(col(C.R, 0), pt[0] * .9), vez(col(C.R, 2), pt[1] * .7))) : C.p, fr_ = rz(H), lo = mv(mt(fr_), ol), vê = suave(1.75, 1.05, abs(atan2(-lo[0], lo[1]))), u = this.t, longe = mv(fr_, [1.3 * ruido1(u * .33, 11), 5, md.alt * .93 + .35 * ruido1(u * .27, 12)]), al = mixv(longe, ol, vê), [R, p] = resolve(md, X, H, vez(al, 1 / e), (this.olhaPeso ?? 1) * (this.pesoP = mix(this.pesoP ?? .95, OLHA_MENOS[this.pose] ?? .95, 1 - exp(-dt * 6))));
    // olhos procuram a pessoa (ou o longe, se ela está atrás); piscada de vez em quando
    const d = mv(mt(R[O.cabeca]), norm(tira(vez(al, 1 / e), soma(p[O.cabeca], mv(R[O.cabeca], [0, .05, .1]))))), fr = d[1] > .1 ? 1 : 0, sac = ruido1(floor(this.t * 1.7) * 1.37, 3) * .08, v = this.olhoS ||= [0, 0], k = 1 - exp(-dt * 16); v[0] += (lim(d[0] * 1.5, -1, 1) * fr + sac - v[0]) * k; v[1] += (lim(d[2] * 1.5, -1, 1) * fr - v[1]) * k;
    this.e = misturaE(this.e, this.ex, dt > 0 ? 1 - exp(-dt * 11) : 1); const z = { ...this.e }; if ((this.pisca -= dt) < -.14) this.pisca = 1.6 + 2.6 * abs(ruido1(this.t, 9)); const a = -this.pisca, pi = a > -.055 ? suave(-.055, -.005, a) * (1 - suave(.015, .13, a)) : 0; if (z.arco < .5 && z.fecha < .5 && z.olho > .15 && !this.semPiscar) z.olho *= 1 - pi * .97; const g = [lim(z.olhar[0] + v[0], -1, 1), lim(z.olhar[1] + v[1], -1, 1)];
    if (this.fala) { const t = this.t, q = max(0, ruido1(t * 7.3, 5) * .5 + .42) * suave(-.55, -.2, ruido1(t * .9, 8)); z.ab = q * .75; z.lar = 1 + ruido1(t * 5.1, 2) * .4; z.bico = max(0, ruido1(t * 4.3, 6)) * .8; z.dentes *= .45; z.sob += .18 * q; }
    const ch = JSON.stringify([z.olho, z.arco, z.sob, z.ang, z.sor, z.ab, z.lar, z.bico, z.dentes, z.iris, z.rub, z.brilha, z.sombra, z.semluz].map(x => round(x * 500))); if (ch !== this.cores) { this.cores = ch; this.tela.rosto(...P.rosto(z)); }
    const [RX, PX] = P.extras(R, p, g), RB = [...R, ...RX], PB = [...p, ...PX].map(q => vez(q, e)), w = this.vento, W = [sin(this.t * .7) * .8 * w + .7 * w, cos(this.t * .5) * .6 * w, 0]; let r = this.novo ? (this.novo = 0, 90) : max(1, min(4, round(dt * 60))); const h = r > 10 ? 1 / 60 : max(dt, 1e-4) / r; if (dt > 0 || r > 10) for (let i = 0; i < r; i++) this.bal.passo(RB, PB, W, h); matrizes(P, R, p, g, this.bal, this.tela.ossosB); this.R = R; this.p = p; if (MAT && P.nos > 1023) throw Error("ossos demais");
  }
  /** Câmera: zoom 0 = corpo inteiro, 1 = rosto; alt = altura do alvo de 0 a 1. */
  camera(asp) { const md = this.P.md, A = md.topo * md.esc, c = this.cam, al = [0, 0, mix(A * .5, A * c.alt, 1)], fov = 26, h = A * 1.16 * c.zoom, d = h / 2 / Math.tan(grau(fov) / 2) * max(1, .56 / (this.asp || 1)); return camera([0, cos(c.pit) * d, al[2] + sin(c.pit) * d], al, fov); }
  quadro(o = {}) { const cl = { ...CFG.climas[o.clima || this.clima || "dia"], ...(o.fundo ?? this.fundo ? LUZ_PALCO : {}), ...this.luz }; this.asp = this.tela.W / this.tela.H; this.tela.chao(o.transp ? null : this.fundo ? "palco" : this.chaoTipo || "calcada"); const A = this.P.md.topo * this.P.md.esc; this.tela.quadro({ cam: o.cam || this.camera(), clima: cl, t: this.t, q: this.q, fundo: this.fundo, sub: o.sub || 1, transp: o.transp, foco: [0, 0, A * .55], raio: max(3, A * 1.5) }); }
}
const LUZ_PALCO = { raios: 0, nevoa_dens: 0 };
async function liga(canvas) { CFG = JSON.parse(Dtxt("d-cfg")); CORES = CFG.cores; guardaMov(abre(await infla(Dtxt("d-mov")))); const q = abre(await infla(Dtxt("d-mod"))); MOD = { ...q.meta, arr: q.arr }; const t = new Tela(canvas); await t.prepara(JSON.parse(Dtxt("d-glsl"))); return new Cena(t); }
