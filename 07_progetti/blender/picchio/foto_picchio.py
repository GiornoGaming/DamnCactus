"""Stesse foto per ogni versione. blender -b --factory-startup -P foto_picchio.py -- nome file.(glb|blend) cartella"""
import bpy,sys,math
from mathutils import Vector
n,f,P=sys.argv[sys.argv.index("--")+1:][:3]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
if f.endswith("glb"): bpy.ops.import_scene.gltf(filepath=f)
else:
    with bpy.data.libraries.load(f) as (a,b): b.objects=[x for x in a.objects if x.startswith("Picchio")]
    for o in b.objects: sc.collection.objects.link(o)
bpy.context.view_layer.update(); ms=[o for o in sc.objects if o.type=="MESH"]
pt=[o.matrix_world @ v.co for o in ms for v in list(o.data.vertices)[::5]]; lo=Vector(map(min,zip(*pt))); hi=Vector(map(max,zip(*pt))); c0=(lo+hi)/2; H=hi.z-lo.z
r=sc.render; r.image_settings.file_format="PNG"; r.image_settings.color_mode="RGBA"; r.film_transparent=True; r.resolution_x=r.resolution_y=900; sc.view_settings.view_transform="Standard"
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; g=next(x for x in w.node_tree.nodes if x.type=="BACKGROUND"); g.inputs[0].default_value=(.62,.64,.68,1); g.inputs[1].default_value=.75
rig=bpy.data.objects.new("rig",None); rig.location=c0; sc.collection.objects.link(rig)
for e,d in((55,(-1.4,-2.2,1.8)),(20,(2.2,-1.2,.6)),(35,(.4,2.2,1.8))):
    l=bpy.data.lights.new("l","AREA"); l.size=H; l.energy=e*H*H; o=bpy.data.objects.new("l",l); o.parent=rig; o.location=Vector(d)*H; o.rotation_euler=(-o.location).to_track_quat("-Z","Y").to_euler(); sc.collection.objects.link(o)
c=bpy.data.cameras.new("c"); cam=bpy.data.objects.new("c",c); sc.collection.objects.link(cam); sc.camera=cam; c.type="ORTHO"; c.ortho_scale=H*1.24; c.clip_start=.001
def scatta(t,az,el):
    x,e=math.radians(az),math.radians(el); rig.rotation_euler.z=x; d=Vector((math.sin(x)*math.cos(e),-math.cos(x)*math.cos(e),math.sin(e))); cam.location=c0+d*H*4; cam.rotation_euler=(-d).to_track_quat("-Z","Y").to_euler(); r.filepath=f"{P}/{n}_{t}.png"; bpy.ops.render.render(write_still=True)
r.engine="BLENDER_EEVEE"
for t,x,e in(("fronte",0,0),("trequarti",-40,10),("lato",-90,0),("retro",180,0)): scatta(t,x,e)
if "vicini" in sys.argv:
    base=c.ortho_scale; k=H/1.57
    def vicino(t,az,el,p,q=.95):
        global c0; o=c0; c0=Vector((p[0]*k,p[1]*k,lo.z+p[2]*k)); c.ortho_scale=q*k; scatta(t,az,el); c0=o
    vicino("viso",-38,6,(0,.02,1.25)); vicino("nuca",145,18,(0,.15,1.25)); vicino("occhio",-30,3,(-.10,-.2,1.2),.42); vicino("ala",160,8,(.45,.05,.6)); vicino("taglio",-90,0,(-.45,.06,.62),.62); vicino("taglio_sopra",-95,38,(-.40,.06,.66),.62); vicino("taglio_retro",-125,12,(-.42,.06,.60),.62); vicino("petto",-20,2,(0,0,.6),.8); c.ortho_scale=base
r.engine="BLENDER_WORKBENCH"; s=sc.display.shading; s.light="STUDIO"; s.color_type="SINGLE"; s.single_color=(.62,.62,.64); s.show_cavity=True; s.cavity_type="BOTH"
scatta("argilla",-40,10)
print("FOTO",n,"tri",sum(len(p.vertices)-2 for o in ms for p in o.data.polygons),"dim",[round(k,3) for k in hi-lo])
