"""Prove di lettura dell'interno: stessa vetrina, cambiano fondo, spirali e luce. Non salva nulla nel .blend ne' posti.json. blender macchinetta_v004_uv.blend -P prove_interno.py   -> controlli_bozza/interno_*.png"""
import os, sys
_q = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); _s = open(_q + "/vetrina_piena.py", encoding="utf-8").read().replace('json.dump(esito, open(C + "/posti.json"', 'json.dump(esito, open(C + "/controlli_bozza/_posti_prova.json"').split("def vai():")[0]
exec(compile(_s, "vetrina_piena.py", "exec")); sys.argv.append("bozza"); os.makedirs(C + "/controlli_bozza", exist_ok=True)
def smalto(n, col, ruv=.6, met=0, macchie=.25):      # colore piatto con un po' di usura, solo per la prova
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; b = next(x for x in t.nodes if x.type == "BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value = ruv; b.inputs["Metallic"].default_value = met
    k = t.nodes.new("ShaderNodeTexNoise"); k.inputs["Scale"].default_value = 7; k.inputs["Detail"].default_value = 8; r = t.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .35, .62
    r.color_ramp.elements[0].color = (*[c * (1 - macchie) for c in col], 1); r.color_ramp.elements[1].color = (*col, 1); t.links.new(k.outputs[0], r.inputs[0]); t.links.new(r.outputs[0], b.inputs["Base Color"]); return m
def veste(n, m):
    o = bpy.data.objects[n]; o.data.materials.clear(); o.data.materials.append(m); o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons)); o.data.update()
def vai():
    try:
        ns = passi._ns(C, BOZZA=False); passi._aperto(ns, "uv"); passi._es(ns, "rendi.py"); ns["tutte"] = lambda o: None; passi._es(ns, "materiale.py"); scena(); vista = ("vetrina_menu", (.0, -1.95, 1.262), (.0, -.434, 1.262), 30.5, (1920, 1080))
        scatta = lambda n: foto(n, *vista[1:]); scatta("interno_0_adesso")
        for o in bpy.data.objects:
            if o.name.startswith("spirale"): o.matrix_world = Matrix.Translation((0, .055, 0)) @ o.matrix_world      # dietro all'oggetto
            if o.type == "LIGHT" and o.name.startswith("L"): o.data.color = (1, .87, .70)
        veste("spirale", smalto("SpiraleScura", (.045, .035, .03), .7, .2))
        for n, fondo, piano in (("1_scuro", (.022, .017, .015), (.05, .036, .028)), ("2_petrolio", (.05, .15, .15), (.035, .085, .085)), ("3_crema", (.50, .42, .29), (.30, .235, .15))):
            veste("interno", smalto("F" + n, fondo)); veste("ripiani", smalto("R" + n, piano)); veste("divisori", smalto("D" + n, piano)); scatta("interno_" + n)
        e = {"ok": True}
    except Exception: e = {"errore": traceback.format_exc()}
    json.dump(e, open(C + "/_esito.json", "w"), indent=1)
bpy.app.timers.register(vai, first_interval=1.5)
