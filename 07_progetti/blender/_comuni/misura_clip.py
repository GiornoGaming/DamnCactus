"""Numeri di ogni clip: piedi che scivolano, strappi delle ossa (accelerazioni fuori scala), giunzione del ciclo, punto piu' basso. blender -b <anim.blend> -P misura_clip.py -- <Nome> <osso,osso (piedi)> [scala cm]"""
import bpy,sys,numpy as np
a=sys.argv[sys.argv.index("--")+1:]; NO,PI=a[0],a[1].split(",") if a[1] else []; K=float(a[2]) if len(a)>2 else 100.; ob=bpy.data.objects[f"SK_{NO}_Rig"]; sc=bpy.context.scene; import json,os; J=json.load(open(os.path.dirname(bpy.data.filepath)+"/animazioni.json"))["clip"]
for n,c in J.items():
    ac=bpy.data.actions[f"A_{NO}_{n}"]; ob.animation_data.action=ac; ob.animation_data.action_slot=ac.slots[0]; N=c["fotogrammi"]; B=ob.pose.bones; P=np.empty((N+1,len(B),3)); q=np.empty(len(B)*16); ix=np.array([B.find(p) for p in PI],int)
    for f in range(N+1): sc.frame_set(f); B.foreach_get("matrix",q); P[f]=q.reshape(-1,4,4)[:,3,:3]; P[f][ix]=np.array([B[p].tail for p in PI]).reshape(-1,3)
    P*=K; v=np.diff(P,axis=0); ac_=np.linalg.norm(np.diff(v,axis=0),axis=2); i=np.unravel_index(ac_.argmax(),ac_.shape); s=f"CLIP {n:10s} {N/60:5.1f}s strappo max {ac_.max():.2f} cm ({B[i[1]].name} al {i[0]+1})"
    if c["ciclo"]: s+=f" giunzione {np.abs(P[-1]-P[0]).max():.3f} e nel moto {np.linalg.norm(v[0]-v[-1],axis=1).max():.3f}"
    r=ob.data.bones; vel=np.array(c.get("passi_v",[c.get("velocita",0)]*(N+1)))[:N]*K/60
    for p in PI:
        k=B.find(p); z=r[p].tail_local.z*K; t=(P[:-1,k,2]<z+.006*K*1.0)&(P[1:,k,2]<z+.006*K); d=v[:,k].copy(); d[:,1]-=vel; d=np.linalg.norm(d[:,:2],axis=1)*60
        s+=f"\n      {p}: a terra {t.mean()*100:.0f}% scivola fino a {np.percentile(d[t],98) if t.any() else 0:.1f} cm/s"
    print(s)
