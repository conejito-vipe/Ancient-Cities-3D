"""Builds the Machu Picchu browser viewer: viewer/index.html (self-contained page) and viewer/model.b64.txt (glTF payload).

Run after build_stufe_d.py:  python3 -I skripte/baue_viewer.py
The page loads three.js r128 and GLTFLoader from cdn.jsdelivr.net (same version as the Ephesos viewer).

Camera anchors are in local metres (Z = elevation - 2020 m). glTF is Y-up, so a Blender point (x, y, z)
becomes (x, z, -y) in the viewer. Anchors come from the data file and from CAM_MP_01 / CAM_MP_02 of stage D.
"""
import base64, gzip, json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
MP = os.path.abspath(os.path.join(HERE, ".."))
GLB = os.path.join(MP, "modell", "machu_picchu_stufe_d.glb")
VIEWER = os.path.join(MP, "viewer")
os.makedirs(VIEWER, exist_ok=True)

b64 = base64.b64encode(gzip.compress(open(GLB, "rb").read(), 9, mtime=0)).decode("ascii")
with open(os.path.join(VIEWER, "model.b64.txt"), "w", encoding="ascii") as f:
    f.write(b64)

# view anchors (Blender local coordinates)
def sonnen_cam():
    cx, cy, a, u, v = -86.7, -33.3, math.radians(45), 10.0, -7.0
    return (cx + u * math.cos(a) + v * math.sin(a), cy - u * math.sin(a) + v * math.cos(a), 425.6)

VIEWS = [
    # key, label DE, label EN, camera position, target
    ("gesamt", "Gesamt", "Overview", (-1100.0, 900.0, 1500.0), (0.0, 0.0, 420.0)),
    ("hauptplatz", "Hauptplatz", "Main plaza", (25.0, -35.0, 425.0), (-32.0, 33.0, 426.0)),
    ("intihuatana", "Intihuatana", "Intihuatana", (-52.0, 0.0, 437.0), (-32.5, 33.3, 423.0)),
    ("sonnentempel", "Sonnentempel", "Sun Temple", (-108.0, -45.0, 429.0), (-86.7, -33.3, 424.5)),
    ("hoehle", "Höhle unter dem Sonnentempel", "Cave below the Sun Temple", (-103.0, -27.0, 421.0), (-90.0, -32.3, 419.6)),
    ("kondor", "Kondortempel", "Temple of the Condor", (76.0, -62.0, 401.0), (58.0, -69.5, 391.5)),
    ("wohnviertel", "Wohnviertel", "Residential quarter", (175.0, -95.0, 425.0), (45.0, -55.0, 396.0)),
    ("morgen", "Blick Huayna Picchu", "View to Huayna Picchu", (-35.0, -140.0, 458.0), (-25.0, 180.0, 433.0)),
]

def to_three(p):
    return [p[0], p[2], -p[1]]

views_js = json.dumps([
    {"key": k, "de": de, "en": en, "pos": to_three(p), "tgt": to_three(t)} for k, de, en, p, t in VIEWS
], ensure_ascii=False)

# afternoon light (azimuth 315, elevation 56) as in the data file's presets
el, az = math.radians(56.0), math.radians(315.0)
sun = [math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)]
sun_three = [sun[0], sun[2], -sun[1]]

