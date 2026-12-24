// ---- walk core (tools/walk_core.js): collision of the walker, the same in every city. Put into every viewer by tools/walk_core.py
// The body is two spheres that are pushed out of nearby triangles, so it slides along walls and cannot get caught between them.
const NEAR = { x: 1e9, z: 1e9, t: 0, src: null, n: 0, T: new Float32Array(9000), B: new Float32Array(6000) }, NGRID = new WeakMap(), NCELL = 8, NR = 7, BODY = 0.28, BODY_H = [0.92, 1.45];
function nearAdd(e, p, a, b, c, x, z) {
  const N = NEAR; if ((N.n + 1) * 9 > N.T.length) { const T = new Float32Array(N.T.length * 2), B = new Float32Array(N.B.length * 2); T.set(N.T); B.set(N.B); N.T = T; N.B = B; }
  const o = N.n * 9, T = N.T, id = [a, b, c]; for (let k = 0; k < 3; k++) { const X = p.getX(id[k]), Y = p.getY(id[k]), Z = p.getZ(id[k]); T[o + k * 3] = e[0] * X + e[4] * Y + e[8] * Z + e[12]; T[o + k * 3 + 1] = e[1] * X + e[5] * Y + e[9] * Z + e[13]; T[o + k * 3 + 2] = e[2] * X + e[6] * Y + e[10] * Z + e[14]; }
  const q = N.n * 6, B = N.B; for (let k = 0; k < 3; k++) { B[q + k] = Math.min(T[o + k], T[o + 3 + k], T[o + 6 + k]); B[q + 3 + k] = Math.max(T[o + k], T[o + 3 + k], T[o + 6 + k]); }
  if (B[q] < x + NR && B[q + 3] > x - NR && B[q + 2] < z + NR && B[q + 5] > z - NR) N.n++;
}
function nearGrid(m) {                                  // triangles of a mesh by 8 m cells, built once
  let g = NGRID.get(m); if (g && g.geo === m.geometry) return g; m.updateMatrixWorld(); g = { geo: m.geometry, c: new Map(), big: [] };
  const p = m.geometry.attributes.position, ix = m.geometry.index, n = ix ? ix.count : p.count, e = m.matrixWorld.elements, X = new Float32Array(p.count), Z = new Float32Array(p.count);
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i); X[i] = e[0] * x + e[4] * y + e[8] * z + e[12]; Z[i] = e[2] * x + e[6] * y + e[10] * z + e[14]; }
  for (let i = 0; i < n; i += 3) { const a = ix ? ix.getX(i) : i, b = ix ? ix.getX(i + 1) : i + 1, c = ix ? ix.getX(i + 2) : i + 2, F = v => Math.floor(v / NCELL), x0 = F(Math.min(X[a], X[b], X[c])), x1 = F(Math.max(X[a], X[b], X[c])), z0 = F(Math.min(Z[a], Z[b], Z[c])), z1 = F(Math.max(Z[a], Z[b], Z[c]));
    if ((x1 - x0 + 1) * (z1 - z0 + 1) > 200) { g.big.push(i); continue; } for (let u = x0; u <= x1; u++) for (let v = z0; v <= z1; v++) { const k = u * 100003 + v; let l = g.c.get(k); if (!l) g.c.set(k, l = []); l.push(i); } }
  NGRID.set(m, g); return g;
}
const _nm = new THREE.Matrix4();
function nearFind(x, z) {
  const N = NEAR, now = performance.now(); if (N.src === solids && N.len === solids.length && Math.abs(x - N.x) < 2.2 && Math.abs(z - N.z) < 2.2 && now - N.t < 600) return; Object.assign(N, { x, z, t: now, src: solids, len: solids.length, n: 0 });
  for (const m of solids) {
    const geo = m.geometry, p = geo.attributes.position, ix = geo.index; if (!p) continue; const tri = (e, i) => ix ? nearAdd(e, p, ix.getX(i), ix.getX(i + 1), ix.getX(i + 2), x, z) : nearAdd(e, p, i, i + 1, i + 2, x, z);
    if (m.isInstancedMesh) { if (!geo.boundingSphere) geo.computeBoundingSphere(); const c = geo.boundingSphere.center, A = m.instanceMatrix.array;
      for (let k = 0; k < m.count; k++) { _nm.fromArray(A, k * 16).premultiply(m.matrixWorld); const e = _nm.elements, r = geo.boundingSphere.radius * _nm.getMaxScaleOnAxis() + NR; if (Math.hypot(e[0] * c.x + e[4] * c.y + e[8] * c.z + e[12] - x, e[2] * c.x + e[6] * c.y + e[10] * c.z + e[14] - z) > r) continue; for (let i = 0, n = ix ? ix.count : p.count; i < n; i += 3) tri(e, i); }
      continue; }
    const g = nearGrid(m), e = m.matrixWorld.elements, seen = new Set(), F = v => Math.floor(v / NCELL); for (let u = F(x - NR); u <= F(x + NR); u++) for (let v = F(z - NR); v <= F(z + NR); v++) { const l = g.c.get(u * 100003 + v); if (l) for (const i of l) if (!seen.has(i)) { seen.add(i); tri(e, i); } } for (const i of g.big) tri(e, i);
  }
}
function groundAt(x, z, y) {                            // highest floor not above step height
  const g = terrainH(x, z); if (g !== g) return NaN; nearFind(x, z); const { T, B, n } = NEAR, top = y + STEP; let h = g;
  for (let i = 0; i < n; i++) { const q = i * 6; if (x < B[q] || x > B[q + 3] || z < B[q + 2] || z > B[q + 5] || B[q + 4] <= h || B[q + 1] > top) continue; const o = i * 9, ax = T[o], az = T[o + 2], ux = T[o + 3] - ax, uz = T[o + 5] - az, vx = T[o + 6] - ax, vz = T[o + 8] - az, d = ux * vz - uz * vx; if (Math.abs(d) < 1e-7) continue;
    const s = ((x - ax) * vz - (z - az) * vx) / d, t = (ux * (z - az) - uz * (x - ax)) / d; if (s < -1e-4 || t < -1e-4 || s + t > 1.0002) continue; const k = T[o + 1] + s * (T[o + 4] - T[o + 1]) + t * (T[o + 7] - T[o + 1]); if (k > h && k <= top) h = k; }
  return h;
}
const _cp = [0, 0, 0];
function nearPoint(T, o, x, y, z) {                     // closest point on a triangle
  const ax = T[o], ay = T[o + 1], az = T[o + 2], bx = T[o + 3] - ax, by = T[o + 4] - ay, bz = T[o + 5] - az, cx = T[o + 6] - ax, cy = T[o + 7] - ay, cz = T[o + 8] - az, px = x - ax, py = y - ay, pz = z - az, set = (s, t) => { _cp[0] = ax + s * bx + t * cx; _cp[1] = ay + s * by + t * cy; _cp[2] = az + s * bz + t * cz; };
  const d1 = bx * px + by * py + bz * pz, d2 = cx * px + cy * py + cz * pz; if (d1 <= 0 && d2 <= 0) return set(0, 0); const bb = bx * bx + by * by + bz * bz, bc = bx * cx + by * cy + bz * cz, cc = cx * cx + cy * cy + cz * cz, d3 = d1 - bb, d4 = d2 - bc; if (d3 >= 0 && d4 <= d3) return set(1, 0);
  const vc = d1 * d4 - d3 * d2; if (vc <= 0 && d1 >= 0 && d3 <= 0) return set(d1 / ((d1 - d3) || 1), 0); const d5 = d1 - bc, d6 = d2 - cc; if (d6 >= 0 && d5 <= d6) return set(0, 1); const vb = d5 * d2 - d1 * d6; if (vb <= 0 && d2 >= 0 && d6 <= 0) return set(0, d2 / ((d2 - d6) || 1));
  const va = d3 * d6 - d5 * d4; if (va <= 0 && d4 - d3 >= 0 && d5 - d6 >= 0) { const w = (d4 - d3) / ((d4 - d3 + d5 - d6) || 1); return set(1 - w, w); } const k = 1 / ((va + vb + vc) || 1); set(vb * k, vc * k);
}
let nearC = []; function nearClose(x, y, z) { const { B, n } = NEAR, R = 0.75; nearC = []; for (let i = 0; i < n; i++) { const q = i * 6; if (B[q] < x + R && B[q + 3] > x - R && B[q + 2] < z + R && B[q + 5] > z - R && B[q + 1] < y + 1.75 && B[q + 4] > y + 0.6) nearC.push(i * 9); } }
function bodyPen(x, y, z, out) {                        // deepest overlap of the body with walls; out = moved free position
  let deep = 0; if (out) { out.x = x; out.z = z; }
  for (let it = 0; it < (out ? 5 : 1); it++) { deep = 0; for (const o of nearC) for (const h of BODY_H) { const X = out ? out.x : x, Z = out ? out.z : z; nearPoint(NEAR.T, o, X, y + h, Z); const dx = X - _cp[0], dy = y + h - _cp[1], dz = Z - _cp[2]; if (Math.abs(dy) >= BODY) continue; const r = Math.sqrt(BODY * BODY - dy * dy), d = Math.hypot(dx, dz); if (d >= r) continue; if (d < 1e-5) { if (Math.abs(dy) < 0.02) deep = Math.max(deep, r); continue; } deep = Math.max(deep, r - d); if (out) { out.x += dx / d * (r - d + 0.001); out.z += dz / d * (r - d + 0.001); } } if (deep < 0.004) break; }
  return deep;
}
const _q = { x: 0, z: 0 }; let stuckT = 0, freeAt = [];
function walkTry(p, dx, dz) {                           // one short step; true if the walker moved
  const old = bodyPen(p.x, p.y, p.z), nx = p.x + dx, nz = p.z + dz; bodyPen(nx, p.y, nz, _q); const x = _q.x, z = _q.z, L = Math.hypot(dx, dz), m = Math.hypot(x - p.x, z - p.z); if (m > L + 0.3 || m < 1e-4) return false;
  const pen = bodyPen(x, p.y, z); if (pen > 0.03 && pen > old - 0.002) return false; const th = terrainH(x, z), t0 = terrainH(p.x, p.z); if (th !== th || th < WATER && th < t0) return false; if ((th - t0) / Math.max(m, 0.02) > 1.3 && th > p.y + 0.3) return false;
  const g = groundAt(x, z, p.y); if (g !== g || g > p.y + STEP + 0.05) return false; p.x = x; p.z = z; return true;
}
function walkMove(p, tx, tz, dt) {
  nearFind(p.x, p.z); const L = Math.hypot(tx, tz), n = Math.max(1, Math.ceil(L / 0.12)), x0 = p.x, z0 = p.z; for (let i = 0; i < n; i++) { nearClose(p.x, p.y, p.z); walkTry(p, tx / n, tz / n) || walkTry(p, tx / n, 0) || walkTry(p, 0, tz / n); }
  if (Math.hypot(p.x - x0, p.z - z0) > 0.15 * L) { stuckT = 0; const l = freeAt[freeAt.length - 1]; if ((!l || Math.hypot(l[0] - p.x, l[2] - p.z) > 0.6) && bodyPen(p.x, p.y, p.z) < 0.01) { freeAt.push([p.x, p.y, p.z]); if (freeAt.length > 40) freeAt.shift(); } return; }
  if ((stuckT += dt) < 0.5) return; stuckT = 0; nearClose(p.x, p.y, p.z); for (let k = 0; k < 12; k++) { const t = { x: p.x, y: p.y, z: p.z }; if (walkTry(t, Math.cos(k * 0.5236) * 0.12, Math.sin(k * 0.5236) * 0.12) && bodyPen(t.x, t.y, t.z) < 0.03) return; }   // only facing a wall
  for (let r = 0.3; r < 3; r += 0.3) for (let k = 0; k < 16; k++) { const x = p.x + r * Math.cos(k * 0.3927), z = p.z + r * Math.sin(k * 0.3927), g = groundAt(x, z, p.y); if (g !== g || Math.abs(g - p.y) > STEP || g < WATER) continue; nearClose(x, g, z); if (bodyPen(x, g, z) < 0.01) { p.x = x; p.z = z; p.y = g; return; } }
  const l = freeAt.pop(); if (l) { p.x = l[0]; p.y = l[1]; p.z = l[2]; }
}
function nearRay(o, d, far) {                           // distance to the first nearby wall, for the camera behind the walker
  nearFind(walk.pos.x, walk.pos.z); const { T, n } = NEAR; let best = far; for (let i = 0; i < n; i++) { const k = i * 9, ax = T[k], ay = T[k + 1], az = T[k + 2], ux = T[k + 3] - ax, uy = T[k + 4] - ay, uz = T[k + 5] - az, vx = T[k + 6] - ax, vy = T[k + 7] - ay, vz = T[k + 8] - az, hx = d.y * vz - d.z * vy, hy = d.z * vx - d.x * vz, hz = d.x * vy - d.y * vx, a = ux * hx + uy * hy + uz * hz; if (a > -1e-9 && a < 1e-9) continue;
    const f = 1 / a, sx = o.x - ax, sy = o.y - ay, sz = o.z - az, u = f * (sx * hx + sy * hy + sz * hz); if (u < 0 || u > 1) continue; const qx = sy * uz - sz * uy, qy = sz * ux - sx * uz, qz = sx * uy - sy * ux, v = f * (d.x * qx + d.y * qy + d.z * qz); if (v < 0 || u + v > 1) continue; const t = f * (vx * qx + vy * qy + vz * qz); if (t > 0.02 && t < best) best = t; }
  return best;
}
// ---- end of walk core
