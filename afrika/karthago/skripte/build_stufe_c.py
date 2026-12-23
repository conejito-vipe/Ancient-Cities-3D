"""Karthago, Stufe C (Innenräume): Stufe B, aber die Gebäude sind geschlossene Hüllen mit Räumen,
Böden und Mosaiken, Wandmalerei (Fresko) und Hofbrunnen. Alle Dächer heißen "...Dach" und lassen sich
im Viewer ausblenden. Innenraum-Grundrisse sind TYPOLOGISCH (keine Pläne in der Quelle), siehe README.
Aufruf (Blender 5.x / bpy):
    python3 -I skripte/build_stufe_c.py build modell
    python3 -I skripte/build_stufe_c.py render renderings/stufe_c
"""
import bpy, bmesh, math, os, random, sys
from mathutils import Vector, Matrix

MODE, OUT = sys.argv[-2], sys.argv[-1]
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import karthago_lib as L
import karthago_boden as B
import karthago_natur as NAT
from karthago_lib import S, J, hz, mat, box, cyl, segment, Frame, decal

L.init("Karthago_StufeC")
rnd = random.Random(11)
SAND, MARB, GRAN, PAVE, PLAS = (mat(k) for k in ["MAT_SANDSTONE_CARTHAGE", "MAT_MARBLE_CARTHAGE", "MAT_GRANITE_CARTHAGE",
                                                  "MAT_LIMESTONE_PAVING_CARTHAGE", "MAT_PLASTER_LIME_CARTHAGE"])
MOSAIC, FRESCO = mat("MOSAIC"), mat("FRESCO")
WATER = mat("MAT_MEDITERRANEAN_SEA_CARTHAGE")

def liner(f, W, L, H, inset, door_w, z0, material):
    """Fresko-Verkleidung dicht an der Innenseite einer Hüllenwand (Türöffnung im Süden frei)."""
    hw, hl = W / 2 - inset, L / 2 - inset
    h = H - 0.3
    f.wall("Fresko_S_links", (-hw, -hl), (-door_w / 2, -hl), 0.05, h, z0 + 0.02, material)
    f.wall("Fresko_S_rechts", (door_w / 2, -hl), (hw, -hl), 0.05, h, z0 + 0.02, material)
    f.wall("Fresko_N", (-hw, hl), (hw, hl), 0.05, h, z0 + 0.02, material)
    f.wall("Fresko_W", (-hw, -hl), (-hw, hl), 0.05, h, z0 + 0.02, material)
    f.wall("Fresko_O", (hw, -hl), (hw, hl), 0.05, h, z0 + 0.02, material)


# ------------------------------------------------------------------ CAR_01 Byrsa: Block, Forum, Eshmun-Tempel als Hülle
s = S["CAR_01"]; cx, cy = s["local_x_m"], s["local_y_m"]; z0 = hz(cx, cy); top = z0 + s["height_m"]
box("CAR_01_Block", cx, cy, z0, s["width_m"], s["length_m"], s["height_m"], s["azimuth_deg"], SAND)
for k, ox in enumerate([-1, 1]):
    box(f"CAR_01_Terrasse{k}", cx + ox * (s["width_m"] / 2 + 6), cy, z0 - 4, 12, s["length_m"] * 0.8, s["height_m"] * 0.6, 0, SAND)
for ix in range(-9, 10):
    for side in (-1, 1):
        L.column(f"CAR_01_Saeule_{ix}_{side}", cx + ix * 10, cy + side * 60, top, 0.45, 8.5, MARB, 12)
for side in (-1, 1):
    box(f"CAR_01_Gebalk_{side}", cx, cy + side * 60, top + 8.5, 200, 1.8, 1.2, 0, MARB)
# Statuensockel im Forum (zwischen den Reihen)
for k, x in enumerate([cx + 0, cx + 40, cx + 80, cx - 80]):
    box(f"CAR_01_Statuensockel_{k}", x, cy, top, 1.5, 1.5, rnd.uniform(0.8, 3.5), 0, MARB)
# Eshmun-Tempel: Hülle, Cella mit Kultsockel und Altar, Bodenmosaik
tf = Frame(cx - 40, cy, 0, top)
tf.shell("CAR_01_Eshmun", 36, 50, 12, 1.0, MARB, door_w=6, door_h=4.0, roof=True, mat_roof=MARB)
tf.floor("CAR_01_Eshmun_Boden", 0, 0, 34, 48, top + 0.02, MOSAIC)
tf.local_box("CAR_01_Eshmun_Kultsockel", 0, 12, 7, 6, 1.6, top + 0.15, MARB)
tf.local_box("CAR_01_Eshmun_Altar", 0, -14, 3, 3, 1.2, top + 0.15, SAND)
liner(tf, 36, 50, 12, 1.0 / 2 + 0.03, 6, top, FRESCO)
tf.local_box("CAR_01_Eshmun_Statue_Koerper", 0, 12, 1.0, 0.6, 2.2, top + 1.75, MARB)
RELIEF = mat("RELIEF")                                               # Reliefplatten an der Außenseite der Nordwand
for i in range(5):
    box(f"CAR_01_Eshmun_Relief_{i}", cx - 40 + (i - 2) * 6.5, cy + 25 + 0.15, top + 4.0, 5.0, 0.3, 3.0, 0, RELIEF)
