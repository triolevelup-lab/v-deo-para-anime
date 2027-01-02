"use strict";
// ---- contas: vetores [x,y,z], matrizes 3x3 em lista de 9 (linha a linha). Metros, Z para cima, o personagem olha para +Y.
const PI = Math.PI, { sin, cos, sqrt, abs, min, max, floor, hypot, atan2, asin, exp, round } = Math;
const lim = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, mix = (a, b, t) => a + (b - a) * t, suave = (a, b, x) => { x = lim(b !== a ? (x - a) / (b - a) : +(x >= a)); return x * x * (3 - 2 * x); };
const soma = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]], tira = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], vez = (a, k) => [a[0] * k, a[1] * k, a[2] * k], esc3 = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cruz = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], tam = a => sqrt(esc3(a, a)), norm = a => { const n = tam(a); return n > 1e-9 ? vez(a, 1 / n) : [0, 0, 0]; }, mixv = (a, b, t) => a.map((x, i) => x + (b[i] - x) * t);
const EYE = () => [1, 0, 0, 0, 1, 0, 0, 0, 1], diag = (a, b, c) => [a, 0, 0, 0, b, 0, 0, 0, c];
const mm = (a, b) => { const o = Array(9); for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) o[i * 3 + j] = a[i * 3] * b[j] + a[i * 3 + 1] * b[3 + j] + a[i * 3 + 2] * b[6 + j]; return o; };
const mv = (m, v) => [m[0] * v[0] + m[1] * v[1] + m[2] * v[2], m[3] * v[0] + m[4] * v[1] + m[5] * v[2], m[6] * v[0] + m[7] * v[1] + m[8] * v[2]], mt = m => [m[0], m[3], m[6], m[1], m[4], m[7], m[2], m[5], m[8]], col = (m, i) => [m[i], m[3 + i], m[6 + i]];
const colunas = (x, y, z) => [x[0], y[0], z[0], x[1], y[1], z[1], x[2], y[2], z[2]];
const rx = a => { const c = cos(a), s = sin(a); return [1, 0, 0, 0, c, -s, 0, s, c]; }, ry = a => { const c = cos(a), s = sin(a); return [c, 0, s, 0, 1, 0, -s, 0, c]; }, rz = a => { const c = cos(a), s = sin(a); return [c, -s, 0, s, c, 0, 0, 0, 1]; };
function eixo(k, a) { const [x, y, z] = norm(k), c = cos(a), s = sin(a), C = 1 - c; return [c + x * x * C, x * y * C - z * s, x * z * C + y * s, y * x * C + z * s, c + y * y * C, y * z * C - x * s, z * x * C - y * s, z * y * C + x * s, c + z * z * C]; }
const euler = (p = 0, l = 0, g = 0) => mm(mm(rz(g), rx(-p)), ry(l)), grau = a => a * PI / 180;
function base_y(y, z = [0, 0, 1]) { y = norm(y); let x = cruz(y, z); x = tam(x) > 1e-6 ? norm(x) : norm(cruz(y, abs(y[0]) < .9 ? [1, 0, 0] : [0, 1, 0])); return colunas(x, y, cruz(x, y)); }
function base_z(z, y = [0, 1, 0]) { z = norm(z); let x = cruz(y, z); x = tam(x) > 1e-6 ? norm(x) : norm(cruz([1, 0, 0], z)); return colunas(x, cruz(z, x), z); }
function quat(R) {
  const t = R[0] + R[4] + R[8]; if (t > 0) { const s = sqrt(t + 1) * 2; return [s / 4, (R[7] - R[5]) / s, (R[2] - R[6]) / s, (R[3] - R[1]) / s]; }
  const d = [R[0], R[4], R[8]], i = d.indexOf(max(...d)), j = (i + 1) % 3, k = (i + 2) % 3, e = (a, b) => R[a * 3 + b], s = sqrt(max(1e-12, 1 + e(i, i) - e(j, j) - e(k, k))) * 2, q = [0, 0, 0, 0]; q[0] = (e(k, j) - e(j, k)) / s; q[1 + i] = s / 4; q[1 + j] = (e(j, i) + e(i, j)) / s; q[1 + k] = (e(k, i) + e(i, k)) / s; return q;
}
function de_quat(q) { const n = max(hypot(...q), 1e-9), [w, x, y, z] = q.map(a => a / n); return [1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y), 2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x), 2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]; }
function rmix(A, B, t) { const a = quat(A); let b = quat(B); if (a.reduce((s, x, i) => s + x * b[i], 0) < 0) b = b.map(x => -x); return de_quat(a.map((x, i) => x + (b[i] - x) * t)); }
/** Menor giro que leva a direção a até b. */
function de_para(a, b) { a = norm(a); b = norm(b); const v = cruz(a, b), c = esc3(a, b); if (c < -.9999) return eixo(norm(cruz(a, [.3, .5, .8])), PI); const K = [0, -v[2], v[1], v[2], 0, -v[0], -v[1], v[0], 0], Q = mm(K, K), k = 1 / (1 + c); return EYE().map((x, i) => x + K[i] + Q[i] * k); }
function inversa(m) { const [a, b, c, d, e, f, g, h, i] = m, A = e * i - f * h, B = f * g - d * i, C = d * h - e * g, D = a * A + b * B + c * C; return [A, c * h - b * i, b * f - c * e, B, a * i - c * g, c * d - a * f, C, b * g - a * h, a * e - b * d].map(x => x / D); }
/** Percentil com interpolação (igual ao numpy). */
function pct(L, p) { const a = Float64Array.from(L).sort(), x = (a.length - 1) * p / 100, i = floor(x); return a.length ? a[i] + ((a[i + 1] ?? a[i]) - a[i]) * (x - i) : NaN; }
function interp(x, X, Y) { if (x <= X[0]) return Y[0]; for (let i = 1; i < X.length; i++) if (x <= X[i]) return mix(Y[i - 1], Y[i], (x - X[i - 1]) / max(X[i] - X[i - 1], 1e-12)); return Y[Y.length - 1]; }
function spline(t, ks) { const n = ks.length; if (t <= ks[0][0]) return ks[0][1]; if (t >= ks[n - 1][0]) return ks[n - 1][1]; let i = 0; while (t >= ks[i + 1][0]) i++; const P = j => ks[lim(j, 0, n - 1)][1], a = P(i - 1), b = P(i), c = P(i + 1), d = P(i + 2), u = (t - ks[i][0]) / (ks[i + 1][0] - ks[i][0]); return b.map((_, k) => .5 * (2 * b[k] + (c[k] - a[k]) * u + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * u * u + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * u ** 3)); }
function ruido1(t, s = 0) { const i = floor(t); let f = t - i; f = f * f * (3 - 2 * f); const h = k => { const q = sin((k + s * 57.31) * 127.1) * 43758.5453; return (q - floor(q)) * 2 - 1; }; return h(i) * (1 - f) + h(i + 1) * f; }
const linha = (a, b, n) => Array.from({ length: n }, (_, i) => a + (b - a) * i / (n - 1)), volta = (n, a0 = 0) => Array.from({ length: n }, (_, i) => a0 + 2 * PI * i / n);
let CORES = {};
function cor(c) { if (Array.isArray(c)) return c; c = (CORES[c] || c).replace("#", ""); if (c.length === 3) c = [...c].map(x => x + x).join(""); const r = [0, 2, 4].map(i => parseInt(c.slice(i, i + 2), 16) / 255); return r.some(isNaN) ? [.5, .5, .5] : r; }
const MAT = { liso: 0, tecido: 1, pele: 2, cabelo: 3, metal: 4, madeira: 13, vidro: 14, luz: 22, couro: 27, borracha: 28, boneco: 30 };
// ---- malha: v posição, n normal, f triângulos, r textura, c cor e auxiliar, m material, g grupo (contorno), b ossos, w pesos
class Malha {
  constructor(v, f, o = {}) {
    const k = v.length / 3; this.v = Float32Array.from(v); this.f = Uint32Array.from(f); this.n = o.n ? Float32Array.from(o.n) : this.normais(); this.r = this.v.slice(); const c = cor(o.c || "cinza");
    this.c = new Float32Array(k * 4); this.m = new Float32Array(k).fill(MAT[o.mat || "liso"]); this.g = new Float32Array(k).fill(1); this.b = new Uint16Array(k * 4); this.w = new Float32Array(k * 4);
    for (let i = 0; i < k; i++) { this.c[i * 4] = c[0]; this.c[i * 4 + 1] = c[1]; this.c[i * 4 + 2] = c[2]; this.c[i * 4 + 3] = o.aux || 0; this.b[i * 4] = o.osso || 0; this.w[i * 4] = 1; }
  }
  get k() { return this.v.length / 3; }
  normais() { const { v, f } = this, N = new Float32Array(v.length); for (let i = 0; i < f.length; i += 3) { const a = f[i] * 3, b = f[i + 1] * 3, c = f[i + 2] * 3, ux = v[b] - v[a], uy = v[b + 1] - v[a + 1], uz = v[b + 2] - v[a + 2], wx = v[c] - v[a], wy = v[c + 1] - v[a + 1], wz = v[c + 2] - v[a + 2], x = uy * wz - uz * wy, y = uz * wx - ux * wz, z = ux * wy - uy * wx; for (const q of [a, b, c]) { N[q] += x; N[q + 1] += y; N[q + 2] += z; } } return unit(N); }
  vira() { const f = this.f; for (let i = 0; i < f.length; i += 3) { const t = f[i]; f[i] = f[i + 2]; f[i + 2] = t; } return this; }
  move(p = [0, 0, 0], R = null, e = 1) {
    e = Array.isArray(e) ? e : [e, e, e]; const { v, n } = this; for (let i = 0; i < v.length; i += 3) { let a = [v[i] * e[0], v[i + 1] * e[1], v[i + 2] * e[2]], b = [n[i] / e[0], n[i + 1] / e[1], n[i + 2] / e[2]]; if (R) { a = mv(R, a); b = mv(R, b); } for (let j = 0; j < 3; j++) { v[i + j] = a[j] + p[j]; n[i + j] = b[j]; } }
    unit(n); if (e[0] * e[1] * e[2] < 0) this.vira(); this.r = this.v.slice(); return this;
  }
  osso(o) { this.b.fill(0); this.w.fill(0); for (let i = 0; i < this.k; i++) { this.b[i * 4] = o; this.w[i * 4] = 1; } return this; }
  grupo(g) { this.g.fill(g); return this; }
  copia() { const o = Object.create(Malha.prototype); for (const k of [...CAMPOS, "f"]) o[k] = this[k].slice(); return o; }
}
const CAMPOS = ["v", "n", "r", "c", "m", "g", "b", "w"];
function unit(N) { for (let i = 0; i < N.length; i += 3) { const d = max(hypot(N[i], N[i + 1], N[i + 2]), 1e-9); N[i] /= d; N[i + 1] /= d; N[i + 2] /= d; } return N; }
function junta(L) {
  const o = Object.create(Malha.prototype); for (const k of [...CAMPOS, "f"]) { const T = L[0][k].constructor, A = new T(L.reduce((s, m) => s + m[k].length, 0)); let i = 0, d = 0; for (const m of L) { A.set(m[k], i); if (k === "f" && d) for (let j = i; j < i + m.f.length; j++) A[j] += d; i += m[k].length; d += m.k; } o[k] = A; } return o;
}
// ---- formas
const plana = V => { const o = []; for (const p of V) o.push(p[0], p[1], p[2]); return o; };
function caixa(t, p, ch, o) {
  t = t.map(x => x / 2); const c = min(ch, ...t.map(x => x * .98)), V = [], N = [], F = [], idx = {}, S = [-1, 1]; const ad = (...q) => q.forEach(x => F.push(...x));
  for (const sx of S) for (const sy of S) for (const sz of S) { const s = [sx, sy, sz]; for (let a = 0; a < 3; a++) { const e = s.map((q, i) => (i === a ? t[i] : t[i] - c) * q); idx[[sx, sy, sz, a]] = V.length; V.push(e); N.push(norm(s.map((q, i) => q * .18 + (i === a ? q * .86 : 0)))); } }
  const quad = (a, b, c_, d) => { const n = cruz(tira(V[b], V[a]), tira(V[c_], V[a])); esc3(n, soma(V[a], V[c_])) > 0 ? ad([a, b, c_], [a, c_, d]) : ad([a, c_, b], [a, d, c_]); };
  for (let a = 0; a < 3; a++) { const u = (a + 1) % 3, w = (a + 2) % 3, k = (x, y, z, q) => { const e = [0, 0, 0]; e[a] = x; e[u] = y; e[w] = z; return idx[[...e, q]]; }; for (const s of S) quad(k(s, -1, -1, a), k(s, 1, -1, a), k(s, 1, 1, a), k(s, -1, 1, a)); for (const x of S) for (const y of S) quad(k(-1, x, y, u), k(1, x, y, u), k(1, x, y, w), k(-1, x, y, w)); }
  for (const sx of S) for (const sy of S) for (const sz of S) { const [a, b, c_] = [0, 1, 2].map(i => idx[[sx, sy, sz, i]]); ad(sx * sy * sz > 0 ? [a, b, c_] : [a, c_, b]); }
  return new Malha(plana(V.map(v => soma(v, p))), F, { ...o, n: plana(N) });
}
/** Pele por anéis: centros, raios [largura, fundura], forma 2 = elipse, 4 = quase caixa. */
function loft(C, Ra, seg, o = {}) {
  const n = C.length, fo = o.forma || 2; Ra = Ra.map(r => Array.isArray(r) ? r : [r, r]); let R = o.R; if (!R) { let y = [0, 1, 0]; R = C.map((_, i) => { const t = i === 0 ? tira(C[1], C[0]) : i === n - 1 ? tira(C[n - 1], C[n - 2]) : vez(tira(C[i + 1], C[i - 1]), .5), M = base_z(t, y); y = col(M, 1); return M; }); }
  const V = [], F = []; for (let i = 0; i < n; i++) for (const a of volta(seg)) { const c = cos(a), s = sin(a), x = Math.sign(c) * abs(c) ** (2 / fo) * Ra[i][0], y = Math.sign(s) * abs(s) ** (2 / fo) * Ra[i][1]; V.push(soma(C[i], soma(vez(col(R[i], 0), x), vez(col(R[i], 1), y)))); }
  for (let i = 0; i < n - 1; i++) for (let j = 0; j < seg; j++) { const a = i * seg + j, b = i * seg + (j + 1) % seg; F.push(a, b, b + seg, a, b + seg, a + seg); }
  const m = V.length; V.push(C[0], C[n - 1]); for (let j = 0; j < seg; j++) { const k = (j + 1) % seg; F.push(m, k, j, m + 1, (n - 1) * seg + j, (n - 1) * seg + k); } return new Malha(plana(V), F, o);
}
const tubo = (P, r, seg, o) => loft(P, Array.isArray(r) ? r : P.map(() => r), seg, o);
function cilindro(r, h, o = {}) {
  const r2 = o.r2 ?? r, seg = o.seg || 20, c = min(o.chanfro || 0, h / 2.1, r * .9), z = c <= 0 ? [0, 0, h, h] : [0, 0, c, h - c, h, h], R = c <= 0 ? [0, r, r2, 0] : [0, r - c, r, r2, r2 - c, 0], an = volta(seg), L = [];
  for (const lado of [1, 0]) { const V = [], F = []; for (let i = 0; i < z.length - 1; i++) { const dz = abs(z[i + 1] - z[i]), dr = abs(R[i + 1] - R[i]), nz = dr / max(hypot(dz, dr), 1e-9); if ((nz < .7) !== !!lado) continue; const b = V.length; for (const q of [i, i + 1]) for (const a of an) V.push([R[q] * cos(a), R[q] * sin(a), z[q]]); for (let j = 0; j < seg; j++) { const k = (j + 1) % seg; F.push(b + j, b + k, b + seg + k, b + j, b + seg + k, b + seg + j); } } if (F.length) L.push(new Malha(plana(V), F, o)); }
  return junta(L);
}
function esfera(r, p, det, o) {
  const f = (1 + sqrt(5)) / 2, V = [[-1, f, 0], [1, f, 0], [-1, -f, 0], [1, -f, 0], [0, -1, f], [0, 1, f], [0, -1, -f], [0, 1, -f], [f, 0, -1], [f, 0, 1], [-f, 0, -1], [-f, 0, 1]].map(norm);
  let F = [[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]];
  for (let i = 0; i < det; i++) { const M = {}, G = [], mid = (a, b) => M[[min(a, b), max(a, b)]] ??= V.push(norm(soma(V[a], V[b]))) - 1; for (const [a, b, c] of F) { const x = mid(a, b), y = mid(b, c), z = mid(c, a); G.push([a, x, z], [b, y, x], [c, z, y], [x, y, z]); } F = G; }
  return new Malha(plana(V.map(v => soma(vez(v, r), p))), F.flat(), { ...o, n: plana(V) });
}
/** Anel fechado pelos pontos C, com seção r x alt. */
function rosca(C, r, alt, o = {}) {
  const m = C.length, n = norm(o.eixo || [0, 0, 1]), V = [], F = []; for (let i = 0; i < m; i++) { const L = cruz(norm(tira(C[(i + 1) % m], C[(i + m - 1) % m])), n); for (const a of volta(8)) V.push(soma(C[i], soma(vez(L, cos(a) * r), vez(n, sin(a) * alt)))); }
  for (let i = 0; i < m; i++) for (let j = 0; j < 8; j++) { const p = i * 8 + j, q = i * 8 + (j + 1) % 8, k = (i + 1) % m * 8, p2 = k + j, q2 = k + (j + 1) % 8; F.push(p, p2, q2, p, q2, q); }
  const M = new Malha(plana(V), F, o); let s = 0; for (let i = 0; i < M.k; i++) { const c = C[i >> 3]; for (let j = 0; j < 3; j++) s += (M.v[i * 3 + j] - c[j]) * M.n[i * 3 + j]; } if (s < 0) { M.vira(); for (let i = 0; i < M.n.length; i++) M.n[i] = -M.n[i]; } return M;
}
// ---- escultura por campos: soma e recorte de formas com união macia, depois vira malha
const fElipse = (c, r) => ({ c, t: r, f: p => { const a = [(p[0] - c[0]) / r[0], (p[1] - c[1]) / r[1], (p[2] - c[2]) / r[2]], k0 = tam(a), k1 = hypot(a[0] / r[0], a[1] / r[1], a[2] / r[2]); return k1 < 1e-6 ? -min(...r) : k0 * (k0 - 1) / k1; } });
const fBloco = (c, t, rd) => ({ c, t: t.map(x => x / 2), f: p => { const q = [0, 1, 2].map(i => abs(p[i] - c[i]) - (t[i] / 2 - rd)); return hypot(max(q[0], 0), max(q[1], 0), max(q[2], 0)) + min(max(...q), 0) - rd; } });
function esculpe(forma, h, o = {}) {
  const { corte, corta } = o, kc = .005, campo = p => { let d = forma.f(p); if (corte) { const e = -corte.f(p), g = max(kc - abs(e - d), 0) / kc; d = max(e, d) + g * g * kc * .25; } return corta ? corta(p, d) : d; };
  const lo = forma.c.map((x, i) => x - forma.t[i] - .02 - h * 2), n = forma.t.map(x => Math.ceil((2 * x + .04 + h * 4) / h) + 1), [nx, ny, nz] = n, D = new Float32Array(nx * ny * nz), id = (i, j, k) => (i * ny + j) * nz + k;
  for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) for (let k = 0; k < nz; k++) D[id(i, j, k)] = campo([lo[0] + i * h, lo[1] + j * h, lo[2] + k * h]);
  const V = [], N = [], F = [], ix = new Int32Array(D.length).fill(-1), cn = []; for (let a = 0; a < 8; a++) cn.push([a >> 2 & 1, a >> 1 & 1, a & 1]); const ar = []; for (let a = 0; a < 8; a++) for (let b = a + 1; b < 8; b++) if (cn[a].reduce((s, x, i) => s + abs(x - cn[b][i]), 0) === 1) ar.push([a, b]);
  for (let i = 0; i < nx - 1; i++) for (let j = 0; j < ny - 1; j++) for (let k = 0; k < nz - 1; k++) {
    const q = cn.map(c => D[id(i + c[0], j + c[1], k + c[2])]), c = q.filter(x => x < 0).length; if (!c || c === 8) continue; let P = [0, 0, 0], w = 0; for (const [a, b] of ar) if ((q[a] < 0) !== (q[b] < 0)) { P = soma(P, mixv(cn[a], cn[b], q[a] / (q[a] - q[b]))); w++; }
    let p = [0, 1, 2].map(e => lo[e] + ([i, j, k][e] + P[e] / w) * h), g; for (let it = 0; it < 2; it++) { g = norm([0, 1, 2].map(e => { const a = [...p], b = [...p]; a[e] += h / 2; b[e] -= h / 2; return campo(a) - campo(b); })); p = tira(p, vez(g, lim(campo(p), -h * .6, h * .6))); } ix[id(i, j, k)] = V.length; V.push(p); N.push(g);
  }
  for (let a = 0; a < 3; a++) { const u = (a + 1) % 3, w = (a + 2) % 3, du = [0, 0, 0], dw = [0, 0, 0]; du[u] = 1; dw[w] = 1; const st = [0, 0, 0]; st[a] = 1; for (let i = 1 - st[0]; i < nx - 1; i++) for (let j = 1 - st[1]; j < ny - 1; j++) for (let k = 1 - st[2]; k < nz - 1; k++) { const s = D[id(i, j, k)] < 0; if (s === D[id(i + st[0], j + st[1], k + st[2])] < 0) continue; const q = [soma(du, dw), dw, [0, 0, 0], du].map(x => ix[id(i - x[0], j - x[1], k - x[2])]); if (q.some(x => x < 0)) continue; s ? F.push(q[0], q[1], q[2], q[0], q[2], q[3]) : F.push(q[2], q[1], q[0], q[3], q[2], q[0]); } }
  return new Malha(plana(V), F, { ...o, n: plana(N) });
}
