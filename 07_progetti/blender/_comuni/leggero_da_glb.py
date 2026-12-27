"""Da un modello del generatore a uno leggero con UV e texture nostre: altezza 1, davanti -Y, piedi a z=0.
blender -b --factory-startup -P leggero_da_glb.py -- <cartella> <Nome> <file.glb> tri=26000 ris=4096 [giro=0] [prof=.004 distanza della cottura] [scala=alt|lung]
Scrive <cartella>/<cartella>_leggero_v001.blend (oggetto SK_<Nome>) e texture/T_<Nome>_{BaseColor,ORM,Normal_GL}.png; tiene l'originale raddrizzato in alta.npz."""
import bpy,bmesh,sys,os,math,time,numpy as np
from mathutils import Matrix
a=sys.argv[sys.argv.index("--")+1:]; C,NOME,GLB=a[:3]; K=dict(x.split("=") for x in a[3:]); TRI=int(K.get("tri",26000)); RIS=int(K.get("ris",4096)); D=(__import__("os").path.abspath(__file__).replace("\\","/").split("07_progetti")[0]+"07_progetti/blender/")+C+"/"; os.makedirs(D+"texture",exist_ok=True); os.makedirs(D+"render",exist_ok=True); t0=time.time(); dico=lambda *x:print("LEG",round(time.time()-t0),"s",*x,flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; bpy.ops.import_scene.gltf(filepath=GLB); ms=[o for o in sc.objects if o.type=="MESH"]; bpy.context.view_layer.update()
for o in ms: W=o.matrix_world.copy(); o.parent=None; o.data.transform(Matrix.Rotation(math.radians(float(K.get("giro",0))),4,"Z")@W); o.matrix_world=Matrix()
bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in ms]; bpy.context.view_layer.objects.active=ms[0]
if len(ms)>1: bpy.ops.object.join()
A=ms[0]; A.name="ALTA"
for o in list(sc.objects):
    if o is not A: bpy.data.objects.remove(o,do_unlink=True)
def co(o): v=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get("co",v); return v.reshape(-1,3)
v=co(A); lo,hi=v.min(0),v.max(0); k=1/((hi-lo)[1] if K.get("scala")=="lung" else (hi-lo)[2]); v=(v-[(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2]])*k; A.data.vertices.foreach_set("co",v.ravel()); A.data.update(); A.data.shade_smooth(); dico("alta",len(A.data.polygons),"da",v.min(0).round(3),"a",v.max(0).round(3)); np.savez(D+"alta.npz",v=v)
mt=A.data.materials[0]; t=mt.node_tree; bs=next(n for n in t.nodes if n.type=="BSDF_PRINCIPLED"); out=next(n for n in t.nodes if n.type=="OUTPUT_MATERIAL")
def da(s): return bs.inputs[s].links[0].from_socket if bs.inputs[s].links else None
SRC={"BaseColor":da("Base Color"),"Rough":da("Roughness")}
# ---- leggera
B=A.copy(); B.data=A.data.copy(); B.name="SK_"+NOME; B.data.name="SK_"+NOME; sc.collection.objects.link(B); B.data.materials.clear(); bpy.ops.object.select_all(action="DESELECT"); B.select_set(True); bpy.context.view_layer.objects.active=B
b=bmesh.new(); b.from_mesh(B.data); bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5)
vis=set(); pezzi=[]                                                                    # via i coriandoli staccati
for f0 in b.faces:
    if f0 in vis: continue
    p=[f0]; vis.add(f0)
    for f in p:
        for e in f.edges:
            for g in e.link_faces:
                if g not in vis: vis.add(g); p.append(g)
    pezzi.append(p)
