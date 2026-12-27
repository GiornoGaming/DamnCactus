"""Legge le catture (FBX) e ne salva i movimenti delle ossa a 60 al secondo: 05_animazioni/mocap/<nome>.npz con M [fotogrammi, ossa, 4, 4] nel mondo, in metri, davanti -Y.
blender -b --factory-startup -P leggi_mocap.py -- file.fbx ..."""
import bpy,sys,os,numpy as np
from mathutils import Matrix
G=(__import__("os").path.abspath(__file__).replace("\\","/").split("07_progetti")[0]+"05_animazioni/mocap/npz/"); os.makedirs(G,exist_ok=True)
for f in sys.argv[sys.argv.index("--")+1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f); a=next(o for o in bpy.data.objects if o.type=="ARMATURE"); sc=bpy.context.scene; r=a.animation_data.action.frame_range; fps=sc.render.fps/sc.render.fps_base; n=int(round((r[1]-r[0])/fps*60)); B=[b.name for b in a.pose.bones]; M=np.empty((n+1,len(B),4,4),"f4")
    for k in range(n+1):
        t=r[0]+k*fps/60; sc.frame_set(int(t),subframe=t-int(t)); W=a.matrix_world
        for i,b in enumerate(a.pose.bones): M[k,i]=np.array(W @ b.matrix)
    s=np.linalg.norm(M[:,:,:3,0],axis=-1,keepdims=True)[...,None]; M[:,:,:3,:3]/=s; q=os.path.splitext(os.path.basename(f))[0]
    np.savez_compressed(G+q+".npz",M=M,nomi=np.array(B)); print("LETTA",q,"fps",fps,"fot",n,"alto",round(float(M[0,:,2,3].max()),2),B[:6] if "Loop" in q else "")
