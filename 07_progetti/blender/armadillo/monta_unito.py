"""Monta unito.npz in Blender (corpo della A, testa e tinte della C): pezzi della corazza a parte, corpo e zampe fusi in una pelle sola. Si lancia nel Blender aperto o con blender -b."""
import bpy, numpy as np, os
from mathutils import noise, Vector
D=(__import__("os").path.abspath(__file__).replace("\\","/").split("07_progetti")[0]+"07_progetti/blender/armadillo/"); A=np.load(D+"unito.npz")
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
nomi=sorted({k.split("|")[0] for k in A.files if k.endswith("|v") and not k.startswith("testa")}); fusi=[n for n in nomi if n.startswith("m_")]
def verso(o):
    import bmesh; b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(o.data); b.free()
for n in nomi:
    if n in fusi: continue
    o=mesh("Armadillo_"+n,A[n+"|v"],A[n+"|f"]); 
    if len(o.data.vertices)==len(A[n+"|c"]): colora(o.data,A[n+"|c"])
    verso(o); o.data.shade_smooth(); o.data.materials.append(LU if "occhio" in n else UM if n=="naso" else OP)
# copia della testa, senza orecchie e poco piu' piccola: fusa nella pelle, cosi' collo e nuca continuano la testa
nv,nf=A["testa|n"]; tv,tf=A["testa|v"][:nv].astype(float),A["testa|f"][:nf]; no=np.cross(tv[tf[:,1]]-tv[tf[:,0]],tv[tf[:,2]]-tv[tf[:,0]]); vn=np.zeros_like(tv)
for i in range(3): np.add.at(vn,tf[:,i],no)
vn/=np.linalg.norm(vn,axis=1)[:,None]+1e-12; ore=(tv[:,2]>.69)&(np.abs(tv[:,0])>.11); COPIA=(tv-vn*.004,tf[~ore[tf].any(1)])
b=0; V=[]; F=[]
for n in fusi:
    v,f=A[n+"|v"],A[n+"|f"]; me=bpy.data.meshes.new("t"); V.append(v); F.append(f+b); b+=len(v)
    k=len(v)-1; r=int(f[0][1]-f[0][0]) if False else 0
o=mesh("Armadillo_pelle",np.concatenate(V),np.concatenate(F)); verso(o)
import bmesh; bm=bmesh.new(); bm.from_mesh(o.data); cp=[bm.verts.new(p) for p in COPIA[0]]
for t in COPIA[1]: bm.faces.new([cp[i] for i in t])
bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context="VERTS"); bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
m=o.modifiers.new("r","REMESH"); m.mode="VOXEL"; m.voxel_size=.0062; m=o.modifiers.new("s","SMOOTH"); m.factor=.6; m.iterations=7
bpy.context.view_layer.update(); nuova=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); vecchia=o.data; o.modifiers.clear(); o.data=nuova; bpy.data.meshes.remove(vecchia); nuova.name="Armadillo_pelle"
me=o.data; q=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get("co",q); q=q.reshape(-1,3); ed=np.empty(len(me.edges)*2,np.int32); me.edges.foreach_get("vertices",ed); ed=ed.reshape(-1,2); gr=np.bincount(ed.ravel(),minlength=len(q))[:,None]; ram=lambda a,b,x:(lambda k:k*k*(3-2*k))(np.clip((x-a)/(b-a),0,1)); pz=(ram(-.625,-.56,q[:,1])*ram(-.36,-.44,q[:,1]))[:,None]*.5
for _ in range(90): sm=np.stack([np.bincount(ed[:,0],q[ed[:,1],i],len(q))+np.bincount(ed[:,1],q[ed[:,0],i],len(q)) for i in range(3)],1)/gr; q=(q+(sm-q)*pz).astype(np.float32)
me.vertices.foreach_set("co",q.ravel()); me.update(); PELLE_Q=q.copy(); nn=np.empty_like(q); me.vertices.foreach_get("normal",nn.ravel()); zb=A["zb"]; za=np.stack([np.interp(q[:,2],zb,A["zampe"][:,i]) for i in range(3)],1)*1.12; kp=np.clip((.30-np.abs(q[:,0])*1.6-np.maximum(0,.20-q[:,2])*3+.05)/.10,0,1)*(np.abs(q[:,1])<.50); c=(za*(1-kp[:,None])+A["pancia"]*1.25*kp[:,None]); kc=np.clip((-.36-q[:,1])/.14,0,1)*np.clip((q[:,2]-.20)/.08,0,1)*(np.abs(q[:,0])<.24); c=(c*(1-kc[:,None])+A["collo"]*kc[:,None]).astype(np.float32); g=np.zeros(len(q))
for i,p in enumerate(q):                                                         # squame larghe davanti alle zampe, grana altrove
    if p[2]<.36:
        d,_=noise.voronoi(Vector((p[0]*25,p[1]*25,p[2]*21))); e=min(1,max(0,(d[1]-d[0])/.30)); k=min(1,max(0,(.36-p[2])/.06))*min(1,max(0,(p[2]-.055)/.04)); k*=1 if abs(p[0])>.12 else 0; c[i]*=1-k*.38*(1-e)+k*.14*e; g[i]=.0032*k*e
    c[i]*=.88+.24*(.5+.5*noise.noise(Vector(p*22)))
