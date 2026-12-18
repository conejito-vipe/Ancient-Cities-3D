// Coordinate HUD + minimap for city viewers (Ephesos conventions): East = x, North = -z, Height = y (three.js space).
// Loaded after the viewer's own script; uses the globals scene, camera, controls.
(function () {
  const $ = id => document.getElementById(id);
  const GRID = 4; // m per heightfield cell
  let hf = null, miniBase = null, lastAz = 0;
  const geoTxt = $("geoTxt"), mini = $("mini"), mctx = mini.getContext("2d");
  const fmt = v => (v >= 0 ? " " : "") + v.toFixed(1);

  // Ground = the named terrain, else the flat, wide meshes (sand, grass, rock platforms), else the largest mesh.
  // Ground = all flat, wide meshes (sand, grass, rock platforms and their surroundings); else the largest mesh.
  function groundMeshes() {
    const all = [];
    scene.traverse(o => { if (o.isMesh && !o.isInstancedMesh && o.geometry && o.geometry.attributes.position) all.push(o); });
    const flat = all.filter(o => {
      o.geometry.computeBoundingBox(); const b = o.geometry.boundingBox;
      return (b.max.y - b.min.y) < 10 && (b.max.x - b.min.x) * (b.max.z - b.min.z) > 4e4;
    });
    if (flat.length) return flat;
    all.sort((a, b) => b.geometry.attributes.position.count - a.geometry.attributes.position.count);
    return all.slice(0, 1);
  }

  function buildHF() {
    const meshes = groundMeshes();
    if (!meshes.length) return null;
    let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
    const tris = [];
    for (const m of meshes) {
      m.updateMatrixWorld(true);
      const e = m.matrixWorld.elements, p = m.geometry.attributes.position, ix = m.geometry.index, n = p.count;
      const W = new Float32Array(n * 3);
      for (let i = 0; i < n; i++) {
        const x = p.getX(i), y = p.getY(i), z = p.getZ(i);
        const wx = e[0] * x + e[4] * y + e[8] * z + e[12], wy = e[1] * x + e[5] * y + e[9] * z + e[13], wz = e[2] * x + e[6] * y + e[10] * z + e[14];
        W[i * 3] = wx; W[i * 3 + 1] = wy; W[i * 3 + 2] = wz;
        if (wx < x0) x0 = wx; if (wx > x1) x1 = wx; if (wz < z0) z0 = wz; if (wz > z1) z1 = wz;
      }
      const count = ix ? ix.count : n;
      for (let t = 0; t < count; t += 3) {
        const a = ix ? ix.getX(t) : t, b = ix ? ix.getX(t + 1) : t + 1, c = ix ? ix.getX(t + 2) : t + 2;
        tris.push([W[a * 3], W[a * 3 + 1], W[a * 3 + 2], W[b * 3], W[b * 3 + 1], W[b * 3 + 2], W[c * 3], W[c * 3 + 1], W[c * 3 + 2]]);
      }
    }
    x0 = Math.floor(x0 / GRID) * GRID; z0 = Math.floor(z0 / GRID) * GRID;
    const w = Math.ceil((x1 - x0) / GRID) + 1, h = Math.ceil((z1 - z0) / GRID) + 1;
    const data = new Float32Array(w * h).fill(NaN);
    for (const t of tris) {
      const [ax, ay, az, bx, by, bz, cx, cy, cz] = t;
      const minx = Math.min(ax, bx, cx), maxx = Math.max(ax, bx, cx), minz = Math.min(az, bz, cz), maxz = Math.max(az, bz, cz);
      const i0 = Math.max(0, Math.ceil((minx - x0) / GRID)), i1 = Math.min(w - 1, Math.floor((maxx - x0) / GRID));
      const j0 = Math.max(0, Math.ceil((minz - z0) / GRID)), j1 = Math.min(h - 1, Math.floor((maxz - z0) / GRID));
      const den = (bz - cz) * (ax - cx) + (cx - bx) * (az - cz);
      if (Math.abs(den) < 1e-9) continue;
      for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
        const px = x0 + i * GRID, pz = z0 + j * GRID;
        const u = ((bz - cz) * (px - cx) + (cx - bx) * (pz - cz)) / den, v = ((cz - az) * (px - cx) + (ax - cx) * (pz - cz)) / den, s = 1 - u - v;
        if (u < -1e-6 || v < -1e-6 || s < -1e-6) continue;
        const y = u * ay + v * by + s * cy, k = j * w + i;
        if (!(data[k] >= y)) data[k] = y; // keep the highest surface (roofs are not ground, but the terrain is usually the lowest)
      }
    }
    // fill gaps from neighbours so the minimap has no holes inside the terrain
    for (let pass = 0; pass < 2; pass++) for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
      const k = j * w + i; if (data[k] === data[k]) continue;
      let s = 0, n = 0; for (const [di, dj] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const ii = i + di, jj = j + dj; if (ii < 0 || jj < 0 || ii >= w || jj >= h) continue; const v = data[jj * w + ii]; if (v === v) { s += v; n++; } }
      if (n) data[k] = s / n;
    }
    return { x0, z0, w, h, data };
  }

  function H(i, j) { const v = hf.data[Math.min(hf.h - 1, Math.max(0, j)) * hf.w + Math.min(hf.w - 1, Math.max(0, i))]; return v; }
  function buildMini() {
    const S = mini.width, c = document.createElement("canvas"); c.width = c.height = S;
    const x = c.getContext("2d"), im = x.createImageData(S, S);
    let lo = Infinity, hi = -Infinity; for (const v of hf.data) if (v === v) { if (v < lo) lo = v; if (v > hi) hi = v; }
    for (let j = 0; j < S; j++) for (let i = 0; i < S; i++) {
      const gi = Math.round(i / S * (hf.w - 1)), gj = Math.round(j / S * (hf.h - 1)), h = H(gi, gj), k = (j * S + i) * 4;
      if (h !== h) { im.data[k] = 40; im.data[k + 1] = 48; im.data[k + 2] = 44; im.data[k + 3] = 255; continue; }
      const sh = Math.max(0.6, Math.min(1.4, 1 + ((h - H(gi + 1, gj)) + (h - H(gi, gj + 1))) * 0.25));
      const q = hi - lo < 1 ? 0.5 : (h - lo) / (hi - lo);
      im.data[k] = (70 + 120 * q) * sh; im.data[k + 1] = (90 + 100 * q) * sh; im.data[k + 2] = (70 + 50 * q) * sh; im.data[k + 3] = 255;
    }
    x.putImageData(im, 0, 0); miniBase = c;
  }

  function drawMini(p, az) {
    if (!miniBase || !hf) return;
    const S = mini.width, mx = (p.x - hf.x0) / (hf.w * GRID) * S, my = (p.z - hf.z0) / (hf.h * GRID) * S;
    mctx.drawImage(miniBase, 0, 0);
    const a = az * Math.PI / 180, Lg = 46, sp = 0.38;
    mctx.fillStyle = "rgba(255,230,120,.35)"; mctx.beginPath(); mctx.moveTo(mx, my);
    mctx.lineTo(mx + Math.sin(a - sp) * Lg, my - Math.cos(a - sp) * Lg); mctx.lineTo(mx + Math.sin(a + sp) * Lg, my - Math.cos(a + sp) * Lg); mctx.closePath(); mctx.fill();
    mctx.fillStyle = "#ff3b30"; mctx.strokeStyle = "#fff"; mctx.lineWidth = 2; mctx.beginPath(); mctx.arc(mx, my, 6, 0, 7); mctx.fill(); mctx.stroke();
    mctx.fillStyle = "#fff"; mctx.font = "bold 20px sans-serif"; mctx.fillText("N", S / 2 - 7, 22);
  }

  function update() {
    if (!hf) return;
    const c = camera.position, tg = controls.target, f = tg.clone().sub(c);
    const az = (Math.atan2(f.x, -f.z) * 180 / Math.PI + 360) % 360, tilt = Math.asin(Math.max(-1, Math.min(1, f.y / (f.length() || 1)))) * 180 / Math.PI;
    // labels follow the page language (html data-lang, set by the shared DE/US switch)
    const W = document.documentElement.getAttribute("data-lang") === "de"
      ? { cam: "Kamera", tgt: "Ziel", look: "Blick", e: "Ost", n: "Nord", h: "Höhe", tilt: "Neigung", d: ["N", "NO", "O", "SO", "S", "SW", "W", "NW"] }
      : { cam: "Camera", tgt: "Target", look: "View", e: "East", n: "North", h: "Height", tilt: "Tilt", d: ["N", "NE", "E", "SE", "S", "SW", "W", "NW"] };
    geoTxt.innerHTML = "<b>" + W.cam + "</b>  " + W.e + " " + fmt(c.x) + " · " + W.n + " " + fmt(-c.z) + " · " + W.h + " " + fmt(c.y) + " m<br><b>" + W.tgt + "</b>  " + W.e + " " + fmt(tg.x) + " · " + W.n + " " + fmt(-tg.z) + " · " + W.h + " " + fmt(tg.y) + " m<br><b>" + W.look + "</b> " + W.d[Math.round(az / 45) % 8] + " " + Math.round(az) + "° · " + W.tilt + " " + Math.round(tilt) + "°";
    drawMini(c, az);
  }

  // The viewer publishes its objects as window.__viewer (see tools/inject_hud.py).
  let scene, camera, controls;
  // Wait until the model is in the scene, then build the heightfield once.
  const t = setInterval(() => {
    const V = window.__viewer; if (!V || !V.scene || !V.camera || !V.controls) return;
    scene = V.scene; camera = V.camera; controls = V.controls;
    let meshes = 0; scene.traverse(o => { if (o.isMesh) meshes++; });
    if (meshes < 20 || hf) { if (hf) update(); return; }
    clearInterval(t);
    hf = buildHF(); if (!hf) return;
    window.__hud = { get hf() { return hf; } };
    buildMini();
    setInterval(update, 120);
    update();
  }, 300);
})();
