"""Versione leggera: pelle ridotta, pezzi rifatti con pochi lati, UV in un atlante solo, cotture (posizione, parametri, normali, occlusione).
I pezzi di sinistra servono anche a destra: la copia specchiata usa le stesse UV. Nel Blender aperto: exec(open(...).read())."""
import bpy, bmesh, math, json, time, numpy as np
D=(__import__("os").path.abspath(__file__).replace("\\","/").split("07_progetti")[0]+r"07_progetti/blender/picchio/"); RIS=globals().get("RIS",4096); TRI_PELLE=22000; t0=time.time()
if not globals().get("SCENA_PULITA"): bpy.ops.wm.read_homefile(use_empty=True)
W_=bpy.context.window_manager.windows[0]; A_=next(a for a in W_.screen.areas if a.type=="VIEW_3D"); ov=bpy.context.temp_override(window=W_,screen=W_.screen,area=A_,region=next(r for r in A_.regions if r.type=="WINDOW")); ov.__enter__()
g={"BASSA":True}; exec(compile(open(D+"crea_picchio.py",encoding="utf-8").read(),"crea","exec"),g); sc=bpy.context.scene; COL=g["COL"]
alta=COL.objects["Picchio_pelle"]; alta.name="ALTA_pelle"
json.dump({"CC":[[list(map(float,p)) for p in c[:4]]+[c[4]] for c in g["CC"]],"S":g["S"],"PANCIA":g["PANCIA"],"ROSSO_DA":g["ROSSO_DA"],"SOTTO":g["SOTTO"],"SOPRA":g["SOPRA"],"occhio":[list(q) for q in g["occ"][1]]},open(D+"pittura.json","w"))
import os; os.makedirs(D+"texture",exist_ok=True); np.savez(D+"texture/alta.npz",p=g["PUNTI"].astype(np.float32),n=g["NORM"].astype(np.float32),c=g["CLASSI"].astype(np.float32),cavo=g["CAVO"].astype(np.float32))
for o in list(COL.objects):
    if any(k in o.name for k in ("alaD","_D","ditoD","artiglioD","narice")): bpy.data.objects.remove(o,do_unlink=True)
def attiva(*os):
    bpy.ops.object.select_all(action="DESELECT")
    for o in os: o.select_set(True)
    bpy.context.view_layer.objects.active=os[0]
bas=alta.copy(); bas.data=alta.data.copy(); bas.name="Picchio_pelle"; COL.objects.link(bas); n0=sum(len(p.vertices)-2 for p in bas.data.polygons); md=bas.modifiers.new("d","DECIMATE"); md.ratio=TRI_PELLE/n0; attiva(bas); bpy.ops.object.modifier_apply(modifier="d")
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=math.radians(70),island_margin=0,area_weight=.3); bpy.ops.object.mode_set(mode="OBJECT")
def isole(me):
    """Etichetta di isola UV per faccia."""
    b=bmesh.new(); b.from_mesh(me); u=b.loops.layers.uv.active; b.faces.ensure_lookup_table(); et=-np.ones(len(b.faces),int); k=0
    for f in b.faces:
        if et[f.index]>=0: continue
        st=[f]; et[f.index]=k
        while st:
            a=st.pop()
            for l in a.loops:
                m=l.link_loop_radial_next
                if m is l or et[m.face.index]>=0: continue
                if (l[u].uv-m.link_loop_next[u].uv).length<1e-6 and (l.link_loop_next[u].uv-m[u].uv).length<1e-6: et[m.face.index]=k; st.append(m.face)
        k+=1
    b.free(); return et,k
def uv(o): a=np.empty(len(o.data.loops)*2); o.data.uv_layers.active.data.foreach_get("uv",a); return a.reshape(-1,2)
def metti(o,a): o.data.uv_layers.active.data.foreach_set("uv",np.asarray(a,np.float64).ravel())
# pelle in scala vera, testa piu' fitta
me=bas.data; a=uv(bas); au=0
for p in me.polygons:
    q=a[p.loop_start:p.loop_start+p.loop_total]; au+=abs(np.cross(q[1]-q[0],q[2]-q[0]))/2 if len(q)==3 else 0
a*=math.sqrt(sum(p.area for p in me.polygons)/au); et,k=isole(me); cz=np.array([p.center.z for p in me.polygons]); cy=np.array([p.center.y for p in me.polygons]); ar=np.array([p.area for p in me.polygons])
for i in range(k):
    f=np.where(et==i)[0]; z=np.average(cz[f],weights=ar[f]+1e-12); y=np.average(cy[f],weights=ar[f]+1e-12); s=1.45 if z>1.0 and y<.12 else 1.15 if z>1.0 else 1.0; L=np.concatenate([np.arange(me.polygons[j].loop_start,me.polygons[j].loop_start+me.polygons[j].loop_total) for j in f]); a[L]=a[L]*s+np.array([0,i*0.0])
