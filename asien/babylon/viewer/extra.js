// ---- Babylon, stage D: additions to the shared viewer (inserted by tools/build_site.py, config key "extra")
// People in Neo-Babylonian dress (tools/figures/babylon.py, Herodotus 1.195); places and routes in szene.json (skripte/figuren_d.py, assumption).
// Avatar in the long fringed linen tunic of a citizen.
window.AC_FIG_PACKS = { walker: "bab_walker", people: "bab_people" };
window.AC_AVATAR = { cloth: 0xd8cdb4, cloth2: 0x2f4a7a, skin: [0.74, 0.62, 0.52] };
window.AC_FIG_COLORS = {
  cloth: [0xe2d9c4, 0xd6c9ac, 0xc9b48c, 0xb8a27e, 0x9a3a2a, 0x7a2430, 0x2f4a7a, 0x8a6a3a, 0xe8e2d4, 0xa98a5f],   // undyed and bleached linen, wool in madder red, indigo, ochre
  cl2: [0x7a2430, 0x2f3f6a, 0xa8752c, 0x8c2a20, 0x3a2a24, 0x4a5a7a, 0xb0482c],
  skin: [[.74, .62, .52], [.66, .54, .44], [.80, .69, .58], [.58, .47, .38]], hair: [[1, 1, 1], [.75, .72, .70], [1.25, 1.15, 1.1]] };
fetch("szene.json").then(r => r.json()).then(d => { window.AC_FIG_DATA = { inst: d.inst, ways: d.ways }; if (window.AC_FIG && AC_FIG.avatarTick && !AC_FIG.ready) AC_FIG.populate(d.inst, d.ways); }).catch(e => console.warn("szene", e));
// Levels of detail for the instances (tools/DETAIL_STANDARD.md: about 1.5 million triangles in view on a phone):
// courtyard houses in full near the viewer, further away a plain block of the same size; trees, merlons and towers only in view and within range.
const phoneB = matchMedia("(pointer:coarse)").matches || innerWidth < 760, BL = [], BF = new THREE.Frustum(), BM = new THREE.Matrix4(), BS = new THREE.Sphere(); let bT0 = 0, bKey = "";
function babInst() {
  const k = phoneB ? .6 : 1, box = {};
  scene.traverse(o => { if (!o.isInstancedMesh) return; const n = o.name, kind = /^H\d[sn]/.test(n) ? "haus" : /^D\d[sn]/.test(n) ? "dach" : /^(Palme|Pappel|Tamariske|Baum_)/.test(n) ? "baum" : /^Stadtmauer_Zinne/.test(n) ? "zinne" : /^Stadtmauer_/.test(n) ? "turm" : null; if (!kind) return;
    o.geometry.computeBoundingSphere(); o.geometry.computeBoundingBox(); const S = { m: o, kind, key: n.slice(0, 3), A: o.instanceMatrix.array.slice(), n: o.count, r: o.geometry.boundingSphere.radius + o.geometry.boundingSphere.center.length(), f: null,
      near: { haus: 900, dach: 900, baum: 1500, zinne: 900, turm: 1e9 }[kind] * k }; o.frustumCulled = false; BL.push(S); if (kind === "haus") (box[S.key] = box[S.key] || { b: new THREE.Box3(), S }).b.union(o.geometry.boundingBox); });
  const mat = new THREE.MeshStandardMaterial({ color: new THREE.Color(0x9a7d5c).convertSRGBToLinear(), roughness: 1, envMapIntensity: .6 });
  for (const { b, S } of Object.values(box)) { const s = new THREE.Vector3(), c = new THREE.Vector3(); b.getSize(s); b.getCenter(c); const g = new THREE.BoxGeometry(s.x, s.y, s.z); g.translate(c.x, c.y, c.z); g.deleteAttribute("uv");
    S.f = new THREE.InstancedMesh(g, mat, S.n); S.f.count = 0; S.f.name = S.key + "_fern"; S.f.castShadow = S.f.receiveShadow = true; S.f.frustumCulled = false; S.f.raycast = () => {}; scene.add(S.f); cat.haus.push(S.f); }
}
function babLod(now) {
  if (now - bT0 < 150 || !BL.length) return; bT0 = now; const c = camera.position, key = c.toArray().concat(camera.quaternion.toArray(), camera.fov, $("tHouses").checked).map(v => (+v).toFixed(2)).join(); if (key === bKey) return; bKey = key;
  BF.setFromProjectionMatrix(BM.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse));
  for (const S of BL) { const A = S.A, B = S.m.instanceMatrix.array, F = S.f && S.f.instanceMatrix.array; let a = 0, b = 0;
    for (let i = 0; i < S.n; i++) { const o = i * 16, x = A[o + 12], y = A[o + 13], z = A[o + 14], d = Math.hypot(x - c.x, y - c.y, z - c.z); if (!F && d > S.near) continue; BS.center.set(x, y, z); BS.radius = S.r * Math.hypot(A[o], A[o + 1], A[o + 2]) * 1.1; if (!BF.intersectsSphere(BS)) continue;
      if (d < S.near) { B.set(A.subarray(o, o + 16), a * 16); a++; } else { F.set(A.subarray(o, o + 16), b * 16); b++; } }
    S.m.count = a; S.m.instanceMatrix.needsUpdate = true; if (F) { S.f.count = b; S.f.instanceMatrix.needsUpdate = true; } }
}
{ const parse = THREE.GLTFLoader.prototype.parse;
  THREE.GLTFLoader.prototype.parse = function (buf, path, ok, err) { return parse.call(this, buf, path, g => { ok(g); babInst(); (function tick(now) { requestAnimationFrame(tick); babLod(now || 0); })(); }, err); };
}
