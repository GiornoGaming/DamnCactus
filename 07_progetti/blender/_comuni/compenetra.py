"""Le mani entrano in qualcosa? Per ogni clip e fotogramma: quanto i punti di mani e avambracci stanno dentro corpo e altra mano (cm), e quante facce attraversano mantello e oggetti appesi.
blender -b <anim.blend> -P compenetra.py -- <Nome> [passo=6] [k=100 cm per unita']"""
import bpy,sys,numpy as np
from mathutils.bvhtree import BVHTree
a=sys.argv[sys.argv.index("--")+1:]; NOME=a[0]; K=dict(x.split("=",1) for x in a[1:]); PA=int(K.get("passo",6)); U=float(K.get("k",100)); SOLO=K.get("clip")
ob=bpy.data.objects[f"SK_{NOME}_Rig"]; me_=bpy.data.objects[f"SK_{NOME}"]; me=me_.data; n=[g.name for g in me_.vertex_groups]; ma=[n[max(v.groups,key=lambda g:g.weight).group] for v in me.vertices]
D_=("index","middle","ring","pinky","thumb","hand"); QU={}
def zona(m):
    if m.startswith(D_): return "mano"+m[-2:]
    if m.startswith("lowerarm"): return "avambraccio"+m[-2:]
    if m.startswith(("upperarm","clavicle")): return "braccio"+m[-2:]
    return "mantello" if m.startswith("mantello") else "corpo" if m.startswith(("pelvis","spine","neck","head","thigh","calf")) else "oggetti"
zo=np.array([zona(m) for m in ma]); FA=[tuple(p.vertices) for p in me.polygons]; FZ={}
for p in FA: FZ.setdefault(zo[p[0]] if len({zo[i] for i in p})==1 else None,[]).append(p)
IV={z:np.where(zo==z)[0] for z in set(zo)}
for ac in bpy.data.actions:
    nome=ac.name.split("_")[-1]
    if SOLO and nome!=SOLO: continue
    ob.animation_data.action=ac; ob.animation_data.action_slot=ac.slots[0]; N=int(ac.frame_range[1]); R={}
    for f in range(0,N+1,PA):
        bpy.context.scene.frame_set(f); e=me_.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; P=np.empty(len(e.vertices)*3); e.vertices.foreach_get("co",P); P=P.reshape(-1,3); L=[tuple(x) for x in P.tolist()]; T={z:BVHTree.FromPolygons(L,FZ[z]) for z in FZ if z and not z.startswith("braccio")}
        for x in("mano_r","mano_l","avambraccio_r","avambraccio_l"):
            for y in("corpo","mano_l" if x[-1]=="r" else None):
                if not y: continue
                g=0
                for i in IV[x]:
                    q,no,_,d=T[y].find_nearest(L[i],.07)
                    if q is not None and d>.001: s=(q-type(q)(L[i])).normalized().dot(no)*d; g=max(g,s if (q-type(q)(L[i])).normalized().dot(no)>.5 else 0)
                R.setdefault((x,y),[]).append((round(g*U,1),f))
            for y in("mantello","oggetti"): R.setdefault((x,y+" (facce)"),[]).append((len(T[x].overlap(T[y])),f))
    for k,v in R.items():
        c=[q for q in v if q[0]>(.5 if "facce" not in k[1] else 0)]
        if c: print("COMP",nome,*k,"max",max(c),"fotogrammi",len(c),"/",len(v),"a",[q[1] for q in c][:14])
    print("COMP",nome,"finita")
