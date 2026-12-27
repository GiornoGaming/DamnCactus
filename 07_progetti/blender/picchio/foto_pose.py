"""Tavola di pose: blender -b picchio_rig_v001.blend -P foto_pose.py -- uscita"""
import bpy,sys,math,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from pose_picchio import *
sc=bpy.context.scene; ob=bpy.data.objects["SK_Picchio_Rig"]; rig=Rig(ob); me=bpy.data.objects["SK_Picchio"]; O=sys.argv[sys.argv.index("--")+1]
r=sc.render; r.engine="BLENDER_EEVEE"; r.resolution_x=r.resolution_y=520; r.image_settings.file_format="PNG"; r.image_settings.color_mode="RGBA"; r.film_transparent=True; sc.view_settings.view_transform="Standard"
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; g=next(x for x in w.node_tree.nodes if x.type=="BACKGROUND"); g.inputs[0].default_value=(.62,.64,.68,1); g.inputs[1].default_value=.75
fuoco=bpy.data.objects.new("f",None); sc.collection.objects.link(fuoco)
for e,d in((55,(-1.4,-2.2,1.8)),(20,(2.2,-1.2,.6)),(35,(.4,2.2,1.8))): l=bpy.data.lights.new("l","AREA"); l.size=1.6; l.energy=e*2.6; o=bpy.data.objects.new("l",l); o.parent=fuoco; o.location=Vector(d)*1.6; o.rotation_euler=(-o.location).to_track_quat("-Z","Y").to_euler(); sc.collection.objects.link(o)
c=bpy.data.cameras.new("c"); cam=bpy.data.objects.new("c",c); sc.collection.objects.link(cam); sc.camera=cam; c.type="ORTHO"
bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=.42,depth=3,location=(0,TRONCO-.42,.8)); tr=bpy.context.object; m=bpy.data.materials.new("t"); m.diffuse_color=(.1,.25,.14,1); m.use_nodes=True; next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED").inputs["Base Color"].default_value=(.07,.19,.10,1); tr.data.materials.append(m)
VISTE=(("a",-38,8),("b",-90,0),("c",150,12))
for n,p,t in(("chiuso",FERMO,0),("volo_su",dict(VOLO,flap=48,fea=-8,feb=-10,fec=-14),0),("volo_giu",dict(VOLO,flap=-42,fea=8,feb=10,fec=14),0),("volo_chiuso",dict(VOLO,fold=1,drop=0,elb=0,wri=0),0),("appeso",APPESO,1),("carica",CARICA,1),("colpo",COLPO,1)):
    rig.applica(p); bpy.context.view_layer.update(); D=rig.calcola(p); tr.hide_render=not t; print("POSA",n,"becco",[round(x,3) for x in punta(D,rig)],"gamba manca",round(rig.tirata,3))
    dg=me.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; co=[me.matrix_world @ v.co for v in list(dg.vertices)[::7]]; lo=Vector(map(min,zip(*co))); hi=Vector(map(max,zip(*co))); ce=(lo+hi)/2; fuoco.location=ce; c.ortho_scale=max((hi-lo))*1.12
    for v,az,el in VISTE:
        if t and v=="c": az=62
        x,e=math.radians(az),math.radians(el); fuoco.rotation_euler.z=x; d=Vector((math.sin(x)*math.cos(e),-math.cos(x)*math.cos(e),math.sin(e))); cam.location=ce+d*6; cam.rotation_euler=(-d).to_track_quat("-Z","Y").to_euler(); r.filepath=f"{O}/posa_{n}_{v}.png"; bpy.ops.render.render(write_still=True)
