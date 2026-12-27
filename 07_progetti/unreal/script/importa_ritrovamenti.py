"""Porta in Unreal i ritrovamenti di Konver: mangianastri, 21 fogli (i documenti anche strappati) e le cinque forme della carta. lancia_editor.ps1 -Script importa_ritrovamenti.py"""
import unreal
from pathlib import Path
_p = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())).parent / "script"
exec((_p / "importa_oggetti.py").read_text(encoding="utf-8").split('SOLO = os.environ')[0].replace("__file__", "None")); ESITO = ESITO.with_name("importa_ritrovamenti.json"); RT = f"{G}/Ritrovamenti"; TR = RADICE / "03_texture/asset/ritrovamenti"; MI = unreal.MaterialEditingLibrary
_tex = tex
def tex(f, dove):      # i fogli si leggono da vicino: sempre a piena risoluzione
    q = _tex(f, dove); t = EAL.load_asset(q); t.set_editor_property("never_stream", True); EAL.save_loaded_asset(t, False); return q
def carta():
    for f in ("T_Carta_Dietro_BC", "T_Carta_N"): tex(TR / f"{f}.png", RT)
    m = nuovo("M_Carta", RT); m.set_editor_property("two_sided", True); m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED); m.set_editor_property("opacity_mask_clip_value", .5); CO = unreal.MaterialSamplerType.SAMPLERTYPE_COLOR
    a = E(m, "TextureSampleParameter2D", -1100, 0, parameter_name="Davanti", texture=EAL.load_asset(f"{RT}/T_Carta_Dietro_BC"), sampler_type=CO); b = E(m, "TextureSampleParameter2D", -1100, 300, parameter_name="Dietro", texture=EAL.load_asset(f"{RT}/T_Carta_Dietro_BC"), sampler_type=CO)
    s = E(m, "TwoSidedSign", -1100, 600); c = E(m, "Clamp", -900, 600); MEL.connect_material_expressions(s, "", c, ""); l = E(m, "LinearInterpolate", -600, 100)
    for x, o, k in ((b, "RGB", "A"), (a, "RGB", "B"), (c, "", "Alpha")): MEL.connect_material_expressions(x, o, l, k)
    v = E(m, "Constant", -600, 260, r=.72); u = E(m, "Multiply", -350, 100); MEL.connect_material_expressions(l, "", u, "A"); MEL.connect_material_expressions(v, "", u, "B"); MEL.connect_material_property(u, "", MP.MP_BASE_COLOR); MEL.connect_material_property(a, "A", MP.MP_OPACITY_MASK); MEL.connect_material_property(camp(m, f"{RT}/T_Carta_N", -1100, 800), "RGB", MP.MP_NORMAL); MEL.connect_material_property(E(m, "Constant", -600, 500, r=.88), "", MP.MP_ROUGHNESS); chiudi(m)
    for f in sorted((RADICE / "02_modelli/props/ritrovamenti").glob("SM_*.fbx")): modello(f, RT, m, False)
def fogli(quali):
    m = EAL.load_asset(f"{RT}/M_Carta"); AT = unreal.AssetToolsHelpers.get_asset_tools()
    for f in sorted(TR.glob(f"T_{quali}_*_BC.png")):
        tex(f, RT)
        if f.stem.endswith("_Dietro_BC"): continue
        n = "MI_" + f.stem[2:-3]; i = EAL.load_asset(f"{RT}/{n}") if EAL.does_asset_exist(f"{RT}/{n}") else AT.create_asset(n, RT, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); MI.set_material_instance_parent(i, m); MI.set_material_instance_texture_parameter_value(i, "Davanti", EAL.load_asset(f"{RT}/{f.stem}"))
        d = TR / (f.stem[:-3] + "_Dietro_BC.png")
        if d.exists(): tex(d, RT); MI.set_material_instance_texture_parameter_value(i, "Dietro", EAL.load_asset(f"{RT}/{d.stem}"))
        MI.update_material_instance(i); EAL.save_loaded_asset(i, False); esito.setdefault("fogli", []).append(n)
PASSI = [("Arriva il mangianastri", lambda: attrezzo("mangianastri")), ("Arriva la carta", carta)] + [(f"Arrivano i {q}", (lambda q=q: fogli(q))) for q in ("Foglietto", "Documento", "Giornale")] + [("Il mangianastri si monta", lambda: esito.update(montato=len(oggetto("mangianastri"))))]
exec((_p / "passi_editor.py").read_text(encoding="utf-8"))
