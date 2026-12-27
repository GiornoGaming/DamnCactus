"""Le zampe bucano la pancia? Per ogni clip: [quanto esce dalla pelle la cima delle zampe, quanto entrano le dita], il caso peggiore, in millesimi di unita' (sotto zero = non succede). blender -b picchio_anim_v001.blend --python"""
import bpy, sys, numpy as np, json
from mathutils.bvhtree import BVHTree
from mathutils import Vector
D=(__import__("os").path.abspath(__file__).replace("\\","/").split("07_progetti")[0]+r"07_progetti/blender/picchio/"); sys.path.insert(0,D); from pose_picchio import *
ob=bpy.data.objects["SK_Picchio_Rig"]; M=bpy.data.objects["SK_Picchio"]; me=M.data; n=len(me.vertices); co=np.empty(n*3); me.vertices.foreach_get("co",co); co=co.reshape(-1,3)
# pezzi staccati: la pelle e' il piu' grande, le zampe quelli che stanno su coscia, polpaccio e piede
pa=list(range(n))
def f(a):
    while pa[a]!=a: pa[a]=pa[pa[a]]; a=pa[a]
    return a
for e in me.edges: a,b=f(e.vertices[0]),f(e.vertices[1]); pa[a]=b
L=np.array([f(i) for i in range(n)]); u,c=np.unique(L,return_counts=True); gn={g.index:g.name for g in M.vertex_groups}; zam=[]
for k in u:
    ii=np.nonzero(L==k)[0]; g={gn[x.group] for i in ii[:40] for x in me.vertices[int(i)].groups if x.weight>0}
    if any(a.startswith(("calf","thigh")) for a in g) and not any(a.startswith(("spine","pelvis","tail")) for a in g) and len(ii)>60: zam.append(ii)
# pelle: tra i pezzi che contengono peso di spine
pel=max((np.nonzero(L==k)[0] for k in u if c[u==k][0]>1000),key=len); cima=np.concatenate([z[co[z][:,2]>.235] for z in zam]); dita=np.array([v.index for v in me.vertices if any(gn[x.group].startswith("toe") and x.weight>.3 for x in v.groups)]); sp=set(pel.tolist()); F=[tuple(p.vertices) for p in me.polygons if p.vertices[0] in sp]
def esce():
    e=M.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); P=np.empty(n*3); e.vertices.foreach_get("co",P); P=P.reshape(-1,3); t=BVHTree.FromPolygons([Vector(p) for p in P],F); m=-9
    def dentro(p):
        v=0
        for d in(Vector((.31,.22,.92)),Vector((-.55,.70,.45)),Vector((.12,-.61,-.78))):      # quante volte un raggio attraversa la pelle: dispari = dentro
            k=0; o=p.copy(); d=d.normalized()
            while k<40:
                h=t.ray_cast(o,d)
                if h[0] is None: break
                k+=1; o=h[0]+d*1e-5
            v+=k%2
        return v>=2
    for i in cima: p=Vector(P[i]); d=t.find_nearest(p)[3]; m=max(m,-d if dentro(p) else d)
    k=-9
    for i in dita: p=Vector(P[i]); d=t.find_nearest(p)[3]; k=max(k,d if d<.12 and dentro(p) else -d)
    return [round(m*1000,1),round(k*1000,1)]
print("PEZZI",len(zam),"cima",len(cima),"pelle",len(pel))
sc=bpy.context.scene; o={}
if "--pose" in sys.argv:
    rig=Rig(ob); ob.animation_data.action=None; V=json.loads(sys.argv[-1])
    for v in V: rig.applica(dict(VOLO,**v)); bpy.context.view_layer.update(); o[json.dumps(v)]=esce()
else:
    for a in bpy.data.actions:
        ob.animation_data.action=a; ob.animation_data.action_slot=a.slots[0]; r=[]
        for k in range(0,int(a.frame_range[1])+1,4): sc.frame_set(k); r.append(esce())
        o[a.name[10:]]=np.max(r,0).tolist()+[[k*4 for k,x in enumerate(r) if x[1]>0]]
print("ESITO",json.dumps(o))