for k, ox in enumerate((-6.0, 6.0)):                                  # Stele AO 23538 (CC0) als Reliefplatte neben der Tempeltür
    decal(f"CAR_01_Eshmun_Stele_AO23538_{k}", cx - 40 + ox, cy - 25 - 0.56, top + 0.5, 1.4, 0.1, 1.4 / 0.519, mat("STELE_TANIT"))
cyl("CAR_01_Eshmun_Statue_Kopf", *tf.w(0, 12), top + 3.95, 0.3, 0.4, MARB, 16)
for k, (px, py) in enumerate([(-1.0, -14), (0.0, -12), (1.0, -14)]):          # Weihgaben auf dem Altar
    cyl(f"CAR_01_Eshmun_Weihgabe_{k}", *tf.w(px, py), top + 1.35, 0.15, 0.4, SAND, 12)
for k in range(-2, 3):                                                     # Säulen vor der Front
    L.column(f"CAR_01_Tempelsaeule_{k}", cx - 40 + 21, cy + k * 10, top, 0.5, 10, MARB, 12)
print("CAR_01: Forum, Statuensockel, Eshmun-Tempel mit Cella, Altar, Bodenmosaik")

# ------------------------------------------------------------------ CAR_02 Cothon: Ringkai, Schiffshäuser, Kiosk
s = S["CAR_02"]; cx, cy = s["local_x_m"], s["local_y_m"]
R_COTHON, R_INSEL, Z_BECKEN = L.R_COTHON, L.R_INSEL, L.Z_BECKEN
cyl("CAR_02_Insel", cx, cy, Z_BECKEN, R_INSEL, 4.0 - Z_BECKEN, PAVE, 48)
cyl("CAR_02_Kiosk_Sockel", cx, cy, 4.0, 12.0, 1.0, SAND, 24)
kf = Frame(cx, cy, 0, 5.0)
kf.shell("CAR_02_Kiosk", 16, 16, 9, 0.8, SAND, door_w=4, door_h=3.0, roof=True, windows=(2, 1.2, 1.6, [1.5, 5.0]))
kf.floor("CAR_02_Kiosk_Boden", 0, 0, 14.4, 14.4, 5.02, MOSAIC)
kf.local_box("CAR_02_Kiosk_Podest", 0, 4, 4, 3, 1.0, 5.15, MARB)
cyl("CAR_02_Kiosk_Tisch_Fuss", *kf.w(0, -3), 5.17, 0.06, 0.7, MARB, 8)
cyl("CAR_02_Kiosk_Tisch_Platte", *kf.w(0, -3), 5.17 + 0.7, 0.6, 0.06, MARB, 16)
for k, px in enumerate([-1.2, 1.2]):
    cyl(f"CAR_02_Kiosk_Hocker_{k}", *kf.w(px, -3), 5.17, 0.2, 0.45, SAND, 12)
L.ring("CAR_02_Ringkai", cx, cy, R_COTHON, R_COTHON + 12, Z_BECKEN, 3.0 - Z_BECKEN, mat("QUAY"))  # Quader 2,30 x 0,75 m (Ennabli 1992)
for k in range(48):                                                        # Poller auf dem Ringkai
    a = 2 * math.pi * k / 48
    cyl(f"CAR_02_Poller_{k}", cx + (R_COTHON + 6) * math.cos(a), cy + (R_COTHON + 6) * math.sin(a), 3.0, 0.3, 1.0, GRAN, 8)
# Schiffshäuser: 30 auf der Insel (Ennabli 1992, gemessen), 140 am Beckenrand (Beschaouch 1993, Lancel 2000, rekonstruiert).
# Breite 6 m, Länge 20 m: Annahmen. Öffnung zum Wasser; Boote nur in den Inselhäusern.
def _proto(build):
    """Baut ein Bauteil am Ursprung und fasst es je Dach/kein Dach zu je einem Mesh zusammen (für Instanzen)."""
    before = set(bpy.data.objects); build()
    obs = [o for o in bpy.data.objects if o not in before]
    out = {}
    groups = {key: [o for o in obs if ("Dach" in o.name) == key] for key in (False, True)}   # vor dem Zusammenfügen trennen
    for key, grp in groups.items():
        if not grp: continue
        with bpy.context.temp_override(active_object=grp[0], object=grp[0], selected_objects=grp, selected_editable_objects=grp):
            bpy.ops.object.join()
        out[key] = grp[0]
    return out
