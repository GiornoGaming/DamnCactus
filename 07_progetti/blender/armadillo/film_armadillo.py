"""Filmato delle animazioni vere del file, con un mucchietto di spine di prova (solo per il filmato). -- vista(a|b)"""
import bpy,sys,math,json,random
D=(__import__("os").path.abspath(__file__).replace("\\","/").split("07_progetti")[0]+"07_progetti/blender/armadillo/"); sys.path.insert(0,D); from pose_armadillo import *
V=sys.argv[sys.argv.index("--")+1]; O=D+"render/film"; J=json.load(open(D+"animazioni.json"))["clip"]; sc=bpy.context.scene; ob=bpy.data.objects["SK_Armadillo_Rig"]; r=sc.render; r.engine="BLENDER_EEVEE"; sc.eevee.taa_render_samples=16; r.resolution_x=r.resolution_y=640; r.image_settings.file_format="JPEG"; r.image_settings.quality=92; sc.view_settings.view_transform="Standard"
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; g=next(x for x in w.node_tree.nodes if x.type=="BACKGROUND"); g.inputs[0].default_value=(.45,.60,.78,1); g.inputs[1].default_value=.85
s=bpy.data.lights.new("s","SUN"); s.energy=2.3; s.angle=.05; o=bpy.data.objects.new("s",s); o.rotation_euler=(math.radians(36),math.radians(-30),0); sc.collection.objects.link(o)
def mat(n,c,ru=.9): m=bpy.data.materials.new(n); m.use_nodes=True; b=next(x for x in m.node_tree.nodes if x.type=="BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value=(*c,1); b.inputs["Roughness"].default_value=ru; return m
sab,sas,spi=mat("sab",(.55,.24,.09)),mat("sas",(.30,.13,.06)),mat("spi",(.80,.66,.42),.5); random.seed(4)
bpy.ops.mesh.primitive_plane_add(size=60); bpy.context.object.data.materials.append(sab); suolo=bpy.data.objects.new("suolo",None); sc.collection.objects.link(suolo); PE=6.
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1); k0=bpy.context.object; k0.data.materials.append(sas); k0.location=(0,0,-9)
for i in range(90):                                                                    # sassolini che scorrono: si vede se i piedi pattinano
    x=random.uniform(-3,3); y=random.uniform(0,PE)
    if abs(x)<.42: continue
    q=random.uniform(.012,.04)
    for h in(-2,-1,0,1): k=k0.copy(); k.parent=suolo; k.location=(x,y+h*PE,0); k.scale=(q*1.3,q,q*.6); k.rotation_euler.z=i; sc.collection.objects.link(k)
c=bpy.data.cameras.new("c"); cam=bpy.data.objects.new("c",c); sc.collection.objects.link(cam); sc.camera=cam; c.lens=50
az,el,ce,di=(-38,12,(0,-.06,.50),4.0) if V=="a" else (-90,3,(0,.0,.50),4.25)
x,e=math.radians(az),math.radians(el); d=Vector((math.sin(x)*math.cos(e),-math.cos(x)*math.cos(e),math.sin(e))); cam.location=Vector(ce)+d*di; cam.rotation_euler=(-d).to_track_quat("-Z","Y").to_euler()
# spine: posto a terra davanti al muso, posto sulla schiena (sull'osso "carico"), lancio e volo in unita' del modello
G_=24.; bpy.ops.mesh.primitive_cone_add(vertices=8,radius1=.011,radius2=.001,depth=.34); sp0=bpy.context.object; sp0.data.materials.append(spi); sp0.location=(0,0,-9); SP=[]
for i in range(26):
    k=sp0.copy(); sc.collection.objects.link(k); a=random.uniform(0,6.28); te=Vector((random.uniform(-.17,.17),-1.02+random.uniform(-.10,.08),.012+.01*(i%4))); su=Vector((random.gauss(0,.085),random.gauss(0,.085),0)); su.z=-.012-.75*(su.x**2+su.y**2)+.011*(i%7); SP.append(dict(o=k,te=te,ra=Euler((math.radians(90),0,a)).to_quaternion(),su=su,rs=Euler((math.radians(90+random.uniform(-16,16)),0,random.uniform(0,6.28))).to_quaternion(),v=Vector((random.uniform(-1.9,1.9),random.uniform(-.9,1.2),random.uniform(2.6,4.2))),t0=random.uniform(20,50),gi=random.uniform(-9,9)))