HTML = """<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Machu Picchu 3D</title>
<style>
:root{--bg:#0f1417;--fg:#e8eef0;--muted:#9fb2b9;--accent:#62bccb;--panel:rgba(15,20,23,.82);--line:rgba(232,238,240,.18)}
@media (prefers-color-scheme:light){:root{--bg:#dfe7ea;--fg:#14262d;--muted:#506770;--accent:#17697a;--panel:rgba(255,255,255,.88);--line:rgba(20,38,45,.18)}}
*{box-sizing:border-box}
html,body{margin:0;height:100%;background:var(--bg);color:var(--fg);font:15px/1.45 system-ui,-apple-system,"Segoe UI",sans-serif;overflow:hidden}
#c{position:fixed;inset:0;width:100%;height:100%;display:block;touch-action:none}
#bar{position:fixed;left:0;right:0;top:0;display:flex;gap:8px;flex-wrap:wrap;padding:12px 16px;background:var(--panel);border-bottom:1px solid var(--line);backdrop-filter:blur(6px)}
#bar h1{font-size:16px;margin:0 auto 0 0;font-weight:700}
button{font:inherit;color:var(--fg);background:transparent;border:1px solid var(--line);border-radius:999px;padding:6px 12px;cursor:pointer}
button[aria-pressed=true],button:hover{border-color:var(--accent);color:var(--accent)}
#info{position:fixed;left:12px;bottom:12px;max-width:min(420px,calc(100% - 24px));background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:10px 14px;font-size:13px;color:var(--muted)}
#info b{color:var(--fg)}
#status{position:fixed;inset:0;display:flex;align-items:center;justify-content:center;pointer-events:none;color:var(--muted)}
#status.hide{display:none}
</style>
</head>
<body>
<div id="bar">
  <h1>Machu Picchu <span lang="en">3D</span></h1>
  <div id="views"></div>
</div>
<canvas id="c"></canvas>
<div id="status"><span lang="de">Modell wird geladen …</span><span lang="en" style="display:none">Loading model …</span></div>
<div id="info">
  <span lang="de"><b>Stufe D, Vorschau.</b> Rekonstruktion auf Basis der Datendatei und eines Copernicus-DEM (GLO-30, Oberflächenmodell). Keine Bauaufnahme. Ziehen dreht, Rad zoomt, Schaltflächen springen zu Ansichten.</span>
  <span lang="en" style="display:none"><b>Stage D, preview.</b> Reconstruction based on the data file and a Copernicus DEM (GLO-30, surface model). Not a survey. Drag to orbit, wheel to zoom, buttons jump to views.</span>
</div>
<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/build/three.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/loaders/GLTFLoader.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>
<script>
(function(){
  var VIEWS = __VIEWS__;
  var SUN = __SUN__;
  var lang = (document.documentElement.lang === 'en') ? 'en' : 'de';
  var canvas = document.getElementById('c');
  var renderer = new THREE.WebGLRenderer({canvas: canvas, antialias: true});
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.outputEncoding = THREE.sRGBEncoding;
  var scene = new THREE.Scene();
  scene.background = new THREE.Color(0x9fb0b8);
  scene.fog = new THREE.Fog(0x9fb0b8, 1800, 4200);
  var camera = new THREE.PerspectiveCamera(40, 1, 1, 12000);
  var controls = new THREE.OrbitControls(camera, canvas);
  controls.enableDamping = true;
  controls.maxPolarAngle = Math.PI * 0.495;
  scene.add(new THREE.HemisphereLight(0xffffff, 0x556068, 0.9));
  var sun = new THREE.DirectionalLight(0xfff1e0, 1.6);
  sun.position.set(SUN[0] * 1000, SUN[1] * 1000, SUN[2] * 1000);
  scene.add(sun);

  function setView(v, animate) {
    camera.position.set(v.pos[0], v.pos[1], v.pos[2]);
    controls.target.set(v.tgt[0], v.tgt[1], v.tgt[2]);
    controls.update();
  }
  var bar = document.getElementById('views');
  VIEWS.forEach(function(v, i) {
    var b = document.createElement('button');
    b.textContent = lang === 'en' ? v.en : v.de;
    b.setAttribute('aria-pressed', i === 0 ? 'true' : 'false');
    b.addEventListener('click', function() {
      Array.prototype.forEach.call(bar.children, function(x) { x.setAttribute('aria-pressed', 'false'); });
      b.setAttribute('aria-pressed', 'true');
      setView(v);
    });
    bar.appendChild(b);
  });

  function resize() {
    var w = window.innerWidth, h = window.innerHeight;
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
  }
  window.addEventListener('resize', resize);
  resize();
  setView(VIEWS[0]);

  function animate() {
    requestAnimationFrame(animate);
    controls.update();
    renderer.render(scene, camera);
  }
  animate();

  fetch('model.b64.txt').then(function(r) {
    if (!r.ok) throw new Error('HTTP ' + r.status);
    return r.text();
  }).then(function(txt) {
    var bin = atob(txt.replace(/\\s+/g, '')), u8 = new Uint8Array(bin.length);
    for (var i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
    new THREE.GLTFLoader().parse(u8.buffer, '', function(gltf) {
      scene.add(gltf.scene);
      document.getElementById('status').classList.add('hide');
    }, function(err) { showError(err); });
  }).catch(showError);

  function showError(err) {
    var s = document.getElementById('status');
    s.textContent = (lang === 'en' ? 'Model could not be loaded: ' : 'Modell konnte nicht geladen werden: ') + err;
  }
})();
</script>
</body>
</html>
"""

html = HTML.replace("__VIEWS__", views_js).replace("__SUN__", json.dumps(sun_three))
with open(os.path.join(VIEWER, "index.html"), "w", encoding="utf-8") as f:
    f.write(html)
print("geschrieben: viewer/index.html und model.b64.txt,", len(b64), "Zeichen Payload")