P_SHED = _proto(lambda: Frame(0, 0, 0, 0.0).shell("Proto_Schiffshaus", 6, 20, 6, 0.5, SAND, door_w=4, door_h=3.2, roof=True))
def _boat():
    fb = Frame(0, 0, 0, 0.0)
    fb.local_box("Proto_Boot", 0, 0, 2.2, 16, 0.9, 0.1, SAND)          # Rumpf, vereinfacht
    fb.local_box("Proto_Mast", 0, -1, 0.15, 0.15, 5.0, 0.9, SAND)
P_BOAT = _proto(_boat)
for n, r, turn in ((30, R_INSEL + 10, 90), (140, R_COTHON - 10, -90)):
    for k in range(n):
        a = 2 * math.pi * k / n; x, y = cx + r * math.cos(a), cy + r * math.sin(a); rot = a + math.radians(turn)
        NAT.instance(L.C_K, P_SHED[False].data, f"CAR_02_Schiffshaus_{n}_{k}", x, y, 0.0, rot)
        NAT.instance(L.C_K, P_SHED[True].data, f"CAR_02_Schiffshaus_{n}_{k}_Dach", x, y, 0.0, rot)
        if n == 30:
            NAT.instance(L.C_K, P_BOAT[False].data, f"CAR_02_Schiffshaus_{n}_{k}_Boot", x, y, 0.0, rot)
for o in list(P_SHED.values()) + list(P_BOAT.values()):
    bpy.data.objects.remove(o)                                        # Vorlagen entfernen, Meshes bleiben für die Instanzen
print("CAR_02: Ringkai, 24 Schiffshäuser als Hüllen, Poller, Kiosk mit Innenboden")

# ------------------------------------------------------------------ CAR_03 Thermen: Hülle mit Räumen
s = S["CAR_03"]; cx, cy = s["local_x_m"], s["local_y_m"]; z0 = hz(cx, cy)
W, Lt, H = s["width_m"], s["length_m"], s["height_m"]
th = Frame(cx, cy, s["azimuth_deg"], z0)
th.shell("CAR_03_Thermen", W, Lt, H, 1.2, MARB, door_w=6, door_h=4.5, roof=False, windows=(6, 4.0, 6.0, [8.0, 18.0]))   # Thermenfenster (Annahme)
liner(th, W, Lt, H, 1.2 / 2 + 0.03, 6, z0, FRESCO)
# Stufenweises Dach (Dach-Objekte, im Viewer ausblendbar)
box("CAR_03_Dach_Stufe1", cx, cy, z0 + H, W * 0.75, Lt * 0.85, 4.0, s["azimuth_deg"], MARB)
box("CAR_03_Dach_Stufe2", cx, cy, z0 + H + 4.0, W * 0.5, Lt * 0.6, 3.0, s["azimuth_deg"], MARB)
# Raumfolge in Längsrichtung (typologisch): Apodyterium, Frigidarium, Tepidarium, Caldarium
for py in (-60, -25, 10):
    th.partition(f"CAR_03_Trennwand_{py}", (-W / 2, py), (W / 2, py), 0.6, H - 2, z0, FRESCO, gap_w=4.0)
th.floor("CAR_03_Boden_Apodyterium", 0, -75, W - 2.4, 28, z0 + 0.02, MOSAIC)
th.floor("CAR_03_Boden_Frigidarium", 0, -42.5, W - 2.4, 33, z0 + 0.02, MOSAIC)
th.floor("CAR_03_Boden_Tepidarium", 0, -7.5, W - 2.4, 33, z0 + 0.02, MOSAIC)
th.floor("CAR_03_Boden_Caldarium", 0, 50, W - 2.4, 78, z0 + 0.02, MOSAIC)
th.local_box("CAR_03_Caldarium_Becken", 0, 50, 10, 6, 0.8, z0 + 0.17, MARB)     # Caldarium-Becken (Block)
th.local_box("CAR_03_Frigidarium_Becken", 0, -42.5, 30, 16, 0.15, z0 + 0.02, WATER)
for k, px in enumerate([-40, 40]):                                         # Labra (Waschbecken)
    cyl(f"CAR_03_Labrum_{k}", *th.w(px, -42.5), z0 + 0.17, 1.2, 0.9, MARB, 24)
    cyl(f"CAR_03_Labrum_Wasser_{k}", *th.w(px, -42.5), z0 + 0.95, 1.0, 0.02, WATER, 24)