RB={b.name:b.matrix_local.copy() for b in ob.data.bones}
def osso(n): return ob.pose.bones[n].matrix@RB[n].inverted()
CAR=ob.data.bones["carico"].head_local.copy()
def spine(stato,f):
    Mc=osso("carico"); Mt=osso("head")
    for s_ in SP:
        k=s_["o"]; k.rotation_mode="QUATERNION"; sch=Mc@(CAR+s_["su"]); rsc=Mc.to_quaternion()@s_["rs"]; k.hide_render=False
        if stato=="via": k.hide_render=True
        elif stato=="su": k.location=sch; k.rotation_quaternion=rsc
        elif stato=="raccolta":
            pr,la,ar=[J["raccolta"][x]*60 for x in("presa_s","lancio_s","arrivo_s")]
            if f<pr-4: k.location=s_["te"]; k.rotation_quaternion=s_["ra"]
            elif f<la:
                u=(f-pr+4)/(la-pr+4); mu=Mt@Vector((s_["su"].x*.6,-.97,.55)); k.location=s_["te"].lerp(mu,dolce(u)); k.rotation_quaternion=s_["ra"]; s_["da"]=k.location.copy()
            elif f<ar: t=(f-la)/60; T=(ar-la)/60; z=CAR+s_["su"]; p0=s_["da"]; vz=(z.z-p0.z)/T+.5*G_*T; k.location=(p0.x+(z.x-p0.x)*t/T,p0.y+(z.y-p0.y)*t/T,p0.z+vz*t-.5*G_*t*t); k.rotation_quaternion=s_["ra"].slerp(s_["rs"],t/T)@Euler((6.283*t/T,0,0)).to_quaternion()
            else: k.location=sch; k.rotation_quaternion=rsc
        elif stato=="scarico":
            if f<s_["t0"]: k.location=sch; k.rotation_quaternion=rsc; s_["da"]=sch.copy(); s_["rd"]=rsc.copy()
            else:
                t=(f-s_["t0"])/60; v=s_["v"]; v=Vector((v.x+math.copysign(.9,v.x),v.y,v.z)); p0=s_["da"]; tt=(v.z+math.sqrt(v.z**2+2*G_*(p0.z-.012)))/G_; t=min(t,tt); k.location=(p0.x+v.x*t,p0.y+v.y*t,max(.012,p0.z+v.z*t-.5*G_*t*t)); R_=s_["rd"]@Euler((0,s_["gi"]*t,s_["gi"]*t*.5)).to_quaternion(); k.rotation_quaternion=R_.slerp(s_["ra"],dolce(t/tt))
def dolce(t): t=max(0,min(1,t)); return t*t*(3-2*t)
i=0; corsa=0.
def clip(n,giri=1,stato="via",a=0,passo=2):
    global i,corsa
    ac=bpy.data.actions["A_Armadillo_"+n]; ob.animation_data.action=ac; ob.animation_data.action_slot=ac.slots[0]; N=J[n]["fotogrammi"]; v=J[n].get("velocita",0)
    for k in range(a,N*giri,passo):
        sc.frame_set(k%N if J[n]["ciclo"] else k); corsa+=v*passo/60; suolo.location.y=corsa%PE; bpy.context.view_layer.update(); spine(stato,k); r.filepath=f"{O}/{V}_{i:04d}.jpg"; bpy.ops.render.render(write_still=True); i+=1
clip("attesa"); clip("raccolta",stato="raccolta"); clip("camminata",5,"su"); clip("trotto",8,"su"); clip("scarico",stato="scarico"); print("FILM",V,i)
