"""Come si montano e si muovono attrezzi, macchinetta e cactus in Unreal: legge parti.json e posizioni_*.json. Lo usano importa_oggetti.py e vetrina.py (dopo importa_cactus_mano.py, da cui prende RADICE, G, EAL...).
Dal Blender all'Unreal la Y cambia segno: una rotazione attorno a X o Z cambia verso, attorno a Y no."""
import math
PROPS = RADICE / "02_modelli/props"; OG = f"{G}/Oggetti"
ATTREZZI = ["cannuccia", "borraccia", "pinzette", "coltellino", "sega", "pettine", "nastro", "pinza", "rullo", "rasoio", "epilatore", "aspiraspine", "aspiraspine_bocca", "decespugliatore", "motosega", "sacchetto", "setaccio", "rastrello"]
RECIPIENTI = ["secchio", "tanica", "cisterna"]
ALTRI = ["macchinetta", "mangianastri"] + RECIPIENTI
_M = {n.replace("_", ""): getattr(unreal.MotoPezzo, n) for n in dir(unreal.MotoPezzo) if n.isupper()}; VV, GI = _M["VAEVIENE"], _M["GIRA"]
# pezzo: (moto, asse in Unreal, gradi in Unreal o gradi al secondo, corsa in cm, tempi)
MOTI = {"SM_Secchio_Manico": (VV, "X", 128, None, None), "SM_Tanica_Tappo": (VV, (-.4032, .0250, .9148), -50, (-3.02, .19, 6.86), None), "SM_Cisterna_Volantino": (GI, "Z", 45, None, None), "SM_Cisterna_Manopola": (VV, "Z", -90, None, None),
 "SM_AspiraspineBocca_Canna": (VV, None, 0, (0, 0, 20), None), "SM_AspiraspineBocca_Leva": (VV, "X", 7, None, None), "SM_AspiraspineBocca_Lancetta": (VV, "Z", -260, None, None),
 "SM_Coltellino_Lama": (VV, "Y", 180, None, None), "SM_Decespugliatore_Testina": (GI, (0, -.77, .64), 1500, None, None), "SM_Decespugliatore_Grilletto": (VV, "X", 6, None, None), "SM_Decespugliatore_Maniglia": (VV, None, 0, (0, 16, 0), (.02, .06, .08, .16)),
 "SM_Epilatore_Testina": (GI, "X", 900, None, None), "SM_Motosega_Grilletto": (VV, "Y", 8, None, None), "SM_Pinza_BraccioDx": (VV, "Y", -3.4, None, None), "SM_Pinza_BraccioSx": (VV, "Y", 3.4, None, None), "SM_Pinzette_BraccioDx": (VV, "Y", -2.4, None, None), "SM_Pinzette_BraccioSx": (VV, "Y", 2.4, None, None), "SM_Rullo_Rullo": (GI, "X", 200, None, None),
 "SM_Mangianastri_BobinaSx": (GI, "Z", 110, None, None), "SM_Mangianastri_BobinaDx": (GI, "Z", 70, None, None), "SM_Mangianastri_Play": (VV, "X", -4, None, (.02, .04, .94, .97)),
 "SM_Macchinetta_Gancio": (VV, "X", 75, None, (.10, .20, .86, .95)), "SM_Macchinetta_Sportello": (VV, "Z", 100, None, (.24, .44, .62, .82)), "SM_Macchinetta_Sportellino": (VV, "X", 55, None, (.02, .08, .88, .98)), "SM_Macchinetta_Rullo1": (GI, "X", 18, None, None), "SM_Macchinetta_Rullo2": (GI, "X", 60, None, None), "SM_Macchinetta_Rullo3": (GI, "X", 200, None, None), **{f"SM_Macchinetta_Rullo{i}": (GI, "X", 60 * (i - 2), None, None) for i in (4, 5, 6, 7)}, "SM_Macchinetta_Manovella": (GI, "X", 120, None, None)}
ASSI = {"X": (1, 0, 0), "Y": (0, 1, 0), "Z": (0, 0, 1)}
def cart(n): return {"SM_Sega": "sega"}.get(n) or max((c for c in ATTREZZI + ALTRI if n.lower().startswith("sm_" + c.replace("_", ""))), key=len)
def mesh(n): return EAL.load_asset(f"{OG}/{cart(n)}/{n}")
def tr(p, q=(0, 0, 0, 1), s=1.0): s = s if isinstance(s, (tuple, list)) else (s, s, s); return unreal.Transform(unreal.Vector(*map(float, p)), unreal.Quat(*map(float, q)).rotator(), unreal.Vector(*map(float, s)))
def oggetto(c):
    """Pezzi di un attrezzo o della macchinetta per l'attore Montato."""
    f = PROPS / c / "parti.json"
    if not f.exists(): P = {p.stem: {} for p in sorted((PROPS / c).glob("SM_*.fbx"))}
    else: P = json.loads(f.read_text(encoding="utf-8"))["pezzi"]
    nomi, out = [], []
    for n, d in P.items():
        if n == "SM_Motosega_Catena": continue            # al suo posto le maglie che scorrono
        z = unreal.PezzoMontato(); m = mesh(d.get("usa", n)); assert m, n; z.set_editor_property("mesh", m); z.set_editor_property("padre", nomi.index(d["padre"]) if d.get("padre") else -1); z.set_editor_property("posto", tr(d.get("posizione_cm", (0, 0, 0)), d.get("quaternione_xyzw", (0, 0, 0, 1)), d.get("scala", 1.0)))
        if n in MOTI:
            mo, a, g, co, t = MOTI[n]; z.set_editor_property("moto", mo); a = ASSI.get(a, a) if a else (0, 0, 1); z.set_editor_property("asse", unreal.Vector(*map(float, a))); z.set_editor_property("gradi", float(g))
            if co: z.set_editor_property("corsa", unreal.Vector(*map(float, co)))
            if t: z.set_editor_property("tempi", unreal.Vector4(*t))
        nomi.append(n); out.append(z)
    return out
