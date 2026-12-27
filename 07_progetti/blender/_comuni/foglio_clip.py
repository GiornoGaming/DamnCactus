"""Foglio di fotogrammi di una clip, da due lati, per giudicare le pose. blender -b <anim.blend> -P foglio_clip.py -- <cartella> <Nome> <clip> <da> <a> <quanti> <uscita.jpg> [az=-30,-115] [lato=300] [colonne=8] [zoom=1] [osso=testa che la camera segue]"""
import bpy,sys,math,numpy as np
from mathutils import Vector
a=sys.argv[sys.argv.index("--")+1:]; C,NOME,CL,da,a_,q,US=a[:7]; da,a_,q=int(da),int(a_),int(q); K=dict(x.split("=",1) for x in a[7:]); L=int(K.get("lato",300)); CO=int(K.get("colonne",8)); AZ=[float(x) for x in K.get("az","-30,-115").split(",")]
sc=bpy.context.scene; ob=bpy.data.objects[f"SK_{NOME}_Rig"]; me=bpy.data.objects[f"SK_{NOME}"]; ac=bpy.data.actions[f"A_{NOME}_{CL}"]; ob.animation_data.action=ac; ob.animation_data.action_slot=ac.slots[0]
r=sc.render; r.engine="BLENDER_WORKBENCH"; sc.display.shading.light="STUDIO"; sc.display.shading.color_type="TEXTURE"; sc.display.shading.show_shadows=True; sc.display.shading.show_cavity=True; r.resolution_x=r.resolution_y=L; r.image_settings.file_format="PNG"; sc.view_settings.view_transform="Standard"
w=bpy.data.worlds.new("w"); sc.world=w; w.color=(.62,.62,.60); sc.display.shading.background_type="WORLD"
sc.frame_set(da); P=np.array([v.co for v in me.data.vertices]); lo,hi=P.min(0),P.max(0); M=max(hi-lo)*1.12/float(K.get("zoom",1)); ce=Vector((lo+hi)/2)
bpy.ops.mesh.primitive_grid_add(size=6*M,x_subdivisions=24,y_subdivisions=24); g=bpy.context.object; m=bpy.data.materials.new("g"); m.diffuse_color=(.5,.42,.3,1); g.data.materials.append(m); h=g.copy(); h.data=g.data.copy(); h.modifiers.new("w","WIREFRAME").thickness=.004*M; h.location.z=.001*M; m2=bpy.data.materials.new("l"); m2.diffuse_color=(.2,.16,.1,1); h.data.materials[0]=m2; sc.collection.objects.link(h)
c=bpy.data.cameras.new("c"); cam=bpy.data.objects.new("c",c); sc.collection.objects.link(cam); sc.camera=cam; c.type="ORTHO"; c.ortho_scale=M; F=[round(da+(a_-da)*i/max(1,q-1)) for i in range(q)]; R=(q+CO-1)//CO; T=np.zeros((R*len(AZ)*L,CO*L,3),"f4"); el=math.radians(float(K.get("el",8))); tmp=US.rsplit(".",1)[0]+"_t.png"
for i,f in enumerate(F):
    sc.frame_set(f); s=Vector((0,0,0))
    if "osso" in K: ce=ob.matrix_world @ ob.pose.bones[K["osso"]].head
    for j,az in enumerate(AZ):
        x=math.radians(az); d=Vector((math.sin(x)*math.cos(el),-math.cos(x)*math.cos(el),math.sin(el))); cam.location=ce+d*M*6; c.clip_end=20*M; c.clip_start=.01*M; cam.rotation_euler=(-d).to_track_quat("-Z","Y").to_euler(); r.filepath=tmp; bpy.ops.render.render(write_still=True)
        im=bpy.data.images.load(tmp,check_existing=False); p=np.empty(L*L*4,"f4"); im.pixels.foreach_get(p); bpy.data.images.remove(im); p=p.reshape(L,L,4)[::-1,:,:3].copy(); p[:3,:max(3,int(L*(f-da)/max(1,a_-da)))]=(1,.3,0); y=((i//CO)*len(AZ)+j)*L; T[y:y+L,(i%CO)*L:(i%CO+1)*L]=p
im=bpy.data.images.new("o",T.shape[1],T.shape[0]); q_=np.ones((*T.shape[:2],4),"f4"); q_[...,:3]=T[::-1]; im.pixels.foreach_set(q_.ravel()); im.filepath_raw=US; im.file_format="JPEG"; im.save(); print("FOGLIO",US,F)
