// Shared people, statues and the walk-through avatar for every viewer (tools/DETAIL_STANDARD.md "People, statues, animals and the avatar").
// A city with its own dress sets window.AC_FIG_PACKS = { walker: "<file>", people: "<file>" } and window.AC_FIG_COLORS = { cloth, cl2, skin, hair, lama, lama2 } before this file runs.
// Data: walker.bin (avatar), people.bin, statues.bin next to this file, made by tools/figures/. Uses the viewer's globals: scene, camera, avatar, walk.
(() => {
  const BASE = document.currentScript.src.replace(/[^/]*$/, ""), V = new URL(document.currentScript.src).search, packs = {}, phone = matchMedia("(pointer:coarse)").matches || innerWidth < 760;
  const FIG = window.AC_FIG = { sets: [], walkers: [], ready: false }, Yax = new THREE.Vector3(0, 1, 0), k = phone ? 0.6 : 1, lin = h => new THREE.Color(h).convertSRGBToLinear();
  const load = name => packs[name] = packs[name] || (async () => {
    const r = await fetch(BASE + ((window.AC_FIG_PACKS || {})[name] || name) + ".bin" + V); if (!r.ok) throw new Error(name + " " + r.status);
    let u = await r.arrayBuffer(); if (new Uint8Array(u, 0, 1)[0] === 0x1f) u = await new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer();
    const n = new Uint32Array(u, 0, 1)[0], h = JSON.parse(new TextDecoder().decode(new Uint8Array(u, 4, n))), o = 4 + n; return { h, u, o };
  })();
  function geometry(P, name, l, frame = 0) {
    const H = P.h[name], L = H.lod[Math.min(l, H.lod.length - 1)], q = new Int16Array(P.u, P.o + L.p, L.n * 4 * H.f), m = new Int8Array(P.u, P.o + L.m, L.n * 4 * H.f), g = new THREE.BufferGeometry(), p = new Float32Array(L.n * 3), nn = new Float32Array(L.n * 3), mk = new Float32Array(L.n);
    for (let i = 0, o = frame * L.n * 4; i < L.n; i++) { for (let a = 0; a < 3; a++) { p[i * 3 + a] = q[o + i * 4 + a] * H.s + H.c[a]; nn[i * 3 + a] = m[o + i * 4 + a] / 127; } mk[i] = q[o + i * 4 + 3]; }
    g.setAttribute("position", new THREE.BufferAttribute(p, 3)); g.setAttribute("normal", new THREE.BufferAttribute(nn, 3)); g.setAttribute("aMask", new THREE.BufferAttribute(mk, 1));
    g.setAttribute("aCol", new THREE.BufferAttribute(new Uint8Array(P.u, P.o + L.c, L.n * 4), 4, true)); g.setIndex(new THREE.BufferAttribute(new Uint16Array(P.u, P.o + L.i, L.t * 3), 1)); g.computeBoundingSphere(); g.boundingSphere.radius *= 1.3;
    if (H.f > 1) {                       // all frames of the step cycle in one texture; the last row block is the mean = standing
      const W = 1024, R = Math.ceil(L.n / W), t = new Float32Array(W * R * (H.f + 1) * 4), mean = new Float32Array(L.n * 6);
      for (let f = 0; f < H.f; f++) for (let i = 0; i < L.n; i++) { const s = (f * L.n + i) * 4, d = (f * R * W + i) * 4; for (let a = 0; a < 3; a++) { t[d + a] = q[s + a] * H.s + H.c[a]; mean[i * 6 + a] += t[d + a] / H.f; mean[i * 6 + 3 + a] += m[s + a] / 127 / H.f; } t[d + 3] = (m[s] + 128) + (m[s + 1] + 128) * 256 + (m[s + 2] + 128) * 65536; }
      let lo = 9; for (let i = 0; i < L.n; i++) lo = Math.min(lo, mean[i * 6 + 1]);
      for (let i = 0; i < L.n; i++) { const d = (H.f * R * W + i) * 4, e = i * 6, z = Math.hypot(mean[e + 3], mean[e + 4], mean[e + 5]) || 1, b = x => Math.round(x / z * 127) + 128; t[d] = mean[e]; t[d + 1] = mean[e + 1] - lo * Math.max(0, 1 - mean[e + 1] / 0.9); t[d + 2] = mean[e + 2]; t[d + 3] = b(mean[e + 3]) + b(mean[e + 4]) * 256 + b(mean[e + 5]) * 65536; }
      const T = new THREE.DataTexture(t, W, R * (H.f + 1), THREE.RGBAFormat, THREE.FloatType); T.internalFormat = "RGBA32F"; T.minFilter = T.magFilter = THREE.NearestFilter; T.generateMipmaps = false; T.needsUpdate = true; g.userData = { tex: T, rows: R, frames: H.f };
    }
    return g;
  }
  // kind: "person" (tinted cloth, skin, hair) | "marble" | "bronze"; anim: geometry.userData of a walker
  function material(kind, anim, single) {
    const st = kind !== "person", m = new THREE.MeshStandardMaterial({ roughness: kind === "bronze" ? 0.36 : kind === "marble" ? 0.6 : 0.86, metalness: kind === "bronze" ? 0.55 : 0, envMapIntensity: kind === "bronze" ? 0.7 : 0.4, side: THREE.DoubleSide });
    m.color.set(kind === "bronze" ? 0xb98a45 : kind === "marble" ? 0xc6beb0 : 0xffffff); if (st) m.color.convertSRGBToLinear();
    const U = m.userData.u = { fTex: { value: anim ? anim.tex : null }, fT: { value: 0 }, fAmp: { value: 0 }, sA: { value: lin(0xc9b48c) }, sB: { value: lin(0xe8e2d4) }, sS: { value: new THREE.Color(1, 1, 1) }, sH: { value: new THREE.Color(1, 1, 1) } };
    m.onBeforeCompile = sh => { Object.assign(sh.uniforms, U);
      const A = anim ? `uniform highp sampler2D fTex; uniform float fT, fAmp; ${single ? "" : "attribute float iP;"}\nvec4 fr(int f) { return texelFetch(fTex, ivec2(gl_VertexID % 1024, f * ${anim.rows} + gl_VertexID / 1024), 0); }\nvec3 fn(float w) { return normalize(vec3(mod(w, 256.0), mod(floor(w / 256.0), 256.0), floor(w / 65536.0)) - 128.0); }\n` : "";
      sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nattribute vec4 aCol; attribute float aMask; varying vec3 vFig; varying vec3 vO;\n" + (st ? "" : single ? "uniform vec3 sA, sB, sS, sH;\n" : "attribute vec3 iA, iB, iS, iH;\n") + A)
        .replace("#include <beginnormal_vertex>", (anim ? `float ph = fract(${single ? "fT" : "fT + iP"}) * ${anim.frames}.0; int f0 = int(ph), f1 = (f0 + 1) % ${anim.frames}; vec4 a0 = fr(f0), a1 = fr(f1), am = fr(${anim.frames}); float am1 = ${single ? "fAmp" : "1.0"};\nvec3 objectNormal = normalize(mix(fn(am.w), mix(fn(a0.w), fn(a1.w), fract(ph)), min(am1, 1.0)));` : "#include <beginnormal_vertex>"))
        .replace("#include <begin_vertex>", (anim ? "vec3 transformed = am.xyz + (mix(a0.xyz, a1.xyz, fract(ph)) - am.xyz) * am1;" : "#include <begin_vertex>") + "\nvO = position;\n" + (st ? "vFig = vec3(aCol.a);" : `vec3 tA = ${single ? "sA" : "iA"}, tB = ${single ? "sB" : "iB"}, tS = ${single ? "sS" : "iS"}, tH = ${single ? "sH" : "iH"};\nvFig = pow(aCol.rgb, vec3(2.2)) * (aMask < 0.5 ? vec3(1.0) : aMask < 1.5 ? tA : aMask < 2.5 ? tB : aMask < 3.5 ? tS : tH) * aCol.a;`));
      sh.fragmentShader = sh.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec3 vFig; varying vec3 vO;").replace("#include <color_fragment>", "diffuseColor.rgb *= vFig;" + (kind === "marble" ? "{ float n = sin(vO.y * 9.0 + 3.0 * sin(vO.x * 7.0 + vO.z * 5.0)) * sin(vO.x * 13.0 + 2.0 * sin(vO.y * 6.0)); diffuseColor.rgb *= 0.97 + 0.05 * n; }" : "")); };
    m.customProgramCacheKey = () => "fig" + kind + (anim ? anim.rows + "x" + anim.frames : "") + (single ? "s" : ""); m.name = "Figur"; return m;
  }
  const own = m => { m.userData.detail = true; m.raycast = () => {}; m.castShadow = m.receiveShadow = true; m.frustumCulled = false; m.name = "Figur"; return m; };

  // ---- avatar
  const DRESS = Object.assign({ cloth: 0xcdb78e, skin: 0xffffff, hair: 0xffffff }, window.AC_AVATAR);
  async function dress() {
    const P = await load("walker"), g = geometry(P, "geht_mann", phone ? 1 : 0), m = material("person", g.userData, true), f = own(new THREE.Mesh(g, m)), u = m.userData.u; u.sA.value.copy(lin(DRESS.cloth)); if (DRESS.cloth2 !== undefined) u.sB.value.copy(lin(DRESS.cloth2)); if (Array.isArray(DRESS.skin)) u.sS.value.setRGB(...DRESS.skin);
    avatar.children.slice().forEach(c => { c.visible = false; }); f.rotation.y = Math.PI; avatar.add(f); let last = 0, amp = 0;
    const depth = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, side: THREE.DoubleSide });
    depth.onBeforeCompile = sh => { sh.uniforms.fTex = u.fTex; sh.uniforms.fT = u.fT; sh.uniforms.fAmp = u.fAmp; sh.vertexShader = sh.vertexShader.replace("#include <common>", `#include <common>\nuniform highp sampler2D fTex; uniform float fT, fAmp;\nvec4 fr(int f) { return texelFetch(fTex, ivec2(gl_VertexID % 1024, f * ${g.userData.rows} + gl_VertexID / 1024), 0); }`)
      .replace("#include <begin_vertex>", `float ph = fract(fT) * ${g.userData.frames}.0; int f0 = int(ph); vec3 am = fr(${g.userData.frames}).xyz; vec3 transformed = am + (mix(fr(f0).xyz, fr((f0 + 1) % ${g.userData.frames}).xyz, fract(ph)) - am) * fAmp;`); };
    f.customDepthMaterial = depth;
    FIG.avatarTick = now => { const dt = Math.min(0.1, (now - last) / 1000); last = now; const v = walk.on ? walk.speed : 0; amp += (Math.min(1.25, v / 1.6) - amp) * Math.min(1, dt * 9); u.fT.value = (u.fT.value + dt * v / (1.45 + 0.28 * Math.max(0, v - 1.4))) % 1; u.fAmp.value = amp; };
  }

  // ---- instanced people and statues. list: [x, y, z, a, s] in model axes (x east, y north, z up)
  const CLOTH = [0xb99d6b, 0xcdbd98, 0x8d6f49, 0xa3532f, 0x6d7a55, 0x5d7186, 0xd8cfb8, 0x9c7f58, 0x7a3b34, 0xb58a3c, 0x55585c].map(lin), OWN = window.AC_FIG_COLORS || {}, CL2 = [0xe6ddc9, 0xa14a30, 0x44606e, 0x75804e, 0xc79a45, 0x6b3a4d, 0xd9cdb2].map(lin), TOGA = [0xd6ccb8, 0xcdbfa6, 0xdbd3c4].map(lin);
  const SKIN = [[1, 1, 1], [.80, .74, .70], [.62, .54, .48], [.92, .88, .84], [.42, .34, .30]].map(c => new THREE.Color(...c)), HAIR = [[1, 1, 1], [.55, .5, .5], [1.7, 1.45, 1.1], [3.2, 3.0, 2.9]].map(c => new THREE.Color(...c));
  const rnd = (i, s) => { const x = Math.sin(i * 127.1 + s * 311.7 + 9.2) * 43758.5453; return x - Math.floor(x); }, pick = (a, r) => a[Math.min(a.length - 1, Math.floor(r * a.length))];
  const pal = (k, d) => OWN[k] ? (OWN["_" + k] = OWN["_" + k] || OWN[k].map(c => Array.isArray(c) ? new THREE.Color(...c) : lin(c))) : d;
  function tints(name, i, a, o) { const lama = /^lama/.test(name) && OWN.lama, c = lama ? [pick(pal("lama"), rnd(i, 1)), rnd(i, 2) < 0.6 ? pick(pal("lama"), rnd(i, 1)) : pick(pal("lama2", pal("lama")), rnd(i, 5)), SKIN[0], HAIR[0]] : [pick(pal("cloth", CLOTH), rnd(i, 1)), /toga/.test(name) ? pick(TOGA, rnd(i, 2)) : pick(pal("cl2", CL2), rnd(i, 2)), pick(pal("skin", SKIN), rnd(i, 3) ** 1.4), pick(pal("hair", HAIR), rnd(i, 4) ** 1.5)]; c.forEach((x, j) => x.toArray(a[j], o * 3)); }
  function addSet(P, name, kind, list, dist) {
    const n = list.length, mat = new Float32Array(n * 16), M = new THREE.Matrix4(), q = new THREE.Quaternion(), p = new THREE.Vector3(), s = new THREE.Vector3(), person = kind === "person";
    list.forEach((e, i) => { M.compose(p.set(e[0], e[2], -e[1]), q.setFromAxisAngle(Yax, e[3]), s.setScalar(e[4] || 1)).toArray(mat, i * 16); });
    const src = person ? [0, 1, 2, 3].map(() => new Float32Array(n * 3)) : null; if (person) for (let i = 0; i < n; i++) tints(name, i + name.length * 31, src, i);
    const L = P.h[name].lod.map((_, l) => { const cap = Math.min(n, l === 0 ? 24 : n), g = geometry(P, name, l), m = own(new THREE.InstancedMesh(g, material(kind), cap)); m.count = 0; let at = null; if (person) { at = ["iA", "iB", "iS", "iH"].map(k2 => { const b = new THREE.InstancedBufferAttribute(new Float32Array(cap * 3), 3); b.setUsage(THREE.DynamicDrawUsage); g.setAttribute(k2, b); return b; }); } if (l === 2) m.castShadow = !person; scene.add(m); return { m, at, cap }; });
    FIG.sets.push({ n, mat, src, L, dist, h: P.h[name].h });
  }
  const fr = new THREE.Frustum(), pm = new THREE.Matrix4(), sp = new THREE.Sphere(); let tl = 0, key = "";
  function lod(now) {
    if (now - tl < 130) return; const c = camera.position, kk = c.toArray().concat(camera.quaternion.toArray()).map(x => x.toFixed(2)).join() + FIG.sets.length; tl = now; if (kk === key) return; key = kk; fr.setFromProjectionMatrix(pm.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse));
    for (const S of FIG.sets) { const cnt = [0, 0, 0];
      for (let i = 0; i < S.n; i++) { const o = i * 16, x = S.mat[o + 12], y = S.mat[o + 13], z = S.mat[o + 14], d = Math.hypot(x - c.x, y - c.y, z - c.z); if (d > S.dist[2] * k) continue; sp.center.set(x, y + S.h / 2, z); sp.radius = S.h * (d < 40 ? 4 : 1); if (!fr.intersectsSphere(sp)) continue;
        let l = d < S.dist[0] * k ? 0 : d < S.dist[1] * k ? 1 : 2; if (l === 0 && cnt[0] >= S.L[0].cap) l = 1; const T = S.L[l], j = cnt[l]++; T.m.instanceMatrix.array.set(S.mat.subarray(o, o + 16), j * 16); if (T.at) T.at.forEach((b, a) => b.array.set(S.src[a].subarray(i * 3, i * 3 + 3), j * 3)); }
      S.L.forEach((T, l) => { T.m.count = cnt[l]; T.m.visible = cnt[l] > 0; if (cnt[l]) { T.m.instanceMatrix.needsUpdate = true; if (T.at) T.at.forEach(b => b.needsUpdate = true); } }); }
  }

  // ---- passers-by on their way: path = [[x, y, z], …] in model axes, walked back and forth
  function addWalkers(P, name, ways) {
    const n = ways.length; if (!n) return; const H = P.h[name], L = [0, 1, 2].map(l => { const g = geometry(P, name, l), m = own(new THREE.InstancedMesh(g, material("person", g.userData), n)); m.count = 0; if (l) m.castShadow = l < 2; const at = ["iA", "iB", "iS", "iH"].map(k2 => { const b = new THREE.InstancedBufferAttribute(new Float32Array(n * 3), 3); b.setUsage(THREE.DynamicDrawUsage); g.setAttribute(k2, b); return b; }), ip = new THREE.InstancedBufferAttribute(new Float32Array(n), 1); ip.setUsage(THREE.DynamicDrawUsage); g.setAttribute("iP", ip); scene.add(m); return { m, at, ip }; });
    const src = [0, 1, 2, 3].map(() => new Float32Array(n * 3)); const W = ways.map((e, i) => { const w = e.w || e;   // e = [[x, y, z], …] or {w: path, v: speed, t: start 0…1 of the round trip, o: metres to the left (< 0 right) of the walking direction}
      tints(name, i + 400 + name.length, src, i); const s = [0]; for (let j = 1; j < w.length; j++) s.push(s[j - 1] + Math.hypot(w[j][0] - w[j - 1][0], w[j][1] - w[j - 1][1])); const len = s[s.length - 1]; if (e.w) return { w, s, len, v: e.v, t0: e.t * 2 * len, lane: e.o, sc: 0.95 + rnd(i, 10) * 0.1 }; return { w, s, len, v: 1.05 + rnd(i, 7) * 0.4, t0: rnd(i, 8) * 2000, off: (rnd(i, 9) - 0.5) * 1.0, sc: 0.95 + rnd(i, 10) * 0.1 }; });
    FIG.walkers.push({ L, W, src, f: 1.32, n });
  }
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), Pp = new THREE.Vector3(), Sc = new THREE.Vector3();
  function stroll(now) {
    const c = camera.position, t = now / 1000; for (const G of FIG.walkers) { const cnt = [0, 0, 0];
      G.W.forEach((w, i) => { const s = (w.t0 + t * w.v) % (2 * w.len), back = s > w.len, u = back ? 2 * w.len - s : s; let j = 1; while (j < w.s.length - 1 && w.s[j] < u) j++; const a = w.w[j - 1], b = w.w[j], r = (u - w.s[j - 1]) / Math.max(1e-6, w.s[j] - w.s[j - 1]), dx = (b[0] - a[0]) * (back ? -1 : 1), dy = (b[1] - a[1]) * (back ? -1 : 1), q = Math.hypot(dx, dy) || 1, off = w.lane !== undefined ? w.lane * Math.min(1, u / 2, (w.len - u) / 2) : w.off * (back ? -1 : 1), x = a[0] + (b[0] - a[0]) * r - dy / q * off, y = a[1] + (b[1] - a[1]) * r + dx / q * off, z = a[2] + (b[2] - a[2]) * r, d = Math.hypot(x - c.x, z - c.y, -y - c.z);
        if (d > 170 * k) return; sp.center.set(x, z + 0.9, -y); sp.radius = d < 25 ? 6 : 1.2; if (!fr.intersectsSphere(sp)) return; const l = d < 14 * k ? 0 : d < 45 * k ? 1 : 2, T = G.L[l], n = cnt[l]++; M.compose(Pp.set(x, z, -y), Q.setFromAxisAngle(Yax, Math.atan2(dx, -dy)), Sc.setScalar(w.sc)).toArray(T.m.instanceMatrix.array, n * 16); T.ip.array[n] = (w.t0 + t * w.v) / (G.f * w.sc) % 1; T.at.forEach((b2, a2) => b2.array.set(G.src[a2].subarray(i * 3, i * 3 + 3), n * 3)); });
      G.L.forEach((T, l) => { T.m.count = cnt[l]; T.m.visible = cnt[l] > 0; if (cnt[l]) { T.m.instanceMatrix.needsUpdate = T.ip.needsUpdate = true; T.at.forEach(b => b.needsUpdate = true); } }); }
  }

  FIG.populate = async (inst, ways) => {      // inst: {"Fig_<name>": [...], "Fig_st_<name>": [...], "Fig_gold_<name>": [...]}; ways: {"geht_mann": [path, …]}
    const E = Object.entries(inst || {}).filter(e => /^Fig_/.test(e[0]) && e[1].length), row = e => [e[0], e[1], e[2], e[3], e[4]];
    await Promise.all([
      E.some(e => /^Fig_(st|gold)_/.test(e[0])) && load("statues").then(P => E.forEach(([n, l]) => { const m = n.match(/^Fig_(gold_)?(st_.+)$/); if (m && P.h[m[2]]) addSet(P, m[2], m[1] ? "bronze" : "marble", l.map(row), [40, 150, 1100]); })),
      (E.some(e => !/^Fig_(st|gold)_/.test(e[0])) || ways) && load("people").then(async P => { E.forEach(([n, l]) => { const m = n.slice(4); if (P.h[m]) addSet(P, m, "person", l.map(row), [13, 42, 230]); }); if (ways) { const A = await load("walker"); for (const [n, l] of Object.entries(ways)) addWalkers(A.h[n] ? A : P, n, l); } })]);
    key = ""; if (typeof updateShadow === "function") updateShadow(); FIG.ready = true;
  };
  // spectators close to the viewer: full figures instead of the simple ones (Colosseum: KOL.seats)
  FIG.crowd = async (seats, meshes, dy, R = 34) => {
    const P = await load("people"), names = ["sitz_mann", "sitz_frau", "sitz_mann", "sitz_mann"], by = {}; seats.forEach((e, i) => { const n = names[Math.floor(rnd(i, 21) * 4)]; (by[n] = by[n] || []).push([e[0] - Math.sin(e[3]) * 0.16, -(e[2] - Math.cos(e[3]) * 0.16), e[1] + dy, e[3] + Math.PI, e[4]]); });
    for (const [n, l] of Object.entries(by)) addSet(P, n, "person", l, [6, 16, R]); key = ""; const keep = meshes.map(m => m.map(x => x.instanceMatrix.array.slice())), half = seats.length >> 1; let at = null;
    FIG.crowdTick = () => { const c = camera.position; if (at && at.distanceTo(c) < 2) return; at = c.clone(); meshes.forEach((ms, g) => ms.forEach((m, j) => { const A = m.instanceMatrix.array; A.set(keep[g][j]); for (let i = 0; i < m.count; i++) { const e = seats[g * half + i]; if (Math.hypot(e[0] - c.x, e[1] - c.y, e[2] - c.z) < R * k) A.fill(0, i * 16, i * 16 + 15); } m.instanceMatrix.needsUpdate = true; })); };
  };
  FIG.people = () => load("people"); FIG.addSet = addSet;
  FIG.colosseum = async K => {                // arcade statues and spectators of the detailed Colosseum
    const S = await load("statues"), T = ["st_toga", "st_goettin", "st_panzer"]; T.forEach((n, j) => addSet(S, n, "marble", K.statues.filter((_, i) => i % 3 === j).map(e => [e[0], -e[2], e[1], e[3] + Math.PI, e[4] * 0.95]), [26, 100, 520])); K.oldStatues.forEach(m => { m.visible = false; });
    await FIG.crowd(K.seats, K.crowds, -0.42);
  };
  let kol = false;
  let started = false; const go = () => { if (started || !scene || !renderer.capabilities.isWebGL2) return; started = true; dress().catch(e => console.warn("avatar", e)); if (window.AC_FIG_DATA) FIG.populate(window.AC_FIG_DATA.inst, window.AC_FIG_DATA.ways).catch(e => console.warn("figures", e)); };
  (function loop(now) { requestAnimationFrame(loop); now = now || 0; if (!started) { const l = document.getElementById("loader"); if (l && l.hidden || walk.on) go(); return; } if (FIG.avatarTick) FIG.avatarTick(now); if (!kol && typeof KOL !== "undefined" && KOL.ready && KOL.seats) { kol = true; FIG.colosseum(KOL).catch(e => console.warn("colosseum", e)); } if (FIG.crowdTick) FIG.crowdTick(); if (FIG.sets.length) lod(now); if (FIG.walkers.length) stroll(now); })();
})();