def catena(a):
    a.set_editor_property("maglie", [EAL.load_asset(f"{OG}/motosega/SM_Motosega_Maglia{i}") for i in (1, 2, 3, 4)]); a.set_editor_property("giro_catena", unreal.Vector4(4.02, 38.6, 65.4, -1.15)); a.set_editor_property("quante_maglie", 56); a.set_editor_property("velocita_catena", 160.0)
# quanti gesti dura ogni cosa (00_design/economia.py); la borraccia non si rompe
USI = {"cannuccia": 1, "coltellino": 25, "borraccia": 250, "pinzette": 250, "pettine": 170, "sega": 15, "nastro": 170, "pinza": 125, "rullo": 100, "rasoio": 100, "motosega": 20, "epilatore": 100, "decespugliatore": 85, "aspiraspine": 65, "sacchetto": 200, "setaccio": 200, "rastrello": 200}
def merci():
    """I diciassette posti della vetrina, da posti.json (lo scrive vetrina_piena.py in Blender)."""
    out = []
    for d in json.loads((PROPS / "macchinetta/posti.json").read_text(encoding="utf-8")):
        x, z, p = d["posto_mm"]; m = unreal.Merce(); n = max(1, min(11, round(1 + 10 * math.log(USI[d["oggetto"]]) / math.log(250))))
        for k, v in (("oggetto", d["oggetto"]), ("nome", d["nome"]), ("prezzo", d["prezzo"]), ("libera", d["libero"]), ("tacche", n), ("dove", unreal.Vector(x / 10, z / 10, p / 10)), ("posto", tr(d["posizione_cm"], d["quaternione_xyzw"], d["scala"])), ("pezzi", oggetto(d["oggetto"]))): m.set_editor_property(k, v)
        out.append(m)
    return out
# ---------- cactus
def qm(a, b): x, y, z, w = a; X, Y, Z, W = b; return (w*X+x*W+y*Z-z*Y, w*Y-x*Z+y*W+z*X, w*Z+x*Y-y*X+z*W, w*W-x*X-y*Y-z*Z)
def qv(q, v): x, y, z, w = q; t = (2*(y*v[2]-z*v[1]), 2*(z*v[0]-x*v[2]), 2*(x*v[1]-y*v[0])); return (v[0]+w*t[0]+y*t[2]-z*t[1], v[1]+w*t[1]+z*t[0]-x*t[2], v[2]+w*t[2]+x*t[1]-y*t[0])
def verso(d, giro):
    l = math.sqrt(sum(x*x for x in d)); d = [x/l for x in d]; w = 1 + d[2]; q = (-d[1], d[0], 0, w) if w > 1e-5 else (1, 0, 0, 0); n = math.sqrt(sum(x*x for x in q)); return qm(tuple(x/n for x in q), (0, 0, math.sin(giro/2), math.cos(giro/2)))
FAMIGLIE = {"fico": ("Fico", "SM_Fico_", "spine", "coperte", "SM_SpinaFico_"), "cholla": ("Cholla", "SM_Cholla_", "ciuffi", "coperti", "SM_Ciuffo_"), "saguaro": ("Saguaro", "SM_Saguaro_", "ciuffi", "coperti", "SM_Ciuffo12_")}
def pianta(fam, quale):
    """(pezzi, gruppi, spine) di una pianta gia' montata, in centimetri e assi di Unreal."""
    D, pre, voce, cop, sp = FAMIGLIE[fam]; d = json.loads((PROPS / f"cactus/posizioni_{fam}.json").read_text(encoding="utf-8")); pz = []; gr = {0: [], 1: [], 2: []}
    for x in d["piante"][quale]:
        w, a, b, c = x["quaternione"]; q = (-a, b, -c, w); p = (x["posizione"][0]*100, -x["posizione"][1]*100, x["posizione"][2]*100); s = x["scala"]; z = unreal.PezzoMontato(); z.set_editor_property("mesh", EAL.load_asset(f"{G}/{D}/{pre}{x['tipo']}")); z.set_editor_property("posto", tr(p, q, s)); pz.append(z)
        for i, y in enumerate(d[voce][x["tipo"]]):
            if i in x[cop]: continue
            v = qv(q, (y["base"][0]*100*s, -y["base"][1]*100*s, y["base"][2]*100*s)); dd = qv(q, (y["dir"][0], -y["dir"][1], y["dir"][2])); g = y["lunga"]/.1; l = .80+.45*g; gr[y["tipo"]].append(tr([p[k]+v[k] for k in range(3)], verso(dd, y["giro"]), (l, l, g) if fam == "fico" else g * (s if fam == "saguaro" else 1)))
    G_ = []
    for t, L in gr.items(): z = unreal.GruppoMontato(); z.set_editor_property("mesh", EAL.load_asset(f"{G}/{D}/{sp}{'ABC'[t]}")); z.set_editor_property("posti", L); G_.append(z)
    return pz, G_, sum(map(len, gr.values()))
