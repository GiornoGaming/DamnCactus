"""Un passo nel Blender aperto a schermo: blender [file.blend] --python a_schermo.py -- <passo> [bozza]. L'esito va in _esito.json; la finestra resta aperta."""
import sys, os, json, bpy, traceback
C = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); sys.path.insert(0, os.path.abspath(C + "/../../../../_tools/forme_dure")); import passi
arg = sys.argv[sys.argv.index("--") + 1:]
def vai():
    try: r = {a: passi.esegui(a, C, bozza="bozza" in arg) for a in arg if a != "bozza"}
    except Exception: r = {"errore": traceback.format_exc()}
    json.dump(r, open(C + "/_esito.json", "w", encoding="utf-8"), indent=1, default=str)
bpy.app.timers.register(vai, first_interval=1.5)
