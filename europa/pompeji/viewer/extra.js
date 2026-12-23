// ---- Pompeii additions to the shared viewer (inserted by tools/build_site.py, config key "extra")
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
const TEXP = { dach: [2.6, 1, 1], lava: [3.2, .9, 0], bruch: [2.6, .9, 1], tuff: [3.0, .85, 1], mosaik: [1.4, .7, 0], putz: [2.4, .8, 1], marmor: [2.4, .55, 1], travertin: [2.4, .75, 0], erde: [3.0, .8, 0], ziegel: [1.0, .8, 1], Gelaende: [7, .75, 0], holz: [1.2, .5, 1], laub: [1.6, .9, 0] };
const TEXFILE = { ziegel: "../../ephesos/tex/tex_brick", Gelaende: "tex/tex_erde", holz: "tex/tex_putz", laub: "tex/tex_erde" };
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
  m.envMapIntensity = .24; m.customProgramCacheKey = () => "pompeji" + mode; m.needsUpdate = true;
}
renderer.toneMappingExposure = .82; scene.traverse(o => { if (o.isHemisphereLight) o.intensity = .42; });
// 3. sun: noon on 24 August, 61 degrees (daten/recherche/materialien_ausstattung.md)
function setSun() { const el = THREE.MathUtils.degToRad(61.4); sunVec.set(-.10 * Math.cos(el), Math.sin(el), Math.cos(el)).normalize(); updateShadow(); buildSky(); }
// 4. "uncertain" note at the Doric temple
{ const box = document.createElement("div"); box.id = "unsicher"; box.className = "panel"; box.setAttribute("role", "status"); box.hidden = true;
  box.style.cssText = "position:fixed;z-index:8;left:50%;transform:translateX(-50%);bottom:max(64px,calc(env(safe-area-inset-bottom,0px) + 56px));width:min(calc(100vw - 32px),460px);padding:9px 13px;font-size:13px;line-height:1.4";
  document.body.appendChild(box);
  const TXT = { de: "<b>Dorischer Tempel: unsicher.</b> Der Tempel ist hier intakt gezeigt. Um 60 n. Chr. war er wahrscheinlich schon verfallen und durch ein kleines Heiligtum ersetzt. Säulenhöhe und Dach sind Annahmen.",
    en: "<b>Doric temple: uncertain.</b> Shown intact. By about AD 60 the temple had probably decayed and been replaced by a small shrine. Column height and roof are assumptions." };
  const T = new THREE.Vector3(160.8, 26, 191.5); let last = "";
  setInterval(() => { const p = walk.on ? walk.pos : controls.target, on = p.distanceTo(T) < (walk.on ? 45 : 30) && camera.position.distanceTo(T) < 160;
    if (on && last !== LANG) { box.innerHTML = TXT[LANG]; last = LANG; } if (box.hidden === on) box.hidden = !on; }, 400);
}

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
