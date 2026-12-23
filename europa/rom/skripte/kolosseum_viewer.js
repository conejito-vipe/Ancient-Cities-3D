// ---- Kolosseum, detail version (skripte/kolosseum_detail.py --web): each part is one unbent bay, repeated and bent along the ellipse here
const KOL = { x: 572, z: 255, y: 18, r: [94.5, 78], crowd: null, proxies: [], ready: false };
function kolGround() {            // level square under the building; the terrain there is a tilted plane without a source for the ancient surface
  scene.traverse(o => { if (!o.isMesh || !/Gelaende/i.test(o.name + " " + ((o.material && o.material.name) || ""))) return;
    const p = o.geometry.attributes.position, v = new THREE.Vector3(), inv = o.matrixWorld.clone().invert();
    for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).applyMatrix4(o.matrixWorld); const q = Math.hypot((v.x - KOL.x) / KOL.r[0], (v.z - KOL.z) / KOL.r[1]); if (q > 1.75) continue;
      const k = THREE.MathUtils.smoothstep(q, 1.3, 1.75); v.y = (KOL.y + (q < 0.52 ? 0.08 : -0.12)) * (1 - k) + v.y * k; v.applyMatrix4(inv); p.setXYZ(i, v.x, v.y, v.z); }
    p.needsUpdate = true; o.geometry.computeVertexNormals(); });
}
async function loadKolosseum() {
  try {
    const res = await fetch("kolosseum.b64.txt"); if (!res.ok) throw new Error(res.status);
    const bin = atob((await res.text()).trim()), u8 = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
    const buf = await new Response(new Blob([u8]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer();
    new THREE.GLTFLoader().parse(buf, "", g => { try { buildKolosseum(g.scene); } catch (e) { console.error(e); } }, e => console.error(e));
  } catch (e) { console.error(e); }          // the simple version stays visible
}
function buildKolosseum(src) {
  const info = JSON.parse(src.userData.kolosseum), M = 8192, [A, B] = [info.ax, info.bx], cum = new Float64Array(M + 1);
  for (let i = 1; i <= M; i++) { const a = (i - 1) / M * 2 * Math.PI, b = i / M * 2 * Math.PI; cum[i] = cum[i - 1] + Math.hypot(A * (Math.cos(b) - Math.cos(a)), B * (Math.sin(b) - Math.sin(a))); }
  const PER = cum[M];
  const plan = (s, d, o) => {       // arc length s, distance d outwards -> world x, z and outward normal
    s = ((s % PER) + PER) % PER; let lo = 0, hi = M; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (cum[m] <= s) lo = m; else hi = m; }
    const t = (lo + (s - cum[lo]) / (cum[hi] - cum[lo])) / M * 2 * Math.PI; let nx = Math.cos(t) / A, ny = Math.sin(t) / B; const l = Math.hypot(nx, ny); nx /= l; ny /= l;
    o.x = KOL.x + A * Math.cos(t) + nx * d; o.z = KOL.z - (B * Math.sin(t) + ny * d); o.nx = nx; o.nz = -ny; return o; };
  const tl = (f, w, h, srgb) => { const t = texLoader.load("tex/" + f); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(1 / w, 1 / h); t.anisotropy = 8; if (srgb) t.encoding = THREE.sRGBEncoding; return t; };
  const ash = tl("k_ashlar.jpg", 6.2, 4.96, true), ashN = tl("k_ashlar_n.jpg", 6.2, 4.96), sand = tl("k_sand.jpg", 6, 6, true), D = THREE.DoubleSide;
  const std = (c, r, x) => new THREE.MeshStandardMaterial(Object.assign({ color: c, roughness: r, metalness: 0, envMapIntensity: ENV_K, side: D }, x)), nsc = new THREE.Vector2(0.55, 0.55);
  const MT = {
    trav: std(0xf2cfa3, .85, { map: ash, normalMap: ashN, normalScale: nsc }), trav_dark: std(0xb59a78, .9, { map: ash, normalMap: ashN, normalScale: nsc }), pave: std(0xb39c80, .9, { map: ash, normalMap: ashN, normalScale: nsc }),
    marble: std(0xb9ab95, .6), granite: std(0x7d7570, .4), brick: std(0x8d6a52, .95), plaster: std(0xcbb79a, .95), tile: std(0xa9593a, .9), wood: std(0x6b4a30, .85), sand: std(0xffffff, 1, { map: sand }),
    cloth: std(0xe6d9bf, .95, { emissive: 0x3a3226 }), rope: std(0x6e5a3c, 1), bronze: std(0x8a5524, .4, { metalness: .5, envMapIntensity: .5 }), gold: std(0xb98428, .4, { metalness: .5, envMapIntensity: .5 }), red: std(0x7a1512, .85), dark: std(0x0d0b09, 1) };
  const dim = {}; for (const k in MT) { dim[k] = MT[k].clone(); dim[k].color.multiplyScalar(0.3); dim[k].envMapIntensity = 0.08; }     // passages behind the arches: no ambient occlusion in the browser, so darker by hand
  const matOf = m => MT[(m.name || "").replace(/^K_/, "").replace(/\.\d+$/, "")] || MT.trav;
  const root = new THREE.Group(); root.name = "Kolosseum_Detail"; const bag = new Map(), o = {}, figs = {};
  const bend = (geo, s0s, isBent, out) => {
    const P = geo.attributes.position, N = geo.attributes.normal, U = geo.attributes.uv, I = geo.index.array;
    for (const s0 of s0s) { const base = out.p.length / 3;
      for (let i = 0; i < P.count; i++) { const u = P.getX(i), y = P.getY(i), d = -P.getZ(i), nu = N.getX(i), ny = N.getY(i), nd = -N.getZ(i);
        if (isBent) { plan(s0 + u, d, o); out.p.push(o.x, KOL.y + y, o.z); const tx = o.nz, tz = -o.nx; out.n.push(tx * nu + o.nx * nd, ny, tz * nu + o.nz * nd); }   // tangent = direction of growing s
        else { out.p.push(KOL.x + u, KOL.y + y, KOL.z - d); out.n.push(nu, ny, -nd); }
        if (U) out.u.push(U.getX(i) + s0, 1 - U.getY(i)); else out.u.push(0, 0); }
      for (let i = 0; i < I.length; i += 3) isBent ? out.i.push(base + I[i], base + I[i + 2], base + I[i + 1]) : out.i.push(base + I[i], base + I[i + 1], base + I[i + 2]); } };
  const mk = (b, mat) => { const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(b.p, 3)); g.setAttribute("normal", new THREE.Float32BufferAttribute(b.n, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(b.u, 2)); g.setIndex(b.i); return new THREE.Mesh(g, mat); };
  const nb = () => ({ p: [], n: [], u: [], i: [] }), nodes = []; src.traverse(n => { if (n.userData && n.userData.s0) nodes.push(n); });
  const QUAD = 4;                  // split into four sectors so that only the visible part is drawn
  for (const n of nodes) { const ms = []; n.traverse(c => { if (c.isMesh) ms.push(c); }); const nm = n.name, s0 = Array.from(n.userData.s0);
    if (/^KF_/.test(nm)) { figs[nm] = ms; continue; }
    if (/^KP_/.test(nm)) { for (const s of s0) { const b = nb(); for (const m of ms) bend(m.geometry, [s], true, b); const p = mk(b, MT.dark); p.geometry.computeBoundingSphere(); p.updateMatrixWorld(true); KOL.proxies.push(p); } continue; }
    const part = /^Velarium/.test(nm) ? "V" : /^Cavea|^Treppen|^Arena/.test(nm) ? "C" : "F";
    for (let q = 0; q < QUAD; q++) { const sel = s0.filter(s => Math.min(QUAD - 1, Math.floor(s / PER * QUAD)) === q); if (!sel.length) continue;
      for (const m of ms) { const mat = /^Umgang/.test(nm) ? dim[Object.keys(MT).find(k => MT[k] === matOf(m.material))] : matOf(m.material), key = part + q + mat.uuid; if (!bag.has(key)) bag.set(key, { b: nb(), mat, part }); bend(m.geometry, sel, !!n.userData.bend, bag.get(key).b); } } }
  for (const { b, mat, part } of bag.values()) { const m = mk(b, mat); m.name = part === "V" ? "Velarium" : "Kolosseum_Detail"; m.castShadow = part !== "C" && mat !== MT.pave; m.receiveShadow = true; root.add(m); }
  // statues and spectators as instances
  const Y = new THREE.Vector3(0, 1, 0), q = new THREE.Quaternion(), mt = new THREE.Matrix4(), sc = new THREE.Vector3(), ps = new THREE.Vector3(), W = PER / 80;
  const inst = (geo, mat, list, colors, sh) => { const im = new THREE.InstancedMesh(geo, mat, list.length); list.forEach((e, i) => { q.setFromAxisAngle(Y, e[3]); mt.compose(ps.set(e[0], e[1], e[2]), q, sc.setScalar(e[4])); im.setMatrixAt(i, mt); if (colors) im.setColorAt(i, colors[i]); }); im.frustumCulled = false; im.castShadow = im.receiveShadow = !!sh; return im; };
  const st = []; for (const h of info.statues) for (let i = 0; i < 80; i++) { plan(i * W, -1.15, o); st.push([o.x, KOL.y + h, o.z, Math.atan2(-o.nx, -o.nz), 1.95]); }     // figures face -z in glTF space
  KOL.statues = st; KOL.oldStatues = figs.KF_Statue.map(m => { const i = inst(m.geometry, MT.marble, st, null, true); root.add(i); return i; });
  const phone = mobile() || matchMedia("(pointer:coarse)").matches, want = phone ? 5000 : 12000, CL = [0xd2c8b4, 0xbfae92, 0xddd5c6, 0x8f7a55, 0x6f5237, 0xcabda3, 0x7a251d, 0xa58a58, 0x4c5a6b, 0xc6c1b6, 0x8a3f28].map(c => new THREE.Color(c)), SK = [0x9a6a4a, 0xb07d5c, 0x7d5238].map(c => new THREE.Color(c)), HA = [0x1c1410, 0x2c1d14, 0x5a5048].map(c => new THREE.Color(c));
  const seats = []; for (const [x, z, c] of info.seats) { plan(0, info.in + x, o); let len = 0; const a = {}, gap = [.95, .56, .54, .56, .60][c]; for (let s = 0; s < PER;) { plan(s, info.in + x, o); plan(s + .5, info.in + x, a); const k = Math.hypot(a.x - o.x, a.z - o.z) / .5;
      if (!((c === 1 || c === 2) && info.stairs.some(v => Math.abs(((s - v + PER * 1.5) % PER) - PER / 2) < .8)) && !(c === 0 && [PER / 4, 3 * PER / 4].some(v => Math.abs(s - v) < 9))) seats.push([o.x, KOL.y + z, o.z, Math.atan2(o.nx, o.nz) + (Math.random() - .5) * .35, .94 + Math.random() * .14]); s += gap / k; } }
  for (let i = seats.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [seats[i], seats[j]] = [seats[j], seats[i]]; }
  seats.length = Math.min(seats.length, want); const half = seats.length >> 1, crowd = new THREE.Group(); crowd.name = "Zuschauer"; const pick = a => a[Math.floor(Math.random() * a.length)], cm = std(0xc4b8a8, .95);
  [["KF_Zuschauer_0", seats.slice(0, half)], ["KF_Zuschauer_1", seats.slice(half)]].forEach(([k, l]) => (figs[k] || []).forEach(m => { const nm = m.material.name; crowd.add(inst(m.geometry, cm, l, l.map(() => pick(/skin/.test(nm) ? SK : /hair/.test(nm) ? HA : CL)))); }));
  root.add(crowd); KOL.crowd = crowd; KOL.seats = seats; KOL.crowds = [figs.KF_Zuschauer_0.length, figs.KF_Zuschauer_1.length].map((n, i) => crowd.children.slice(i ? figs.KF_Zuschauer_0.length : 0, i ? undefined : n)); scene.add(root); root.updateMatrixWorld(true);
  scene.traverse(n => { if (/^Kolosseum_(Rang|Pilaster|Arena)/.test(n.name)) n.visible = false; });
  KOL.root = root; KOL.ready = true; refreshSolids();
}
function kolTick() {               // spectators only where they can be seen
  if (!KOL.crowd) return; const dx = camera.position.x - KOL.x, dz = camera.position.z - KOL.z, dy = camera.position.y - KOL.y;
  KOL.crowd.visible = Math.hypot(dx / KOL.r[0], dz / KOL.r[1]) < 1 || (dy > 50 && Math.hypot(dx, dy, dz) < 420);
}