pezzi.sort(key=len,reverse=True); via=[f for p in pezzi[1:] if len(p)<float(K.get("tieni",.004))*len(b.faces) for f in p]; dico("pezzi",[len(p) for p in pezzi[:8]],"tolte",len(via)); bmesh.ops.delete(b,geom=via,context="FACES"); b.to_mesh(B.data); b.free()
m=B.modifiers.new("d","DECIMATE"); m.ratio=TRI/len(B.data.polygons); bpy.ops.object.modifier_apply(modifier="d"); B.data.shade_smooth()
while B.data.uv_layers: B.data.uv_layers.remove(B.data.uv_layers[0])
B.data.uv_layers.new(name="UVMap"); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=math.radians(70),island_margin=0,area_weight=.2); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True,margin_method="FRACTION",margin=.0022); bpy.ops.object.mode_set(mode="OBJECT"); u_=np.empty(len(B.data.loops)*2,np.float32); B.data.uv_layers[0].data.foreach_get("uv",u_); B.data.uv_layers[0].data.foreach_set("uv",u_*float(K.get("riserva",1))); dico("leggera",len(B.data.polygons),"vertici",len(B.data.vertices))
# ---- cotture
sc.render.engine="CYCLES"; p=bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type="OPTIX"; p.get_devices(); [setattr(d,"use",True) for d in p.devices]; sc.cycles.device="GPU"; bk=sc.render.bake; bk.use_selected_to_active=True; bk.cage_extrusion=float(K.get("prof",.004)); bk.max_ray_distance=float(K.get("prof",.004))*3; bk.margin=16
mb=bpy.data.materials.new("M_"+NOME); mb.use_nodes=True; B.data.materials.append(mb); T=mb.node_tree
def cuoci(nome,tipo,sorg=None,dati=True,camp=1):
    i=bpy.data.images.new(nome,RIS,RIS,alpha=False,float_buffer=False); i.colorspace_settings.name="Non-Color" if dati else "sRGB"; n=T.nodes.new("ShaderNodeTexImage"); n.image=i; T.nodes.active=n; sc.cycles.samples=camp
    if tipo=="EMIT":
        e=t.nodes.new("ShaderNodeEmission"); L0=out.inputs[0].links[0].from_socket
        if sorg: t.links.new(sorg,e.inputs[0])
        else: e.inputs[0].default_value=(.7,.7,.7,1)
        t.links.new(e.outputs[0],out.inputs[0])
    if tipo=="AO": bk.use_selected_to_active=False
    A.hide_render=tipo=="AO"; bpy.ops.object.select_all(action="DESELECT"); A.select_set(tipo!="AO"); B.select_set(True); bpy.context.view_layer.objects.active=B; bpy.ops.object.bake(type=tipo,**({"normal_space":"TANGENT"} if tipo=="NORMAL" else {})); bk.use_selected_to_active=True
    if tipo=="EMIT": t.links.new(L0,out.inputs[0]); t.nodes.remove(e)
    q=np.empty(RIS*RIS*4,np.float32); i.pixels.foreach_get(q); dico("cotta",nome); return i,n,q.reshape(RIS,RIS,4)
def salva(i,nome): i.filepath_raw=D+f"texture/T_{NOME}_{nome}.png"; i.file_format="PNG"; i.save()
bc,nb,_=cuoci("bc","EMIT",SRC["BaseColor"],False); salva(bc,"BaseColor"); nr,nn,_=cuoci("nor","NORMAL"); salva(nr,"Normal_GL"); _,n1,ro=cuoci("ro","EMIT",SRC["Rough"]); _,n2,ao=cuoci("ao","AO",camp=48)
q=np.ones((RIS,RIS,4),np.float32); q[...,0]=.3+.7*ao[...,0]; q[...,1]=np.clip(ro[...,0],float(K.get("rmin",.35)),1); q[...,2]=0; oi=bpy.data.images.new("orm",RIS,RIS,alpha=False); oi.colorspace_settings.name="Non-Color"; oi.pixels.foreach_set(q.ravel()); salva(oi,"ORM")
# posizione di ogni texel, per i ritocchi di colore
g=T.nodes.new("ShaderNodeNewGeometry"); e=T.nodes.new("ShaderNodeEmission"); T.links.new(g.outputs["Position"],e.inputs[0]); om=next(n for n in T.nodes if n.type=="OUTPUT_MATERIAL"); L0=om.inputs[0].links[0].from_socket; T.links.new(e.outputs[0],om.inputs[0]); ip=bpy.data.images.new("pos",RIS,RIS,float_buffer=True); ip.colorspace_settings.name="Non-Color"; np_=T.nodes.new("ShaderNodeTexImage"); np_.image=ip; T.nodes.active=np_; bk.use_selected_to_active=False; bk.margin=16; sc.cycles.samples=1; bpy.ops.object.select_all(action="DESELECT"); B.select_set(True); bpy.context.view_layer.objects.active=B; bpy.ops.object.bake(type="EMIT"); q=np.empty(RIS*RIS*4,np.float32); ip.pixels.foreach_get(q); np.save(D+"texture/pos.npy",q.reshape(RIS,RIS,4)[...,:3].astype(np.float16)); T.links.new(L0,om.inputs[0]); [T.nodes.remove(n) for n in(g,e,np_)]
for n in(n1,n2): T.nodes.remove(n)
no=T.nodes.new("ShaderNodeTexImage"); no.image=oi; s=T.nodes.new("ShaderNodeSeparateColor"); P=next(n for n in T.nodes if n.type=="BSDF_PRINCIPLED"); nm=T.nodes.new("ShaderNodeNormalMap"); L=T.links.new; L(nb.outputs[0],P.inputs["Base Color"]); L(no.outputs[0],s.inputs[0]); L(s.outputs[1],P.inputs["Roughness"]); L(nn.outputs[0],nm.inputs["Color"]); L(nm.outputs[0],P.inputs["Normal"])
bpy.data.objects.remove(A,do_unlink=True); bpy.ops.wm.save_as_mainfile(filepath=D+f"{C}_leggero_v001.blend"); dico("FATTO")
