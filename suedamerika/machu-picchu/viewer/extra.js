// ---- Machu Picchu, stage F: additions to the shared viewer (inserted by tools/build_site.py, config key "extra")
// 1. people in Inca dress and llamas (tools/figures/inka.py); avatar in the everyday dress of the inhabitants
window.AC_FIG_PACKS = { walker: "inka_walker", people: "inka_people" };
window.AC_AVATAR = { cloth: 0xb59468, cloth2: 0x8c2a20, skin: [0.80, 0.71, 0.64] };
window.AC_FIG_COLORS = { cloth: [0xa98a5f, 0x7d5d3e, 0xc9b48c, 0x8f7a62, 0x5d4632, 0xd6c9ac, 0x8a3b2a, 0x9a7a34, 0x6f675c, 0xb59468], cl2: [0x8c2a20, 0x2f3f58, 0xa8752c, 0x7a2430, 0x4d5a34, 0x3a2a24, 0xb0482c],
  skin: [[.80, .71, .64], [.72, .62, .54], [.88, .81, .74], [.64, .54, .46]], hair: [[1, 1, 1], [.7, .7, .7], [1.3, 1.2, 1.15]], lama: [0xd9ccb0, 0x8a5b3a, 0xb08a5e, 0x57402f, 0xe6dcc8, 0x8b8379], lama2: [0xe6dcc8, 0x6b4a33, 0x3d2e26, 0xd9ccb0] };
const phoneMP = matchMedia("(pointer:coarse)").matches || innerWidth < 760;
// 2. materials: [texture, tile size in m, 1 = aligned to the face / 0 = triplanar, colour, roughness]
const TEXP = { MAT_GRANITE_ASHLAR_INCA: ["platten", 2.4, 1, 0xe6e2da], MAT_GRANITE_RUBBLE_MORTAR: ["bruch", 3.0, 1, 0xf2eee4], GRANIT_WEISS: ["granit", 2.6, 0, 0xd2cec4], GRANIT_HELL: ["granit", 2.2, 0, 0xc4bfb3], MAT_GRANITE_BEDROCK_MP: ["fels", 5.0, 0, 0xb9b4a8], MAT_ANDEAN_TERRACE_GRASS: ["gras", 2.6, 0, 0x84905a],
  NISCHE_GRANIT: ["granit", 2.2, 0, 0x7a766c], NISCHE_PUTZ: ["putz", 3, 0, 0x7d6a48], OEFFNUNG: ["platten", 2.4, 0, 0xb8b2a6], STEINPLATTE: ["platten", 2.4, 0, 0xdcd7cc], STROH: ["stroh", 2.2, 1, 0xe2d6c0], MAT_THATCH_GRASS_ROOF: ["stroh", 2.2, 1, 0xe2d6c0], GRANIT_WEISS_FUGE: ["granit", 2.6, 0, 0x55524b], STROH_INNEN: ["stroh", 2.2, 1, 0x9a8a70], HOLZ: ["holz", .9, 1, 0xd8cbb8], ERDE: ["erde", 2.4, 0, 0xa8855c], LEHM: ["erde", 1.4, 0, 0xb08a62], STAMM: ["holz", 1.2, 1, 0x9a8f80],
  PUTZ_ROT: ["putz", 3, 0, 0x8f3d2c], PUTZ_DUNKELROT: ["putz", 3, 0, 0x6e2b22], PUTZ_OCKER: ["putz", 3, 0, 0xc99a4e], PUTZ_HELL: ["putz", 3, 0, 0xd9c49a], PUTZ_WEISS: ["putz", 3, 0, 0xe6dfcd], PUTZ_SCHWARZ: ["putz", 3, 0, 0x2e2823], MAT_PIGMENT_OCHRE: ["putz", 2, 0, 0x86351f],
  FELL: ["gras", .7, 0, 0xc4b49a], WOLLE_ROT: ["putz", .5, 0, 0x8c2a20], WOLLE_BRAUN: ["putz", .5, 0, 0x7a5a3e], CREME: ["putz", .8, 0, 0xd8c9a6], OCKER: ["putz", .5, 0, 0xb07a2c], SCHWARZ: ["putz", .5, 0, 0x2c2420], ROT: ["putz", .8, 0, 0x8a2e20], TON: ["putz", .8, 0, 0xa65f3c], TON_DUNKEL: ["putz", .8, 0, 0x4a3a30], MATTE: ["stroh", .8, 1, 0xd8c69a], KORB: ["stroh", .35, 1, 0xc9ab72], SEIL: ["stroh", .4, 1, 0xb59a68], ASCHE: ["erde", 1, 0, 0x8c8780] };