for k, px in enumerate([-44, 44]):                                         # Bänke in der Apodyterium
    th.local_box(f"CAR_03_Bank_{k}", px, -75, 0.5, 18, 0.45, z0 + 0.17, SAND)
for k, (px, py) in enumerate([(-50, -15), (-50, 5), (50, -15), (50, 5)]):  # Lampenständer
    cyl(f"CAR_03_Lampenstaender_{k}", *th.w(px, py), z0 + 0.17, 0.12, 1.4, GRAN, 8)
for px in (-42, 42):                                                       # Säulen im Frigidarium
    for py in (-38, -48):
        L.column(f"CAR_03_Saeule_{px}_{py}", *th.w(px, py), z0, 0.6, 12, MARB, 12)
for k in range(18):                                                        # Säulenreihen außen
    for side in (-1, 1):
        L.column(f"CAR_03_Aussensaeule_{k}_{side}", *th.w(side * (W / 2 + 3), -Lt / 2 + 5 + k * 10), z0, 0.6, 12, MARB, 12)
for k in range(4):
    L.column(f"CAR_03_Granit_{k}", *th.w(-30 + 20 * k, -Lt / 2 - 6), z0, 0.7, 15.0, GRAN, 16)                 # Höhe 15 m wie die stehende Säule (Konfidenz C)
box("CAR_03_Vorplatz_Mosaik", *th.w(0, -Lt / 2 - 22), z0 + 0.05, 40, 30, 0.2, 0, MOSAIC)
print("CAR_03: Hülle, Raumfolge (Apodyterium bis Caldarium), Bodenmosaike, Frigidarium-Becken, Säulen")

# ------------------------------------------------------------------ CAR_04 Theater: offene Cavea (wie Stufe B)
s = S["CAR_04"]; cx, cy = s["local_x_m"], s["local_y_m"]; z0 = hz(cx, cy)
steps = 5; r_out = min(s["width_m"], s["length_m"]) / 2; h_step = s["height_m"] / steps
for k in range(steps):
    r = r_out - k * (r_out - 16) / steps
    cyl(f"CAR_04_Cavea_{k}", cx, cy, z0 + k * h_step, r, h_step, SAND, 48)
box("CAR_04_Scaenae", cx, cy + r_out + 2, z0, 40, 10, 14, s["azimuth_deg"], SAND)
for k in range(8):
    L.column(f"CAR_04_Saeule_{k}", cx - 18 + k * 5.2, cy + r_out + 9, z0, 0.6, 12, MARB, 12)

# ------------------------------------------------------------------ Amphitheater (eigener Bau, nicht im Datensatz)
# Lage 36.856336 N, 10.314921 E und Außenachsen 156 x 128 m (Wikipedia "List of Roman amphitheatres"; Außenmaße auch AMVPPC);
# Arena 64,66 x 36,70 m, Podium 2,5 m, 54 Joche (Wikipedia "Carthage amphitheatre"); drei Arkadengeschosse (AMVPPC).
# Annahmen: Höhe 30 m (3 x 10 m), Hauptachse Ost-West, Cavea in 8 Ringen.
AX, AY = -746.4, 357.8; az0 = hz(AX, AY)
A_OUT, B_OUT, A_AR, B_AR, H_AM = 78.0, 64.0, 32.33, 18.35, 30.0
box("CAR_04_Amphi_Arena", AX, AY, az0 - 0.3, 2 * A_AR, 2 * B_AR, 0.3, 0, mat("MAT_TERRAIN"))   # Arenaboden (rechteckig unter der Ellipse)
L.ering("CAR_04_Amphi_Podium", AX, AY, A_AR, B_AR, A_AR + 1.0, B_AR + 1.0, az0, 2.5, SAND)
for k in range(8):                                                   # Cavea: 8 Ringe, nach außen ansteigend
    f0, f1 = k / 8, (k + 1) / 8
    ai, bi = A_AR + 1 + (A_OUT - 4 - A_AR - 1) * f0, B_AR + 1 + (B_OUT - 4 - B_AR - 1) * f0
    ao, bo = A_AR + 1 + (A_OUT - 4 - A_AR - 1) * f1, B_AR + 1 + (B_OUT - 4 - B_AR - 1) * f1
    L.ering(f"CAR_04_Amphi_Cavea_{k}", AX, AY, ai, bi, ao, bo, az0, 2.5 + (H_AM - 4.5) * f1, SAND)