metti(bas,a); n_pelle=k
# pezzi: UV dalla griglia con cui sono nati
for o in [o for o in COL.objects if o.name not in("ALTA_pelle","Picchio_pelle")]:
    me=o.data; n=me["p_n"]; tp=me["p_tipo"]; me.uv_layers.new(name="UVMap"); P=np.empty(len(me.vertices)*3); me.attributes["Par"].data.foreach_get("vector",P); P=P.reshape(-1,3); a=np.zeros((len(me.loops),2)); co=np.empty(len(me.vertices)*3); me.vertices.foreach_get("co",co); co=co.reshape(-1,3); righe=len(co)//n
    if tp==8:
        b=bmesh.new(); b.from_mesh(me); lay=b.verts.layers.float_vector["Par"]; bmesh.ops.delete(b,geom=[f for f in b.faces if all(v[lay].z<-.012 for v in f.verts)],context="FACES"); b.to_mesh(me); b.free(); P=np.empty(len(me.vertices)*3); me.attributes["Par"].data.foreach_get("vector",P); P=P.reshape(-1,3); a=np.zeros((len(me.loops),2))
        for l in me.loops: q=P[l.vertex_index]; r=math.hypot(q[0],q[1])+1e-9; k=.088*math.atan2(r/.088,max(-.2,q[2]/.072))/r; a[l.index]=q[:2]*k*1.5
        metti(o,a); continue
    cen=co.reshape(righe,n,3).mean(1); arco=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(cen,axis=0),axis=1))]); rag=np.linalg.norm(co.reshape(righe,n,3)-cen[:,None],axis=2).mean()
    if tp==9: arco=np.arange(righe+1)*2*math.pi*.0115/righe; rag=.0935
    for p in me.polygons:
        vi=[me.loops[l].vertex_index for l in p.loop_indices]
        if len(vi)>4: a[list(p.loop_indices)]=(9,9); continue
        c=[v%n for v in vi]; j=(n-1) if (0 in c and n-1 in c) else min(c); ri=[v//n for v in vi]; giro=tp==9 and 0 in ri and righe-1 in ri
        for l,v,k,i in zip(p.loop_indices,vi,c,ri):
            if giro and i==0: i=righe
            if tp in(1,2,3):
                sotto=j>=n//2; q=.30 if (sotto and tp!=3 and "penna" not in o.name) else (.8 if sotto else 1.0); a[l]=(P[v][0]*P[v][2]*q+(5 if sotto else 0),P[v][1]*me["p_L"]*q)
            else: kk=n if (j==n-1 and k==0) else k; a[l]=(kk/n*2*math.pi*rag*1.1,arco[i]*1.1)
    metti(o,a)
base=[o for o in COL.objects if o.name!="ALTA_pelle"]
for o in base:
    me=o.data; tp=me.get("p_tipo",0); n=len(me.vertices)
    q=np.zeros((n,3),np.float32); q[:]=(tp,me.get("p_L",0),me.get("p_W",0)); me.attributes.new("Par2","FLOAT_VECTOR","POINT").data.foreach_set("vector",q.ravel())
    if "Par" not in me.attributes: me.attributes.new("Par","FLOAT_VECTOR","POINT")
    P=np.empty(n*3,np.float32); me.attributes["Par"].data.foreach_get("vector",P); P=P.reshape(-1,3)
    if tp in(1,2,3,6,7): P[:,2]=me["p_seme"]
    me.attributes["Par"].data.foreach_set("vector",P.ravel())
attiva(*base); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.pack_islands(rotate=True,rotate_method="ANY",scale=True,margin_method="FRACTION",margin=.0016,shape_method="CONCAVE"); bpy.ops.object.mode_set(mode="OBJECT")
usata=0
for o in base:
    a=uv(o)
    for p in o.data.polygons: q=a[p.loop_start:p.loop_start+p.loop_total]; usata+=abs(sum(q[i][0]*q[(i+1)%len(q)][1]-q[(i+1)%len(q)][0]*q[i][1] for i in range(len(q))))/2
# copie specchiate a destra
for o in [o for o in base if any(k in o.name for k in("alaS","_S","ditoS","artiglioS"))]:
    c=o.copy(); c.data=o.data.copy(); c.name=o.name.replace("alaS","alaD").replace("ditoS","ditoD").replace("artiglioS","artiglioD").replace("_S","_D"); COL.objects.link(c); b=bmesh.new(); b.from_mesh(c.data)
    for v in b.verts: v.co.x*=-1
    bmesh.ops.reverse_faces(b,faces=b.faces[:]); b.to_mesh(c.data); b.free()
# ---------- cotture
sc.render.engine="CYCLES"; pr=bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type="OPTIX"; pr.get_devices()
for d in pr.devices: d.use=d.type=="OPTIX"
sc.cycles.device="GPU"; sc.render.bake.margin=0
def img(n,flo=True): i=bpy.data.images.get(n) or bpy.data.images.new(n,RIS,RIS,alpha=True,float_buffer=flo); i.colorspace_settings.name="Non-Color"; i.generated_color=(0,0,0,0); return i
M=bpy.data.materials.new("Cotta"); M.use_nodes=True; T=M.node_tree; T.nodes.clear(); out=T.nodes.new("ShaderNodeOutputMaterial"); em=T.nodes.new("ShaderNodeEmission"); T.links.new(em.outputs[0],out.inputs[0]); ti=T.nodes.new("ShaderNodeTexImage"); T.nodes.active=ti; ge=T.nodes.new("ShaderNodeNewGeometry"); at=T.nodes.new("ShaderNodeAttribute"); at.attribute_name="Par"; at2=T.nodes.new("ShaderNodeAttribute"); at2.attribute_name="Par2"
for o in base: o.data.materials.clear(); o.data.materials.append(M)
unito=[]
for o in base: c=o.copy(); c.data=o.data.copy(); COL.objects.link(c); unito.append(c)
attiva(*unito); bpy.ops.object.join(); U=bpy.context.view_layer.objects.active; U.name="UNITO"
def cuoci(nome,sorg,tipo,camp):
    ti.image=img(nome); sc.cycles.samples=camp; sc.cycles.use_denoising=False
    if sorg is not None: T.links.new(sorg,em.inputs[0])
    attiva(U); bpy.ops.object.bake(type=tipo,margin=0,use_clear=True); a=np.empty(RIS*RIS*4,np.float32); ti.image.pixels.foreach_get(a); np.save(D+f"texture/cotta_{nome}.npy",a.reshape(RIS,RIS,4)[...,:4].astype(np.float32))
import os; os.makedirs(D+"texture",exist_ok=True)
for o in COL.objects: o.hide_render=o is not U
cuoci("pos",ge.outputs["Position"],"EMIT",1); cuoci("norm",ge.outputs["Normal"],"EMIT",1); cuoci("par",at.outputs["Vector"],"EMIT",1); cuoci("par2",at2.outputs["Vector"],"EMIT",1)
# occlusione: tutto visibile tranne i doppioni; normali: dalla pelle alta a quella leggera
for o in COL.objects: o.hide_render=not(o is U or "alaD" in o.name or o.name.endswith("_D") or "ditoD" in o.name or "artiglioD" in o.name)
sc.world=sc.world or bpy.data.worlds.new("w"); sc.world.light_settings.distance=.12; cuoci("ao",None,"AO",24)
for o in COL.objects: o.hide_render=o not in(alta,bas)
ti.image=img("nor"); sc.cycles.samples=1; b_=sc.render.bake; b_.use_selected_to_active=True; b_.cage_extrusion=.006; b_.max_ray_distance=.02; b_.normal_space="TANGENT"
attiva(bas,alta); bpy.ops.object.bake(type="NORMAL",margin=0,use_clear=True,use_selected_to_active=True,cage_extrusion=.006,max_ray_distance=.02); a=np.empty(RIS*RIS*4,np.float32); ti.image.pixels.foreach_get(a); np.save(D+"texture/cotta_nor.npy",a.reshape(RIS,RIS,4))
bpy.data.objects.remove(U,do_unlink=True); bpy.data.objects.remove(alta,do_unlink=True)
for i in list(bpy.data.images): bpy.data.images.remove(i)
for o in COL.objects: o.hide_render=False
bpy.data.orphans_purge(); bpy.ops.wm.save_as_mainfile(filepath=D+"picchio_leggero_v001.blend")
result={"tri":sum(len(p.vertices)-2 for o in COL.objects for p in o.data.polygons),"tri_pelle":len(bas.data.polygons),"isole_pelle":n_pelle,"area_usata":round(usata,3),"oggetti":len(COL.objects),"sec":round(time.time()-t0)}

ov.__exit__(None,None,None)
