"""Monta blocco.npz in Blender: pezzi della corazza a parte, corpo e zampe fusi in una pelle sola. Si lancia nel Blender aperto o con blender -b."""
import bpy, numpy as np, os
from mathutils import noise, Vector
D=(__import__("os").path.abspath(__file__).replace("\\","/").split("07_progetti")[0]+"07_progetti/blender/armadillo/"); A=np.load(D+"blocco.npz")
COL=bpy.data.collections.get("Armadillo") or bpy.data.collections.new("Armadillo")
if COL.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(COL)
for o in list(COL.objects): bpy.data.objects.remove(o,do_unlink=True)
bpy.data.orphans_purge(do_recursive=True)
def materiale(nome,ruv):
    m=bpy.data.materials.get(nome) or bpy.data.materials.new(nome); m.use_nodes=True; n=m.node_tree.nodes; b=next(x for x in n if x.type=="BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value=ruv
    a=next((x for x in n if x.type=="VERTEX_COLOR"),None) or n.new("ShaderNodeVertexColor"); a.layer_name="Col"; m.node_tree.links.new(a.outputs[0],b.inputs["Base Color"]); return m
OP=materiale("Armadillo_opaco",.72); LU=materiale("Armadillo_occhio",.12); UM=materiale("Armadillo_naso",.42)
def colora(me,c): ca=me.color_attributes.new("Col","FLOAT_COLOR","POINT"); ca.data.foreach_set("color",np.c_[c,np.ones(len(c))].astype(np.float32).ravel())
def mesh(nome,v,f):
    me=bpy.data.meshes.new(nome); me.vertices.add(len(v)); me.vertices.foreach_set("co",v.ravel()); me.loops.add(f.size); me.loops.foreach_set("vertex_index",f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set("loop_start",np.arange(0,f.size,4,dtype=np.int32)); me.update(calc_edges=True); me.validate(); o=bpy.data.objects.new(nome,me); COL.objects.link(o); return o
nomi=sorted({k.split("|")[0] for k in A.files}); fusi=[n for n in nomi if n.startswith("m_")]
def verso(o):
    import bmesh; b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(o.data); b.free()
for n in nomi:
    if n in fusi: continue
    o=mesh("Armadillo_"+n,A[n+"|v"],A[n+"|f"]); 
    if len(o.data.vertices)==len(A[n+"|c"]): colora(o.data,A[n+"|c"])
    verso(o); o.data.shade_smooth(); o.data.materials.append(LU if "occhio" in n else UM if n=="naso" else OP)
b=0; V=[]; F=[]
for n in fusi:
    v,f=A[n+"|v"],A[n+"|f"]; me=bpy.data.meshes.new("t"); V.append(v); F.append(f+b); b+=len(v)
    k=len(v)-1; r=int(f[0][1]-f[0][0]) if False else 0
o=mesh("Armadillo_pelle",np.concatenate(V),np.concatenate(F)); verso(o)
import bmesh; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
m=o.modifiers.new("r","REMESH"); m.mode="VOXEL"; m.voxel_size=.0062; m=o.modifiers.new("s","SMOOTH"); m.factor=.6; m.iterations=7
bpy.context.view_layer.update(); nuova=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); vecchia=o.data; o.modifiers.clear(); o.data=nuova; bpy.data.meshes.remove(vecchia); nuova.name="Armadillo_pelle"
me=o.data; q=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get("co",q); q=q.reshape(-1,3); nn=np.empty_like(q); me.vertices.foreach_get("normal",nn.ravel()); c=np.tile(A[fusi[0]+"|c"][0],(len(q),1)).astype(np.float32); g=np.zeros(len(q))
for i,p in enumerate(q):                                                         # squame larghe davanti alle zampe, grana altrove
    if p[2]<.36:
        d,_=noise.voronoi(Vector((p[0]*25,p[1]*25,p[2]*21))); e=min(1,max(0,(d[1]-d[0])/.30)); k=min(1,max(0,(.36-p[2])/.06))*min(1,max(0,(p[2]-.055)/.04)); k*=1 if abs(p[0])>.12 else 0; c[i]*=1-k*.34*(1-e); g[i]=.0032*k*e
    c[i]*=.88+.24*(.5+.5*noise.noise(Vector(p*22)))
q+=nn*g[:,None].astype(np.float32); me.vertices.foreach_set("co",q.ravel()); c*=(.72+.28*np.clip((q[:,2]-0)/.12,0,1))[:,None]; colora(me,c); me.materials.append(OP); me.shade_smooth(); me.update()
if not bpy.app.background:
    for w in bpy.context.window_manager.windows:
        for a in w.screen.areas:
            if a.type=="VIEW_3D":
                sh=a.spaces.active.shading; sh.type="SOLID"; sh.light="STUDIO"; sh.color_type="VERTEX"; a.spaces.active.clip_start=.01; r3=a.spaces.active.region_3d; r3.view_location=(0,0,.5); r3.view_distance=3.6; r3.view_rotation=Vector((-.9,1,-.25)).to_track_quat("-Z","Y")
result={"oggetti":len(COL.objects),"tri":sum(len(x.data.polygons)*2 for x in COL.objects),"dim_pelle":[round(x,3) for x in o.dimensions]}
print("MONTATO",result)
