// ---- o boneco: molde (corpo modelado) + ficha (escolhas) = malha com ossos, rosto que se mexe e cabelo e pano que balançam
const OS = ["raiz", "quadril", "barriga", "peito", "pescoco", "cabeca", "cabelo"]; for (const l of "ED") for (const n of ["braco", "antebraco", "mao", "coxa", "canela", "pe", "ponta"]) OS.push(n + l); for (const l of "ED") for (let d = 0; d < 5; d++) for (let j = 0; j < 2; j++) OS.push(`dedo${d}${j}${l}`);
const O = Object.fromEntries(OS.map((n, i) => [n, i])), NO = OS.length, EX = []; for (const l of "ED") for (const n of ["clav", "delt", "cotov", "pulso", "olho"]) EX.push(n + l); for (const l of "ED") for (let d = 0; d < 5; d++) EX.push(`dedo${d}2${l}`);
const OX = Object.fromEntries(EX.map((n, i) => [n, NO + i])), NX = EX.length, NB = NO + NX, LADO = { E: "left", D: "right" }, pesEm = (o, l) => o + l;
let CFG = {}; const MOLDES = {};
async function infla(txt) { const b = Uint8Array.from(atob(txt), c => c.charCodeAt(0)), r = new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream("deflate"))); return new Uint8Array(await r.arrayBuffer()); }
/** Pacote do estúdio: cabeçalho JSON e listas de números. */
function abre(u8) { const d = new DataView(u8.buffer, u8.byteOffset), n = d.getUint32(0, true), h = JSON.parse(new TextDecoder().decode(u8.subarray(4, 4 + n))), T = { u1: Uint8Array, i1: Int8Array, u2: Uint16Array, i2: Int16Array, u4: Uint32Array, i4: Int32Array, f4: Float32Array }, A = {}, b = u8.slice(4 + n).buffer; for (const k in h.arr) { const [t, o, c] = h.arr[k]; A[k] = new T[t](b, o, c); } return { meta: h.meta, arr: A }; }
class Molde {
  constructor(nome, pac) {
    const i = pac.meta; this.nome = nome; this.z = pac.arr; this.P = Array.from({ length: pac.arr.P.length / 3 }, (_, k) => [...pac.arr.P.subarray(k * 3, k * 3 + 3)]); this.pais = i.pais; this.h = i.humano; this.partes = i.partes; this.mola = Object.fromEntries(i.molas.map(q => [q[0], q.slice(1)])); this.m_ = {};
    const M = this.M = {}, h = this.h, pe = (k, o) => { if (h[k] !== undefined) M[h[k]] = o; }; for (const [k, o] of [["hips", "quadril"], ["spine", "barriga"], ["chest", "peito"], ["upperChest", "peito"], ["neck", "pescoco"], ["head", "cabeca"]]) pe(k, o);
    for (const l of "ED") { const n = LADO[l]; for (const [k, o] of [["Shoulder", "clav"], ["UpperArm", "braco"], ["LowerArm", "antebraco"], ["Hand", "mao"], ["UpperLeg", "coxa"], ["LowerLeg", "canela"], ["Foot", "pe"], ["Toes", "ponta"], ["Eye", "olho"]]) pe(n + k, o + l); ["Thumb", "Index", "Middle", "Ring", "Little"].forEach((q, d) => (q === "Thumb" && h[n + "ThumbMetacarpal"] !== undefined ? ["Metacarpal", "Proximal", "Distal"] : ["Proximal", "Intermediate", "Distal"]).forEach((w, z) => pe(n + q + w, `dedo${d}${z}${l}`))); }
  }
  p(k) { return this.P[this.h[k]]; }
  /** Tamanho do corpo por baixo da roupa: tronco (meia largura, meio e fundura), grossura de braço e perna, pé, mão e cabeça. */
  larg() {
    if (this.lg) return this.lg; const e = this.parte("pele"), y0 = this.p("leftUpperLeg")[1], hx = this.p("hips")[0], G = {}, L = {}, pc = (a, q) => { const x = (a.length - 1) * q / 100, i = floor(x); return a[i] + ((a[i + 1] ?? a[i]) - a[i]) * (x - i); }, ord = (I, v, g) => Float64Array.from(I, i => g(v[i * 3], v[i * 3 + 1], v[i * 3 + 2])).sort();
    for (let i = 0; i < e.k; i++) { let k = 0; for (let c = 1; c < 4; c++) if (e.w[i * 4 + c] > e.w[i * 4 + k]) k = c; (G[this.M[e.b[i * 4 + k]] || ""] ??= []).push(i); }
    for (const o of ["quadril", "barriga", "peito", "pescoco"]) { const Y = ord(G[o], e.v, (x, y) => y - y0), a = pc(Y, 3), b = pc(Y, 97); L[o] = [pc(ord(G[o], e.v, x => abs(x - hx)), 92), (a + b) / 2, (b - a) / 2]; }
    for (const [o, c] of [["braco", [1, 2]], ["antebraco", [1, 2]], ["coxa", [0, 1]], ["canela", [0, 1]]]) { let t = 0; for (const i of c) { const q = ord(G[o + "D"], e.v, (...u) => u[i]); t += pc(q, 95) - pc(q, 5); } L[o] = t / 4; }
    const I = [...G.peD || [], ...G.pontaD || []], F = this.p("rightFoot"), X = ord(I, e.v, x => x - F[0]), Y = ord(I, e.v, (x, y) => y - F[1]), a = pc(Y, 2), b = pc(Y, 98), c = this.parte("face"); L.pe = [pc(X, 97) - pc(X, 3), (a + b) / 2, (b - a) / 2]; L.mao = tam(tira(this.p("rightHand"), this.p("rightMiddleDistal"))); L.cabeca = pc(ord(Array.from({ length: c.k }, (_, i) => i), c.v, x => abs(x - hx)), 97); return this.lg = L;
  }
  parte(t) {
    if (this.m_[t]) return this.m_[t]; const q = this.partes[t], z = this.z, V = z[t + "_v"], N = z[t + "_n"], U = z[t + "_u"], W = z[t + "_w"], k = V.length / 3, v = new Float32Array(k * 3), n = new Float32Array(k * 3), u = new Float32Array(k * 2), w = new Float32Array(k * 4);
    for (let i = 0; i < k; i++) { for (let e = 0; e < 3; e++) { v[i * 3 + e] = V[i * 3 + e] / 65535 * (q.hi[e] - q.lo[e]) + q.lo[e]; n[i * 3 + e] = N[i * 3 + e] / 127; } for (let e = 0; e < 2; e++) u[i * 2 + e] = U[i * 2 + e] / 65535 * (q.u1[e] - q.u0[e]) + q.u0[e]; let s = 0; for (let e = 0; e < 4; e++) s += W[i * 4 + e]; for (let e = 0; e < 4; e++) w[i * 4 + e] = W[i * 4 + e] / max(s, 1e-9); }
    return this.m_[t] = { v, n, u, b: z[t + "_b"], w, f: z[t + "_f"], d: z[t + "_d"], k };
  }
}
class Medidas {
  constructor(m, f) {
    const k = this.k = { ...CFG.medidas, ...CFG.corpos[f.corpo || "normal"], ...f.medidas }, p = n => m.p(n), D = (a, b) => tam(tira(p(a), p(b))), ch = (m.partes.pes || m.partes.pele).lo[2], s = this; s.alt = f.altura || 1.75;
    s.coxa = D("leftUpperLeg", "leftLowerLeg") * k.perna_c; s.canela = D("leftLowerLeg", "leftFoot") * k.perna_c; s.torn = (p("leftFoot")[2] - ch) * k.pe; s.x_coxa = abs(p("leftUpperLeg")[0] - p("hips")[0]) * (k.bacia * .6 + k.perna * .4); const z = s.z_coxa = s.torn + s.coxa + s.canela, q = p("leftUpperLeg"), y0 = q[1], t = n => z + p(n)[2] - q[2]; s.z_quadril = z + .045;
    s.z_barriga = t("spine"); s.z_peito = t("chest"); s.z_pesc = t("neck"); s.z_ombro = t("leftUpperArm"); s.x_ombro = abs(p("leftUpperArm")[0] - p("hips")[0]) * k.ombro; s.cb = .80 * k.cabeca; s.z_cab = t("head") + .10 * s.cb; s.bra = D("leftUpperArm", "leftLowerArm") * k.braco_c; s.ante = D("leftLowerArm", "leftHand") * k.braco_c; s.topo = t("head") + .222 * k.cabeca; s.esc = s.alt / s.topo; s.by = [(p("leftToes")[1] - p("leftFoot")[1]) * k.pe * .96, -.052 * k.pe];
    const P = this.P = OS.map(() => [0, 0, 0]); P[O.quadril] = [0, 0, s.z_quadril]; for (const [o, n] of [["barriga", "spine"], ["peito", "chest"], ["pescoco", "neck"], ["cabeca", "head"]]) P[O[o]] = [0, p(n)[1] - y0, t(n)]; P[O.cabelo] = P[O.cabeca]; s.clav = {}; const ys = p("leftUpperArm")[1] - y0;
    for (const l of "ED") {
      const x = l === "E" ? -1 : 1, a = LADO[l], xo = s.x_ombro; P[O["braco" + l]] = [x * xo, ys, s.z_ombro]; P[O["antebraco" + l]] = [x * (xo + s.bra), ys, s.z_ombro]; const mo = P[O["mao" + l]] = [x * (xo + s.bra + s.ante), ys, s.z_ombro]; P[O["coxa" + l]] = [x * s.x_coxa, 0, z]; P[O["canela" + l]] = [x * s.x_coxa, 0, z - s.coxa]; const pe = P[O["pe" + l]] = [x * s.x_coxa, 0, s.torn], dt = vez(tira(p(a + "Toes"), p(a + "Foot")), k.pe); P[O["ponta" + l]] = [pe[0] + dt[0] * .3, pe[1] + dt[1], pe[2] + dt[2]];
      const c = p(a + "Shoulder"); s.clav[l] = [(c[0] - p("hips")[0]) * k.ombro, c[1] - y0, t(a + "Shoulder")]; for (const j in m.M) { const o = m.M[j]; if (o.startsWith("dedo") && o.at(-1) === l && o[5] !== "2") P[O[o]] = soma(mo, vez(tira(m.P[j], p(a + "Hand")), k.mao)); }
    }
  }
}
const ORDEM = ["face", "boca", "iris", "branco", "luz", "cilio", "linha", "sobr", "pele", "cima", "baixo", "pes", "acess", "costas", "cabelo0", "cabelo1", "cabelo2"], GRUPO = { cima: 3, baixo: 4, pes: 5, acess: 6 };
const LISO = ["face", "boca", "iris", "branco", "cilio", "linha", "sobr", "pele", "baixo", "pes"], liso = f => f.manequim && f.manequim !== "roupa";   // partes do manequim
/** Ficha que vale na hora de montar: o manequim é sempre o mesmo corpo neutro. */
const vale = f => liso(f) ? { ...f, molde: "rapaz", roupa: { baixo: { molde: "elegante" } }, cabelo: {}, armadura: undefined, pinta: undefined } : f;
/** De que molde vem cada parte do corpo desta ficha. */
function fontes(f) {
  f = vale(f);   const cab = f.cabelo || {}, r = f.roupa || {}, F = {}; for (const t of ORDEM) { let q = f.molde; if (t.startsWith("cabelo") || t === "costas") q = cab.tipo || q; else if (["cima", "baixo", "pes", "acess"].includes(t)) q = r[t]?.molde || (t === "acess" && r.cima?.molde) || q; if (liso(f) && !LISO.includes(t)) continue; if (MOLDES[q]?.partes[t] && !r[t]?.sem) F[t] = q; } return F;
}
const moldesDe = f => (f = vale(f), [...new Set([f.molde, f.cabelo?.tipo, f.roupa?.cima?.molde, f.roupa?.baixo?.molde, f.roupa?.pes?.molde, f.roupa?.acess?.molde].filter(Boolean))]);
class Boneco {
  constructor(f) {
    f = vale(f); const s = this; s.f = f; const b = s.b = MOLDES[f.molde], md = s.md = new Medidas(b, f); s.correntes = []; s.js = []; s.jx = {}; s.af = {}; s.partes = []; s.fx = {}; s.fonte = fontes(f); const L = []; let n0 = 0; s.nr = 0;
    for (const t of ORDEM) {
      if (!s.fonte[t]) continue; const q = MOLDES[s.fonte[t]], e = q.parte(t), m = s.canon(q, e), k = e.k; m.f = Uint32Array.from(e.f); m.r = new Float32Array(k * 3); m.c = new Float32Array(k * 4); for (let i = 0; i < k; i++) { m.r[i * 3] = e.u[i * 2]; m.r[i * 3 + 1] = e.u[i * 2 + 1]; m.c[i * 4] = m.c[i * 4 + 1] = m.c[i * 4 + 2] = 1; m.c[i * 4 + 3] = CFG.ti[t] / 255; }
      m.m = new Float32Array(k).fill(MAT.boneco); m.g = new Float32Array(k).fill(GRUPO[t] || (t === "costas" || t.startsWith("cabelo") ? 7 : 1)); s.fx[t] = [n0, n0 + k]; L.push(m); n0 += k; if (CFG.rosto.includes(t)) s.nr = n0;
    }
    const nm = CFG.morfos.length; s.morf = CFG.morfos.map(() => new Float32Array(s.nr * 3)); for (const t of CFG.rosto) if (s.fx[t]) { const e = MOLDES[s.fonte[t]].parte(t), a = s.fx[t][0] * 3, n = e.k * 3; if (e.d) for (let i = 0; i < nm; i++) for (let j = 0; j < n; j++) s.morf[i][a + j] = e.d[i * n + j] * 1e-4 * md.k.cabeca; }
    s.m = junta(L); s.sobr(); s.v0 = s.m.v.slice(0, s.nr * 3); s.rostoBase(); s.molasPronto(); s.nos = NB + s.js.length; const n1 = s.m.k; veste(s); if (liso(f)) { const [a, b] = s.fx.pele, { v, n } = s.m; for (let i = a * 3; i < b * 3; i += 3) if (gola(abs(v[i]), v[i + 2], md)) for (let j = 0; j < 3; j++) v[i + j] += n[i + j] * .010 * lim((v[(i - i % 3) + 2] - md.z_coxa - .08) / .08); }   // a camiseta do manequim
    for (const e of liso(f) ? [{ tipo: "cinto", z: .122 }] : f.roupa?.extras || []) try { acessorio(s, e); } catch (x) { console.warn("acessório", e, x); }
    if (f.armadura && !liso(f)) armadura(s, typeof f.armadura === "string" ? { modelo: f.armadura } : f.armadura);
    s.ncorpo = n1; if (s.partes.length) s.m = junta([s.m, ...s.partes]); if (f.manequim) { const c = s.m.c; for (let i = n1; i < s.m.m.length; i++) { const k = i * 4; c[k] = c[k + 1] = c[k + 2] = .70 + .24 * (c[k] * .3 + c[k + 1] * .59 + c[k + 2] * .11); if (s.m.m[i] !== MAT.luz) s.m.m[i] = MAT.tecido; } } for (let i = 0; i < s.m.g.length; i++) s.m.g[i] += 10;
  }
  por(m, g) { m.grupo(g); this.partes.push(m); return m; }
  junta_(q, j) {
    const o = q.M[j]; if (o !== undefined) return o in O ? O[o] : OX[o]; const c = q.nome + "|" + j; if (c in this.jx) return this.jx[c];
    if (q.mola[j] && !String(q.mola[j].at(-1)).toLowerCase().includes("bust")) { const pai = this.junta_(q, q.pais[j]); this.jx[c] = NB + this.js.length; this.js.push({ q, j, pai, k: q.mola[j] }); return this.jx[c]; }
    return this.jx[c] = q.pais[j] >= 0 ? this.junta_(q, q.pais[j]) : O.quadril;
  }
  /** Por junta do molde q: matriz, origem e destino que levam o molde para o esqueleto do estúdio em pose T. */
  afim(q) {
    if (this.af[q.nome]) return this.af[q.nome]; const md = this.md, k = md.k, P = q.P, n = P.length, A = Array(n), T = Array(n), p = a => q.p(a), y0 = p("leftUpperLeg")[1], zc = p("leftUpperLeg")[2], hx = p("hips")[0], ch = q.partes.pes ? q.partes.pes.lo[2] : 0, bb = this.b, outro = q !== bb, LB = outro && bb.larg(), LQ = outro && q.larg(), rz_ = o => outro ? lim(LB[o] / LQ[o], .6, 1.6) : 1;   // roupa de outro molde: ajusta no corpo de quem veste
    const CT = ["quadril", "barriga", "peito", "pescoco"], zq = ["leftUpperLeg", "spine", "chest", "neck", "head"].map(c => p(c)[2]), zb = [md.z_coxa, md.z_barriga, md.z_peito, md.z_pesc, md.P[O.cabeca][2]], inc = [0, 1, 2, 3].map(i => (zb[i + 1] - zb[i]) / max(zq[i + 1] - zq[i], .01)), t_ = .5 + .5 * k.tronco, KT = { quadril: [k.bacia, t_], barriga: [k.cintura * t_, t_], peito: [k.tronco * .5 + k.ombro * .5, k.tronco], pescoco: [k.pescoco, k.pescoco] };
    const osso = (de, para, alvo, comp, gr) => { const R = de_para(tira(p(para), p(de)), alvo), u = alvo, S = EYE().map((x, i) => x * gr + u[i / 3 | 0] * u[i % 3] * (comp - gr)); return mm(S, R); };
    for (const js in q.M) {
      const j = +js, o = q.M[j], l = o.at(-1), a = LADO[l], x = l === "E" ? -1 : 1, B = md.P[O[o]], D = (c, d) => tam(tira(p(a + c), p(a + d)));
      if (outro && KT[o]) { const i = CT.indexOf(o), [bx, bc, bd] = LB[o], [ax, ac, ad] = LQ[o], [kx, ky] = KT[o], ry_ = lim(bd / ad, .6, 1.6), yb = bb.p(["hips", "spine", "chest", "neck"][i])[1] - bb.p("leftUpperLeg")[1]; A[j] = diag(kx * lim(bx / ax, .6, 1.6), ky * ry_, inc[i]); T[j] = [0, yb + ky * (bc - yb) + ky * ry_ * (P[j][1] - y0 - ac), zb[i] + (P[j][2] - zq[i]) * inc[i]]; }
      else if (o === "quadril" || o === "barriga") { A[j] = diag(o === "quadril" ? k.bacia : k.cintura * (.5 + .5 * k.tronco), .5 + .5 * k.tronco, 1); T[j] = [0, P[j][1] - y0, md.z_coxa + P[j][2] - zc]; }
      else if (o === "peito") { A[j] = diag(k.tronco * .5 + k.ombro * .5, k.tronco, 1); T[j] = [0, P[j][1] - y0, md.z_coxa + P[j][2] - zc]; }
      else if (o === "pescoco") { A[j] = diag(k.pescoco, k.pescoco, 1); T[j] = B; } else if (o === "cabeca") { const c = k.cabeca * rz_("cabeca"); A[j] = diag(c, c, c); T[j] = B; }
      else if (o.startsWith("olho")) { A[j] = diag(k.cabeca, k.cabeca, k.cabeca); T[j] = soma(md.P[O.cabeca], vez(tira(P[j], p("head")), k.cabeca)); }
      else if (o.startsWith("clav")) { A[j] = diag(md.x_ombro / max(abs(p(a + "UpperArm")[0] - hx), 1e-6), k.tronco * (outro ? lim(LB.peito[2] / LQ.peito[2], .6, 1.6) : 1), k.tronco * (outro ? inc[2] : 1)); T[j] = md.clav[l]; }
      else if (o.startsWith("braco")) { A[j] = osso(a + "UpperArm", a + "LowerArm", [x, 0, 0], md.bra / D("UpperArm", "LowerArm"), k.braco * rz_("braco")); T[j] = B; } else if (o.startsWith("antebraco")) { A[j] = osso(a + "LowerArm", a + "Hand", [x, 0, 0], md.ante / D("Hand", "LowerArm"), (k.braco * .9 + .1) * rz_("antebraco")); T[j] = B; }
      else if (o.startsWith("mao") || o.startsWith("dedo")) { const c = k.mao * rz_("mao"); A[j] = diag(c, c, c); T[j] = soma(md.P[O["mao" + l]], vez(tira(P[j], p(a + "Hand")), c)); }
      else if (o.startsWith("coxa")) { A[j] = osso(a + "UpperLeg", a + "LowerLeg", [0, 0, -1], md.coxa / D("UpperLeg", "LowerLeg"), k.perna * rz_("coxa")); T[j] = B; } else if (o.startsWith("canela")) { A[j] = osso(a + "LowerLeg", a + "Foot", [0, 0, -1], md.canela / D("Foot", "LowerLeg"), k.perna * rz_("canela")); T[j] = B; }
      else { const F = p(a + "Foot"), ez = md.torn / max(F[2] - ch, .02), [bw, bc, bd] = outro ? LB.pe : [1, 0, 1], [aw, ac, ad] = outro ? LQ.pe : [1, 0, 1], ex = k.pe * lim(bw / aw, .6, 1.6), ey = k.pe * lim(bd / ad, .6, 1.6); A[j] = diag(ex, ey, ez); T[j] = soma(md.P[O["pe" + l]], [(P[j][0] - F[0]) * ex, (P[j][1] - F[1]) * ey + k.pe * bc - ey * ac, (P[j][2] - F[2]) * ez]); }
    }
    for (let j = 0; j < n; j++) if (!A[j]) { const i = q.pais[j]; A[j] = i >= 0 ? A[i] : EYE(); T[j] = i >= 0 ? soma(T[i], mv(A[i], tira(P[j], P[i]))) : P[j]; } return this.af[q.nome] = { A, P, T };
  }
  canon(q, e) {
    const { A, P, T } = this.afim(q), { b, w, v, n, k } = e, md = this.md, m = Object.create(Malha.prototype), V = m.v = new Float32Array(k * 3), N = m.n = new Float32Array(k * 3), B = m.b = new Uint16Array(k * 4), W = m.w = new Float32Array(k * 4), us = new Set(); for (let i = 0; i < b.length; i++) if (w[i] > 0) us.add(b[i]);
    const mp = {}, IA = {}, off = {}; for (const j of [...us].sort((x, y) => x - y)) { mp[j] = this.junta_(q, j); IA[j] = mt(inversa(A[j])); off[j] = tira(T[j], mv(A[j], P[j])); } const ob = [], ow = [];
    for (let i = 0; i < k; i++) {
      const x = v[i * 3], y = v[i * 3 + 1], z = v[i * 3 + 2], a = n[i * 3], c = n[i * 3 + 1], d = n[i * 3 + 2]; let X = 0, Y = 0, Z = 0, nx = 0, ny = 0, nz = 0; ob.length = ow.length = 0;
      for (let e_ = 0; e_ < 4; e_++) { const p = w[i * 4 + e_]; if (p <= 0) continue; const j = b[i * 4 + e_], R = A[j], I = IA[j], o = off[j]; X += p * (R[0] * x + R[1] * y + R[2] * z + o[0]); Y += p * (R[3] * x + R[4] * y + R[5] * z + o[1]); Z += p * (R[6] * x + R[7] * y + R[8] * z + o[2]); nx += p * (I[0] * a + I[1] * c + I[2] * d); ny += p * (I[3] * a + I[4] * c + I[5] * d); nz += p * (I[6] * a + I[7] * c + I[8] * d); }
      const s = max(hypot(nx, ny, nz), 1e-9); V[i * 3] = X; V[i * 3 + 1] = Y; V[i * 3 + 2] = Z; N[i * 3] = nx / s; N[i * 3 + 1] = ny / s; N[i * 3 + 2] = nz / s;
      const pe = (o, p) => { if (p <= 0) return; const t = ob.indexOf(o); if (t < 0) { ob.push(o); ow.push(p); } else ow[t] += p; }, ax = abs(X);
      for (let e_ = 0; e_ < 4; e_++) { const p = w[i * 4 + e_]; if (p <= 0) continue; const o = mp[b[i * 4 + e_]], nm = o < NO ? OS[o] : ""; if (nm.startsWith("braco")) { const d_ = lim(1 - lim((ax - md.x_ombro) / md.bra) / .62); pe(OX["delt" + nm.at(-1)], p * d_); pe(o, p * (1 - d_)); } else if (nm.startsWith("antebraco")) { const u = lim((ax - md.x_ombro - md.bra) / md.ante), g = lim(1 - 2 * u), h = lim(2 * u - 1); pe(OX["cotov" + nm.at(-1)], p * g); pe(OX["pulso" + nm.at(-1)], p * h); pe(o, p * (1 - g - h)); } else pe(o, p); }
      let t = 0; const or = ob.map((_, h) => h).sort((g, h) => ow[h] - ow[g]).slice(0, 4); for (const h of or) t += ow[h]; or.forEach((h, c_) => { B[i * 4 + c_] = ob[h]; W[i * 4 + c_] = ow[h] / t; });
    } return m;
  }
  /** Ossos calculados da pose: clavícula, ombro e antebraço que torcem aos poucos, ponta dos dedos, olhos. */
  extras(R, p, olhar) {
    const md = this.md, B0 = md.P, RX = Array(NX), PX = Array(NX), iP = O.peito, Rt = R[iP], pt = p[iP], Rh = R[O.cabeca], ph = p[O.cabeca];
    for (const l of "ED") {
      const x = l === "E" ? -1 : 1, i = O["braco" + l], j = O["antebraco" + l], m = O["mao" + l], C = md.clav[l], u0 = tira(B0[i], C), u1 = tira(soma(mv(mt(Rt), tira(p[i], pt)), B0[iP]), C), Rc = mm(Rt, de_para(u0, u1)), d = col(R[i], 0), pe = (n, r, q) => { const a = OX[n + l] - NO; RX[a] = r; PX[a] = q; };
      pe("clav", Rc, soma(pt, mv(Rt, tira(C, B0[iP])))); pe("delt", mm(Rc, de_para([x, 0, 0], vez(mv(mt(Rc), d), x))), p[i]); const q = mm(mt(R[j]), R[m]), an = atan2(q[7], q[4]); pe("cotov", mm(R[j], rx(-an)), p[j]); pe("pulso", mm(R[j], rx(an)), p[j]); pe("olho", mm(mm(Rh, rz(-olhar[0] * .30)), rx(olhar[1] * .20)), soma(ph, mv(Rh, tira(this.olho0[l], B0[O.cabeca]))));
      for (let g = 0; g < 5; g++) { const a = OX[`dedo${g}2${l}`] - NO, b = O[`dedo${g}1${l}`], r = mm(mt(R[O[`dedo${g}0${l}`]]), R[b]); RX[a] = mm(R[b], rmix(EYE(), r, .62)); PX[a] = soma(p[b], mv(R[b], tira(this.PX0[a], B0[b]))); }
    } return [RX, PX];
  }
  molasPronto() {
    const s = this, md = s.md, B0 = md.P, { T } = s.afim(s.b); s.PX0 = EX.map(() => null); s.olho0 = {}; for (const j in s.b.M) { const o = s.b.M[j]; if (o in OX) s.PX0[OX[o] - NO] = T[j]; }
    for (const l of "ED") { const pe = (n, v) => s.PX0[OX[n + l] - NO] = v; pe("clav", md.clav[l]); pe("delt", B0[O["braco" + l]]); pe("cotov", B0[O["antebraco" + l]]); pe("pulso", B0[O["antebraco" + l]]); let q = s.PX0[OX["olho" + l] - NO]; if (!q) { const [a, b] = s.fx.iris; let c = [0, 0, 0], n = 0; for (let i = a; i < b; i++) if (s.m.v[i * 3] < 0 === (l === "E")) { c = soma(c, [...s.m.v.subarray(i * 3, i * 3 + 3)]); n++; } q = tira(vez(c, 1 / n), [0, .03, 0]); pe("olho", q); } s.olho0[l] = q; }
    s.PX0 = s.PX0.map(x => x || [0, 0, 0]); s.P0 = [...B0, ...s.PX0];
    for (const J of s.js) {
      const { q, j } = J, { T } = s.afim(q), fi = c => q.pais.map((a, i) => a === c ? i : -1).filter(i => i >= 0), P = q.pais[j], F = fi(j); J.p = T[j]; J.t = F.length ? vez(F.reduce((a, c) => soma(a, T[c]), [0, 0, 0]), 1 / F.length) : soma(T[j], P >= 0 ? vez(norm(tira(T[j], T[P])), .06) : [0, 0, -.06]); if (tam(tira(J.t, J.p)) < .012) J.t = soma(J.p, vez(norm(tira(J.p, T[P])), .05));
      let [rig, gp, dr, ra, nome] = J.k, L = tam(tira(J.t, J.p)), c = j; for (let g = fi(c); g.length; g = fi(c)) { L += tam(tira(T[g[0]], T[c])); c = g[0]; } c = j; while (q.mola[q.pais[c]]) { L += tam(tira(T[c], T[q.pais[c]])); c = q.pais[c]; } J.m = [rig * lim(.34 / max(L, .05), .8, 2.6), gp, dr, ra, nome.includes("irt") ? 1 : nome.includes("ood") || nome.includes("leeve") ? 2 : 0]; s.P0.push(J.p);
    }
  }
  /** Sobrancelha com mais corpo: o traço original some de longe. */
  sobr() {
    if (!this.fx.sobr) return; const [a, b] = this.fx.sobr, v = this.m.v, k = this.f.sobrancelha ?? 1.5;
    for (const l of [true, false]) { const I = []; for (let i = a; i < b; i++) if (v[i * 3] < 0 === l) I.push(i * 3); const M = [0, 0, 0, 0, 0, 0, 0, 0, 0], y = [0, 0, 0], x0 = I.reduce((s, i) => s + v[i], 0) / I.length; for (const i of I) { const x = (v[i] - x0) * 50, q = [x * x, x, 1]; for (let e = 0; e < 3; e++) { y[e] += q[e] * v[i + 2]; for (let g = 0; g < 3; g++) M[e * 3 + g] += q[e] * q[g]; } } const q = mv(inversa(M), y); for (const i of I) { const x = (v[i] - x0) * 50, e = q[0] * x * x + q[1] * x + q[2]; v[i + 2] = e + (v[i + 2] - e) * k; } }
  }
  rostoBase() {
    const s = this, m = s.m, k = s.md.k.cabeca, h = s.ho = s.md.P[O.cabeca], [a, b] = s.fx.face; for (let i = a * 3; i < b * 3; i += 3) { const v = [0, 1, 2].map(e => m.v[i + e] - h[e]), e = norm([v[0] / .80, v[1] - .005 * k, (v[2] - .095 * k) / 1.15]), w = suave(-.02 * k, .05 * k, v[1]) * .78; for (let j = 0; j < 3; j++) m.n[i + j] = m.n[i + j] * (1 - w) + e[j] * w; } unit(m.n.subarray(a * 3, b * 3));   // normais de bola: a sombra do rosto fica limpa, como no desenho
    for (const t of CFG.rosto.slice(1)) if (s.fx[t]) for (let i = s.fx[t][0]; i < s.fx[t][1]; i++) { m.n[i * 3] = m.n[i * 3 + 2] = 0; m.n[i * 3 + 1] = 1; }
    s.c0 = m.c.slice(0, s.nr * 4); s.cen = {}; for (const t of ["iris", "luz"]) if (s.fx[t]) s.cen[t] = [true, false].map(l => { const I = []; let c = [0, 0, 0]; for (let i = s.fx[t][0]; i < s.fx[t][1]; i++) if (s.v0[i * 3] < 0 === l) { I.push(i); c = soma(c, [...s.v0.subarray(i * 3, i * 3 + 3)]); } return [I, vez(c, 1 / max(I.length, 1))]; });
  }
  /** Expressão -> peso de cada movimento do rosto. */
  pesos(e) {
    const w = {}, p = (n, v) => w[n] = (w[n] || 0) + v, { ab, sor, ang, sob, lar, olho: ol } = e, ar = lim(e.arco), fe = lim(max(0, 1 - ol) * (1 - ar)); p("EYE_Joy", ar); p("EYE_Close", fe ** 1.05 * .98); const a_ = 1 - max(ar, fe); if (ol > 1) p("EYE_Surprised", lim((ol - 1) * 4.5, 0, 1.25));
    if (ang > 0) { p("BRW_Angry", lim(ang * 1.35, 0, 1.7)); p("EYE_Angry", lim(ang) * .9 * a_); } else { p("BRW_Sorrow", lim(-ang * 1.5, 0, 1.6)); p("EYE_Sorrow", lim(-ang) * .9 * a_); } if (sob > 0) p("BRW_Surprised", lim(sob * 1.4, 0, 1.3)); else if (ang < .3) p("BRW_Angry", lim(-sob) * .35); if (sor > 0 && ab < .05 && ang <= .2) { p("BRW_Fun", sor * .4); p("EYE_Joy", sor * .10 * a_); }
    const d = lim(e.dentes), b = lim(e.bico);
    if (ab < .05) { if (sor > 0) p("MTH_Fun", lim(sor)); else p(ang < 0 ? "MTH_Sorrow" : "MTH_Angry", lim(-sor) * (d < .5 ? .9 : .5)); if (d > .5) p("MTH_I", .55); }
    else { const q = lim(ab, 0, 1.1) * (1 + .22 * lim((ab - .55) / .4)), r = 1 - b; if (sor > .3 && d < .5) p("MTH_Joy", q * r * .9); else if (d > .5 && ab < .5) { p("MTH_I", .75 + .3 * q); p("MTH_Angry", .35); } else if (d > .5) { p("MTH_A", q * 1.08); p("MTH_I", .35); p("MTH_Angry", .25); } else { const la = lim((lar - .75) / .6); p("MTH_A", q * r * (1 - .55 * la)); p("MTH_E", q * r * la * .75); p("MTH_O", q * b * .9); p("MTH_U", b * .5); } if (sor < -.3 && d < .5) p("MTH_Sorrow", .5); }
    return w;
  }
  rosto(e) {
    const s = this, W = s.pesos(e), V = s.v0.slice(), C = s.c0.slice(), k = s.md.k.cabeca; for (const n in W) { const i = CFG.morfos.indexOf(n), x = W[n]; if (i < 0 || abs(x) < .004) continue; const M = s.morf[i]; for (let j = 0; j < V.length; j++) V[j] += M[j] * x; }
    for (const t in s.cen) for (const [I, c] of s.cen[t]) { const z = e.iris * (t === "iris" ? 1 : max(0, 1 - e.semluz)); if (z !== 1) for (const i of I) for (let j = 0; j < 3; j++) V[i * 3 + j] = c[j] + (V[i * 3 + j] - c[j]) * z; }
    if (e.brilha > .02 && s.fx.iris) for (let i = s.fx.iris[0]; i < s.fx.iris[1]; i++) C[i * 4] = C[i * 4 + 1] = C[i * 4 + 2] = 1 + 2.6 * e.brilha;
    if (e.rub > .02) for (let i = s.fx.face[0]; i < s.fx.face[1]; i++) { const q = [0, 1, 2].map(j => (s.v0[i * 3 + j] - s.ho[j]) / k); if (q[1] < .02) continue; const g = exp(-(((abs(q[0]) - .052) / .022) ** 2) - ((q[2] - .028) / .016) ** 2) * e.rub * .8; C[i * 4 + 1] *= 1 - g * .36; C[i * 4 + 2] *= 1 - g * .30; }
    if (e.sombra > .02) for (const t of CFG.rosto) if (s.fx[t]) for (let i = s.fx[t][0]; i < s.fx[t][1]; i++) { const h = suave(.028, .085, (s.v0[i * 3 + 2] - s.ho[2]) / k) * e.sombra * (["iris", "luz", "branco"].includes(t) ? .35 : 1); C[i * 4] *= 1 - h * .80; C[i * 4 + 1] *= 1 - h * .84; C[i * 4 + 2] *= 1 - h * .68; }
    return [V, C];
  }
}
// ---- pose -> ossos (mão e pé são alvos; cotovelo e joelho se resolvem)
let MOV = null, S = {}, NP = 0;
function guardaMov(pac) { MOV = pac; for (const [n, k] of pac.meta.campos) { S[n] = [NP, NP + k]; NP += k; } const e = pac.arr.esc; MOV.pose = {}; for (const n of pac.meta.poses) MOV.pose[n] = Float64Array.from(pac.arr["p_" + n], (x, i) => x * e[i]); MOV.clipe = {}; for (const n in pac.meta.clipes) { const { n: q, hz } = pac.meta.clipes[n], D = pac.arr["c_" + n], X = Array.from({ length: q }, (_, t) => Float64Array.from({ length: NP }, (_, i) => D[i * q + t] * e[i])); MOV.clipe[n] = { X, hz, dur: (q - 1) / hz, media: Float64Array.from({ length: NP }, (_, i) => X.reduce((s, x) => s + x[i], 0) / q) }; } }
const mixX = (a, b, w) => a.map((x, i) => x + (b[i] - x) * w);
function noClipe(c, u) { const x = lim(u * c.hz, 0, c.X.length - 1.0001), i = floor(x), X = mixX(c.X[i], c.X[i + 1], x - i), q = S.qr[0]; for (let j = q; j < q + 3; j++) X[j] -= 360 * round(X[j] / 360); return X; }
const PARADOS = { b_calmo: 1, b_parado: 1, b_forte: 1, b_escuta: 1 };
/** Vício de postura de quem foi filmado parado (cabeça caída, quadril para a frente): tira a média e deixa o balanço. */
function postura(c) { if (c.post) return c.post; const m = c.media, d = new Float64Array(NP), [q] = S.q, [t] = S.t, [h] = S.c; d[q] = m[q] * .5; d[q + 1] = m[q + 1] * .85; d[t] = m[t] - lim(m[t], -3, .5); d[t + 2] = m[t + 2] * .4; d[h] = m[h] - lim(m[h], -4, 3); d[h + 1] = m[h + 1] * .6; d[h + 2] = m[h + 2] - lim(m[h + 2], -9, 9); return c.post = d; }
/** Movimento ou pose no instante t. */
function poseEm(nome, t) {
  const c = MOV.clipe[nome]; if (c) { const fd = min(.5, c.dur * .25), ci = nome.startsWith("c_") && c.dur < 1.6; if (ci) return noClipe(c, t % c.dur); const L = c.dur - fd, x = t % L; let X = x >= fd ? noClipe(c, x) : mixX(noClipe(c, x + L), noClipe(c, x), suave(0, fd, x)); if (PARADOS[nome]) { const p = postura(c); X = X.map((v, i) => v - p[i]); } return X; }
  const X = Float64Array.from(MOV.pose[nome] || MOV.pose.neutro), b = MOV.clipe.b_forte, ar = X[S.ar[0]] > .5; if (ar) { X[S.q[0]] += .03 * sin(t * 1.1); X[S.q[0] + 2] += .05 * sin(t * 1.9); X[S.fd[0] + 1] += .02 * sin(t * 1.5); return X; }
  const k = ["bracos_cruzados", "maos_cintura"].includes(nome) ? .5 : 1, u = t % b.dur, V = noClipe(b, u), w = suave(0, .5, u) * suave(0, .5, b.dur - u); for (const n of ["q", "qr", "b", "t", "c", "me", "md", "oe", "od"]) for (let i = S[n][0]; i < S[n][1]; i++) X[i] += (V[i] - b.media[i]) * k * w * .8; return X;
}
// ---- pé plantado: a mesma ideia do motor dos vídeos, calculada uma vez por movimento (que aqui se repete)
const NO_AR = { voo: 1, flutua: 1, salto: 1 };
/** Pontos da sola: os vértices mais baixos presos no pé e na ponta, no lugar de cada osso. */
function solas(P) {
  return P.solas ??= ["E", "D"].map(l => { const m = P.m, a = O["pe" + l], b = O["ponta" + l], L = []; let z0 = 9; for (let i = 0; i < m.v.length / 3; i++) { let k = 0; for (let j = 1; j < 4; j++) if (m.w[i * 4 + j] > m.w[i * 4 + k]) k = j; const o = m.b[i * 4 + k]; if (o === a || o === b) { const z = m.v[i * 3 + 2]; z0 = min(z0, z); L.push([o, i, z]); } } const Q = L.filter(q => q[2] < z0 + .016), n = min(40, Q.length); return Array.from({ length: n }, (_, k) => { const [o, i] = Q[floor(k * Q.length / n)]; return [o, tira([m.v[i * 3], m.v[i * 3 + 1], m.v[i * 3 + 2]], P.P0[o])]; }); });
}
function planta(P, nome) {
  const ja = P.chao ??= {}; if (ja[nome] !== undefined) return ja[nome]; const c = MOV.clipe[nome], hz = 30, fd = c ? min(.5, c.dur * .25) : 0, per = c ? nome.startsWith("c_") && c.dur < 1.6 ? c.dur : c.dur - fd : MOV.clipe.b_forte.dur, n = max(4, round(per * hz)), anda = nome.startsWith("c_"), S_ = solas(P); if (NO_AR[nome] || !S_[0].length || !S_[1].length) return ja[nome] = null;
  const md = P.md, V = [[], []], ar = []; for (let i = 0; i < n; i++) { const X = poseEm(nome, i * per / n), [R, p] = resolve(md, X, 0); ar.push(X[S.ar[0]] > .3); for (const f of [0, 1]) V[f].push(S_[f].map(([o, q]) => soma(p[o], mv(R[o], q)))); } const o7 = Array.from({ length: n }, () => Array(7).fill(0)), ap = [Array(n).fill(false), Array(n).fill(false)], W = i => ((i % n) + n) % n, h_ = n / per;
  for (const f of [0, 1]) {
    const j = V[f].map(l => l.reduce((k, q, i) => q[2] < l[k][2] ? i : k, 0)), h = V[f].map((l, i) => l[j[i]][2]), vm = V[f].map((l, i) => vez(tira(V[f][W(i + 1)][j[i]], V[f][W(i - 1)][j[i]]), h_ / 2)), k = vm.map((v, i) => !ar[i] && h[i] < .065 && (anda ? v[1] < -.15 && abs(v[2]) < .8 : tam(v) < .65)), o = Array.from({ length: n }, () => [0, 0, 0]), C = [];
    if (k.every(x => x)) C.push([0, n]); else { const z = k.findIndex((x, i) => !x && !k[W(i + 1)] && !k[W(i + 2)]), i0 = z < 0 ? k.indexOf(false) : z; let i = i0; while (i < i0 + n) { if (k[W(i)]) { const a = i; while (i < i0 + n && (k[W(i)] || k[W(i + 1)] && !ar[W(i)])) i++; if (i - a >= .08 * hz) C.push([a, i]); } i++; } }
    for (const [a, b] of C) { const d = []; let x = 0, y = 0; for (let i = a; i < b; i++) { if (!anda) { x -= vm[W(i)][0] / h_; y -= vm[W(i)][1] / h_; } d.push([x, y]); } const me = [0, 1].map(q => (max(...d.map(z => z[q])) + min(...d.map(z => z[q]))) / 2), m = max(...d.map(z => hypot(z[0] - me[0], z[1] - me[1])), 1e-6), e = min(1, .17 / m); for (let i = a; i < b; i++) { o[W(i)] = [(d[i - a][0] - me[0]) * e, (d[i - a][1] - me[1]) * e, -h[W(i)]]; ap[f][W(i)] = true; } }
    C.forEach(([, a1], q) => { const b0 = q + 1 < C.length ? C[q + 1][0] : C[0][0] + n, g = b0 - a1; if (g <= 0) return; const A = o[W(a1 - 1)], B = o[W(b0)], cur = g < .30 * hz, r = min(1, .16 * hz / g); for (let i = a1; i < b0; i++) { const u = (i - a1 + 1) / (g + 1), wa = 1 - suave(0, cur ? 1 : r, u), wb = suave(cur ? 0 : 1 - r, 1, u); o[W(i)] = soma(vez(A, wa), vez(B, wb)); } });
    const sobe = () => o.forEach((q, i) => { if (!ar[i]) q[2] = max(q[2], -h[i]); }); sobe(); for (let r = 0; r < 2; r++) { const u = o.map(q => [...q]); o.forEach((_, i) => o[i] = [0, 1, 2].map(z => (u[W(i - 1)][z] + 2 * u[i][z] + u[W(i + 1)][z]) / 4)); } sobe(); o.forEach((q, i) => q.forEach((x, z) => o7[i][f * 3 + z] = ar[i] && !ap[f][i] ? 0 : lim(x, -.2, .2)));
  }
  const b = o7.map((q, i) => { const s = (ap[0][i] ? 1 : 0) + (ap[1][i] ? 1 : 0); return s ? ((ap[0][i] ? q[2] : 0) + (ap[1][i] ? q[5] : 0)) / s : 0; }), w = linha(-3, 3, 7).map(k => .5 + .5 * cos(PI * k / 4)), sw = w.reduce((a, x) => a + x, 0); o7.forEach((q, i) => q[6] = w.reduce((a, x, k) => a + x * b[W(i + k - 3)], 0) / sw * .7); return ja[nome] = { per, n, T: o7 };
}
/** A pose no instante t com as solas encostadas no chão. */
function poseNoChao(P, nome, t) { const X = poseEm(nome, t), c = planta(P, nome); if (!c) return X; const x = ((t % c.per) + c.per) % c.per / c.per * c.n, i = floor(x) % c.n, A = c.T[i], B = c.T[(i + 1) % c.n], q = A.map((a, k) => mix(a, B[k], x - floor(x))), L = P.md.coxa + P.md.canela; for (let k = 0; k < 3; k++) { X[S.fe[0] + k] += q[k] / L; X[S.fd[0] + k] += q[3 + k] / L; } X[S.q[0] + 2] += q[6] / L; return X; }
function ik(A, T, l1, l2, polo) { let d = tira(T, A); const D = lim(tam(d), abs(l1 - l2) + .01, (l1 + l2) * .9985), u = norm(d), a = (l1 * l1 - l2 * l2 + D * D) / (2 * D), h = sqrt(max(0, l1 * l1 - a * a)); let p = tira(polo, vez(u, esc3(polo, u))); p = tam(p) > 1e-5 ? norm(p) : norm(cruz(u, [1, .1, 0])); return [soma(A, soma(vez(u, a), vez(p, h))), soma(A, vez(u, D)), p]; }
function dobra(d, polo, s) { const x = vez(d, s); let y = vez(polo, -1); y = norm(tira(y, vez(x, esc3(x, y)))); return colunas(x, y, cruz(x, y)); }
function resolve(md, X, g, olha, peso) {
  const B0 = md.P, L = md.coxa + md.canela, La = md.bra + md.ante, x = n => X.slice(S[n][0], S[n][1]), E = n => euler(...[...x(n)].map(grau)), R = Array(NO), p = Array(NO), H = rz(g), B = mm(H, E("corpo")), ar = lim(x("ar")[0]), q0 = x("q"), zq = [0, 0, md.z_quadril], pes = {}; let pq = mv(H, soma(zq, vez(q0, L))); const piv = mv(H, soma(zq, vez(q0, L * ar))); R[0] = H; p[0] = [0, 0, 0]; const Rq = mm(B, E("qr"));
  for (const [l, s] of [["e", -1], ["d", 1]]) { const f = x("f" + l), a = x("a" + l), tor = [s * md.x_coxa + f[0] * L, f[1] * L, f[2] * L + md.torn], ori = rz(-s * grau(a[1])), Rf = mm(ori, rx(-grau(a[0]))), c = [0, a[0] > 0 ? md.by[0] : md.by[1], .02 - md.torn], alvo = tira(soma(tor, mv(ori, c)), mv(Rf, c)), W = soma(piv, mv(B, tira(alvo, zq))), v = x("P" + l), w = hypot(...v) / sqrt(2); pes[l] = [W, mm(B, w < .02 ? Rf : rmix(Rf, base_y([v[0], v[1], v[2]], [v[3], v[4], v[5]]), min(1, w))), a]; }
  const qd = mv(Rq, [md.x_coxa, 0, md.z_coxa - md.z_quadril]), qe = mv(Rq, [-md.x_coxa, 0, md.z_coxa - md.z_quadril]); for (let i = 0; i < 2; i++) for (const [l, q] of [["e", qe], ["d", qd]]) { const v = tira(soma(pq, q), pes[l][0]), h = hypot(v[0], v[1]), m = L * .9975; if (ar < .5 && v[2] > 0 && h < m && esc3(v, v) > m * m) pq = tira(pq, [0, 0, v[2] - sqrt(m * m - h * h)]); }
  R[O.quadril] = Rq; p[O.quadril] = pq; for (const [a, b, n] of [["quadril", "barriga", "b"], ["barriga", "peito", "t"]]) { R[O[b]] = mm(R[O[a]], E(n)); p[O[b]] = soma(p[O[a]], mv(R[O[a]], tira(B0[O[b]], B0[O[a]]))); }
  const Rt = R[O.peito], pt = p[O.peito]; let nk = mm(Rt, euler(...[...x("c")].map(a => grau(a * .4)))), hd = mm(Rt, E("c")); p[O.pescoco] = soma(pt, mv(Rt, tira(B0[O.pescoco], B0[O.peito])));
  if (olha && peso > 0) { const hp = soma(p[O.pescoco], soma(mv(nk, tira(B0[O.cabeca], B0[O.pescoco])), mv(hd, [0, .05, .1]))), d = mv(mt(Rt), norm(tira(olha, hp))), yaw = atan2(-d[0], d[1]), pit = asin(lim(d[2], -1, 1)), k = peso * suave(2.6, 1.7, abs(yaw)); hd = mm(Rt, rmix(mm(mt(Rt), hd), euler(-lim(pit, -.7, .8) + .02, 0, lim(yaw, -1.15, 1.15)), k * .82)); nk = mm(Rt, rmix(EYE(), mm(mt(Rt), hd), .4)); }
  R[O.pescoco] = nk; p[O.cabeca] = p[O.cabelo] = soma(p[O.pescoco], mv(nk, tira(B0[O.cabeca], B0[O.pescoco]))); R[O.cabeca] = R[O.cabelo] = hd;
  for (const [l, s] of [["e", -1], ["d", 1]]) {
    const U = l.toUpperCase(); let i = O["braco" + U], j = O["antebraco" + U], m = O["mao" + U], o = x("o" + l); const v = x("m" + l), el = asin(lim(norm(v)[2], -1, 1)); o = [o[0] + max(0, el + .45) * .62, o[1] + max(0, v[1] - .35) * .45]; let A = soma(pt, mv(Rt, soma(tira(B0[i], B0[O.peito]), [0, .05 * o[1], .045 * o[0]]))); const T = soma(A, mv(B, vez(v, La))), d = norm(tira(T, A)); let b = mv(B, [s * .35, -.45, -1]); b = norm(tira(b, vez(d, esc3(b, d)))); const ce = x("c" + l)[0]; let pol = abs(ce) > .1 ? mv(eixo(d, grau(abs(ce)) * lim(esc3(cruz(d, b), mv(B, [s, 0, 0])) / .25, -1, 1)), b) : b;
    { const y = x("x" + l), w = hypot(...y); if (w > .01) { let q = vez(mv(B, y), 1 / w); q = norm(tira(q, vez(d, esc3(q, d)))); const k = min(1, w * 1.3); pol = norm(soma(vez(pol, 1 - k), vez(q, k))); } }
    let [M, F, po] = ik(A, T, md.bra, md.ante, pol); R[i] = dobra(norm(tira(M, A)), po, s); p[i] = A; const f = x("h" + l), df = norm(tira(F, M)), Rb = dobra(df, tam(cruz(df, po)) > .05 ? po : vez(col(R[i], 1), -1), s), tw = grau(f[2]) * s; R[j] = mm(Rb, rx(tw * .5)); p[j] = M; R[m] = mm(mm(mm(Rb, rx(tw)), rz(s * grau(f[1]))), ry(s * grau(f[0]))); p[m] = F; const cu = x("d" + l);
    for (let g = 0; g < 5; g++) { const a0 = O[`dedo${g}0${U}`], a1 = O[`dedo${g}1${U}`], k = g === 0 ? cu[2] : g === 1 ? cu[0] : cu[1]; p[a0] = soma(F, mv(R[m], tira(B0[a0], B0[m]))); if (g === 0) { R[a0] = mm(mm(R[m], ry(s * .55 * k)), rz(-s * .30 * k)); R[a1] = mm(mm(R[a0], rz(-s * 1.05 * k)), ry(s * .35 * k)); } else { R[a0] = mm(mm(R[m], rz(s * (2.5 - g) * .06 * (1 - k))), ry(s * 1.45 * k)); R[a1] = mm(R[a0], ry(s * 1.65 * k)); } p[a1] = soma(p[a0], mv(R[a0], tira(B0[a1], B0[a0]))); }
    i = O["coxa" + U]; j = O["canela" + U]; m = O["pe" + U]; const q = O["ponta" + U], [W, Rf, a] = pes[l]; A = soma(pq, s < 0 ? qe : qd); pol = mv(mm(ar < .5 ? mm(B, rz(-s * grau(a[1]) * .6)) : Rq, rz(-s * grau(x("k" + l)[0]))), [0, 1, .12]); const y = x("y" + l), w = hypot(...y); if (w > .01) pol = norm(soma(vez(norm(pol), 1 - min(1, w)), vez(mv(B, y), min(1, w) / w))); [M, F, po] = ik(A, W, md.coxa, md.canela, pol);
    const perna = d => { const z = vez(d, -1), y = norm(tira(po, vez(z, esc3(po, z)))); return colunas(cruz(y, z), y, z); }; R[i] = perna(norm(tira(M, A))); p[i] = A; R[j] = perna(norm(tira(F, M))); p[j] = M; R[m] = Rf; p[m] = F; R[q] = mm(Rf, rx(grau(max(0, a[0]) * .85 * (1 - ar) + a[2]))); p[q] = soma(F, mv(Rf, tira(B0[q], B0[m])));
  } return [R, p];
}
// ---- o que balança: cabelo, capuz, saia (molas) e capa, cachecol, faixa (pano)
class Balanco {
  constructor(P) { this.P = P; this.J = null; this.C = P.correntes.map(c => ({ ...c, X: null })); this.t = 0; }
  passo(RB, PB, vento, dt) {   // RB, PB: ossos em metros
    const P = this.P, e = P.md.esc, k = P.md.k, kc = k.cabeca, h1 = soma(PB[O.cabeca], mv(RB[O.cabeca], [0, 0, .10 * e * kc])), h2 = soma(PB[O.cabeca], mv(RB[O.cabeca], [0, .012 * e * kc, .075 * e * kc])), cp = [["quadril", "peito", .105], ["coxaE", "canelaE", .078], ["coxaD", "canelaD", .078], ["canelaE", "peE", .055], ["canelaD", "peD", .055], ["peito", "pescoco", .070]].map(([a, b, r]) => [PB[O[a]], tira(PB[O[b]], PB[O[a]]), r * e]); cp.push([h1, [1e-4, 1e-4, 1e-4], .108 * e * kc], [h2, [1e-4, 1e-4, 1e-4], .092 * e * kc]);
    const novo = !this.J; if (novo) this.J = P.js.map(() => ({})); const RJ = [], HJ = []; this.t += dt; const q60 = dt * 60;
    P.js.forEach((g, j) => {
      const S_ = this.J[j], a = g.pai, Rp = a < NB ? RB[a] : RJ[a - NB], pp = a < NB ? PB[a] : HJ[a - NB], H = HJ[j] = soma(pp, vez(mv(Rp, tira(g.p, P.P0[a])), e)), d = mv(Rp, tira(g.t, g.p)), L = tam(d), Lm = L * e, [rg, gp, dr, ra, tp] = g.m; if (novo) S_.c = S_.a = soma(H, vez(d, e));
      const rig = rg * (tp === 1 ? 1.5 : 1), K = 1 - exp(-rig * 11 * dt / sqrt(max(Lm, .03) / .10)), fr = (1 - min(.85, max(.10, dr)) * .55) ** q60; let v = [0, 1, 2].map(i => { let n = S_.c[i] + (S_.c[i] - S_.a[i]) * fr; n += (H[i] + d[i] * e - n) * K * .55 + vento[i] * dt * .030 * (1 + .6 * sin(this.t * 6.6 + j * 1.7)); return n; }); v[2] -= (gp + .30) * 1.1 * dt * dt * 9.8;
      for (let it = 0; it < 2; it++) { for (const [A, U, r0] of cp) { const w = tira(v, A), t = lim(esc3(w, U) / (esc3(U, U) + 1e-9)), z = tira(w, vez(U, t)), D = tam(z) + 1e-9, m = tam(tira(soma(H, vez(d, e)), soma(A, vez(U, t)))), r = min(r0 + ra * .5 * e, m * .98); if (D < r) v = soma(v, vez(z, (r - D) / D)); } v = soma(H, vez(norm(tira(v, H)), Lm)); }
      let w = tira(v, H); const c = esc3(w, d) / max(Lm * L, 1e-9), lm = tp ? .05 : .55; if (c < lm) { w = soma(w, vez(d, (lm - c) * 1.15 * Lm / L)); v = soma(H, vez(norm(w), Lm)); } S_.a = S_.c; S_.c = v; RJ[j] = mm(de_para(d, tira(v, H)), Rp);
    });
    for (const c of this.C) this.pano(c, RB, PB, vento, dt, cp);
  }
  pano(c, RB, PB, w, dt, cp) {
    const P = this.P, e = P.md.esc, k = P.md.k, pi = c.pai, B0 = P.md.P[pi], nf = c.P.length, nc = c.P[0].length, Rep = c.P.map(l => l.map(q => soma(PB[pi], vez(mv(RB[pi], tira(q, B0)), e)))); if (!c.X) { c.X = Rep.map(l => l.map(q => [...q])); c.V = Rep.map(l => l.map(() => [0, 0, 0])); c.L = c.P.slice(1).map((l, f) => l.map((q, i) => tam(tira(q, c.P[f][i])) * e)); c.La = c.P.map(l => l.map((q, i) => tam(tira(l[(i + 1) % nc], q)) * e)); c.topo = max(...c.P[0].map(q => q[2])); }
    const sub = 2, h = dt / sub, rig = c.nome.startsWith("asa") ? 110 : 9, atr = nc === 2 ? .10 : .05, dob = nc === 2 ? 90 : 30, ar = nc === 2 ? 6.5 : 3, wn = .4 + .12 * tam(w), { X, V } = c, cz = [["quadril", "peito", .135, k.tronco], ["coxaE", "canelaE", .085, k.perna], ["coxaD", "canelaD", .085, k.perna], ["canelaE", "peE", .065, k.perna], ["canelaD", "peD", .065, k.perna], ["peito", "pescoco", .125, k.tronco]].map(([a, b, r, z]) => [PB[O[a]], tira(PB[O[b]], PB[O[a]]), (r * z + .012) * e]);
    const TU = col(RB[pi], 2), TQ = soma(PB[pi], vez(TU, (c.topo - B0[2]) * e)), teto = c.nome === "capa" ? .05 * e : 1e9;
    for (let s = 0; s < sub; s++) {
      const t = this.t + s * h, tu = [1.6 * sin(t * 4.1) * sin(t * 1.7 + 1), 1.6 * sin(t * 3.3 + 2) * sin(t * 2.1), .8 * sin(t * 5.3 + 4)], X0 = X.map(l => l.map(q => [...q]));
      for (let f = 0; f < nf; f++) { const mo = rig * 1.3 * (1 + (.35 - 1) * (f - 1) / max(nf - 2, 1)); for (let a = 0; a < nc; a++) { const on = sin(t * 5.1 + a * 1.3 - f * .8) * .55; for (let i = 0; i < 3; i++) { if (!f) { X[f][a][i] = Rep[f][a][i]; continue; } const v = V[f][a][i] + h * ((w[i] + (tu[i] + on) * wn - V[f][a][i]) * ar - (i === 2 ? 8.8 : 0) + mo * (Rep[f][a][i] - X[f][a][i]) + (f > 1 ? dob * (2 * X[f - 1][a][i] - X[f - 2][a][i] - X[f][a][i]) : 0)); V[f][a][i] = lim(v, -25, 25); X[f][a][i] += V[f][a][i] * h; } } }
      for (let it = 0; it < 5; it++) {
        for (let f = 1; f < nf; f++) for (let a = 0; a < nc; a++) { const d = tira(X[f][a], X[f - 1][a]), l = tam(d), al = c.L[f - 1][a]; X[f][a] = soma(X[f - 1][a], vez(d, lim(l, al * .92, al * 1.02) / max(l, 1e-6))); }
        if (nc > 1) for (let f = 1; f < nf; f++) { const E = []; for (let a = 0; a < nc; a++) { const b = (a + 1) % nc; if (!b) { E.push([0, 0, 0]); continue; } const d = tira(X[f][b], X[f][a]), l = tam(d); E.push(vez(d, (l - c.La[f][a]) / max(l, 1e-6) * .25)); } for (let a = 0; a < nc; a++) X[f][a] = soma(X[f][a], tira(E[a], E[(a + nc - 1) % nc])); }
        for (let f = 1; f < nf; f++) for (let a = 0; a < nc; a++) { let x = X[f][a]; if (teto < 1e8) { const g = esc3(tira(x, TQ), TU) - teto; if (g > 0) x = tira(x, vez(TU, g)); } for (const [A, U, r] of cz) { const y = tira(x, A), q = lim(esc3(y, U) / (esc3(U, U) + 1e-9)), z = tira(y, vez(U, q)), l = tam(z); if (l < r) x = soma(x, vez(z, (r - l) / max(l, 1e-6))); } x[2] = max(x[2], .015); X[f][a] = x; }
      }
      for (let f = 0; f < nf; f++) for (let a = 0; a < nc; a++) for (let i = 0; i < 3; i++) { V[f][a][i] = lim((X[f][a][i] - X0[f][a][i]) / h, -40, 40) * .995; } for (let f = 1; f < nf; f++) for (let a = 0; a < nc; a++) for (let i = 0; i < 3; i++) V[f][a][i] += (V[f - 1][a][i] - V[f][a][i]) * atr;
    }
  }
}
/** Matrizes 3x4 de todos os ossos (linhas), prontas para a placa de vídeo. */
function matrizes(P, R, p, olhar, bal, out) {
  const e = P.md.esc, [RX, PX] = P.extras(R, p, olhar), RB = [...R, ...RX], PB = [...p, ...PX].map(q => vez(q, e)), pe = (i, r, q) => { for (let l = 0; l < 3; l++) { out[i * 16 + l * 4] = r[l * 3]; out[i * 16 + l * 4 + 1] = r[l * 3 + 1]; out[i * 16 + l * 4 + 2] = r[l * 3 + 2]; out[i * 16 + l * 4 + 3] = q[l]; } out[i * 16 + 12] = 1; };
  const rig = (i, r, q, o) => { const M = r.map(x => x * e); pe(i, M, tira(q, mv(M, o))); }; for (let i = 0; i < NB; i++) rig(i, RB[i], PB[i], P.P0[i]); const RJ = [], HJ = [];
  P.js.forEach((g, j) => { const a = g.pai, Rp = a < NB ? RB[a] : RJ[a - NB], pp = a < NB ? PB[a] : HJ[a - NB]; HJ[j] = soma(pp, vez(mv(Rp, tira(g.p, P.P0[a])), e)); const d = mv(Rp, tira(g.t, g.p)), x = bal?.J?.[j]?.c; RJ[j] = x ? mm(de_para(d, tira(x, HJ[j])), Rp) : Rp; rig(NB + j, RJ[j], HJ[j], g.p); });
  (bal ? bal.C : P.correntes).forEach(c => {
    const Q = c.P, nf = Q.length, nc = Q[0].length, pi = c.pai, X = c.X || Q.map(l => l.map(q => soma(PB[pi], vez(mv(RB[pi], tira(q, P.md.P[pi])), e)))), gd = (Z, f, a) => tira(Z[min(f + 1, nf - 1)][a], Z[max(f - 1, 0)][a]), gw = (Z, f, a) => tira(Z[f][min(a + 1, nc - 1)], Z[f][max(a - 1, 0)]), F = (d, a) => { d = norm(d); a = norm(tira(a, vez(d, esc3(a, d)))); return colunas(a, d, cruz(a, d)); };
    for (let f = 0; f < nf; f++) for (let a = 0; a < nc; a++) { const K = mm(F(gd(X, f, a), gw(X, f, a)), mt(F(gd(Q, f, a), gw(Q, f, a)))); rig(c.i0 + f * nc + a, K, X[f][a], Q[f][a]); }
  }); return [RB, PB];
}
