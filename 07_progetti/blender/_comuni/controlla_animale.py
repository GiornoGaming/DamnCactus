"""Reimporta gli FBX di un animale e li confronta con <cartella>_unreal_v001.blend: misure, ossa, pose in tre fotogrammi per clip. blender -b --factory-startup -P controlla_animale.py -- <cartella> <Nome>"""
import bpy, json, os, sys, numpy as np
C,NOME=sys.argv[sys.argv.index("--")+1:][:2]; Q=os.path.dirname(os.path.abspath(__file__)).replace("\\","/"); G=os.path.normpath(Q+"/../../.."); out={}; ANI=json.load(open(f"{G}/02_modelli/personaggi/{C}/{C}.json"))["clip"]
def ossa(R,k): W=R.matrix_world; return {b.name:[np.array(W @ b.matrix.translation)*k,np.array((W.to_3x3() @ b.matrix.to_3x3()).normalized())] for b in R.pose.bones}
bpy.ops.wm.open_mainfile(filepath=f"{Q}/../{C}/{C}_unreal_v001.blend"); R=bpy.data.objects["Armature"]; att={}; FR={}; me=bpy.data.objects[f"SK_{NOME}"].data; p0=np.array([v.co[:] for v in me.vertices])
for c,v in ANI.items():
    n=round(v["secondi"]*60); FR[c]=(0,n//3,2*n//3,n); a=bpy.data.actions[f"A_{NOME}_{c}"]; R.animation_data.action=a; R.animation_data.action_slot=a.slots[0]
    for f in FR[c]: bpy.context.scene.frame_set(f); bpy.context.view_layer.update(); att[c,f]=ossa(R,1)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps=60; bpy.ops.import_scene.fbx(filepath=f"{G}/02_modelli/personaggi/{C}/SK_{NOME}.fbx"); R=next(o for o in bpy.data.objects if o.type=="ARMATURE"); M=next(o for o in bpy.data.objects if o.type=="MESH")
p=np.array([M.matrix_world @ v.co for v in M.data.vertices])*100; out["scarto_misure_cm"]=round(float(max(np.abs(p.min(0)-p0.min(0)).max(),np.abs(p.max(0)-p0.max(0)).max())),4); out["ossa"]=len(R.data.bones); out["radice"]=[b.name for b in R.data.bones if not b.parent]
for c,ff in FR.items():
    pr=set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=f"{G}/05_animazioni/clip/{C}/A_{NOME}_{c}.fbx"); r2=next(o for o in bpy.data.objects if o not in pr and o.type=="ARMATURE"); k0=r2.animation_data.action.frame_range[0]; dp=dg=0
    for f in ff:
        bpy.context.scene.frame_set(int(round(f+k0))); bpy.context.view_layer.update(); z=ossa(r2,100)
        for n,(t,r) in att[c,f].items(): dp=max(dp,float(np.linalg.norm(z[n][0]-t))); dg=max(dg,float(np.degrees(np.arccos(np.clip((np.trace(z[n][1].T@r)-1)/2,-1,1)))))
    out[c]=[r2.animation_data.action.frame_range[1]-k0,round(dp,3),round(dg,2)]
print("ESITO "+json.dumps(out))