L.ering("CAR_04_Amphi_Fassade", AX, AY, A_OUT - 4, B_OUT - 4, A_OUT, B_OUT, az0, H_AM, SAND)
for k in range(54):                                                  # 54 Joche: Pfeilervorlagen an der Fassade
    t = 2 * math.pi * k / 54
    box(f"CAR_04_Amphi_Pfeiler_{k}", AX + (A_OUT + 0.4) * math.cos(t), AY + (B_OUT + 0.4) * math.sin(t), az0, 1.6, 0.8, H_AM,
        math.degrees(math.atan2(A_OUT * math.sin(t), B_OUT * math.cos(t))) + 90, MARB)
print("Amphitheater: 156 x 128 m, Arena 64,7 x 36,7 m, 54 Joche (Höhe 30 m angenommen)")
print("CAR_04: Cavea offen (kein Innenraum), Bühnenwand")

# ------------------------------------------------------------------ CAR_05 Tophet: Hofhäuser mit Räumen, Brunnen
s = S["CAR_05"]; cx, cy = s["local_x_m"], s["local_y_m"]; z0 = hz(cx, cy)
W5, L5 = s["width_m"], s["length_m"]
for ix in range(4):
    for iy in range(4):
        hx = cx - W5 / 2 + 8 + 20 + ix * 38; hy = cy - L5 / 2 + 8 + 20 + iy * 56
        h = s["height_m"] * rnd.uniform(0.7, 1.0)
        f = Frame(hx, hy, 0, z0)
        HPL = [PLAS, mat("PLAS_OCKER"), mat("PLAS_ROT")][(ix + 2 * iy) % 3]   # Putzfarben (Annahme)
        f.shell(f"CAR_05_Haus_{ix}_{iy}", 30, 44, h, 0.5, HPL, door_w=3, door_h=2.6, roof=True,
                windows=(3, 1.0, 1.3, [1.4] if h < 6.5 else [1.4, 4.6]))   # ein oder zwei Geschosse
        # Querwand mit Durchgang: vorn Hof, hinten zwei Räume
        f.partition(f"CAR_05_Haus_{ix}_{iy}_Wand", (-15, -4), (15, -4), 0.4, h - 0.2, z0, FRESCO if (ix == 0 and iy == 0) else PLAS, gap_w=3)
        f.floor(f"CAR_05_Haus_{ix}_{iy}_Boden", 0, 11, 30, 22, z0 + 0.02, PAVE)
        f.floor(f"CAR_05_Haus_{ix}_{iy}_Hof", 0, -15, 30, 16, z0 + 0.02, PAVE)
        f.local_box(f"CAR_05_Haus_{ix}_{iy}_Brunnen", 8, -17, 1.8, 1.8, 0.3, z0 + 0.02, PLAS)
        cyl(f"CAR_05_Haus_{ix}_{iy}_Zisterne", *f.w(-8, -17), z0 - 0.5, 1.0, 1.0, GRAN, 12)
        f.local_box(f"CAR_05_Haus_{ix}_{iy}_Bett", -8, 14, 1.2, 2.2, 0.5, z0 + 0.17, SAND)
        f.local_box(f"CAR_05_Haus_{ix}_{iy}_Tisch", 7, 14, 1.0, 0.7, 0.75, z0 + 0.17, SAND)
        for k, (px, py) in enumerate([(-11, 4), (-11, 8)]):                  # Vorratsgefäße (Amphoren)
            cyl(f"CAR_05_Haus_{ix}_{iy}_Amphore_{k}", *f.w(px, py), z0 + 0.17, 0.35, 0.9, SAND, 16)
        cyl(f"CAR_05_Haus_{ix}_{iy}_Herd", *f.w(6, -11), z0 + 0.17, 0.6, 0.9, PLAS, 16)
for k in range(30):
    x = cx + rnd.uniform(-W5 / 2, W5 / 2) * 0.9; y = cy + rnd.uniform(-L5 / 2, L5 / 2) * 0.9
    box(f"CAR_05_Stele_{k}", x, y, hz(x, y), 0.5, 0.3, rnd.uniform(0.8, 3.5), 0, mat("STELE"))
rt = random.Random(23)                                                # 10 Stelen mit dem Bild von AO 23538 (Foto Shonagon, CC0)
for k in range(10):
    x = cx + rt.uniform(-W5 / 2, W5 / 2) * 0.8; y = cy + rt.uniform(-L5 / 2, L5 / 2) * 0.8; z = hz(x, y)
    box(f"CAR_05_Stele_Tanit_{k}", x, y, z, 0.5, 0.3, 0.5 / 0.519, 0, mat("STELE"))
    decal(f"CAR_05_Stele_Tanit_{k}_Relief", x, y - 0.16, z, 0.5, 0.02, 0.5 / 0.519, mat("STELE_TANIT"))
