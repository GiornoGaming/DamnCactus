"""Estrae in FBX le attese recitate dal Game Animation Sample di Epic (solo in locale: licenza Epic, non si ridistribuiscono). Si lancia nel progetto GameAnimationSample:
UnrealEditor-Cmd.exe GameAnimationSample.uproject -run=pythonscript -script=esporta_attese_gas.py"""
import unreal
O=(__import__("os").path.abspath(__file__).replace("\\","/").split("07_progetti")[0]+"05_animazioni/mocap/gas/"); B="/Game/Characters/UEFN_Mannequin/Animations/Idle/"
NOMI=["M_Relaxed_Stand_Idle_Loop","M_Neutral_Stand_Idle_Loop"]+[f"M_Relaxed_Stand_Idle_Break_v{i:02d}" for i in range(1,13)]+[f"M_Neutral_Stand_Idle_Break_v{i:02d}" for i in range(1,7)]
for n in NOMI:
    a=unreal.load_asset(B+n)
    if not a: unreal.log_warning("MANCA "+n); continue
    t=unreal.AssetExportTask(); t.object=a; t.filename=O+n+".fbx"; t.automated=True; t.prompt=False; t.replace_identical=True
    o=unreal.FbxExportOption(); o.set_editor_property("export_preview_mesh",False); t.options=o; t.exporter=unreal.AnimSequenceExporterFBX()
    unreal.log(f"ESPORTATO {n} {unreal.Exporter.run_asset_export_task(t)} {a.get_play_length():.2f}s")
