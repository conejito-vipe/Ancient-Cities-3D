// ---- Petra: additions to the shared viewer (inserted by tools/build_site.py, config key "extra")
// People in Nabataean dress (tools/figures/ via asien/petra/skripte/nabataer.py); positions from platziere_menschen.py (figuren.json)
// All colours, skin tones and dress types are assumptions, see daten/trachten.md.
window.AC_FIG_PACKS = { walker: "nabataer_walker", people: "nabataer_people" };
window.AC_AVATAR = { cloth: 0xb9a57d, cloth2: 0x8c4a32, skin: [0.66, 0.50, 0.38] };
window.AC_FIG_COLORS = { cloth: [0xcdbd98, 0xb9a57d, 0x9c8460, 0x7d684a, 0xd8cfb8, 0xa3532f, 0x5d7186, 0x6d5a3c, 0xe2d8c0],
  cl2: [0x8c4a32, 0x6b5338, 0xb8a47c, 0x3f4f66, 0xe6ddc9, 0x7a3b34, 0x594433],
  skin: [[.66, .50, .38], [.58, .44, .33], [.74, .58, .45], [.52, .39, .30]], hair: [[1, 1, 1], [.7, .7, .7], [1.3, 1.2, 1.15]] };
fetch("figuren.json").then(r => r.json()).then(d => { window.AC_FIG_DATA = { inst: d.inst, ways: d.ways }; if (window.AC_FIG && AC_FIG.avatarTick && !AC_FIG.ready) AC_FIG.populate(d.inst, d.ways); });
