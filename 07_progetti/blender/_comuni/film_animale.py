"""Filmato e misure delle clip di un animale. blender -b <anim.blend> -P film_animale.py -- <cartella> <Nome> <a|b|misure> "attesa,camminata:4,..." [piedi=hand_l,...] [az=-38] [el=12] [zoom=1]"""
import bpy,sys,math,json,os,random,numpy as np
from mathutils import Vector
a=sys.argv[sys.argv.index("--")+1:]; C,NOME,V,SEQ=a[:4]; K=dict(x.split("=",1) for x in a[4:]); D=(__import__("os").path.abspath(__file__).replace("\\","/").split("07_progetti")[0]+"07_progetti/blender/")+C+"/"; O=D+"render/film"; os.makedirs(O,exist_ok=True); J=json.load(open(D+"animazioni.json"))["clip"]; sc=bpy.context.scene; ob=bpy.data.objects[f"SK_{NOME}_Rig"]; me_=bpy.data.objects[f"SK_{NOME}"]
def metti(n): ac=bpy.data.actions[f"A_{NOME}_{n}"]; ob.animation_data.action=ac; ob.animation_data.action_slot=ac.slots[0]
def co(m): v=np.empty(len(m.vertices)*3); m.vertices.foreach_get("co",v); return v.reshape(-1,3)
dg=lambda:bpy.context.evaluated_depsgraph_get()
if V=="misure":
    me=me_.data; E=np.empty(len(me.edges)*2,int); me.edges.foreach_get("vertices",E); E=E.reshape(-1,2); R=co(me); H=np.ptp(R[:,2]); l0=np.linalg.norm(R[E[:,0]]-R[E[:,1]],axis=1); ok=l0>.004*H; nomi=[g.name for g in me_.vertex_groups]; ma=np.array([max(v.groups,key=lambda g:g.weight).group for v in me.vertices]); pie=K.get("piedi","").split(",") if K.get("piedi") else []; PV={k:np.where(ma==nomi.index(k))[0] for k in pie}
    for nome,c in J.items():
        metti(nome); peg=np.zeros(len(E)); zm=[]; T={k:[] for k in pie}; N=c["fotogrammi"]
        for f in range(0,N+1,1 if N<70 else 3):
            sc.frame_set(f); P=co(me_.evaluated_get(dg()).data); i=P[:,2].argmin(); zm.append((round(float(P[i,2]/H),4),nomi[ma[i]],f)); peg=np.maximum(peg,np.where(ok,np.linalg.norm(P[E[:,0]]-P[E[:,1]],axis=1)/np.maximum(l0,1e-9),0)); primo=P if f==0 else primo
            for k,ix in PV.items():
                j=ix[P[ix,2].argmin()]; T[k].append((f,P[j,1],P[j,2],0 if f==0 else P[T[k][-1][4],1]-T[k][-1][1],j))      # quanto si e' mosso il punto che toccava terra
        print("ANIM",nome,"piu' basso",min(zm),"stirati >2:",int((peg>2).sum()),"max",round(float(peg.max()),1),nomi[ma[E[peg.argmax(),0]]],"giunzione",round(float(np.linalg.norm(P-primo,axis=1).max()/H),5) if c["ciclo"] else "-","zampa manca",c.get("zampa_manca"))
        if "velocita" in c:
            for k,L in T.items():
                L=np.array(L); giu=np.where(L[:,2]<L[:,2].min()+.004*H)[0]; v=[L[j+1,3]*60 for j in giu if j+1 in giu]
                if v: print("ANIM   ",k,"in appoggio",round(float(np.percentile(v,10)),3),round(float(np.percentile(v,90)),3),"dichiarata",round(c["velocita"],3))
    sys.exit()
r=sc.render; r.engine="BLENDER_EEVEE"; sc.eevee.taa_render_samples=16; r.resolution_x=r.resolution_y=640; r.image_settings.file_format="JPEG"; r.image_settings.quality=92; sc.view_settings.view_transform="Standard"
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; g=next(x for x in w.node_tree.nodes if x.type=="BACKGROUND"); g.inputs[0].default_value=(.45,.60,.78,1); g.inputs[1].default_value=.85; s=bpy.data.lights.new("s","SUN"); s.energy=2.3; s.angle=.05; o=bpy.data.objects.new("s",s); o.rotation_euler=(math.radians(36),math.radians(-30),0); sc.collection.objects.link(o)
def mat(n,c): m=bpy.data.materials.new(n); m.use_nodes=True; b=next(x for x in m.node_tree.nodes if x.type=="BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value=(*c,1); b.inputs["Roughness"].default_value=.9; return m
metti(SEQ.split(",")[0].split(":")[0]); sc.frame_set(0); P=co(me_.evaluated_get(dg()).data); lo,hi=P.min(0),P.max(0); M=max(hi-lo)*1.08; PE=6.*M; random.seed(4)
bpy.ops.mesh.primitive_plane_add(size=60*M); bpy.context.object.data.materials.append(mat("sab",(.55,.24,.09))); suolo=bpy.data.objects.new("suolo",None); sc.collection.objects.link(suolo); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1); k0=bpy.context.object; k0.data.materials.append(mat("sas",(.30,.13,.06))); k0.location=(0,0,-9*M)
for i in range(110):
    x=random.uniform(-3,3)*M; y=random.uniform(0,PE)
    if abs(x)<(hi[0]-lo[0])*.62: continue
    q=random.uniform(.012,.035)*M
    for h in(-2,-1,0,1): k=k0.copy(); k.parent=suolo; k.location=(x,y+h*PE,0); k.scale=(q*1.3,q,q*.6); k.rotation_euler.z=i; sc.collection.objects.link(k)
c=bpy.data.cameras.new("c"); cam=bpy.data.objects.new("c",c); sc.collection.objects.link(cam); sc.camera=cam; c.lens=50; c.clip_start=.01*M; az,el=(float(K.get("az",-38)),float(K.get("el",12))) if V=="a" else (float(K.get("azb",-90)),float(K.get("elb",4))); x,e=math.radians(az),math.radians(el); q=Vector((math.sin(x)*math.cos(e),-math.cos(x)*math.cos(e),math.sin(e))); ce=Vector((lo+hi)/2); cam.location=ce+q*M*1.75/float(K.get("zoom",1)); cam.rotation_euler=(-q).to_track_quat("-Z","Y").to_euler()
i=0; corsa=0.
for z in SEQ.split(","):
    n,gi=(z.split(":")+["1"])[:2]; metti(n); N=J[n]["fotogrammi"]; v=J[n].get("velocita",0)
    for k in range(0,N*int(gi),2): sc.frame_set(k%N if J[n]["ciclo"] else k); corsa+=v*2/60; suolo.location.y=corsa%PE; r.filepath=f"{O}/{V}_{i:04d}.jpg"; bpy.ops.render.render(write_still=True); i+=1
open(O+"/quanti.txt","w").write(str(i)); print("FILM",V,i)
