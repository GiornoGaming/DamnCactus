"""Crea (o rifa') il livello a blocchi grigi della prova della spina: materiale, suoni, mappa.
Si lancia nell'editor: UnrealEditor.exe DamnCactus.uproject -ExecutePythonScript=<questo file>
Usa solo forme del motore e suoni nostri: niente contenuti di terzi."""
import unreal
from pathlib import Path

RADICE = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
AUDIO = RADICE.parents[2] / "06_audio" / "segnaposto"
G = "/Game/DamnCactus"
MAPPA = f"{G}/Maps/L_ProvaSpina"
EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
strumenti = unreal.AssetToolsHelpers.get_asset_tools()

def materiale():
    p = f"{G}/Materiali/M_Blocco"
    if EAL.does_asset_exist(p):
        return EAL.load_asset(p)
    m = strumenti.create_asset("M_Blocco", f"{G}/Materiali", unreal.Material, unreal.MaterialFactoryNew())
    col = MEL.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -500, 0)
    col.set_editor_property("parameter_name", "Color")
    col.set_editor_property("default_value", unreal.LinearColor(0.5, 0.5, 0.5, 1))
    luce = MEL.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -500, 250)
    luce.set_editor_property("parameter_name", "Luce")
    luce.set_editor_property("default_value", 0.0)
    molt = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -250, 200)
    ruv = MEL.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -500, 400)
    ruv.set_editor_property("parameter_name", "Ruvido")
    ruv.set_editor_property("default_value", 0.65)
    MEL.connect_material_expressions(col, "", molt, "A")
    MEL.connect_material_expressions(luce, "", molt, "B")
    MEL.connect_material_property(col, "", unreal.MaterialProperty.MP_BASE_COLOR)
    MEL.connect_material_property(molt, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    MEL.connect_material_property(ruv, "", unreal.MaterialProperty.MP_ROUGHNESS)
    MEL.recompile_material(m)
    EAL.save_loaded_asset(m, False)
    return m

def tinta(m, nome, r, g, b):
    p = f"{G}/Materiali/MI_{nome}"
    i = EAL.load_asset(p) if EAL.does_asset_exist(p) else strumenti.create_asset(f"MI_{nome}", f"{G}/Materiali", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(i, m)
    MEL.set_material_instance_vector_parameter_value(i, "Color", unreal.LinearColor(r, g, b, 1))
    EAL.save_loaded_asset(i, False)
    return i

def suoni():
    lavori = []
    for f in sorted(AUDIO.glob("S_*.wav")):
        t = unreal.AssetImportTask()
        t.filename, t.destination_path, t.automated, t.replace_existing, t.save = str(f), f"{G}/Audio", True, True, True
        lavori.append(t)
    strumenti.import_asset_tasks(lavori)
    s = EAL.load_asset(f"{G}/Audio/S_tensione")
    s.set_editor_property("looping", True)
    EAL.save_loaded_asset(s, False)

def mappa(m):
    liv = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    att = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    if EAL.does_asset_exist(MAPPA):
        liv.load_level(MAPPA)
        for a in att.get_all_level_actors():
            if not isinstance(a, (unreal.WorldSettings, unreal.Brush)):
                att.destroy_actor(a)
    else:
        liv.new_level(MAPPA)

    def metti(cl, nome, pos=(0, 0, 0), rot=(0, 0, 0)):
        a = att.spawn_actor_from_class(cl, unreal.Vector(*pos), unreal.Rotator(roll=rot[0], pitch=rot[1], yaw=rot[2]))
        a.set_actor_label(nome)
        return a
    def forma(quale, nome, pos, scala, mat, rot=(0, 0, 0)):
        a = metti(unreal.StaticMeshActor, nome, pos, rot)
        c = a.static_mesh_component
        c.set_static_mesh(EAL.load_asset(f"/Engine/BasicShapes/{quale}"))
        c.set_material(0, mat)
        a.set_actor_scale3d(unreal.Vector(*scala))
        a.set_folder_path("Blocchi")
        return a

    sabbia = tinta(m, "Sabbia", 0.62, 0.36, 0.16)
    duna = tinta(m, "Duna", 0.58, 0.33, 0.15)
    verde = tinta(m, "Lontano", 0.16, 0.26, 0.20)
    scatola = tinta(m, "Scatola", 0.75, 0.22, 0.04)
    grigio = tinta(m, "Grigio", 0.25, 0.25, 0.26)

    sole = metti(unreal.DirectionalLight, "Sole", (0, 0, 800), (0, -42, 35))
    cs = sole.light_component
    cs.set_mobility(unreal.ComponentMobility.MOVABLE)
    cs.set_intensity(5.5)
    cs.set_editor_property("atmosphere_sun_light", True)
    metti(unreal.SkyAtmosphere, "Atmosfera")
    cielo = metti(unreal.SkyLight, "Cielo")
    cielo.light_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    cielo.light_component.set_editor_property("real_time_capture", True)
    neb = metti(unreal.ExponentialHeightFog, "Foschia")
    neb.component.set_editor_property("fog_density", 0.004)
    pp = metti(unreal.PostProcessVolume, "Esposizione")
    pp.set_editor_property("unbound", True)
    s = pp.get_editor_property("settings")
    for k, v in (("auto_exposure_min_brightness", 1.0), ("auto_exposure_max_brightness", 1.0)):
        s.set_editor_property("override_" + k, True)
        s.set_editor_property(k, v)
    pp.set_editor_property("settings", s)

    forma("Cube", "Sabbia", (0, 0, -50), (4000, 4000, 1), sabbia)
    for i, (x, y, sx, sy, sz) in enumerate(((5200, -2600, 40, 60, 7), (6800, 2200, 50, 80, 9), (-3800, 4200, 45, 45, 6), (2400, -5200, 60, 35, 8), (-5200, -2800, 55, 60, 8))):
        forma("Sphere", f"Duna_{i + 1}", (x, y, -80), (sx, sy, sz), duna)
    # una sagoma all'orizzonte e una scatola: servono solo a dare la scala
    forma("Cylinder", "Lontano_tronco", (15000, 5200, 1900), (13, 13, 38), verde)
    forma("Sphere", "Lontano_cima", (15000, 5200, 3800), (13, 13, 13), verde)
    for lato, z in ((-1, 1500), (1, 1900)):
        forma("Cylinder", f"Lontano_braccio_{lato}", (15000, 5200 + lato * 1500, z + 700), (7, 7, 14), verde)
        forma("Sphere", f"Lontano_punta_{lato}", (15000, 5200 + lato * 1500, z + 1400), (7, 7, 7), verde)
        forma("Cylinder", f"Lontano_gomito_{lato}", (15000, 5200 + lato * 850, z), (7, 7, 14), verde, (90, 0, 0))
    forma("Cube", "Scatola", (1150, -620, 95), (0.8, 1.0, 1.9), scatola, (0, 0, 24))
    forma("Cube", "Scatola_vetro", (1112, -636, 115), (0.06, 0.7, 1.1), grigio, (0, 0, 24))

    cactus = unreal.load_class(None, "/Script/DamnCactus.CactusProva")
    for i, (x, y, rami, gr, giro) in enumerate(((340, 0, 3, 1.25, 180), (800, 400, 3, 1.5, 200), (1130, -210, 4, 1.75, 170))):
        c = metti(cactus, f"Cactus_{i + 1}", (x, y, 0), (0, 0, giro))
        c.set_editor_property("rami", rami)
        c.set_editor_property("grandezza", gr)
        c.set_editor_property("seme", 11 + i)
        c.set_folder_path("Cactus")
    metti(unreal.PlayerStart, "Partenza", (0, 0, 100))
    liv.save_current_level()
    unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).set_level_viewport_camera_info(unreal.Vector(-160, -60, 170), unreal.Rotator(pitch=-9, yaw=8, roll=0))

suoni()
mappa(materiale())
EAL.save_directory(G, False, True)
unreal.log("PROTOTIPO PRONTO")