q+=nn*g[:,None].astype(np.float32); me.vertices.foreach_set("co",q.ravel()); colora(me,c); me.materials.append(OP); me.shade_smooth(); me.update(); PELLE_ME=me
# --- testa della C con la sua texture
v,f,uv=A["testa|v"].copy(),A["testa|f"],A["testa|uv"]
from mathutils.bvhtree import BVHTree; from mathutils.kdtree import KDTree
bv=BVHTree.FromPolygons(PELLE_Q.tolist(),[tuple(p.vertices) for p in PELLE_ME.polygons]); kd=KDTree(len(A["testa|bordo"])); [kd.insert(v[i],j) for j,i in enumerate(A["testa|bordo"])]; kd.balance()
v=v.astype(float); e_=np.sort(np.concatenate([tf[:,[0,1]],tf[:,[1,2]],tf[:,[2,0]]]),1); e_,n_e=np.unique(e_,axis=0,return_counts=True); eb=e_[n_e==1]; ib=np.unique(eb)
def liscia(v,ed,peso,giri):
    g=np.maximum(np.bincount(ed.ravel(),minlength=len(v)),1)[:,None]
    for _ in range(giri): v=v+(np.stack([np.bincount(ed[:,0],v[ed[:,1],i],len(v))+np.bincount(ed[:,1],v[ed[:,0],i],len(v)) for i in range(3)],1)/g-v)*peso[:,None]
    return v
pb=np.zeros(len(v)); pb[ib]=.5; v=liscia(v,eb,pb,60); db=np.array([kd.find(p)[2] for p in v[:nv]]); pi=np.zeros(len(v)); pi[:nv]=.5*np.clip(1-db/.035,0,1); pi[ib]=0; v=liscia(v,e_,pi,14)     # bordo senza denti
for j,i in enumerate(A["testa|bordo"]): v[nv+j]=v[i]                              # lembo corto: parte dal bordo e si infila subito sotto la pelle
for i in range(len(v)):                                                          # il bordo della testa si appoggia alla pelle, il lembo ci entra dentro
    h=kd.find(v[i])[2]; k=max(0,1-h/.050)
    if i>=nv or k>0:
        p,n_,_,ds=bv.find_nearest(Vector(v[i]))
        if v[i][2]>.70 and abs(v[i][0])>.125 and ds>.03: continue
        k=k*k*(3-2*k) if i<nv else 1; v[i]=v[i]*(1-k)+np.array(p+n_*(.0012 if i<nv else -.020)+(Vector((0,0,0)) if i<nv else Vector((0,.012,0))))*k
