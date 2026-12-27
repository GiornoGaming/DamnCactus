"""Tavola di pose con misure: blender -b armadillo_rig_v001.blend -P foto_pose.py -- uscita"""
import bpy,sys,math,os,numpy as np
D=(__import__("os").path.abspath(__file__).replace("\\","/").split("07_progetti")[0]+"07_progetti/blender/armadillo/"); sys.path.insert(0,D); import pose_armadillo as pa; from pose_armadillo import *
sc=bpy.context.scene; ob=bpy.data.objects["SK_Armadillo_Rig"]; rig=Rig(ob); me=bpy.data.objects["SK_Armadillo"]; O=D+"render/pose"; os.makedirs(O,exist_ok=True)
r=sc.render; r.engine="BLENDER_EEVEE"; r.resolution_x=r.resolution_y=520; r.image_settings.file_format="PNG"; r.film_transparent=False; sc.view_settings.view_transform="Standard"; sc.eevee.taa_render_samples=16
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; g=next(x for x in w.node_tree.nodes if x.type=="BACKGROUND"); g.inputs[0].default_value=(.75,.77,.80,1); g.inputs[1].default_value=.8
s=bpy.data.lights.new("s","SUN"); s.energy=2; o=bpy.data.objects.new("s",s); o.rotation_euler=(math.radians(35),math.radians(-28),0); sc.collection.objects.link(o)
bpy.ops.mesh.primitive_plane_add(size=9); 
c=bpy.data.cameras.new("c"); cam=bpy.data.objects.new("c",c); sc.collection.objects.link(cam); sc.camera=cam; c.type="ORTHO"; c.clip_start=.01; c.ortho_scale=2.35
def co(m): a=np.empty(len(m.vertices)*3); m.vertices.foreach_get("co",a); return a.reshape(-1,3)
E=np.empty(len(me.data.edges)*2,int); me.data.edges.foreach_get("vertices",E); E=E.reshape(-1,2); R0=co(me.data); l0=np.linalg.norm(R0[E[:,0]]-R0[E[:,1]],axis=1); nomi=[g.name for g in me.vertex_groups]
for n in("FERMO","GIU","SU","GIRA","PASSO","SCROLLA","CHIUSI","MEZZI"):
    p=getattr(pa,n); rig.applica(p); bpy.context.view_layer.update(); Dm=rig.calcola(p); V=co(me.evaluated_get(bpy.context.evaluated_depsgraph_get()).data); st=np.where(l0>.008,np.linalg.norm(V[E[:,0]]-V[E[:,1]],axis=1)/np.maximum(l0,1e-6),0); i=st.argsort()[::-1][:5]
    print("POSA",n,"naso",[round(x,3) for x in naso(Dm)],"z min",round(V[:,2].min(),3),"zampe che mancano",{k:round(v,3) for k,v in rig.manca.items() if v>.001},"stirati >1.8:",int((st>1.8).sum()),[(round(float(st[j]),1),nomi[max(me.data.vertices[E[j,0]].groups,key=lambda g:g.weight).group]) for j in i[:3]])
    for v,az,el in(("a",-40,12),("b",-90,3),("c",150,30)):
        x,e=math.radians(az),math.radians(el); d=Vector((math.sin(x)*math.cos(e),-math.cos(x)*math.cos(e),math.sin(e))); cam.location=Vector((0,0,.5))+d*6; cam.rotation_euler=(-d).to_track_quat("-Z","Y").to_euler(); r.filepath=f"{O}/{n}_{v}.png"; bpy.ops.render.render(write_still=True)