for k in range(6):                                                    # 6 Stelen mit dem Bild von AO 23981 (Granatapfelbaum, Foto Shonagon, CC0)
    x = cx + rt.uniform(-W5 / 2, W5 / 2) * 0.8; y = cy + rt.uniform(-L5 / 2, L5 / 2) * 0.8; z = hz(x, y)
    box(f"CAR_05_Stele_Granatapfel_{k}", x, y, z, 0.6, 0.3, 0.6 / 0.899, 0, mat("STELE"))
    decal(f"CAR_05_Stele_Granatapfel_{k}_Relief", x, y - 0.16, z, 0.6, 0.02, 0.6 / 0.899, mat("STELE_GRANATAPFEL"))
print("CAR_05: 16 Hofhäuser mit Hof, Brunnen, Zisterne und Querwand; eine Fresko-Wand; 30 Stelen")

# ------------------------------------------------------------------ CAR_06 Stadtmauer, Straßen (wie Stufe B)
s = S["CAR_06"]; W6, L6, T, HW = s["width_m"], s["length_m"], 4.0, s["height_m"]
for tx, ty in [(-W6 / 2, -L6 / 2), (W6 / 2, -L6 / 2), (-W6 / 2, L6 / 2), (W6 / 2, L6 / 2), (0, L6 / 2), (0, -L6 / 2), (-W6 / 2, 0), (W6 / 2, 0)]:
    box(f"CAR_06_Turm_{tx}_{ty}", tx, ty, hz(tx, ty) - 1.0, 9, 9, HW + 4, 0, SAND)

# Gelände unter Gebäuden auf deren Unterkante einebnen (Terrassen), danach folgen Mauer und Straßen dem Gelände
n_ob, n_pt = B.ground_pads(list(L.C_K.objects), L.DEM, L.X0, L.Y1, L.STEP, hz, skip=("CAR_02", "Dach", "Baum", "Laub", "Meer"))
print("Bodenanpassung:", n_ob, "Objekte,", n_pt, "Rasterpunkte")
for (px, py), (qx, qy), nm in [((-W6 / 2, L6 / 2), (W6 / 2, L6 / 2), "N"), ((-W6 / 2, -L6 / 2), (W6 / 2, -L6 / 2), "S"),
                                ((W6 / 2, -L6 / 2), (W6 / 2, L6 / 2), "O"), ((-W6 / 2, -L6 / 2), (-W6 / 2, L6 / 2), "W")]:
    B.strip(f"CAR_06_Mauer_{nm}", (px, py), (qx, qy), T, HW, 1.5, SAND, hz, L.add)       # folgt dem Gelände
for x in range(-300, 301, 200):
    NAT.street(B.strip, f"Cardo_{x}", (x, -L6 / 2), (x, L6 / 2), 8, mat("STREET"), PAVE, hz, L.add)
for y in range(-300, 301, 200):
    NAT.street(B.strip, f"Decumanus_{y}", (-W6 / 2, y), (W6 / 2, y), 8, mat("STREET"), PAVE, hz, L.add)
for rid in J["road_axes"]:
    pts = [(w["x"], w["y"]) for w in rid["waypoints_local"]]
    for k in range(len(pts) - 1):
        NAT.street(B.strip, f"{rid['id']}_{k}", pts[k], pts[k + 1], rid["width_m"], mat("STREET"), PAVE, hz, L.add)

# ------------------------------------------------------------------ Pflanzen und Menschen (geteilte Meshes = Instanzen)
SP = NAT.species_meshes()
built = B.ground_pads.mask
def is_built(x, y):
    j = int(round((x - L.X0) / L.STEP)); i = int(round((L.Y1 - y) / L.STEP))
    return not (0 <= i < L.N and 0 <= j < L.N) or bool(built[i, j])
def inside_wall(x, y):
    return abs(x) < W6 / 2 + 6 and abs(y) < L6 / 2 + 6
rp = random.Random(31)
cnt = {"Oelbaum": 0, "Palme": 0, "Zypresse": 0}
for tries in range(20000):
    if sum(cnt.values()) >= 300: break
    x, y = rp.uniform(-1550, 1550), rp.uniform(-1550, 1550); z = hz(x, y)
    if z < 1.5 or is_built(x, y): continue
    if z < 8 and cnt["Palme"] < 70: kind = "Palme"                                  # Küstenstreifen: Dattelpalmen
    elif inside_wall(x, y): kind = "Zypresse" if cnt["Zypresse"] < 50 and rp.random() < 0.4 else None
    else: kind = "Oelbaum" if cnt["Oelbaum"] < 180 else None                        # Ölbaumhaine vor der Mauer
    if not kind: continue
    NAT.instance(L.C_K, SP[kind], f"Baum_{kind}_{cnt[kind]}", x, y, z - 0.1, rp.uniform(0, 6.28), rp.uniform(0.8, 1.15)); cnt[kind] += 1
