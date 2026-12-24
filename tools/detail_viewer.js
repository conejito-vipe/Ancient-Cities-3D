// ---- Detail standard in the browser: textured city, instanced parts with levels of detail, ground types, foliage, grass (tools/DETAIL_STANDARD.md)
// Input: GLB with materials "E_<kind>_<variant>", prototypes P_<name>__<lod>, scene extra "stadt" {inst, ground}
const DET = { solids: [], protos: [], last: null, t: 0, grass: null, map: null };
const DET_TEX = { ashlar: 5.6, brick: 1.3, plaster: 4, marble: 3.6, tile: 2.7, tilez: 2.7, slab: 5, basalt: 4.4, mosaic: 1.6 }, DET_STR = { plaster: 0.5 };
const DET_LOD = [[/^Haus/, [120, 620]], [/^S_/, [130, 1500]], [/^Baum/, [140, 1e9]], [/^Statue/, [140, 900]], [/^Circusjoch/, [330, 1e9]], [/^Joch/, [75, 320]], [/^(Stufen|Sockel)/, [320]], [/^Schiff/, [2500]], [/^Strauch/, [60, 420]], [/./, [900]]];
const detMats = {};
function detMat(kind) {
  if (detMats[kind]) return detMats[kind]; const D = THREE.DoubleSide; let m;
  if (kind === "water") m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.16, envMapIntensity: 0.55, side: D });
  if (kind === "water") { m.onBeforeCompile = sh => { sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 wP;").replace("#include <begin_vertex>", "#include <begin_vertex>\nwP = (modelMatrix * vec4(position, 1.0)).xyz;");
    sh.fragmentShader = sh.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec3 wP;").replace("#include <normal_fragment_maps>", `{ vec2 q = wP.xz; float fd = 1.0 / (1.0 + length(cameraPosition - wP) * 0.012); vec2 g = vec2(sin(q.x * 1.9 + sin(q.y * 1.3) * 1.7) + 0.7 * sin(q.x * 0.6 - q.y * 0.9) + 0.5 * sin(q.x * 4.3 + q.y * 3.1), sin(q.y * 1.7 + sin(q.x * 1.1) * 1.9) + 0.7 * sin(q.y * 0.5 + q.x * 0.8) + 0.5 * sin(q.y * 4.9 - q.x * 2.7)); normal = normalize((viewMatrix * vec4(normalize(vec3(g.x * 0.06 * fd, 1.0, g.y * 0.06 * fd)), 0.0)).xyz); }`); }; m.customProgramCacheKey = () => "water"; }
  else if (kind === "metal") m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.38, metalness: 0.45, envMapIntensity: 0.6, side: D });
  else if (kind === "foliage") {
    const c = document.createElement("canvas"); c.width = c.height = 64; const x = c.getContext("2d"); let s = 7; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
    for (let i = 0; i < 58; i++) { const g = 150 + r() * 105 | 0; x.fillStyle = `rgb(${g},${g},${g})`; x.save(); x.translate(6 + r() * 52, 6 + r() * 52); x.rotate(r() * 6.3); x.beginPath(); x.ellipse(0, 0, 6.5, 1.9, 0, 0, 7); x.fill(); x.restore(); }
    const t = new THREE.CanvasTexture(c); t.encoding = THREE.sRGBEncoding; m = new THREE.MeshStandardMaterial({ vertexColors: true, map: t, alphaTest: 0.35, roughness: 1, envMapIntensity: 0.25, side: D });
    m.onBeforeCompile = sh => { sh.fragmentShader = sh.fragmentShader.replace("#include <normal_fragment_begin>", "vec3 normal = normalize(vNormal); vec3 geometryNormal = normal;"); }; m.customProgramCacheKey = () => "leaf";
  } else { m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.92, envMapIntensity: ENV_K, side: D }); if (DET_TEX[kind]) { TEX[kind] = [DET_TEX[kind], DET_STR[kind] || 1]; m.color.setScalar(1.05); applyTex(m, kind); } }
  m.name = "E_" + kind; return detMats[kind] = m;
}
const detKind = n => { const k = (n.match(/^E_([a-z]+)_/) || [])[1] || "plain"; return DET_TEX[k] ? k : k === "water" ? "water" : k === "gold" || k === "bronze" ? "metal" : k === "foliage" ? "foliage" : "plain"; };
function detMerge(meshes, world) {        // merge primitives by texture kind; colours go into the vertices
  const by = new Map();
  for (const m of meshes) { const k = detKind(m.material.name || ""); if (!by.has(k)) by.set(k, []); by.get(k).push(m); }
  const out = []; const v = new THREE.Vector3();
  for (const [k, l] of by) {
    let nv = 0, ni = 0; for (const m of l) { nv += m.geometry.attributes.position.count; ni += m.geometry.index.count; }
    const P = new Float32Array(nv * 3), N = new Float32Array(nv * 3), C = new Float32Array(nv * 3), U = k === "foliage" ? new Float32Array(nv * 2) : null, I = new Uint32Array(ni); let a = 0, b = 0;
    for (const m of l) { const g = m.geometry, p = g.attributes.position, n = g.attributes.normal, ix = g.index.array, c = m.material.color, nm = new THREE.Matrix3().getNormalMatrix(m.matrixWorld);
      for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); if (world) v.applyMatrix4(m.matrixWorld); const o = (a + i) * 3; P[o] = v.x; P[o + 1] = v.y; P[o + 2] = v.z;
        v.fromBufferAttribute(n, i); if (world) v.applyMatrix3(nm); if (U) { v.set(P[o], Math.abs(P[o + 1]) * 0.15 + 1.2, P[o + 2]).normalize(); U[(a + i) * 2] = (i % 4 === 1 || i % 4 === 2) ? 1 : 0; U[(a + i) * 2 + 1] = i % 4 > 1 ? 1 : 0; } N[o] = v.x; N[o + 1] = v.y; N[o + 2] = v.z; C[o] = c.r; C[o + 1] = c.g; C[o + 2] = c.b; }
      for (let i = 0; i < ix.length; i++) I[b + i] = ix[i] + a; a += p.count; b += ix.length; }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(P, 3)); g.setAttribute("normal", new THREE.BufferAttribute(N, 3)); g.setAttribute("color", new THREE.BufferAttribute(C, 3)); if (U) g.setAttribute("uv", new THREE.BufferAttribute(U, 2)); g.setIndex(new THREE.BufferAttribute(I, 1)); g.computeBoundingSphere(); out.push([k, g]);
  }
  return out;
}
function detGround(b, dryer = 0) {                   // ground types by map, slope and noise
  const m = new THREE.MeshStandardMaterial({ roughness: 1, envMapIntensity: 0.25 }), T = k => { const t = loadTex("tex/tex_" + k + ".jpg", "#c0c0c0"); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return { value: t }; };
  const mp = texLoader.load("tex/boden.png", t => { const c = document.createElement("canvas"); c.width = t.image.width; c.height = t.image.height; const x = c.getContext("2d"); x.drawImage(t.image, 0, 0); DET.map = { w: c.width, h: c.height, d: x.getImageData(0, 0, c.width, c.height).data, b }; }); mp.flipY = false; mp.generateMipmaps = true;
  m.onBeforeCompile = sh => { Object.assign(sh.uniforms, { gG: T("grass"), gD: T("dry"), gE: T("earth"), gR: T("rock"), gB: T("basalt"), gM: { value: mp }, gQ: { value: new THREE.Vector4(b[0], b[1], b[2], b[3]) } });
    sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 gP, gN;").replace("#include <begin_vertex>", "#include <begin_vertex>\ngP = (modelMatrix * vec4(position, 1.0)).xyz; gN = mat3(modelMatrix) * normal;");
    sh.fragmentShader = sh.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec3 gP, gN; uniform sampler2D gG, gD, gE, gR, gB, gM; uniform vec4 gQ;\nvec3 tx(sampler2D s, float k) { vec3 c = pow(texture2D(s, gP.xz / k).rgb, vec3(2.2)) * 1.0 + pow(texture2D(s, gP.zx / (k * 5.3)).rgb, vec3(2.2)) * 0.9; return c; }")
      .replace("#include <map_fragment>", `{ float far = smoothstep(200.0, 1500.0, length(cameraPosition - gP)); vec2 q = vec2((gP.x - gQ.x) / (gQ.y - gQ.x), (gQ.w + gP.z) / (gQ.w - gQ.z)); vec3 mk = texture2D(gM, q).rgb; float inn = step(0.0, q.x) * step(q.x, 1.0) * step(0.0, q.y) * step(q.y, 1.0); mk *= inn;
        float n1 = texture2D(gE, gP.xz / 310.0).r, n2 = texture2D(gD, gP.zx / 97.0).g, n = (n1 + n2) * 0.5; float dt = texture2D(gD, gP.xz / 7.0).g;
        vec3 grass = tx(gG, 2.6) * vec3(0.120, 0.145, 0.050), dry = tx(gD, 6.0) * vec3(0.33, 0.275, 0.135), earth = tx(gE, 5.0) * vec3(0.46, 0.335, 0.205), rock = tx(gR, 9.0) * vec3(0.42, 0.385, 0.33), lane = tx(gB, 4.4) * vec3(0.30, 0.285, 0.265);
        float g = smoothstep(${(0.42 + dryer).toFixed(3)}, ${(0.60 + dryer).toFixed(3)}, n + mk.g * 0.35 + (dt - 0.72) * 0.35); vec3 c = mix(dry, grass, clamp(g, 0.0, 1.0)); float e = smoothstep(0.32, 0.62, mk.b + (dt - 0.72) * 0.9); c = mix(c, earth, e);
        float sl = 1.0 - normalize(gN).y; c = mix(c, rock, smoothstep(0.10, 0.28, sl + (dt - 0.72) * 0.12) * (1.0 - e * 0.5)); c = mix(c, lane, smoothstep(0.40, 0.72, mk.r + (dt - 0.72) * 0.3)); float big = texture2D(gD, gP.xz / 1900.0).g + texture2D(gE, gP.zx / 720.0).r - 1.44; c = mix(c, mix(dry * 0.95, vec3(0.045, 0.065, 0.025), smoothstep(-0.02, 0.10, big)), (1.0 - inn) * smoothstep(-0.12, 0.05, abs(big)) * 0.45); c *= 0.82 + 0.36 * smoothstep(0.3, 0.7, texture2D(gE, gP.zx / 43.0).r + (n1 - 0.72));
        diffuseColor.rgb = c; }`); };
  m.name = "Detail_Boden"; return m;
}
function buildDetail(root) {
  root.updateMatrixWorld(true); const info = JSON.parse(root.userData.stadt); window.AC_FIG_DATA = { inst: info.inst, ways: info.ways }; const P = {}, keep = [];
  for (const o of root.children.slice()) {
    const ms = []; o.traverse(c => { if (c.isMesh) ms.push(c); }); const pr = o.name.match(/^P_(.+)__(\d)$/) || (o.userData.proto && [0, o.userData.proto, o.userData.lod]);
    if (pr) { (P[pr[1]] = P[pr[1]] || [])[+pr[2]] = ms; continue; }
    if (/^(Gelaende|Umland)/.test(o.name)) { DET.ground = DET.ground || detGround(info.ground, info.dry || 0); const m = ms[0]; m.material = DET.ground; if (/^Umland/.test(o.name)) { m.name = "Umland"; m.userData.detail = true; } else { m.name = "Gelaende"; } m.receiveShadow = true; m.matrixAutoUpdate = false; keep.push(m); continue; }
    if (/^Boeschung/.test(o.name)) { DET.ground = DET.ground || detGround(info.ground, info.dry || 0); const m = ms[0]; m.material = DET.ground; m.name = "Boeschung"; m.receiveShadow = true; m.matrixAutoUpdate = false; keep.push(m); continue; }      // fine slopes: ground look, walkable like a building
    for (const [k, g] of detMerge(ms, true)) { const m = new THREE.Mesh(g, detMat(k)); m.name = o.name; m.castShadow = k !== "water"; m.receiveShadow = true; keep.push(m); if (/_Dach$/.test(o.name)) cat.dach.push(m); }
  }
  scene.remove(root); keep.forEach(m => scene.add(m));      // the raw export must not be drawn as well
  const gH = new THREE.Group(), gB = new THREE.Group(), gX = new THREE.Group(); scene.add(gH, gB, gX); cat.haus.push(gH); cat.baum.push(gB); const phone = mobile() || matchMedia("(pointer:coarse)").matches; DET.k = phone ? 0.6 : 1; DET.phone = phone;
  const M = new THREE.Matrix4(), q = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0), p = new THREE.Vector3(), s = new THREE.Vector3();
  for (const [name, list] of Object.entries(info.inst)) {
    const lods = P[name]; if (!lods) continue; const n = list.length, mat = new Float32Array(n * 16), cen = new Float32Array(n * 4); let rad = 0; const levels = lods.map(ms => detMerge(ms, true)); for (const [, g] of levels[0]) rad = Math.max(rad, g.boundingSphere.center.length() + g.boundingSphere.radius);
    list.forEach((e, i) => { p.set(e[0], e[2], -e[1]); q.setFromAxisAngle(Y, e[3]); s.set(e[4], e[6], e[5]); M.compose(p, q, s); M.toArray(mat, i * 16); cen[i * 4] = p.x; cen[i * 4 + 1] = p.y; cen[i * 4 + 2] = p.z; cen[i * 4 + 3] = rad * Math.max(e[4], e[5], e[6]); });
    const grp = /^Haus/.test(name) ? gH : /^(Baum|Strauch)/.test(name) ? gB : gX, L = levels.map(parts => { const at = new THREE.InstancedBufferAttribute(new Float32Array(n * 16), 16); at.setUsage(THREE.DynamicDrawUsage);
      const im = parts.map(([k, g]) => { const m = new THREE.InstancedMesh(g, detMat(k), n); m.instanceMatrix = at; m.count = 0; m.frustumCulled = false; m.castShadow = m.receiveShadow = true; m.name = name; m.userData.detail = true; grp.add(m); return m; }); return { at, im }; });
    const dist = DET_LOD.find(d => d[0].test(name))[1], pr = { name, n, mat, cen, L, dist };
    const open = info.walkin && new RegExp(info.walkin).test(name);      // houses with real doors: collide with the full model
    if (open || /^(Haus|S_|Circusjoch)/.test(name)) { const g = levels[open ? 0 : levels.length - 1].filter(x => x[0] !== "foliage" && x[0] !== "water").map(x => x[1]); pr.col = g.map(x => { const m = new THREE.InstancedMesh(x, detMat("plain"), 64); m.count = 0; m.updateMatrixWorld(); DET.solids.push(m); return m; }); }
    DET.protos.push(pr);
  }
  // grass tufts around the viewer
  const gv = [], gc = [], gn = []; for (let b = 0; b < 11; b++) { const a = b * 2.4, r = 0.03 + 0.022 * b, h = 0.15 + 0.04 * (b % 3), x = Math.cos(a) * r, z = Math.sin(a) * r, w = 0.007, lx = Math.cos(a) * 0.10, lz = Math.sin(a) * 0.10; gv.push(x - Math.sin(a) * w, 0, z + Math.cos(a) * w, x + Math.sin(a) * w, 0, z - Math.cos(a) * w, x + lx, h, z + lz); for (let i = 0; i < 3; i++) { const t = i === 2 ? 1.5 : 0.7; gc.push(0.115 * t, 0.135 * t, 0.04 * t); gn.push(0, 1, 0); } }
  const gg = new THREE.BufferGeometry(); gg.setAttribute("position", new THREE.Float32BufferAttribute(gv, 3)); gg.setAttribute("normal", new THREE.Float32BufferAttribute(gn, 3)); gg.setAttribute("color", new THREE.Float32BufferAttribute(gc, 3));
  DET.grass = new THREE.InstancedMesh(gg, detMat("plain"), phone ? 7000 : 20000); DET.grass.count = 0; DET.grass.frustumCulled = false; DET.grass.receiveShadow = true; DET.grass.userData.detail = true; gB.add(DET.grass);
}
const detF = new THREE.Frustum(), detM = new THREE.Matrix4(), detS = new THREE.Sphere(), detV = new THREE.Vector3();
function detailTick(force) {
  if (!DET.protos.length) return; const now = performance.now(); if (!force && now - DET.t < 110) return; const c = camera.position, key = [c.x, c.y, c.z, camera.quaternion.x, camera.quaternion.y, camera.quaternion.z, camera.quaternion.w].map(x => x.toFixed(2)).join(); if (!force && key === DET.last) return; DET.last = key; DET.t = now;
  camera.updateMatrixWorld(); detF.setFromProjectionMatrix(detM.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse));
  for (const P of DET.protos) {
    const cnt = P.L.map(() => 0); let nc = 0;
    for (let i = 0; i < P.n; i++) { const o = i * 4, dx = P.cen[o] - c.x, dy = P.cen[o + 1] - c.y, dz = P.cen[o + 2] - c.z, r = P.cen[o + 3], d = Math.max(0, Math.sqrt(dx * dx + dy * dy + dz * dz) - r);
      if (P.col && walk.on && d < 6 && nc < 64) { for (const m of P.col) m.instanceMatrix.array.set(P.mat.subarray(i * 16, i * 16 + 16), nc * 16); nc++; }
      detS.center.set(P.cen[o], P.cen[o + 1], P.cen[o + 2]); detS.radius = r + (d < 150 ? 30 : 6); if (!detF.intersectsSphere(detS)) continue;
      let l = 0; while (l < P.L.length && d > (P.dist[l] || (l < P.L.length - 1 ? 0 : 1e9)) * (l < P.dist.length ? DET.k : 1)) l++; if (l >= P.L.length) { if (P.dist.length >= P.L.length && P.dist[P.L.length - 1] < 1e8) continue; l = P.L.length - 1; }
      P.L[l].at.array.set(P.mat.subarray(i * 16, i * 16 + 16), cnt[l] * 16); cnt[l]++; }
    P.L.forEach((L, l) => { L.at.needsUpdate = true; L.im.forEach(m => { m.count = cnt[l]; m.visible = cnt[l] > 0; }); }); if (P.col) P.col.forEach(m => { m.count = nc; });
  }
  detGrass(c, force);
}
function detGrass(c) {
  const G = DET.grass, B = DET.map; if (!B || !hf) return; const h = terrainH(c.x, c.z); G.visible = h === h && c.y - h < 45; if (!G.visible) return;
  if (DET.gp && Math.hypot(DET.gp.x - c.x, DET.gp.z - c.z) < 6) return; DET.gp = c.clone(); const st = DET.phone ? 0.55 : 0.42, R = DET.phone ? 22 : 30, i0 = Math.round(c.x / st), k0 = Math.round(c.z / st), n = Math.ceil(R / st); let q = 0; const max = G.instanceMatrix.count, A = G.instanceMatrix.array, rnd = (a, b, s) => { const x = Math.sin(a * 127.1 + b * 311.7 + s * 74.7) * 43758.5453; return x - Math.floor(x); };
  for (let i = -n; i <= n && q < max; i++) for (let k = -n; k <= n && q < max; k++) { if (i * i + k * k > n * n) continue; const a = i0 + i, b = k0 + k, x = (a + rnd(a, b, 1) - 0.5) * st, z = (b + rnd(a, b, 2) - 0.5) * st, u = ((x - B.b[0]) / (B.b[1] - B.b[0]) * B.w) | 0, v = ((B.b[3] + z) / (B.b[3] - B.b[2]) * B.h) | 0; if (u < 0 || v < 0 || u >= B.w || v >= B.h) continue; const o = (v * B.w + u) * 4; if (B.d[o] > 60 || B.d[o + 2] > 90 + rnd(a, b, 3) * 60) continue;
    const y = terrainH(x, z), s = 0.7 + rnd(a, b, 4) * 1.1, t = rnd(a, b, 5) * 6.28, cs = Math.cos(t) * s, sn = Math.sin(t) * s; if (y !== y || y < WATER + 1) continue; A.set([cs, 0, -sn, 0, 0, s * (0.7 + rnd(a, b, 6) * 0.8), 0, 0, sn, 0, cs, 0, x, y - 0.03, z, 1], q * 16); q++; }
  G.count = q; G.instanceMatrix.needsUpdate = true;
}
