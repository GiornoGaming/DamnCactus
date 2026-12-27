"""Quanto si stirano gli spigoli in ogni animazione, contro il riposo. blender -b picchio_anim_v001.blend -P stira.py"""
import bpy,numpy as np
sc=bpy.context.scene; ob=bpy.data.objects["SK_Picchio_Rig"]; o=bpy.data.objects["SK_Picchio"]; me=o.data; n=len(me.vertices); E=np.empty(len(me.edges)*2,int); me.edges.foreach_get("vertices",E); E=E.reshape(-1,2)
def co(m): a=np.empty(n*3); m.vertices.foreach_get("co",a); return a.reshape(-1,3)
R=co(me); l0=np.linalg.norm(R[E[:,0]]-R[E[:,1]],axis=1); ok=l0>.008; nomi=[g.name for g in o.vertex_groups]
for a in bpy.data.actions:
    ob.animation_data.action=a; ob.animation_data.action_slot=a.slots[0]; peg=np.zeros(len(E)); fr=np.zeros(len(E),int)
    for f in range(0,int(a.frame_range[1])+1,4):
        sc.frame_set(f); P=co(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data); r=np.where(ok,np.linalg.norm(P[E[:,0]]-P[E[:,1]],axis=1)/l0,0); m=r>peg; peg[m]=r[m]; fr[m]=f
    i=peg.argsort()[::-1][:400]; z={}
    for k in i:
        g=max(me.vertices[E[k,0]].groups,key=lambda g:g.weight); z.setdefault(nomi[g.group],[]).append(float(peg[k]))
    print("STIRA",a.name,"99.9%",round(float(np.percentile(peg[ok],99.9)),2),"oltre 2x:",int((peg>2).sum()),{k:(len(v),round(max(v),1)) for k,v in list(z.items())[:6]})
