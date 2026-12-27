"""Vuoto fra ogni piuma e cio' che le sta sotto: raggi dalla faccia interna verso il centro dell'ala. In millesimi di unita' (altezza del picchio circa 1600)."""
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def misura():
    COL=bpy.data.collections["Picchio"]; dg=bpy.context.evaluated_depsgraph_get(); r={}
    al=[o for o in COL.objects if "_alaS_" in o.name]; tr={o.name:BVHTree.FromObject(o,dg) for o in al}; tr["pelle"]=BVHTree.FromObject(COL.objects["Picchio_pelle"],dg)
    for o in al:
        t=o.name.split("_alaS_")[1].rsplit("_",1)[0]
        if t=="penna": continue
        s=1 if t.startswith("dietro") else -1; d=Vector((0,-s,0)); g=[]
        for v in o.data.vertices:
            if v.normal.y*s>-.5: continue
            f=tr["pelle"].ray_cast(v.co,-d,1); 
            if f[0] is not None and f[1].dot(-d)>0: continue        # punto affondato nella pelle: li' non c'e' vuoto
            q=[h[3] for n,b in tr.items() if n!=o.name for h in [b.ray_cast(v.co-d*.02,d,.3)] if h[0] is not None and h[3]>.012]
            if q: g.append(max(0,min(q)-.02))
        r.setdefault(t,[]).extend(g)
    return {k:{"medio":round(float(np.mean(v))*1000,1),"95%":round(float(np.percentile(v,95))*1000,1),"max":round(max(v)*1000,1)} for k,v in r.items()}
