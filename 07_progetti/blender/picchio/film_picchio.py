"""Filmato delle animazioni vere del file: volo in ciclo, poi arrivo, attesa, beccata, partenza. -- cartella vista(a|b)"""
import bpy,sys,math,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from pose_picchio import TRONCO,Vector
O,V=sys.argv[sys.argv.index("--")+1:][:2]; sc=bpy.context.scene; ob=bpy.data.objects["SK_Picchio_Rig"]; r=sc.render; r.engine="BLENDER_EEVEE"; sc.eevee.taa_render_samples=16; r.resolution_x=r.resolution_y=640; r.image_settings.file_format="JPEG"; r.image_settings.quality=92; sc.view_settings.view_transform="Standard"
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; g=next(x for x in w.node_tree.nodes if x.type=="BACKGROUND"); g.inputs[0].default_value=(.42,.58,.78,1); g.inputs[1].default_value=.8
s=bpy.data.lights.new("s","SUN"); s.energy=2.1; s.angle=.05; o=bpy.data.objects.new("s",s); o.rotation_euler=(math.radians(38),math.radians(-30),0); sc.collection.objects.link(o)
bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=.42,depth=7,location=(0,TRONCO-.42,.2)); tr=bpy.context.object; m=bpy.data.materials.new("t"); m.use_nodes=True; b=next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value=(.07,.19,.10,1); b.inputs["Roughness"].default_value=.7; tr.data.materials.append(m)
c=bpy.data.cameras.new("c"); cam=bpy.data.objects.new("c",c); sc.collection.objects.link(cam); sc.camera=cam; c.lens=50
def vista(az,el,ce,di): x,e=math.radians(az),math.radians(el); d=Vector((math.sin(x)*math.cos(e),-math.cos(x)*math.cos(e),math.sin(e))); cam.location=Vector(ce)+d*di; cam.rotation_euler=(-d).to_track_quat("-Z","Y").to_euler()
i=0
def clip(n,a,b,passo=2,prima=None):
    global i
    ac=bpy.data.actions["A_Picchio_"+n]; ob.animation_data.action=ac; ob.animation_data.action_slot=ac.slots[0]
    for f in range(a,b,passo):
        if prima: prima(f)
        sc.frame_set(f); r.filepath=f"{O}/{V}_{i:04d}.jpg"; bpy.ops.render.render(write_still=True); i+=1
tr.hide_render=True; vista(-42 if V=="a" else -90,14 if V=="a" else 2,(0,-.05,.70),3.5)
for _ in range(2): clip("volo",0,80)
tr.hide_render=False; vista(-68 if V=="a" else 48,6 if V=="a" else 14,(0,-.02,.74),3.9)
clip("posa",0,56); clip("attesa",0,130); clip("beccata",0,108); clip("beccata",0,108); clip("decollo",0,44); print("FILM",V,i)