print("Bäume:", cnt)
FOCI = [(S[k]["local_x_m"], S[k]["local_y_m"]) for k in ("CAR_01", "CAR_03", "CAR_04", "CAR_05")] + [(AX, AY), (S["CAR_02"]["local_x_m"], S["CAR_02"]["local_y_m"])]
ng = ns = 0
for tries in range(40000):
    if ng >= 5000: break
    fx, fy = FOCI[tries % len(FOCI)]
    x, y = fx + rp.gauss(0, 110), fy + rp.gauss(0, 110); z = hz(x, y)
    if z < 1.5 or is_built(x, y): continue
    if rp.random() < 0.09:
        NAT.instance(L.C_K, SP["Strauch"], f"Strauch_{ns}", x, y, z - 0.05, rp.uniform(0, 6.28), rp.uniform(0.7, 1.4)); ns += 1
    else:
        NAT.instance(L.C_K, SP["Gras" if rp.random() < 0.45 else "Gras_trocken"], f"Gras_{ng}", x, y, z - 0.02, rp.uniform(0, 6.28), rp.uniform(0.8, 1.5)); ng += 1
print("Gras:", ng, "Sträucher:", ns)
# Menschen (Maßstab und Nutzung, Annahme): Forum auf der Byrsa, Kai, Thermen, Theater, Straßen
spots = [(S["CAR_01"]["local_x_m"] + 20, S["CAR_01"]["local_y_m"], 25, 30), (S["CAR_03"]["local_x_m"], S["CAR_03"]["local_y_m"] - 75, 15, 20),
         (S["CAR_04"]["local_x_m"], S["CAR_04"]["local_y_m"], 20, 15), (AX, AY, 20, 25), (0, -300, 6, 20), (-100, 100, 6, 15)]
npl = 0
for sx_, sy_, rad, n in spots:
    for k in range(n):
        x, y = sx_ + rp.uniform(-rad, rad), sy_ + rp.uniform(-rad, rad)
        NAT.instance(L.C_K, SP[f"Figur_{npl % 3}"], f"Mensch_{npl}", x, y, hz(x, y), rp.uniform(0, 6.28), rp.uniform(0.95, 1.05)); npl += 1
kq = R_COTHON + 6
for k in range(20):                                                   # auf dem Ringkai (Oberkante 3 m)
    a = rp.uniform(0, 6.28); NAT.instance(L.C_K, SP[f"Figur_{npl % 3}"], f"Mensch_{npl}", S["CAR_02"]["local_x_m"] + kq * math.cos(a), S["CAR_02"]["local_y_m"] + kq * math.sin(a), 3.0, a); npl += 1
print("Menschen:", npl)

# ------------------------------------------------------------------ Gelände & Meer (wie Stufe B)
verts, faces = [], []
for i in range(L.N):
    for j in range(L.N):
        verts.append((L.X0 + L.STEP * j, L.Y1 - L.STEP * i, float(L.DEM[i, j])))
for i in range(L.N - 1):
    for j in range(L.N - 1):
        k = i * L.N + j; faces.append((k, k + 1, k + L.N + 1, k + L.N))
me = bpy.data.meshes.new("Gelaende"); me.from_pydata(verts, [], faces); me.update()
for p in me.polygons: p.use_smooth = True
BODEN = os.path.join(L.ROOT, "tex", "boden_color.jpg")
NAT.bake_ground(L.DEM, L.STEP, B.ground_pads.mask, BODEN)            # Sand, Fels, Erde, trockenes Gras, Gras
NAT.terrain_uv(me, L.X0, L.Y1, L.STEP, L.N)
L.add("Gelaende", me, NAT.ground_material(BODEN))
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=11000)   # Meer bis an den Horizont
me = bpy.data.meshes.new("Meer"); bm.to_mesh(me); bm.free()
for v in me.vertices: v.co.z = -0.2
L.add("Meer", me, WATER)
NAT.horizon(L.C_K, L.add)                                             # Höhenzüge im Süden und Westen (schematisch)

# ------------------------------------------------------------------ Licht, Himmel, Kameras
import json
L_NOON = next(l for l in J["lighting_presets"] if l["id"] == "LIGHT_CAR_MEDITERRANEAN_NOON")
sun_d = bpy.data.lights.new("Sonne", "SUN"); sun_d.energy = L_NOON["sun_intensity_blender"]; sun_d.color = (1.0, 0.95, 0.9)
sun = bpy.data.objects.new("Sonne", sun_d); L.C_K.objects.link(sun)
el, az = math.radians(L_NOON["sun_elevation_deg"]), math.radians(L_NOON["sun_azimuth_deg"])
d = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
sun.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
wd = bpy.data.worlds.new("Himmel"); wd.use_nodes = True
bg = wd.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.55, 0.72, 0.85, 1.0); bg.inputs[1].default_value = 1.0
bpy.context.scene.world = wd

