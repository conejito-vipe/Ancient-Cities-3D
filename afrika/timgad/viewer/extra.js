// ---- Timgad additions to the shared viewer (inserted by tools/build_site.py, config key "extra")
// 1. model payload: undo delta + byte planes (skripte/kit.py, pack), then parse the normal GLB
{ const parse = THREE.GLTFLoader.prototype.parse;
  THREE.GLTFLoader.prototype.parse = function (buf, ...r) {
    const u8 = new Uint8Array(buf);
    if (u8[0] === 65 && u8[1] === 67 && u8[2] === 70 && u8[3] === 49) {
      const hl = new DataView(buf).getUint32(4, true), filt = JSON.parse(new TextDecoder().decode(u8.subarray(8, 8 + hl))), out = u8.slice(8 + hl);
      for (const [o, n, st, u] of filt) {
        const src = out.slice(o, o + n * st);
        for (let b = 0; b < st; b++) for (let i = 0, p = o + b, q = b * n; i < n; i++, p += st, q++) out[p] = src[q];
        const A = u === 1 ? out.subarray(o, o + n * st) : u === 2 ? new Uint16Array(out.buffer, o, n * st / 2) : new Uint32Array(out.buffer, o, n * st / 4), k = st / u;
        for (let i = k; i < A.length; i++) A[i] += A[i - k];
      }
      buf = out.buffer;
    }
    return parse.call(this, buf, ...r);
  };
}
// 2. textures: [tile size in m, strength, mode]; mode 1 = aligned to the face (walls, roofs), 0 = triplanar (curved parts, ground)
const TEXP = { dach: [2.6, 1, 1], pflaster: [5.6, .95, 0], sandpflaster: [5.0, .9, 0], sandstein: [3.2, .8, 1], bruch: [2.6, .9, 1], ziegel: [1.0, .8, 1], mosaik: [1.4, .6, 0], putz: [2.4, .8, 1], marmor: [2.4, .55, 1], kalk: [2.6, .6, 0], erde: [3.0, .8, 0], Gelaende: [7, .75, 0], Umland: [7, .75, 0], holz: [1.2, .5, 1], laub: [1.6, .5, 0] };
const TEXFILE = { ziegel: "../../ephesos/tex/tex_brick", Gelaende: "tex/tex_erde", Umland: "tex/tex_erde", holz: "tex/tex_putz", laub: "tex/tex_putz" };
function kindOf(n) { const k = n.replace(/^boden_/, "").replace(/_s$/, ""); return TEXP[k] ? n.replace(/^boden_/, "") : null; }
const pTex = {};
function pLoad(k, suf, fill) {
  const u = (TEXFILE[k] || "tex/tex_" + k) + suf + ".jpg";
  if (!pTex[u]) { const t = loadTex(u, fill); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; t.encoding = THREE.LinearEncoding; pTex[u] = t; }
  return pTex[u];
}
function applyTex(m, name) {
  const k = name.replace(/_s$/, ""), [sc, st, md] = TEXP[k], mode = /_s$/.test(name) ? 0 : md;
  m.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, { tpTex: { value: pLoad(k, "", "#cccccc") }, tpN: { value: pLoad(k, "_n", "#8080ff") }, tpR: { value: pLoad(k, "_r", "#cccccc") }, tpS: { value: 1 / sc }, tpK: { value: st }, tpOn: texU });
    sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vWP; varying vec3 vWN;")
      .replace("#include <begin_vertex>", `#include <begin_vertex>
      vec4 wp4 = vec4(transformed, 1.0); vec3 on_ = objectNormal;
      #ifdef USE_INSTANCING
      wp4 = instanceMatrix * wp4; on_ = mat3(instanceMatrix) * on_;
      #endif
      wp4 = modelMatrix * wp4; vWP = wp4.xyz; vWN = normalize(mat3(modelMatrix) * on_);`);
    const head = "varying vec3 vWP; varying vec3 vWN; uniform sampler2D tpTex, tpN, tpR; uniform float tpS, tpK, tpOn;\n";
    let col, nor, rou;
    if (mode) {                                       // u runs horizontally along the face, v up the wall or the roof slope
      const fr = "vec3 fn = normalize(vWN); vec3 fu = abs(fn.y) > .985 ? vec3(.545, 0., .839) : normalize(cross(vec3(0., 1., 0.), fn)); vec3 fv = cross(fn, fu); vec2 fuv = vec2(dot(vWP, fu), dot(vWP, fv)) * tpS;\n";
      col = `{ ${fr} vec3 tc = pow(texture2D(tpTex, fuv).rgb, vec3(2.2)) * .8; diffuseColor.rgb *= mix(vec3(1.0), tc, tpK * tpOn); }`;
      nor = `{ ${fr} vec3 q = texture2D(tpN, fuv).xyz * 2.0 - 1.0; vec3 wn = normalize(fu * q.x + fv * q.y + fn * q.z); wn = normalize(mix(fn, wn, .9 * tpOn)); normal = normalize((viewMatrix * vec4(wn, 0.0)).xyz) * (gl_FrontFacing ? 1. : -1.); }`;
      rou = `{ ${fr} roughnessFactor = clamp(roughnessFactor * mix(1.0, texture2D(tpR, fuv).r * 1.5, tpOn), 0.04, 1.0); }`;
    } else {
      const w = "vec3 bw = pow(abs(vWN), vec3(4.0)); bw /= (bw.x + bw.y + bw.z + 1e-4);\n", R = p => `mat2(.839, .545, -.545, .839) * vWP.${p} * tpS`;
      col = `{ ${w} vec3 tc = texture2D(tpTex, vWP.zy * tpS).rgb * bw.x + texture2D(tpTex, ${R("xz")}).rgb * bw.y + texture2D(tpTex, vWP.xy * tpS).rgb * bw.z; diffuseColor.rgb *= mix(vec3(1.0), pow(tc, vec3(2.2)) * .8, tpK * tpOn); }`;
      nor = `{ ${w} vec3 q = (texture2D(tpN, ${R("xz")}).xyz * 2.0 - 1.0) * bw.y; vec3 wn = normalize(vWN + vec3(q.x, 0., q.y) * .8 * tpOn); normal = normalize((viewMatrix * vec4(wn, 0.0)).xyz); }`;
      rou = `{ roughnessFactor = clamp(roughnessFactor * mix(1.0, texture2D(tpR, vWP.xz * tpS).r * 1.5, tpOn), 0.04, 1.0); }`;
    }
    sh.fragmentShader = sh.fragmentShader.replace("#include <common>", "#include <common>\n" + head).replace("#include <color_fragment>", "#include <color_fragment>\n" + col).replace("#include <normal_fragment_maps>", "#include <normal_fragment_maps>\n" + nor).replace("#include <roughnessmap_fragment>", "#include <roughnessmap_fragment>\n" + rou);
  };
  m.envMapIntensity = .24; m.customProgramCacheKey = () => "timgad" + mode; m.needsUpdate = true;
}
renderer.toneMappingExposure = .82; scene.traverse(o => { if (o.isHemisphereLight) o.intensity = .42; });
// 3. sun: morning of 18 September, 40 degrees high (daten/recherche/materialien_ausstattung.md, own calculation)
function setSun() { const el = THREE.MathUtils.degToRad(40), az = THREE.MathUtils.degToRad(128); sunVec.set(Math.sin(az) * Math.cos(el), Math.sin(el), -Math.cos(az) * Math.cos(el)).normalize(); updateShadow(); buildSky(); }
camera.far = 45000; camera.updateProjectionMatrix();
// 5. walk mode: grid index for the large merged meshes, so that ground and wall tests stay fast on phones
{ const GC = 3, orig = THREE.Mesh.prototype.raycast, a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), hit = new THREE.Vector3(), sph = new THREE.Sphere();
  function build(m) {
    const pos = m.geometry.attributes.position, idx = m.geometry.index, n = pos.count, W = new Float32Array(n * 3), v = new THREE.Vector3(), cells = new Map();
    for (let i = 0; i < n; i++) { v.fromBufferAttribute(pos, i).applyMatrix4(m.matrixWorld); W[3 * i] = v.x; W[3 * i + 1] = v.y; W[3 * i + 2] = v.z; }
    for (let t = 0; t < idx.count; t += 3) {
      const i = idx.getX(t) * 3, j = idx.getX(t + 1) * 3, k = idx.getX(t + 2) * 3;
      const x0 = Math.floor(Math.min(W[i], W[j], W[k]) / GC), x1 = Math.floor(Math.max(W[i], W[j], W[k]) / GC), z0 = Math.floor(Math.min(W[i + 2], W[j + 2], W[k + 2]) / GC), z1 = Math.floor(Math.max(W[i + 2], W[j + 2], W[k + 2]) / GC);
      for (let x = x0; x <= x1; x++) for (let z = z0; z <= z1; z++) { const q = (x + 4096) * 8192 + z + 4096, l = cells.get(q); if (l) l.push(t); else cells.set(q, [t]); }
    }
    return { W, cells };
  }
  THREE.Mesh.prototype.raycast = function (rc, out) {
    const g = this.geometry, o = rc.ray.origin, d = rc.ray.direction;
    if (this.isInstancedMesh || !g.index || g.index.count < 1500 || !(rc.far < 100)) return orig.call(this, rc, out);
    if (!g.boundingSphere) g.computeBoundingSphere();
    sph.copy(g.boundingSphere).applyMatrix4(this.matrixWorld); if (o.distanceTo(sph.center) > sph.radius + rc.far) return;
    const ex = o.x + d.x * rc.far, ez = o.z + d.z * rc.far, x0 = Math.floor(Math.min(o.x, ex) / GC), x1 = Math.floor(Math.max(o.x, ex) / GC), z0 = Math.floor(Math.min(o.z, ez) / GC), z1 = Math.floor(Math.max(o.z, ez) / GC);
    if ((x1 - x0 + 1) * (z1 - z0 + 1) > 40) return orig.call(this, rc, out);
    const S = this.userData.grid || (this.userData.grid = build(this)), W = S.W, ix = g.index, cull = this.material.side !== THREE.DoubleSide; let best = null;
    for (let x = x0; x <= x1; x++) for (let z = z0; z <= z1; z++) {
      const l = S.cells.get((x + 4096) * 8192 + z + 4096); if (!l) continue;
      for (const t of l) {
        a.fromArray(W, ix.getX(t) * 3); b.fromArray(W, ix.getX(t + 1) * 3); c.fromArray(W, ix.getX(t + 2) * 3);
        if (!rc.ray.intersectTriangle(a, b, c, cull, hit)) continue;
        const dist = o.distanceTo(hit); if (dist < rc.near || dist > rc.far || best && best.distance <= dist) continue;
        best = { distance: dist, point: hit.clone(), object: this, faceIndex: t / 3 };
      }
    }
    if (best) out.push(best);
  };
}

