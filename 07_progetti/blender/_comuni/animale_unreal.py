"""Un animale per Unreal: SK_<Nome>.fbx, le clip A_<Nome>_*.fbx, le tre texture (BC, ORM, N DirectX) e <nome>.json con misure e velocita' in centimetri.
blender -b --factory-startup -P animale_unreal.py -- <cartella> <Nome> <centimetri per unita' del modello>
Parte da <cartella>/<cartella>_anim_v001.blend e animazioni.json; la scena in centimetri va a parte (<cartella>_unreal_v001.blend). In Blender guarda verso -Y, in Unreal arriva a +Y."""
import bpy, os, sys, json, shutil, numpy as np
from mathutils import Matrix
C,NOME,K=sys.argv[sys.argv.index("--")+1:][:3]; K=float(K); QUI=os.path.dirname(os.path.abspath(__file__)).replace("\\","/"); L=os.path.normpath(QUI+"/../"+C).replace("\\","/"); G=os.path.normpath(QUI+"/../../..").replace("\\","/")
MOD,TEX,ANI=f"{G}/02_modelli/personaggi/{C}",f"{G}/03_texture/asset/{C}",f"{G}/05_animazioni/clip/{C}"
for d in(MOD,TEX,ANI): os.makedirs(d,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=f"{L}/{C}_anim_v001.blend"); sc=bpy.context.scene; R=bpy.data.objects[f"SK_{NOME}_Rig"]; M=bpy.data.objects[f"SK_{NOME}"]; T=Matrix.Scale(K,4)
def solo(*obs):
    for o in sc.objects: o.select_set(False)
    for o in obs: o.hide_set(False); o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]
R.animation_data.action=None
for b in R.pose.bones: b.matrix_basis=Matrix()
M.data.transform(T); R.data.transform(T); M.matrix_parent_inverse=Matrix(); M.matrix_basis=Matrix(); R.matrix_world=Matrix(); R.name="Armature"      # "Armature": Unreal non ne fa un osso in piu'
for a in bpy.data.actions:
    for la in a.layers:
        for st in la.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    if fc.data_path.endswith("location"):
                        for k in fc.keyframe_points: k.co.y*=K; k.handle_left.y*=K; k.handle_right.y*=K
for i,m in enumerate(M.data.materials): m.name="Corpo" if i==0 else f"Corpo{i}"
sc.unit_settings.scale_length=.01; sc.render.fps=60
base=dict(use_selection=True,axis_forward="-Y",axis_up="Z",apply_unit_scale=True,apply_scale_options="FBX_SCALE_NONE",add_leaf_bones=False,use_armature_deform_only=False,mesh_smooth_type="FACE",use_tspace=False,primary_bone_axis="Y",secondary_bone_axis="X")
solo(R,M); bpy.ops.export_scene.fbx(filepath=f"{MOD}/SK_{NOME}.fbx",object_types={"ARMATURE","MESH"},bake_anim=False,**base)
J=json.load(open(L+"/animazioni.json")); P=np.empty(len(M.data.vertices)*3); M.data.vertices.foreach_get("co",P); P=P.reshape(-1,3); d=dict(unita="centimetri, guarda +Y in Unreal prima del giro di -90 gradi",scala=K,misure=[(P.max(0)-P.min(0)).round(2).tolist()],triangoli=sum(len(p.vertices)-2 for p in M.data.polygons),ossa=len(R.data.bones),clip={})
for n,c in J["clip"].items():
    a=bpy.data.actions[f"A_{NOME}_{n}"]; R.animation_data.action=a; R.animation_data.action_slot=a.slots[0]; sc.frame_start,sc.frame_end=0,c["fotogrammi"]; sc.frame_set(0); solo(R)
    bpy.ops.export_scene.fbx(filepath=f"{ANI}/A_{NOME}_{n}.fbx",object_types={"ARMATURE"},bake_anim=True,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,bake_anim_force_startend_keying=True,bake_anim_simplify_factor=0,**base)
    e={k:v for k,v in c.items() if k in("secondi","ciclo") or k.endswith("_s")}
    if "velocita" in c: e["velocita_cm_s"]=round(c["velocita"]*K,2)
    if "passi_v" in c: e["passi_cm_s"]=[round(x*K,3) for x in c["passi_v"]]
    d["clip"][n]=e
json.dump(d,open(f"{MOD}/{C}.json","w"),indent=1)
bpy.ops.wm.save_as_mainfile(filepath=f"{L}/{C}_unreal_v001.blend")
for s,t in(("BaseColor","BC"),("ORM","ORM")): shutil.copyfile(f"{L}/texture/T_{NOME}_{s}.png",f"{TEX}/T_{NOME}_{t}.png")
for x in("Pezzi_BC","Pezzi_ORM","Pelo"):
    if os.path.exists(f"{L}/texture/T_{NOME}_{x}.png"): shutil.copyfile(f"{L}/texture/T_{NOME}_{x}.png",f"{TEX}/T_{NOME}_{x}.png")      # i pezzetti a colore unico
i=bpy.data.images.load(f"{L}/texture/T_{NOME}_Normal_GL.png",check_existing=False); i.colorspace_settings.name="Non-Color"; w,h=i.size; p=np.empty(w*h*4,"f4"); i.pixels.foreach_get(p); p=p.reshape(h,w,4); p[...,1]=1-p[...,1]
o=bpy.data.images.new("_n",w,h,alpha=False); o.colorspace_settings.name="Non-Color"; o.pixels.foreach_set(p.ravel()); o.filepath_raw=f"{TEX}/T_{NOME}_N.png"; o.file_format="PNG"; o.save()
print("PRONTO",json.dumps(d))
