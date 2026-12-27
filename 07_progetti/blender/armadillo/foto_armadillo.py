"""Stesse foto per ogni versione. blender -b --factory-startup -P foto_picchio.py -- nome file.(glb|blend) cartella"""
import bpy,sys,math
from mathutils import Vector
n,f,P=sys.argv[sys.argv.index("--")+1:][:3]; GIRO=float(next((a[5:] for a in sys.argv if a.startswith("giro=")),0))
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
if f.endswith("glb"): bpy.ops.import_scene.gltf(filepath=f)
else:
    with bpy.data.libraries.load(f) as (a,b): b.objects=[x for x in a.objects if x.startswith("Armadillo")]
    for o in b.objects: sc.collection.objects.link(o)
if GIRO:
    pv=bpy.data.objects.new("pv",None); sc.collection.objects.link(pv)
    for o in [o for o in sc.objects if o.parent is None and o is not pv]: o.parent=pv
    pv.rotation_euler.z=math.radians(GIRO)
bpy.context.view_layer.update(); ms=[o for o in sc.objects if o.type=="MESH"]
pt=[o.matrix_world @ v.co for o in ms for v in list(o.data.vertices)[::5]]; lo=Vector(map(min,zip(*pt))); hi=Vector(map(max,zip(*pt))); c0=(lo+hi)/2; H=hi.z-lo.z
r=sc.render; r.image_settings.file_format="PNG"; r.image_settings.color_mode="RGBA"; r.film_transparent=True; r.resolution_x=r.resolution_y=900; sc.view_settings.view_transform="Standard"
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; g=next(x for x in w.node_tree.nodes if x.type=="BACKGROUND"); g.inputs[0].default_value=(.62,.64,.68,1); g.inputs[1].default_value=.75
rig=bpy.data.objects.new("rig",None); rig.location=c0; sc.collection.objects.link(rig)
for e,d in((55,(-1.4,-2.2,1.8)),(20,(2.2,-1.2,.6)),(35,(.4,2.2,1.8))):
    l=bpy.data.lights.new("l","AREA"); l.size=H; l.energy=e*H*H; o=bpy.data.objects.new("l",l); o.parent=rig; o.location=Vector(d)*H; o.rotation_euler=(-o.location).to_track_quat("-Z","Y").to_euler(); sc.collection.objects.link(o)
c=bpy.data.cameras.new("c"); cam=bpy.data.objects.new("c",c); sc.collection.objects.link(cam); sc.camera=cam; c.type="ORTHO"; c.ortho_scale=max(H,(hi-lo).y)*1.10; c.clip_start=.001
def scatta(t,az,el):
    x,e=math.radians(az),math.radians(el); rig.rotation_euler.z=x; c.ortho_scale=H*1.22 if t in("fronte","retro") else (hi-lo).y*(1.06 if t=="lato" else .92); d=Vector((math.sin(x)*math.cos(e),-math.cos(x)*math.cos(e),math.sin(e))); cam.location=c0+d*H*4; cam.rotation_euler=(-d).to_track_quat("-Z","Y").to_euler(); r.filepath=f"{P}/{n}_{t}.png"; bpy.ops.render.render(write_still=True)
r.engine="BLENDER_EEVEE"
for t,x,e in(("fronte",0,0),("trequarti",-40,10),("lato",-90,0),("retro",180,0)): scatta(t,x,e)
if "vicini" in sys.argv:
    def vicino(t,az,el,p,q):
        x,e=math.radians(az),math.radians(el); rig.rotation_euler.z=x; d=Vector((math.sin(x)*math.cos(e),-math.cos(x)*math.cos(e),math.sin(e))); P_=Vector(p); cam.location=P_+d*6; cam.rotation_euler=(-d).to_track_quat("-Z","Y").to_euler(); c.ortho_scale=q; r.filepath=f"{P}/{n}_v_{t}.png"; bpy.ops.render.render(write_still=True)
    vicino("viso",-28,4,(0,-.72,.56),.80); vicino("profilo",-90,2,(0,-.66,.58),.85); vicino("nuca",-140,28,(0,-.45,.66),.9); vicino("fianco",-90,5,(0,.05,.60),1.0); vicino("sopra",-20,60,(0,-.55,.70),.80); vicino("dietro",-155,12,(0,.6,.50),1.2)
r.engine="BLENDER_WORKBENCH"; s=sc.display.shading; s.light="STUDIO"; s.color_type="SINGLE"; s.single_color=(.62,.62,.64); s.show_cavity=True; s.cavity_type="BOTH"
scatta("argilla",-40,10)
print("FOTO",n,"tri",sum(len(p.vertices)-2 for o in ms for p in o.data.polygons),"dim",[round(k,3) for k in hi-lo])