// 6. switches "later buildings" (off at the start) and "date open"; the water sanctuary of 213 and one house make way for them
{ const box = [...document.querySelectorAll("#side label.row")].pop(), TXT = { tSpaet: { de: "Spätere Bauten (nach 215)", en: "Later buildings (after 215)" }, tUnsicher: { de: "Bauzeit unsicher", en: "Date uncertain" } };
  const mk = (id, on) => { const l = document.createElement("label"); l.className = "row"; l.innerHTML = `<input type="checkbox" id="${id}"${on ? " checked" : ""}> <span></span>`; box.after(l); return l; };
  const lU = mk("tUnsicher", true), lS = mk("tSpaet", false), names = () => { for (const [k, l] of [["tSpaet", lS], ["tUnsicher", lU]]) l.lastElementChild.textContent = TXT[k][LANG === "de" ? "de" : "en"]; const r = document.querySelector('[data-i18n="tRoof"]'); if (r) r.textContent = LANG === "de" ? "Dächer (ohne Wohnhäuser)" : "Roofs (except houses)"; };
  names(); new MutationObserver(names).observe(document.documentElement, { attributes: true, attributeFilter: ["data-lang"] }); setInterval(names, 1500);
  let sets = null; const kinds = o => /^Spaet_/.test(o.name) ? "s" : /^Weg_/.test(o.name) ? "w" : /^Unsicher_/.test(o.name) ? "u" : null;
  const LABELS = [[-49.7, 1084, 520, "Byzantinische Festung, 539", "Byzantine fort, 539"], [-411, 1084, 165, "Westbasilika und Kloster, 4.–5. Jh.", "West basilica and monastery, 4th–5th c."], [-238, 1066, -245, "Nordbasilika, 4.–5. Jh.", "North basilica, 4th–5th c."], [-333.6, 1057, -219.4, "Brunnen des Liberalis, Mitte 3. Jh.", "Fountain of Liberalis, mid 3rd c."], [31, 1069, -155, "Bibliothek des Rogatianus, 3. oder 4. Jh.", "Library of Rogatianus, 3rd or 4th c."], [100, 1052, -293, "Stadtmauer, spät", "City wall, late"], [-331, 1106, 744, "Kapelle des Johannes, 7. Jh.", "Chapel of John, 7th c."], [-214, 1114, 878, "Friedhofskirche, spätantik", "Cemetery church, late antique"], [-262, 1075, 157, "Kirche, spätantik", "Church, late antique"], [-564, 1053, -449, "Kirche, spätantik", "Church, late antique"]];
  const tags = LABELS.map(([x, y, z, de, en]) => { const d = document.createElement("div"); d.style.cssText = "position:fixed;z-index:4;left:0;top:0;pointer-events:none;padding:3px 8px;border-radius:9px;background:rgba(18,28,33,.74);color:#fff;font:500 12px/1.3 Inter,system-ui,sans-serif;white-space:nowrap;display:none"; document.body.appendChild(d); return { d, p: new THREE.Vector3(x, y, z), de, en }; });
  function apply() {
    if (!sets) { sets = { s: [], w: [], u: [] }; scene.traverse(o => { const k = o.isMesh && kinds(o); if (k) sets[k].push(o); }); if (!sets.s.length) { sets = null; return; } }
    const S = $("tSpaet").checked, U = $("tUnsicher").checked, roof = !$("tRoof") || $("tRoof").checked, h = !$("tHouses") || $("tHouses").checked;
    const v = (o, on) => { o.visible = on && (roof || !/Dach/.test(o.name) || /Haus_Stadt/.test(o.name)) && (h || !/_Haus_/.test(o.name)); };
    sets.s.forEach(o => v(o, S)); sets.w.forEach(o => v(o, !S)); sets.u.forEach(o => v(o, U)); if (walk.on) refreshSolids(); updateShadow();
  }
  ["tSpaet", "tUnsicher", "tRoof", "tHouses"].forEach(i => $(i) && $(i).addEventListener("change", () => setTimeout(apply, 0)));
  document.addEventListener("click", e => { const b = e.target.closest && e.target.closest("#views button"); if (!b) return; if (b === btns.Festung) { $("tSpaet").checked = true; apply(); } else if (b === btns.Quell || b === btns.QuellAuge) { $("tSpaet").checked = false; apply(); } });
  const w8 = setInterval(() => { apply(); if (sets) clearInterval(w8); }, 200), q = new THREE.Vector3();
  (function loop() { requestAnimationFrame(loop); const S = $("tSpaet").checked && !walk.on; for (const t of tags) { q.copy(t.p).project(camera); const on = S && q.z < 1 && Math.abs(q.x) < 1 && Math.abs(q.y) < 1 && camera.position.distanceTo(t.p) < 1100; t.d.style.display = on ? "block" : "none"; if (on) { t.d.textContent = LANG === "de" ? t.de : t.en; t.d.style.transform = `translate(${(q.x + 1) / 2 * innerWidth}px,${(1 - q.y) / 2 * innerHeight}px) translate(-50%,-100%)`; } } })();
}
// 7. statues: shared figures (tools/figures)
window.AC_AVATAR = { cloth: 0xe4d9bf };
window.AC_FIG_DATA = { inst: /*FIG*/{"Fig_st_goettin":[[-3.09,78.95,1063.1,-1.485,1.0],[-2.58,72.98,1063.1,-1.485,1.0],[12.43,88.16,1061.45,-1.485,1.0],[35.08,90.1,1061.45,-1.485,1.0],[12.37,66.83,1061.2,-1.485,1.0],[10.14,48.34,1061.4,-4.627,1.0],[27.15,-5.92,1063.5,-1.485,1.0],[-126.02,98.88,1064.32,-1.485,0.95],[-125.16,88.91,1064.32,-1.485,0.95],[-231.23,-91.88,1071.4,-1.228,1.9],[-233.79,-84.72,1071.4,-1.228,1.9],[-164.63,75.15,1060.6,-6.256,1.0]],"Fig_st_toga":[[0.76,87.16,1061.45,-1.485,1.0],[4.65,87.49,1061.45,-1.485,1.0],[8.54,87.82,1061.45,-1.485,1.0],[16.32,88.49,1061.45,-1.485,1.0],[27.3,89.43,1061.45,-1.485,1.0],[31.19,89.76,1061.45,-1.485,1.0],[38.97,90.43,1061.45,-1.485,1.0],[7.99,47.65,1061.4,-4.627,1.0],[12.33,48.52,1061.4,-4.627,1.0],[14.56,48.21,1061.4,-4.627,1.0],[-129.2,98.6,1064.32,1.656,0.95],[-128.35,88.64,1064.32,1.656,0.95],[-0.14,289.33,1048.53,0.085,1.0],[6.38,289.89,1048.53,0.085,1.0],[-160.23,75.27,1060.6,-6.256,1.0]],"Fig_st_panzer":[[23.41,89.1,1061.45,-1.485,1.0],[23.67,63.79,1061.7,-4.627,1.0],[4.78,52.69,1061.5,0.085,1.0],[4.1,60.66,1061.5,0.085,1.0],[-123.84,96.9,1060.7,-1.485,1.0],[-123.35,91.23,1060.7,-1.485,1.0]],"Fig_gold_st_reiter":[[39.55,84.16,1061.7,-3.056,1.0],[40.11,77.68,1061.7,-3.056,1.0],[41.51,61.24,1061.7,-3.056,1.0],[22.99,71.76,1061.8,-4.627,1.0],[26.8,50.67,1061.8,-4.627,1.0]],"Fig_gold_st_quadriga":[[40.83,69.21,1061.7,-3.056,1.0],[33.77,51.26,1061.8,-4.627,1.0],[-127.18,93.76,1071.1,-1.485,1.15]]}/*FIG*/ };