CAMS = []
for c in J["camera_presets"]:
    loc = list(c["location_local"])
    if c["id"] == "CAM_CAR_01_BYRSA_TO_HARBORS":
        loc[2] = max(loc[2], hz(loc[0], loc[1]) + S["CAR_01"]["height_m"] + 15.0)
    CAMS.append((c["id"], loc, c["target_local"], c["lens_mm"], False))
# Innenraum-Kameras (1,7 m Augenhöhe), Dächer werden beim Rendern ausgeblendet
ix, iy = th.w(0, -76); tx, ty = th.w(0, -20)
CAMS.append(("CAM_C_THERMEN_INNEN", [ix, iy, z0 + 1.7], [tx, ty, z0 + 2.5], 24, True))
hx0 = S["CAR_05"]["local_x_m"] - S["CAR_05"]["width_m"] / 2 + 28; hy0 = S["CAR_05"]["local_y_m"] - S["CAR_05"]["length_m"] / 2 + 28
f0 = Frame(hx0, hy0, 0, z0)
ix2, iy2 = f0.w(0, -22); tx2, ty2 = f0.w(0, 12)
tix, tiy = tf.w(0, -18); ttx, tty = tf.w(0, 12)
CAMS.append(("CAM_C_TEMPEL_INNEN", [tix, tiy, top + 1.9], [ttx, tty, top + 2.2], 24, True))
CAMS.append(("CAM_C_TOPHET_HOF", [ix2, iy2, z0 + 1.7], [tx2, ty2, z0 + 2.0], 24, True))
for cid, loc, tgt, lens, interior in CAMS:
    cd = bpy.data.cameras.new(cid); cd.lens = lens; cd.clip_end = 8000
    co = bpy.data.objects.new(cid, cd); co.location = loc; L.C_K.objects.link(co)
    co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
# Ansichten für den Browser-Viewer (Blender-Koordinaten, z oben): Kameras oben plus Hafen, Tempeleingang, Tophet-Stele
o = bpy.data.objects["CAR_05_Stele_Tanit_0"]; bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
sx, sy, sz = sum(v.x for v in bb) / 8, sum(v.y for v in bb) / 8, min(v.z for v in bb)
hx, hy = S["CAR_02"]["local_x_m"], S["CAR_02"]["local_y_m"]
dx0, dy0 = tf.w(0, -39); dx1, dy1 = tf.w(0, -25)
VIEWS = [(cid, loc, tgt) for cid, loc, tgt, lens, inn in CAMS] + [
    ("HAFEN", [hx + 260, hy - 260, 130], [hx, hy, 0]),
    ("AMPHI", [AX + 150, AY - 150, hz(AX, AY) + 90], [AX, AY, hz(AX, AY)]),
    ("TEMPELTUER", [dx0, dy0, top + 2.5], [dx1, dy1, top + 2.0]),
    ("STELE", [sx, sy - 2.2, sz + 1.0], [sx, sy, sz + 0.5])]
with open(os.path.join(L.ROOT, "modell", "ansichten_stufe_c.json"), "w") as fh:
    json.dump([{"id": i, "p": [round(float(v), 2) for v in p], "t": [round(float(v), 2) for v in t]} for i, p, t in VIEWS], fh, indent=1)

scn = bpy.context.scene
scn.camera = bpy.data.objects["CAM_CAR_03_OVERVIEW_CITY_SEA"]
scn.view_settings.view_transform = "AgX"
scn.render.engine = "CYCLES"; scn.cycles.device = "CPU"

# ------------------------------------------------------------------ Ausgabe
L.merge_objects()
if MODE == "build":
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "karthago_stufe_c.blend"))
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "karthago_stufe_c.glb"), export_format="GLB",
                              export_apply=False, export_yup=True, export_image_format="JPEG", export_image_quality=85)
    print("fertig:", OUT, "Objekte:", len(bpy.data.objects))
elif MODE == "render":
    os.makedirs(OUT, exist_ok=True)
    scn.cycles.samples = 24; scn.render.resolution_x = 1600; scn.render.resolution_y = 900
    for cid, loc, tgt, lens, interior in CAMS:
        roofs = [o for o in bpy.data.objects if "Dach" in o.name]
        for o in roofs: o.hide_render = interior
        scn.camera = bpy.data.objects[cid]
        scn.render.filepath = os.path.join(OUT, f"{cid}.png")
        bpy.ops.render.render(write_still=True)
        print("render:", cid)
