"""Il picchio per Unreal: SK_Picchio.fbx, le cinque clip A_Picchio_*.fbx, le tre texture e picchio.json con i punti di aggancio in centimetri.
Nel Blender aperto: exec con __file__. Parte da picchio_anim_v001.blend e salva la scena in centimetri a parte (picchio_unreal_v001.blend), mai sopra le animazioni.
ALTEZZA e' la misura nel gioco. In Blender guarda verso -Y; in Unreal arriva (x, -y, z), quindi guarda +Y: il gioco lo gira di -90 gradi."""
import bpy, os, json, numpy as np
from mathutils import Matrix
QUI=os.path.dirname(os.path.abspath(__file__)).replace("\\","/"); GIOCO=os.path.normpath(QUI+"/../../..").replace("\\","/")
MOD,TEX,ANI=GIOCO+"/02_modelli/personaggi/picchio",GIOCO+"/03_texture/asset/picchio",GIOCO+"/05_animazioni/clip/picchio"; ALTEZZA=45.
for d in(MOD,TEX,ANI): os.makedirs(d,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=QUI+"/picchio_anim_v001.blend"); W=bpy.context.window_manager.windows[0]; A=next(a for a in W.screen.areas if a.type=="VIEW_3D")
def solo(*obs):
    for o in bpy.context.scene.objects: o.select_set(False)
    for o in obs: o.hide_set(False); o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]
with bpy.context.temp_override(window=W,screen=W.screen,area=A,region=next(r for r in A.regions if r.type=="WINDOW")):
    if W.screen.is_animation_playing: bpy.ops.screen.animation_cancel(restore_frame=False)
    sc=bpy.context.scene; R=bpy.data.objects["SK_Picchio_Rig"]; M=bpy.data.objects["SK_Picchio"]; z=np.empty(len(M.data.vertices)*3); M.data.vertices.foreach_get("co",z); z=z.reshape(-1,3)[:,2]
    K=ALTEZZA/float(z.max()-z.min()); T=Matrix.Scale(K,4)
    M.data.transform(T); R.data.transform(T); M.matrix_parent_inverse=Matrix(); M.matrix_basis=Matrix(); R.matrix_world=Matrix(); R.name="Armature"; n=0          # "Armature": Unreal non ne fa un osso in piu'
    for a in bpy.data.actions:
        for la in a.layers:
            for st in la.strips:
                for cb in st.channelbags:
                    for fc in cb.fcurves:
                        if fc.data_path.endswith("location"):
                            for k in fc.keyframe_points: k.co.y*=K; k.handle_left.y*=K; k.handle_right.y*=K
                            n+=1
    m=M.data.materials[0]; m.name="Corpo"      # lo slot non si chiama come il materiale di Unreal
    sc.unit_settings.scale_length=.01; sc.render.fps=60
    base=dict(use_selection=True,axis_forward="-Y",axis_up="Z",apply_unit_scale=True,apply_scale_options="FBX_SCALE_NONE",add_leaf_bones=False,use_armature_deform_only=False,mesh_smooth_type="FACE",use_tspace=False,primary_bone_axis="Y",secondary_bone_axis="X")
    R.animation_data.action=None
    for b in R.pose.bones: b.matrix_basis=Matrix()
    solo(R,M); bpy.ops.export_scene.fbx(filepath=MOD+"/SK_Picchio.fbx",object_types={"ARMATURE","MESH"},bake_anim=False,**base)
    J=json.load(open(QUI+"/animazioni.json"))
    for nome,c in J["clip"].items():
        a=bpy.data.actions["A_Picchio_"+nome]; R.animation_data.action=a
        if a.slots: R.animation_data.action_slot=a.slots[0]
        sc.frame_start,sc.frame_end=0,c["fotogrammi"]; sc.frame_set(0); solo(R)
        bpy.ops.export_scene.fbx(filepath=f"{ANI}/A_Picchio_{nome}.fbx",object_types={"ARMATURE"},bake_anim=True,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,bake_anim_force_startend_keying=True,bake_anim_simplify_factor=0,**base)
    b=J["becco_al_colpo"]; d=dict(unita="centimetri, assi di Unreal prima del giro di -90 gradi (il picchio guarda +Y)",altezza=ALTEZZA,scala=K,tronco=-J["tronco_y"]*K,becco_al_colpo=[b[0]*K,-b[1]*K,b[2]*K],colpi_s=[22/60,36/60,50/60],strappo_s=79/60,clip={k:v["secondi"] for k,v in J["clip"].items()}); json.dump(d,open(MOD+"/picchio.json","w"),indent=1)
    def img(f,dati): i=bpy.data.images.load(f,check_existing=False); i.colorspace_settings.name="Non-Color"; p=np.empty(i.size[0]*i.size[1]*4,"f4"); i.pixels.foreach_get(p); l=i.size[0]; bpy.data.images.remove(i); return p.reshape(l,l,4)
    import shutil; shutil.copyfile(QUI+"/texture/T_Picchio_BaseColor.png",TEX+"/T_Picchio_BC.png"); shutil.copyfile(QUI+"/texture/T_Picchio_ORM.png",TEX+"/T_Picchio_ORM.png")
    p=img(QUI+"/texture/T_Picchio_Normal_GL.png",True); p[...,1]=1-p[...,1]; i=bpy.data.images.new("_n",p.shape[1],p.shape[0],alpha=False); i.colorspace_settings.name="Non-Color"; i.pixels.foreach_set(p.ravel()); i.filepath_raw=TEX+"/T_Picchio_N.png"; i.file_format="PNG"; i.save(); bpy.data.images.remove(i)
    bpy.ops.wm.save_as_mainfile(filepath=QUI+"/picchio_unreal_v001.blend"); R.animation_data.action=bpy.data.actions["A_Picchio_volo"]; sc.frame_start,sc.frame_end=0,79; r3=A.spaces.active.region_3d; r3.view_distance=95; r3.view_location=(0,2,22); A.spaces.active.clip_end=10000
result=dict(curve=n,**d)