me=bpy.data.meshes.new("Armadillo_testa"); me.from_pydata(v.tolist(),[],f.tolist()); me.uv_layers.new(name="UV").data.foreach_set("uv",uv.astype(np.float32).ravel()); me.update()
o=bpy.data.objects.new("Armadillo_testa",me); COL.objects.link(o); me.shade_smooth(); mt=bpy.data.materials.get("Armadillo_testa_C") or bpy.data.materials.new("Armadillo_testa_C"); mt.use_nodes=True; n=mt.node_tree.nodes; bs=next(x for x in n if x.type=="BSDF_PRINCIPLED"); bs.inputs["Roughness"].default_value=.68
t=next((x for x in n if x.type=="TEX_IMAGE"),None) or n.new("ShaderNodeTexImage"); t.image=bpy.data.images.load(D+"texture/c_colore.png",check_existing=True); t.image.reload(); mt.node_tree.links.new(t.outputs[0],bs.inputs["Base Color"]); n.active=t; me.materials.append(mt)
# --- occhi: sfera sulla posizione della C, colori del disegno
lin=lambda r,g,b:(np.array((r,g,b))/255)**2.2; ss=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1))
for l,sg in(("d",-1),("s",1)):
    e=A["occhio_"+l]; ce,r,gu=e[:3],e[3]+.0014,e[7:]; gu=gu/np.linalg.norm(gu); N_,M_=240,280; a=np.linspace(.001,np.pi-.001,N_)[:,None]; b=np.linspace(0,2*np.pi,M_,endpoint=False)[None]
    d=np.stack([np.sin(a)*np.cos(b),np.sin(a)*np.sin(b),np.broadcast_to(np.cos(a),(N_,M_))],-1).reshape(-1,3); an=np.degrees(np.arccos(np.clip(d@gu,-1,1))); mx=lambda p,q,k:p*(1-k[:,None])+q*k[:,None]
    c=np.tile(lin(236,231,222),(len(d),1)); c=mx(c,lin(142,84,42),ss(27.5,26,an)); c=mx(c,lin(56,30,16),ss(26,24.6,an)*ss(22,25,an)); c=mx(c,np.array((.004,.004,.004)),ss(15.6,14.8,an)); hi=gu+np.array((-.13,-.02,.17)); hi/=np.linalg.norm(hi); c=mx(c,np.array((1,1,1.)),ss(5.2,4.4,np.degrees(np.arccos(np.clip(d@hi,-1,1)))))
    i_,j_=np.meshgrid(np.arange(N_-1),np.arange(M_),indexing="ij"); j2=(j_+1)%M_; F_=np.stack([i_*M_+j_,(i_+1)*M_+j_,(i_+1)*M_+j2,i_*M_+j2],-1).reshape(-1,4).astype(np.int32); o=mesh("Armadillo_occhio_"+l,(ce+d*r).astype(np.float32),F_); colora(o.data,c); o.data.shade_smooth(); o.data.materials.append(LU)
if not bpy.app.background:
    for w in bpy.context.window_manager.windows:
        for a in w.screen.areas:
            if a.type=="VIEW_3D":
                sh=a.spaces.active.shading; sh.type="MATERIAL"; a.spaces.active.clip_start=.01; r3=a.spaces.active.region_3d; r3.view_location=(0,0,.5); r3.view_distance=3.6; r3.view_rotation=Vector((-.9,1,-.25)).to_track_quat("-Z","Y")
result={"oggetti":len(COL.objects),"tri":sum(sum(len(p.vertices)-2 for p in x.data.polygons) if len(x.data.polygons)<60000 else len(x.data.polygons)*2 for x in COL.objects),"dim_pelle":[round(x,3) for x in o.dimensions]}
print("MONTATO",result)
