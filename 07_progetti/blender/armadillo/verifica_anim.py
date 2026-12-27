"""Misure sulla mesh in movimento: piedi sotto terra, scivolamento in appoggio, spigoli stirati, giunzione dei cicli."""
import bpy,json,numpy as np
D=(__import__("os").path.abspath(__file__).replace("\\","/").split("07_progetti")[0]+"07_progetti/blender/armadillo/"); J=json.load(open(D+"animazioni.json"))["clip"]; sc=bpy.context.scene; ob=bpy.data.objects["SK_Armadillo_Rig"]; o=bpy.data.objects["SK_Armadillo"]; me=o.data; n=len(me.vertices); E=np.empty(len(me.edges)*2,int); me.edges.foreach_get("vertices",E); E=E.reshape(-1,2)
def co(m): a=np.empty(n*3); m.vertices.foreach_get("co",a); return a.reshape(-1,3)
R=co(me); l0=np.linalg.norm(R[E[:,0]]-R[E[:,1]],axis=1); ok=l0>.008; nomi=[g.name for g in o.vertex_groups]; ma=np.array([max(v.groups,key=lambda g:g.weight).group for v in me.vertices])
for nome,c in J.items():
    a=bpy.data.actions["A_Armadillo_"+nome]; ob.animation_data.action=a; ob.animation_data.action_slot=a.slots[0]; peg=np.zeros(len(E)); zm=[]; piedi={k:[] for k in("hand_l","hand_r","foot_l","foot_r")}; prima=None; salto=0
    for f in range(0,c["fotogrammi"]+1,1 if c["fotogrammi"]<50 else 3):
        sc.frame_set(f); P=co(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data); i=P[:,2].argmin(); zm.append((round(float(P[i,2]),3),nomi[ma[i]],f)); peg=np.maximum(peg,np.where(ok,np.linalg.norm(P[E[:,0]]-P[E[:,1]],axis=1)/l0,0))
        if f==0: primo=P
        for k in piedi: b=ob.pose.bones[k]; piedi[k].append((f,b.head.y,b.head.z))
    print("ANIM",nome,"punto piu' basso",min(zm),"stirati >2:",int((peg>2).sum()),"max",round(float(peg.max()),1),nomi[ma[E[peg.argmax(),0]]],"giunzione",round(float(np.linalg.norm(P-primo,axis=1).max()),5) if c["ciclo"] else "-")
    if "velocita" in c:
        for k,L in piedi.items():
            L=np.array(L); giu=np.where(L[:,2]<L[:,2].min()+.002)[0]; v=[(L[j+1,1]-L[j,1])*60 for j in giu if j+1 in giu]; print("ANIM   ",k,"velocita' in appoggio",round(min(v),3),round(max(v),3),"dichiarata",round(c["velocita"],3))
