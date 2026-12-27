import bpy,sys,math
D=(__import__("os").path.abspath(__file__).replace("\\","/").split("07_progetti")[0]+"07_progetti/blender/armadillo/"); sys.path.insert(0,D); from pose_armadillo import *
sc=bpy.context.scene; ob=bpy.data.objects["SK_Armadillo_Rig"]; rig=Rig(ob); r=sc.render; r.engine="BLENDER_EEVEE"; r.resolution_x=r.resolution_y=600; r.image_settings.file_format="PNG"; sc.view_settings.view_transform="Standard"
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; g=next(x for x in w.node_tree.nodes if x.type=="BACKGROUND"); g.inputs[0].default_value=(.75,.77,.80,1); g.inputs[1].default_value=.9
s=bpy.data.lights.new("s","SUN"); s.energy=2; o=bpy.data.objects.new("s",s); o.rotation_euler=(math.radians(35),math.radians(-28),0); sc.collection.objects.link(o)
c=bpy.data.cameras.new("c"); cam=bpy.data.objects.new("c",c); sc.collection.objects.link(cam); sc.camera=cam; c.type="ORTHO"; c.clip_start=.01
L=[(CHIUSI,-40,10,(0,-.75,.55),.6),(MEZZI,-40,10,(0,-.75,.55),.6),(P(blink=.7),-10,15,(0,-.75,.55),.6),(FERMO,-90,50,(0,-.62,.7),.7),
 (P(lato=14,nyaw=14,hy=16,hr=6),60,25,(.1,-.55,.6),.9),(P(arco=12,neck=20,hp=8),-60,15,(0,-.6,.4),.9),(PASSO,-90,0,(0,-.3,.18),.55),(PASSO,-90,0,(0,.32,.18),.55),
 (PASSO,-120,-10,(0,-.05,.22),1.1),(P(pz=-.06,arco=6),-60,0,(0,-.25,.2),.7),(P(pz=-.06,arco=6),-140,0,(0,.3,.2),.7),(P(torce=-20,roll=10,hr=14),-90,20,(0,0,.6),1.3)]
for i,(p,az,el,ce,sca) in enumerate(L):
    rig.applica(p); x,e=math.radians(az),math.radians(el); d=Vector((math.sin(x)*math.cos(e),-math.cos(x)*math.cos(e),math.sin(e))); cam.location=Vector(ce)+d*6; cam.rotation_euler=(-d).to_track_quat("-Z","Y").to_euler(); c.ortho_scale=sca; r.filepath=D+f"render/pose/d{i:02d}.png"; bpy.ops.render.render(write_still=True)
