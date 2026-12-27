"""Foglio di un modello (glb o blend) da 8 lati piu' vicino al muso, a colori e solo forma. blender -b --factory-startup -P foto_giro.py -- <file> <uscita.jpg> [viso=x,y,z,larghezza] [giro=0]"""
import bpy,sys,math,os,tempfile
from mathutils import Vector
a=sys.argv[sys.argv.index("--")+1:]; F,O=a[:2]; K=dict(x.split("=") for x in a[2:]); T=tempfile.mkdtemp()
if F.endswith(".blend"): bpy.ops.wm.open_mainfile(filepath=F)
else: bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=F)
sc=bpy.context.scene; bpy.context.view_layer.update(); ms=[o for o in sc.objects if o.type=="MESH" and not o.hide_render]; pt=[o.matrix_world @ v.co for o in ms for v in list(o.data.vertices)[::3]]; lo=Vector(map(min,zip(*pt))); hi=Vector(map(max,zip(*pt))); c0=(lo+hi)/2; R=max((p-c0).length for p in pt)
r=sc.render; S=420; r.resolution_x=r.resolution_y=S; r.image_settings.file_format="PNG"; sc.view_settings.view_transform="Standard"; w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; g=next(x for x in w.node_tree.nodes if x.type=="BACKGROUND"); g.inputs[0].default_value=(1,1,1,1); g.inputs[1].default_value=.7
c=bpy.data.cameras.new("c"); cam=bpy.data.objects.new("c",c); sc.collection.objects.link(cam); sc.camera=cam; c.clip_start=.01; c.angle=math.radians(24); l=bpy.data.lights.new("l","SUN"); l.energy=2.2; o=bpy.data.objects.new("l",l); sc.collection.objects.link(o); o.parent=cam; o.rotation_euler=(math.radians(-35),math.radians(-30),0)
def punta(az,el,m,d): x,e=math.radians(az),math.radians(el); q=Vector((math.sin(x)*math.cos(e),-math.cos(x)*math.cos(e),math.sin(e))); cam.location=m+q*d; cam.rotation_euler=(-q).to_track_quat("-Z","Y").to_euler()
G=float(K.get("giro",0)); V=[(0,3),(-45,10),(-90,3),(-135,15),(180,8),(90,3),(20,60),(0,-35)]; fs=[]; s=sc.display.shading; s.light="STUDIO"; s.color_type="SINGLE"; s.single_color=(.72,.70,.68); s.show_cavity=True; s.cavity_type="BOTH"
vis=[float(x) for x in K["viso"].split(",")] if "viso" in K else None
for t,en in(("c","BLENDER_EEVEE"),("f","BLENDER_WORKBENCH")):
    r.engine=en
    for i,(az,el) in enumerate(V): punta(G+az,el,c0,R/math.sin(math.radians(12))*.95); r.filepath=f"{T}/{t}{i}.png"; bpy.ops.render.render(write_still=True); fs.append(r.filepath)
    if vis:
        for i,(az,el) in enumerate(((0,3),(-40,5),(-90,3),(40,25))): punta(G+az,el,Vector(vis[:3]),vis[3]/2/math.tan(math.radians(12))); r.filepath=f"{T}/{t}v{i}.png"; bpy.ops.render.render(write_still=True); fs.append(r.filepath)
import numpy as np
n=12 if vis else 8; col=n//2 if vis else 4; rig=len(fs)//col; tela=np.ones((rig*S,col*S,4),np.float32)
for i,f in enumerate(fs):
    im=bpy.data.images.load(f); p=np.empty(S*S*4,np.float32); im.pixels.foreach_get(p); y,x=i//col,i%col; tela[(rig-1-y)*S:(rig-y)*S,x*S:(x+1)*S]=p.reshape(S,S,4)
u=bpy.data.images.new("u",col*S,rig*S); u.pixels.foreach_set(tela.ravel()); r.image_settings.file_format="JPEG"; r.image_settings.quality=90; r.resolution_x,r.resolution_y=col*S,rig*S; u.filepath_raw=O; u.file_format="JPEG"; u.save(); print("FOTO",O,"da",[round(x,3) for x in lo],"a",[round(x,3) for x in hi],"tri",sum(len(p.vertices)-2 for o in ms for p in o.data.polygons))
