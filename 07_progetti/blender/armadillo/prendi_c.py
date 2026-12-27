"""Porta la prova C (Pixal3D) alla misura della A e la salva in c.npz: vertici, facce, colore, uv; piu' foto da vicino. blender -b --factory-startup -P prendi_c.py"""
import bpy,numpy as np,math
from mathutils import Vector
D=(__import__("os").path.abspath(__file__).replace("\\","/").split("07_progetti")[0]+"07_progetti/blender/armadillo/"); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
bpy.ops.import_scene.gltf(filepath=(__import__("os").path.abspath(__file__).replace("\\","/").split("07_progetti")[0]+"../_sandbox/Gara3D/uscita/pixal4_armapari_r1536_s7.glb")); o=next(x for x in sc.objects if x.type=="MESH"); me=o.data; W=np.array(o.matrix_world)
v=np.empty(len(me.vertices)*3); me.vertices.foreach_get("co",v); v=v.reshape(-1,3)@W[:3,:3].T+W[:3,3]
lo,hi=v.min(0),v.max(0); k=1.0/(hi[2]-lo[2]); v=(v-[(lo[0]+hi[0])/2,0,lo[2]])*k; v[:,1]+=-1.038-v[:,1].min(); print("C scala",k,"min",v.min(0).round(3),"max",v.max(0).round(3))
f=np.empty(len(me.loops),int); me.loops.foreach_get("vertex_index",f); uv=np.empty(len(me.loops)*2); me.uv_layers[0].data.foreach_get("uv",uv); uv=uv.reshape(-1,2)
im={}
for n in me.materials[0].node_tree.nodes:
    if n.type=="TEX_IMAGE": im[n.image.name]=n.image; print("IMG",n.image.name,n.image.size[:],n.image.colorspace_settings.name,[l.to_node.type+"."+l.to_socket.name for x in n.outputs for l in x.links])
bc=next(n.image for n in me.materials[0].node_tree.nodes if n.type=="TEX_IMAGE" and any("Base Color" in l.to_socket.name for x in n.outputs for l in x.links)); px=np.array(bc.pixels[:],np.float32).reshape(bc.size[1],bc.size[0],4)[...,:3]
np.savez(D+"c.npz",v=v,f=f.reshape(-1,3),uv=uv,px=px)
q=me.vertices; inv=np.linalg.inv(W); 
o.matrix_world=__import__("mathutils").Matrix.Identity(4); o.parent=None; me.vertices.foreach_set("co",v.ravel()); me.update()
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; g=next(x for x in w.node_tree.nodes if x.type=="BACKGROUND"); g.inputs[0].default_value=(1,1,1,1); g.inputs[1].default_value=1.0
c=bpy.data.cameras.new("c"); cam=bpy.data.objects.new("c",c); sc.collection.objects.link(cam); sc.camera=cam; c.type="ORTHO"; c.clip_start=.001; r=sc.render; r.resolution_x=r.resolution_y=700; sc.view_settings.view_transform="Standard"
def sc_(n,az,el,p,s):
    x,e=math.radians(az),math.radians(el); d=Vector((math.sin(x)*math.cos(e),-math.cos(x)*math.cos(e),math.sin(e))); cam.location=Vector(p)+d*5; cam.rotation_euler=(-d).to_track_quat("-Z","Y").to_euler(); c.ortho_scale=s; r.filepath=D+f"render/confronto/_c{n}.png"; bpy.ops.render.render(write_still=True)
V=((0,(0,-.75,.58),.75),(-45,(0,-.75,.58),.8),(-90,(0,-.72,.58),.8),(-140,(0,-.65,.62),.8))
for i,(az,p,s) in enumerate(V): r.engine="BLENDER_EEVEE"; sc_(f"0{i}",az,3,p,s)
r.engine="BLENDER_WORKBENCH"; sh=sc.display.shading; sh.light="STUDIO"; sh.color_type="SINGLE"; sh.show_cavity=True
for i,(az,p,s) in enumerate(V): sc_(f"1{i}",az,3,p,s)
r.engine="BLENDER_EEVEE"
for i,(az,el,p,s) in enumerate(((-90,0,(0,0,.55),1.5),(0,89,(0,-.1,.5),1.7),(-150,20,(0,.2,.6),1.4),(90,0,(0,0,.55),1.5))): sc_(f"2{i}",az,el,p,s)
