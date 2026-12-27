"""Ingrandimenti del leggero, a colori e in grigio (pezzi colorati). blender -b --factory-startup -P zoom.py"""
import bpy,math
from mathutils import Vector
D=(__import__("os").path.abspath(__file__).replace("\\","/").split("07_progetti")[0]+"07_progetti/blender/armadillo/"); bpy.ops.wm.open_mainfile(filepath=D+"armadillo_leggero_v001.blend"); sc=bpy.context.scene; r=sc.render; r.resolution_x=r.resolution_y=640; r.film_transparent=False; sc.view_settings.view_transform="Standard"
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; g=next(x for x in w.node_tree.nodes if x.type=="BACKGROUND"); g.inputs[0].default_value=(.8,.82,.86,1); g.inputs[1].default_value=1.1
c=bpy.data.cameras.new("c"); cam=bpy.data.objects.new("c",c); sc.collection.objects.link(cam); sc.camera=cam; c.type="ORTHO"; c.clip_start=.001
for i,o in enumerate(o for o in sc.objects if o.type=="MESH"): o.color=((.85,.35,.3,1) if "testa" in o.name else (.3,.6,.9,1) if "pelle" in o.name else (.6,.6,.6,1))
V=[(-20,60,(0,-.55,.72),.42),(0,35,(0,-.55,.72),.42),(-70,10,(-.17,-.62,.72),.26),(-35,5,(-.17,-.55,.52),.34)]
for m in(0,1):
    r.engine="BLENDER_WORKBENCH" if m else "BLENDER_EEVEE"; s=sc.display.shading; s.light="STUDIO"; s.color_type="OBJECT"; s.show_backface_culling=bool(m)
    for i,(az,el,p,q) in enumerate(V): x,e=math.radians(az),math.radians(el); d=Vector((math.sin(x)*math.cos(e),-math.cos(x)*math.cos(e),math.sin(e))); cam.location=Vector(p)+d*5; cam.rotation_euler=(-d).to_track_quat("-Z","Y").to_euler(); c.ortho_scale=q; r.filepath=D+f"render/confronto/_z{m}{i}.png"; bpy.ops.render.render(write_still=True)