const PLAINP = { MAIS: 0xd9a92e, MAISBLATT: 0x6f9038, FLUSS: 0x5f7468, WASSER: 0x35484a, GLUT: 0x1c1512 };
const mpT = {}, mpTex = (k, suf, fill) => { const u = "tex/tex_" + k + suf + ".jpg"; if (!mpT[u]) { const t = loadTex(u, fill); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; mpT[u] = t; } return mpT[u]; };
function kindOf(n) { return TEXP[n] || n === "MAT_BODEN" ? n : null; }
function applyTex(m, name) {
  const boden = name === "MAT_BODEN", [k, sc, mode, col] = boden ? ["erde", 1, 0, 0xffffff] : TEXP[name]; m.color.set(col).convertSRGBToLinear(); m.roughness = /GRANIT|Fluss/.test(name) ? .8 : .94; m.envMapIntensity = .1;
  m.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, { mpC: { value: mpTex(k, "", "#bbbbbb") }, mpN: { value: mpTex(k, "_n", "#8080ff") }, mpS: { value: 1 / sc }, mpOn: texU }); if (boden) Object.assign(sh.uniforms, { bG: { value: mpTex("gras", "", "#888888") }, bD: { value: mpTex("trocken", "", "#aaaaaa") }, bR: { value: mpTex("fels", "", "#999999") }, bN: { value: mpTex("gras", "_n", "#8080ff") } });
    sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vWP; varying vec3 vWN; varying vec2 vU;" + (boden ? " varying vec4 vW;" : "")).replace("#include <begin_vertex>", `#include <begin_vertex>
      vec4 wp4 = vec4(transformed, 1.0); vec3 on_ = objectNormal;
      #ifdef USE_INSTANCING
      wp4 = instanceMatrix * wp4; on_ = mat3(instanceMatrix) * on_;
      #endif
      vWP = (modelMatrix * wp4).xyz; vWN = normalize(mat3(modelMatrix) * on_); ${mode ? "vU = uv;" : "vU = vec2(0.);"}` + (boden ? " vW = color;" : ""));
    let c, n; const head = "varying vec3 vWP; varying vec3 vWN; varying vec2 vU; uniform sampler2D mpC, mpN; uniform float mpS, mpOn;" + (boden ? " varying vec4 vW; uniform sampler2D bG, bD, bR, bN;" : "") + "\nvec3 li(vec3 c) { return pow(c, vec3(2.2)); }\n";
    if (boden) {                                        // ground types: lawn, dry grass, cloud forest, bare granite, trodden earth
      c = `{ float d0 = length(cameraPosition - vWP), far = smoothstep(120., 900., d0); vec2 q = vWP.xz; float n1 = texture2D(bD, q / 37.).g, n2 = texture2D(bD, q.yx / 131.).g, n3 = texture2D(mpC, q / 520.).g, nz = (n1 + n2 + n3) / 3. - .5;
        vec3 g = mix(li(texture2D(bG, q / 2.3).rgb), li(texture2D(bG, q / 19.).rgb), far * .7) * vec3(.27, .34, .11), t = li(texture2D(bD, q / 4.7).rgb) * vec3(.50, .43, .21), e = li(texture2D(mpC, q / 3.1).rgb) * vec3(.50, .37, .235);
        vec3 bw = pow(abs(vWN), vec3(4.)); bw /= bw.x + bw.y + bw.z; vec3 r = li(texture2D(bR, vWP.zy / 9.).rgb * bw.x + texture2D(bR, q / 9.).rgb * bw.y + texture2D(bR, vWP.xy / 9.).rgb * bw.z) * vec3(.42, .41, .375), r2 = li(texture2D(bR, vWP.xy / 61.).rgb * (1. - bw.y) + texture2D(bR, q / 61.).rgb * bw.y); r *= mix(vec3(1.), r2 * 2.2, .55);
        float fl = texture2D(bD, q / 11.).g; vec3 w = mix(li(texture2D(bG, q / 14.).rgb), li(texture2D(bD, q.yx / 97.).rgb) * .8, far * .8) * mix(vec3(.026, .058, .020), vec3(.085, .135, .042), smoothstep(.40, .80, fl)) * (.7 + .6 * n2);
        vec3 o = mix(g, t, clamp(vW.r * .75 + nz * .9, 0., 1.)); o = mix(o, w, smoothstep(.25, .7, vW.g + nz * .5)); o = mix(o, r, smoothstep(.35, .75, vW.b + nz * .7)); o = mix(o, e, smoothstep(.35, .85, vW.a + nz * .8) * .92); diffuseColor.rgb = mix(vec3(.12, .16, .07), o * .8, mpOn); }`;
      n = "{ float d0 = length(cameraPosition - vWP); vec3 q = texture2D(bN, vWP.xz / 2.3).xyz * 2. - 1.; vec3 wn = normalize(vWN + vec3(q.x, 0., -q.y) * .55 * mpOn / (1. + d0 * .03)); normal = normalize((viewMatrix * vec4(wn, 0.)).xyz); }";
    } else if (mode) {                                  // u runs horizontally along the wall, v up the wall or the roof slope
      const f = "vec2 uv_ = (vU - .5) * 512. * mpS; vec3 fn = normalize(vWN); vec3 fu = abs(fn.y) > .8 ? vec3(1., 0., 0.) : normalize(cross(vec3(0., 1., 0.), fn)); vec3 fv = cross(fn, fu);\n";
      c = `{ ${f} diffuseColor.rgb *= mix(vec3(.45), li(texture2D(mpC, uv_).rgb) * 1.25, mpOn); ${k === "bruch" || k === "stroh" ? "diffuseColor.rgb *= .78 + .44 * texture2D(mpC, uv_ * .173).g;" : ""} }`; n = `{ ${f} vec3 q = texture2D(mpN, uv_).xyz * 2. - 1.; vec3 wn = normalize(mix(fn, normalize(fu * q.x + fv * q.y + fn * q.z), mpOn)); normal = normalize((viewMatrix * vec4(wn, 0.)).xyz) * (gl_FrontFacing ? 1. : -1.); }`;
    } else {
      const w = "vec3 bw = pow(abs(vWN), vec3(4.)); bw /= bw.x + bw.y + bw.z + 1e-4;\n"; c = `{ ${w} diffuseColor.rgb *= mix(vec3(.45), li(texture2D(mpC, vWP.zy * mpS).rgb * bw.x + texture2D(mpC, vWP.xz * mpS).rgb * bw.y + texture2D(mpC, vWP.xy * mpS).rgb * bw.z), mpOn); }`;
      n = `{ ${w} vec3 a = (texture2D(mpN, vWP.zy * mpS).xyz * 2. - 1.) * bw.x, b = (texture2D(mpN, vWP.xz * mpS).xyz * 2. - 1.) * bw.y, d = (texture2D(mpN, vWP.xy * mpS).xyz * 2. - 1.) * bw.z; vec3 wn = normalize(vWN + (vec3(0., a.y, a.x) + vec3(b.x, 0., -b.y) + vec3(d.x, d.y, 0.)) * .9 * mpOn); normal = normalize((viewMatrix * vec4(wn, 0.)).xyz) * (gl_FrontFacing ? 1. : -1.); }`;
    }
    sh.fragmentShader = sh.fragmentShader.replace("#include <common>", "#include <common>\n" + head).replace("#include <color_fragment>", c).replace("#include <normal_fragment_maps>", "#include <normal_fragment_maps>\n" + n);
  };
  m.customProgramCacheKey = () => "mp" + (boden ? "b" : mode + (k === "bruch" || k === "stroh" ? "v" : "")); m.needsUpdate = true;
}
// 3. light: morning in the southern winter, sun in the north-east
renderer.toneMappingExposure = .80; scene.traverse(o => { if (o.isHemisphereLight) { o.intensity = .85; o.groundColor.set(0x6d7050); } });
function setSun() { const el = THREE.MathUtils.degToRad(37), az = THREE.MathUtils.degToRad(58); sunVec.set(Math.sin(az) * Math.cos(el), Math.sin(el), -Math.cos(az) * Math.cos(el)); updateShadow(); buildSky(); }
camera.far = 24000; camera.updateProjectionMatrix(); skyMesh.scale.setScalar(20000); scene.fog.density = .000095; scene.fog.color.set(0xc4d3dc);
// 4. levels of detail for instances: plants, household goods, climbing stones
const MPL = [], MPF = new THREE.Frustum(), MPM = new THREE.Matrix4(), MPS = new THREE.Sphere(); let mpT0 = 0, mpKey = "";
function farTree(g) {                                   // every third leaf card, enlarged about its centre
  const p = g.attributes.position, uv = g.attributes.uv, nn = g.attributes.normal, ix = g.index, P = [], U = [], N = [], I = []; for (let c = 0; c * 12 < ix.count; c += 4) { const o = c * 12, ids = [], map = new Map(), M = [0, 0, 0]; for (let i = 0; i < 12; i++) { const v = ix.getX(o + i); if (!map.has(v)) { map.set(v, ids.length); ids.push(v); M[0] += p.getX(v); M[1] += p.getY(v); M[2] += p.getZ(v); } }
    const b = P.length / 3; for (const v of ids) { P.push(M[0] / ids.length + (p.getX(v) - M[0] / ids.length) * 1.95, M[1] / ids.length + (p.getY(v) - M[1] / ids.length) * 1.95, M[2] / ids.length + (p.getZ(v) - M[2] / ids.length) * 1.95); U.push(uv.getX(v) / 65535, uv.getY(v) / 65535); N.push(nn.getX(v) / 127, nn.getY(v) / 127, nn.getZ(v) / 127); } for (let i = 0; i < 12; i++) I.push(b + map.get(ix.getX(o + i))); }
  const q = new THREE.BufferGeometry(); q.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); q.setAttribute("uv", new THREE.Float32BufferAttribute(U, 2)); q.setAttribute("normal", new THREE.Float32BufferAttribute(N, 3)); q.setIndex(I); return q;
}
function mpInst() {
  const L = []; scene.traverse(o => { if (o.isInstancedMesh && /^(Baum_|Innen_|Trittstein|MP_04_Tritt|Felsblock)/.test(o.name)) L.push(o); }); const k = phoneMP ? .6 : 1;
  for (const m of L) { const n = m.name, leaf = m.material.name === "LAUB", baum = /^Baum_([123]|Farn)/.test(n), far = baum ? 1e9 : /^Baum_Mais/.test(n) ? 170 : /^Baum_Strauch/.test(n) ? 520 : /^Baum_Gras/.test(n) ? 160 : /^Innen/.test(n) ? 75 : 260, near = baum ? 95 : 1e9, rump = baum && !leaf; m.geometry.computeBoundingSphere();
    const S = { m, A: m.instanceMatrix.array.slice(), n: m.count, near: rump ? 1e9 : near * k, far: rump ? 240 * k : far === 1e9 ? far : far * k, f: null, r: m.geometry.boundingSphere.radius, c: m.geometry.boundingSphere.center.clone() }; if (/^Baum_(Mais|Gras)/.test(n)) m.castShadow = !phoneMP && /Mais/.test(n);
    if (baum && leaf) { S.f = new THREE.InstancedMesh(farTree(m.geometry), m.material, m.count); S.f.name = n; S.f.frustumCulled = false; S.f.receiveShadow = true; S.f.castShadow = false; S.f.raycast = () => {}; scene.add(S.f); cat.baum.push(S.f); } MPL.push(S); }
}
function mpLod(now) {
  if (now - mpT0 < 140 || !MPL.length) return; mpT0 = now; const c = camera.position, key = c.toArray().concat(camera.quaternion.toArray(), camera.fov).map(v => v.toFixed(2)).join(); if (key === mpKey) return; mpKey = key; MPF.setFromProjectionMatrix(MPM.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse));
  for (const S of MPL) { const A = S.A, B = S.m.instanceMatrix.array, F = S.f && S.f.instanceMatrix.array; let a = 0, b = 0;
    for (let i = 0; i < S.n; i++) { const o = i * 16, x = A[o + 12], y = A[o + 13], z = A[o + 14], d = Math.hypot(x - c.x, y - c.y, z - c.z); if (d > S.far) continue; const s = Math.hypot(A[o], A[o + 1], A[o + 2]); MPS.center.set(x, y + S.c.y * s, z); MPS.radius = S.r * s * (d < 60 ? 3 : 1.1); if (!MPF.intersectsSphere(MPS)) continue;
      if (d < S.near) { for (let j = 0; j < 16; j++) B[a * 16 + j] = A[o + j]; a++; } else if (F) { for (let j = 0; j < 16; j++) F[b * 16 + j] = A[o + j]; b++; } }
    S.m.count = a; S.m.instanceMatrix.needsUpdate = true; if (F) { S.f.count = b; S.f.instanceMatrix.needsUpdate = true; } }
}
// 5. grass near the viewer, only where the mask allows it (tex/boden.png: density, height)
const MPG = { d: null, at: null };
{ const im = new Image(); im.onload = () => { const c = document.createElement("canvas"); c.width = im.width; c.height = im.height; const x = c.getContext("2d"); x.drawImage(im, 0, 0); MPG.d = x.getImageData(0, 0, c.width, c.height).data; MPG.w = c.width; MPG.h = c.height; }; im.src = "tex/boden.png"; }
function mpGrassInit() {
  const P = [], N = [], C = [], I = []; let s = 5; const r = () => (s = s * 16807 % 2147483647) / 2147483647;
  for (let k = 0; k < 9; k++) { const a = r() * 6.283, x = (r() - .5) * .22, z = (r() - .5) * .22, h = .10 + r() * .16, w = .006 + r() * .005, l = .03 + r() * .09, dx = Math.cos(a), dz = Math.sin(a), b = P.length / 3; for (const [t, q] of [[0, 1], [.55, .75], [1, 0]]) for (const e of q ? [-1, 1] : [0]) { P.push(x + dx * l * t * t - dz * w * q * e, h * t - .01, z + dz * l * t * t + dx * w * q * e); N.push(dx * .25, 1, dz * .25); const v = .55 + .55 * t; C.push(v, v, v); } I.push(b, b + 1, b + 3, b, b + 3, b + 2, b + 2, b + 3, b + 4); }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.setAttribute("normal", new THREE.Float32BufferAttribute(N, 3)); g.setAttribute("color", new THREE.Float32BufferAttribute(C, 3)); g.setIndex(I);
  const n = phoneMP ? 5200 : 17000, m = new THREE.InstancedMesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, side: THREE.DoubleSide, roughness: 1, envMapIntensity: .2 }), n); m.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(n * 3), 3); m.frustumCulled = false; m.receiveShadow = true; m.raycast = () => {}; m.name = "Baum_Rasen"; m.count = 0; scene.add(m); cat.baum.push(m); MPG.m = m; MPG.n = n;
}
const mpCol = [[.17, .235, .06], [.22, .28, .08], [.30, .29, .10], [.38, .33, .14]].map(c => new THREE.Color(...c));
function mpGrass() {
  if (!MPG.d) return; if (!MPG.m) mpGrassInit(); const c = camera.position, f = new THREE.Vector3(); camera.getWorldDirection(f); const R = phoneMP ? 15 : 24, cx = c.x + f.x * R * .55, cz = c.z + f.z * R * .55; if (MPG.at && Math.hypot(cx - MPG.at[0], cz - MPG.at[1]) < 1.6 && Math.abs(c.y - MPG.at[2]) < 3) return; MPG.at = [cx, cz, c.y];
  const st = phoneMP ? .36 : .30, m = MPG.m, A = m.instanceMatrix.array, C = m.instanceColor.array, h = (i, j, k) => { const v = Math.sin(i * 127.1 + j * 311.7 + k * 74.7) * 43758.5453; return v - Math.floor(v); }; let n = 0; const th = terrainH(c.x, c.z);
  if (!(c.y - th > 40)) for (let i = Math.floor((cx - R) / st); i < (cx + R) / st && n < MPG.n; i++) for (let j = Math.floor((cz - R) / st); j < (cz + R) / st && n < MPG.n; j++) {
    const x = (i + h(i, j, 1)) * st, z = (j + h(i, j, 2)) * st, d = Math.hypot(x - cx, z - cz); if (d > R || h(i, j, 3) < d / R * .8 - .15) continue; const u = Math.floor((x + 160) / .5), v = Math.floor((190 + z) / .5); if (u < 0 || v < 0 || u >= MPG.w || v >= MPG.h) continue; const q = (v * MPG.w + u) * 4; if (MPG.d[q] < 128) continue;
    const y = 300 + (MPG.d[q + 1] * 256 + MPG.d[q + 2]) / 65535 * 200, big = h(i, j, 5) > .988, s = (big ? 2.1 + h(i, j, 6) : .7 + .7 * h(i, j, 6)) * (1 - .45 * d / R), a = h(i, j, 7) * 6.283, o = n * 16; A[o] = Math.cos(a) * s; A[o + 1] = 0; A[o + 2] = -Math.sin(a) * s; A[o + 3] = 0; A[o + 4] = 0; A[o + 5] = s * (big ? 1.3 : 1); A[o + 6] = 0; A[o + 7] = 0; A[o + 8] = Math.sin(a) * s; A[o + 9] = 0; A[o + 10] = Math.cos(a) * s; A[o + 11] = 0; A[o + 12] = x; A[o + 13] = y - .02; A[o + 14] = z; A[o + 15] = 1;
    const t = mpCol[big ? 3 : Math.floor(h(i, j, 8) ** 1.6 * 3.3)] || mpCol[2], l = .8 + .45 * h(i, j, 9); C[n * 3] = t.r * l; C[n * 3 + 1] = t.g * l; C[n * 3 + 2] = t.b * l; n++; }
  m.count = n; m.instanceMatrix.needsUpdate = true; m.instanceColor.needsUpdate = true;
}
// 6. hook into loading: colours before, levels of detail after the scene is built
{ const parse = THREE.GLTFLoader.prototype.parse, laub = texLoader.load("tex/laub.png"); laub.encoding = THREE.sRGBEncoding; laub.flipY = false; laub.anisotropy = 4;
  fetch("szene.json").then(r => r.json()).then(d => { window.AC_FIG_DATA = { inst: d.inst, ways: d.ways }; if (window.AC_FIG && AC_FIG.avatarTick && !AC_FIG.ready) AC_FIG.populate(d.inst, d.ways); });
  THREE.GLTFLoader.prototype.parse = function (buf, path, ok, err) {
    return parse.call(this, buf, path, g => {
      const S = new Set(); g.scene.traverse(o => { if (o.isMesh) S.add(o.material); });
      S.forEach(m => { const n = m.name; if (n === "LAUB") { m.map = laub; m.alphaTest = .42; m.color.set(0xd2dcc0).convertSRGBToLinear(); m.side = THREE.FrontSide; m.roughness = 1; } else if (PLAINP[n]) { m.color.set(PLAINP[n]).convertSRGBToLinear(); if (n === "WASSER") { m.name = "Bach"; m.roughness = .25; }; if (n === "GLUT") { m.emissive.set(0xff5a14); m.emissiveIntensity = 1.4; } if (n === "FLUSS") m.roughness = .35; } });
      ok(g); mpInst(); const both = () => { cat.dach.forEach(o => { o.visible = $("tRoof").checked && $("tHouses").checked; }); for (const S of MPL) if (/^Innen/.test(S.m.name)) S.m.visible = $("tHouses").checked; }; ["tHouses", "tRoof"].forEach(i => $(i).addEventListener("change", both));
      (function tick(now) { requestAnimationFrame(tick); mpLod(now || 0); mpGrass(); })();
    }, err);
  };
}
