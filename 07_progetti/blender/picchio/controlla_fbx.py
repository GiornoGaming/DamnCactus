"""Reimporta gli FBX in una scena vuota e li confronta con picchio_unreal_v001.blend: misure, ossa e pose. blender -b --python
Le clip si confrontano osso per osso in assoluto (testa e punta): un FBX con le sole ossa non porta la posa di riposo."""
import bpy, json, os, numpy as np
Q=os.path.dirname(os.path.abspath(__file__)).replace("\\","/"); G=os.path.normpath(Q+"/../../.."); out={}
def ossa(R,k): W=R.matrix_world; return {b.name:[np.array(W @ b.matrix.translation)*k,np.array((W.to_3x3() @ b.matrix.to_3x3()).normalized())] for b in R.pose.bones}
FR={"volo":(0,7,30,65,80),"posa":(0,14,31,56),"attesa":(0,60,110,180),"beccata":(0,22,50,79,108),"decollo":(0,16,30,44)}
bpy.ops.wm.open_mainfile(filepath=Q+"/picchio_unreal_v001.blend"); R=bpy.data.objects["Armature"]; att={}
for c,ff in FR.items():
    a=bpy.data.actions["A_Picchio_"+c]; R.animation_data.action=a; R.animation_data.action_slot=a.slots[0]
    for f in ff: bpy.context.scene.frame_set(f); bpy.context.view_layer.update(); att[c,f]=ossa(R,1)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps=60; bpy.ops.import_scene.fbx(filepath=G+"/02_modelli/personaggi/picchio/SK_Picchio.fbx"); R=next(o for o in bpy.data.objects if o.type=="ARMATURE"); M=next(o for o in bpy.data.objects if o.type=="MESH")
p=np.array([M.matrix_world @ v.co for v in M.data.vertices]); out["misure_cm"]=[(p.min(0)*100).round(2).tolist(),(p.max(0)*100).round(2).tolist()]; out["ossa"]=len(R.data.bones); out["radice"]=[b.name for b in R.data.bones if not b.parent]; out["tri"]=sum(len(x.vertices)-2 for x in M.data.polygons)
for c,ff in FR.items():
    pr=set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=G+f"/05_animazioni/clip/picchio/A_Picchio_{c}.fbx"); r2=next(o for o in bpy.data.objects if o not in pr and o.type=="ARMATURE"); k0=r2.animation_data.action.frame_range[0]; dp=dg=0
    for f in ff:
        bpy.context.scene.frame_set(int(round(f+k0))); bpy.context.view_layer.update(); z=ossa(r2,100)
        for n,(t,r) in att[c,f].items(): dp=max(dp,float(np.linalg.norm(z[n][0]-t))); dg=max(dg,float(np.degrees(np.arccos(np.clip((np.trace(z[n][1].T@r)-1)/2,-1,1)))))
    out[c]={"fotogrammi":r2.animation_data.action.frame_range[1]-k0,"scarto_cm":round(dp,4),"scarto_gradi":round(dg,3)}
print("ESITO "+json.dumps(out))
