"""Serpente a sonagli: testa dal generatore (bocca tagliata, interno, denti, lingua), corpo da script che prolunga il collo vero, sonaglio. Un foglio UV solo.
A riposo e' dritto: testa verso -Y, asse a z=ZR. blender -b --factory-startup -P crea_serpente.py -> serpente_rig_v001.blend, forma.json, texture/"""
import bpy,bmesh,sys,math,json,time,numpy as np
from mathutils import Vector,Matrix; from mathutils.bvhtree import BVHTree
sys.path.insert(0,(__import__("os").path.abspath(__file__).replace("\\","/").split("07_progetti")[0]+"07_progetti/blender/_comuni")); import pezzi as pz
D=(__import__("os").path.abspath(__file__).replace("\\","/").split("07_progetti")[0]+"07_progetti/blender/serpente/"); RIS=4096; t0=time.time(); dico=lambda *a:print("SER",round(time.time()-t0),"s",*a,flush=True); ss=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1))
YC=.40; ZR=.30; LC=9.2; NG=36; rng=np.random.default_rng(5)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; bpy.ops.import_scene.gltf(filepath=(__import__("os").path.abspath(__file__).replace("\\","/").split("07_progetti")[0]+"../_sandbox/Gara3D/uscita/pixal4_serpente_r1536_s42.glb")); A=next(o for o in sc.objects if o.type=="MESH"); bpy.context.view_layer.update(); W=A.matrix_world.copy(); A.parent=None; A.data.transform(W); A.matrix_world=Matrix(); A.name="ALTA"
for o in list(sc.objects):
    if o is not A: bpy.data.objects.remove(o,do_unlink=True)
def co(m): v=np.empty(len(m.vertices)*3); m.vertices.foreach_get("co",v); return v.reshape(-1,3)
v=co(A.data); cx=(v[:,0].min()+v[:,0].max())/2; q=np.abs(v[:,1]-.38)<.03; ZC=(v[q,2].min()+v[q,2].max())/2; A.data.transform(Matrix.Translation((-cx,0,ZR-ZC))); v=co(A.data); A.data.shade_smooth(); dico("testa",v.min(0).round(3),v.max(0).round(3),"centro collo",round(ZC,3))
# ---------- mappa cilindrica del collo: colore e raggio per (y, angolo)
me=A.data; T_=np.empty(len(me.loops),int); me.loops.foreach_get("vertex_index",T_); uv=np.empty(len(me.loops)*2); me.uv_layers[0].data.foreach_get("uv",uv); uv=uv.reshape(-1,2); Tq=np.array([p.loop_total for p in me.polygons]); assert (Tq==3).all(); T_=T_.reshape(-1,3); uvt=uv.reshape(-1,3,2)
nt=me.materials[0].node_tree; bs=next(n for n in nt.nodes if n.type=="BSDF_PRINCIPLED"); im=bs.inputs["Base Color"].links[0].from_node.image; px=np.empty(im.size[0]*im.size[1]*4,np.float32); im.pixels.foreach_get(px); px=px.reshape(im.size[1],im.size[0],4)[...,:3]
bt=BVHTree.FromPolygons(v.tolist(),T_.tolist()); NY,NF=330,1400; Y0,Y1=.18,YC; ys=np.linspace(Y0,Y1,NY); fs=np.arange(NF)/NF*2*math.pi; RR=np.zeros((NY,NF)); FI=np.zeros((NY,NF),int); PT=np.zeros((NY,NF,3))
for i,y in enumerate(ys):
    for j,f in enumerate(fs):
        d=Vector((math.sin(f),0,-math.cos(f))); h=bt.ray_cast(Vector((d.x*.9,y,ZR+d.z*.9)),-d)
        if h[0] is None: RR[i,j]=RR[i,j-1]; FI[i,j]=FI[i,j-1]; PT[i,j]=PT[i,j-1]
        else: RR[i,j]=.9-h[3]; FI[i,j]=h[2]; PT[i,j]=h[0]
t3=v[T_[FI]]; a,b,c=t3[...,0,:],t3[...,1,:],t3[...,2,:]; e0,e1,e2=b-a,c-a,PT-a; d00,d01,d11,d20,d21=[(x*y).sum(-1) for x,y in((e0,e0),(e0,e1),(e1,e1),(e2,e0),(e2,e1))]; den=d00*d11-d01*d01+1e-20; w1=(d11*d20-d01*d21)/den; w2=(d00*d21-d01*d20)/den; UV=uvt[FI]; U=UV[...,0,:]*(1-w1-w2)[...,None]+UV[...,1,:]*w1[...,None]+UV[...,2,:]*w2[...,None]
COL=px[(U[...,1]*im.size[1]).astype(int)%im.size[1],(U[...,0]*im.size[0]).astype(int)%im.size[0]]; dico("mappa del collo",RR.min().round(3),RR.max().round(3))
def sfuma(a,s,ax,w):
    n=int(s*3); k=np.exp(-.5*(np.arange(-n,n+1)/s)**2); k/=k.sum(); p=np.concatenate([np.take(a,np.arange(-n,0),ax) if w else np.repeat(np.take(a,[0],ax),n,ax),a,np.take(a,np.arange(n),ax) if w else np.repeat(np.take(a,[-1],ax),n,ax)],ax); return np.apply_along_axis(lambda x:np.convolve(x,k,"valid"),ax,p)
LIS=sfuma(sfuma(RR,14,0,False),18,1,True); RIL=np.clip(RR-LIS,-.012,.012); R0=sfuma(RR[-25:].mean(0)[None],12,1,True)[0]                                    # rilievo delle squame e sezione media del collo
# ---------- forma del corpo: a = distanza dal taglio verso la coda
gros=lambda a:np.interp(a,[0,.5,1.5,3.0,5.6,7.4,8.6,LC],[1,1.02,1.22,1.50,1.50,1.12,.66,.46]); r1=lambda f:1/((np.abs(np.sin(f))/.205)**2.25+(np.abs(np.cos(f))/.175)**2.25)**(1/2.25)
def raggio(a,f): k=ss(0,.9,a); return (np.interp(f%(2*math.pi),np.r_[fs,2*math.pi],np.r_[R0,R0[0]])*(1-k)+r1(f)*k)*gros(a)
NA=140; aa=LC*(np.linspace(0,1,NA)); ff=np.arange(NG+1)/NG*2*math.pi; CEL=(4,2); V=[];F=[];UVl=[]
for i,x in enumerate(aa):
    for f in ff[:-1]: r=raggio(x,f); V.append((math.sin(f)*r,YC+x,ZR-math.cos(f)*r))
CW,CH=.25,.275; seg=LC/8; SCU=min((CW-.012)/seg,(CH-.012)/(2*math.pi*.32)); SV=(CH-.012)
def uvc(x,k,s): return ((s%4)*CW+.006+(x-s*seg)*(CW-.012)/seg,(s//4)*CH+.006+k/NG*SV)
tagli=[int(round(s*(NA-1)/8)) for s in range(9)]
for i in range(NA-1):
    s=next(s for s in range(8) if tagli[s]<=i<tagli[s+1])
    for k in range(NG):
        q=(k+1)%NG; F.append((i*NG+k,i*NG+q,(i+1)*NG+q,(i+1)*NG+k)); xa,xb=[tagli[s]/(NA-1)*LC+(ii-tagli[s])/(NA-1)*LC for ii in(i,i+1)]; o_=lambda xx,kk:((s%4)*CW+.006+(xx-aa[tagli[s]])/(aa[tagli[s+1]]-aa[tagli[s]])*(CW-.012),(s//4)*CH+.006+kk/NG*SV); UVl+=[o_(aa[i],k),o_(aa[i],k+1),o_(aa[i+1],k+1),o_(aa[i+1],k)]
def ogg(n,V,F,UVl):
    m=bpy.data.meshes.new(n); m.from_pydata([tuple(map(float,p)) for p in V],[],F); o=bpy.data.objects.new(n,m); sc.collection.objects.link(o); u=m.uv_layers.new(name="UVMap"); u.data.foreach_set("uv",np.array(UVl,np.float32).ravel()); m.shade_smooth(); return o
def fuori(o,cen):
    m=o.data; s=sum((Vector(p.center)-Vector(cen(p.center))).dot(p.normal)*p.area for p in m.polygons)
    if s<0: m.flip_normals()
CO=ogg("corpo",V,F,UVl); fuori(CO,lambda c:(0,c[1],ZR)); dico("corpo",len(F)*2,"tri")
# ---------- testa leggera, tagliata al collo
B=A.copy(); B.data=A.data.copy(); B.name="testa"; sc.collection.objects.link(B); B.data.materials.clear()
def attiva(o): bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active=o
b=bmesh.new(); b.from_mesh(B.data); bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5); bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=(0,YC,0),plane_no=(0,1,0),clear_outer=True); b.to_mesh(B.data); b.free(); g=B.vertex_groups.new(name="orlo"); g.add([w.index for w in B.data.vertices if w.co.y>YC-.004],1,"REPLACE"); attiva(B); m=B.modifiers.new("d","DECIMATE"); m.ratio=15000/len(B.data.polygons); m.vertex_group="orlo"; m.invert_vertex_group=True; m.vertex_group_factor=.3; bpy.ops.object.modifier_apply(modifier="d")
# linea della bocca: il solco piu' profondo lungo il profilo verticale, tutto intorno al muso
LY=np.array([.02,-.08,-.27,-.39,-.485]); LZ=np.array([-.098,-.095,-.104,-.087,-.075])+ZR-ZC; NB=60; lin=[]
for t in np.linspace(0,1,NB):                                                              # t 0 = angolo della bocca (sinistra), 1 = punta
    if t<.8: y=.02-.40*t/.8; o0=Vector((.9,y,0)); d=Vector((-1,0,0)); y_=y
    else: an=(t-.8)/.2*math.pi/2; y_=-.38; o0=Vector((.9*math.cos(an),-.38-.9*math.sin(an),0)); d=Vector((-math.cos(an),math.sin(an),0))
    att=float(np.interp(-y if t<.8 else .485*math.sin((t-.8)/.2*math.pi/2)+.39*(1-math.sin((t-.8)/.2*math.pi/2)),-LY,LZ)); zz=np.linspace(att-.035,att+.035,41); rr=[]
    for z in zz: h=bt.ray_cast(Vector((o0.x,o0.y,z)),d); rr.append(h[3] if h[0] else 1.2)
    rr=np.array(rr); fondo=rr-np.interp(zz,[zz[0],zz[-1]],[rr[0],rr[-1]]); j=int(np.argmax(fondo-6*(zz-att)**2/.035**2*.004)); lin.append((y_ if t<.8 else -.38-.0,zz[j],t,fondo[j]))
Lz=np.array([l[1] for l in lin]); Lz=np.convolve(np.r_[[Lz[0]]*4,Lz,[Lz[-1]]*4],np.hanning(11)[1:-1]/np.hanning(11).sum(),"valid"); dico("bocca z",Lz[::8].round(3))
def tb(x,y): x=abs(x); return np.clip((.02-y)/.40*.8,-1,.8) if y>-.38 else .8+.2*math.atan2(-.38-y,max(x,1e-5))/(math.pi/2)
def f_b(p): t=tb(p.x,p.y); return p.z-float(np.interp(t,np.linspace(0,1,NB),Lz))
b=bmesh.new(); b.from_mesh(B.data); val={w:f_b(w.co) for w in b.verts}; nuovi=set(); Y_ANG=.015
for w,x in list(val.items()):
    if abs(x)<.0012: val[w]=0.
for e in list(b.edges):
    p,q=e.verts; x,y=val[p],val[q]
    if x*y<0 and (p.co.y+q.co.y)/2<Y_ANG: n_e,n_v=bmesh.utils.edge_split(e,p,x/(x-y)); val[n_v]=0.; nuovi.add(n_v)
nuovi|={w for w,x in val.items() if x==0. and w.co.y<Y_ANG}
for fa in list(b.faces):
    z=[l for l in fa.loops if l.vert in nuovi]
    if len(z)==2 and z[0].link_loop_next!=z[1] and z[1].link_loop_next!=z[0]: bmesh.utils.face_split(fa,z[0].vert,z[1].vert)
ta=[e for e in b.edges if e.verts[0] in nuovi and e.verts[1] in nuovi and len(e.link_faces)==2 and (lambda s:s[0]*s[1]<0)([sum(val.get(w,0) for w in fa.verts) for fa in e.link_faces])]; dico("spigoli del taglio",len(ta)); bmesh.ops.split_edges(b,edges=ta); b.faces.ensure_lookup_table()
lay=b.verts.layers.int.new("mascella")
for fa in b.faces:
    s=sum(val.get(w,f_b(w.co)) if w in val else 0 for w in fa.verts)
    if s<0:
        for w in fa.verts: w[lay]=1
b.to_mesh(B.data); b.free(); B.data.shade_smooth()
while B.data.uv_layers: B.data.uv_layers.remove(B.data.uv_layers[0])
B.data.uv_layers.new(name="UVMap"); attiva(B); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=0,area_weight=.2); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True,margin_method="FRACTION",margin=.004); bpy.ops.object.mode_set(mode="OBJECT"); u=np.empty(len(B.data.loops)*2,np.float32); B.data.uv_layers[0].data.foreach_get("uv",u); u=u.reshape(-1,2)*.44+[.003,.556]; B.data.uv_layers[0].data.foreach_set("uv",u.astype(np.float32).ravel()); dico("testa leggera",len(B.data.polygons))
# l'orlo della testa e il primo anello del corpo coincidono: l'anello si appoggia sulla sezione vera
hb=co(B.data); orlo=hb[np.abs(hb[:,1]-YC)<.002]; an=np.arctan2(orlo[:,0],-(orlo[:,2]-ZR))%(2*math.pi); ra=np.hypot(orlo[:,0],orlo[:,2]-ZR); i=np.argsort(an); an,ra=an[i],ra[i]; cv=co(CO.data)
for k in range(NG):
    for i_ in range(7): w=(1-i_/7)**2; f=ff[k]; r=np.hypot(cv[i_*NG+k,0],cv[i_*NG+k,2]-ZR); r2=r*(1-w)+w*(np.interp(f,np.r_[an[-1]-2*math.pi,an,an[0]+2*math.pi],np.r_[ra[-1],ra,ra[0]])-(.0015 if i_==0 else 0)); cv[i_*NG+k]=[math.sin(f)*r2,cv[i_*NG+k,1]-(.006 if i_==0 else 0),ZR-math.cos(f)*r2]
CO.data.vertices.foreach_set("co",cv.ravel())
# ---------- cotture della testa
sc.render.engine="CYCLES"; p=bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type="OPTIX"; p.get_devices(); [setattr(d,"use",True) for d in p.devices]; sc.cycles.device="GPU"; bk=sc.render.bake; bk.use_selected_to_active=True; bk.cage_extrusion=.006; bk.max_ray_distance=.02; bk.margin=12; mb=bpy.data.materials.new("M"); mb.use_nodes=True; B.data.materials.append(mb); T=mb.node_tree; out=next(n for n in nt.nodes if n.type=="OUTPUT_MATERIAL"); CO.hide_render=True
def cuoci(tipo,s=None,camp=1):
    i=bpy.data.images.new("c",RIS,RIS,float_buffer=True); i.colorspace_settings.name="Non-Color"; n=T.nodes.new("ShaderNodeTexImage"); n.image=i; T.nodes.active=n; sc.cycles.samples=camp
    if s: e=nt.nodes.new("ShaderNodeEmission"); nt.links.new(s,e.inputs[0]); L0=out.inputs[0].links[0].from_socket; nt.links.new(e.outputs[0],out.inputs[0])
    bk.use_selected_to_active=tipo!="AO"; A.hide_render=tipo=="AO"; attiva(B); A.select_set(tipo!="AO"); bpy.context.view_layer.objects.active=B; bpy.ops.object.bake(type=tipo)
    if s: nt.links.new(L0,out.inputs[0]); nt.nodes.remove(e)
    q=np.empty(RIS*RIS*4,np.float32); i.pixels.foreach_get(q); T.nodes.remove(n); return q.reshape(RIS,RIS,4)
srgb=lambda a:np.where(a<=.0031308,a*12.92,1.055*np.maximum(a,1e-6)**(1/2.4)-.055)
bc=srgb(cuoci("EMIT",bs.inputs["Base Color"].links[0].from_socket)[...,:3]); no=cuoci("NORMAL")[...,:3]; ro=cuoci("EMIT",bs.inputs["Roughness"].links[0].from_socket)[...,0]; ao=cuoci("AO",camp=48)[...,0]; dico("cotture")
# ---------- foglio: testa cotta + corpo calcolato + pezzi piccoli
def tinta(c):                                                                              # dal verde al sabbia del disegno
    c=np.asarray(c,float); l=c @ np.array([.3,.59,.11]); sat=ss(.04,.16,c.max(-1)-c.min(-1)); w=np.stack([c[...,0]*1.03+.008,c[...,1]*.945,c[...,2]*1.05+.012],-1); return np.clip(c*(1-sat[...,None])+w*sat[...,None],0,1)
BC=np.zeros((RIS,RIS,3),np.float32); NO=np.tile(np.array([.5,.5,1],np.float32),(RIS,RIS,1)); OR=np.zeros((RIS,RIS,3),np.float32); OR[...,0]=1; OR[...,1]=.6
yy,xx=np.mgrid[0:RIS,0:RIS]; uu,vv=(xx+.5)/RIS,(yy+.5)/RIS; te=(uu<.4465)&(vv>.553); BC[te]=tinta(bc[te]); NO[te]=no[te]; OR[te]=np.stack([.35+.65*ao[te],np.clip(ro[te],.32,.75),0*ao[te]],1)
co_=vv<.55; ce=np.minimum((uu/CW).astype(int),3)+4*np.minimum((vv/CH).astype(int),1); at=np.array([aa[t] for t in tagli]); lx=np.clip((uu%CW-.006)/(CW-.012),-.02,1.02); xa=at[ce]+(at[ce+1]-at[ce])*lx; fi=np.clip((vv%CH-.006)/SV,-.01,1.01)*2*math.pi
ag=np.linspace(0,LC,4000); av=np.r_[0,np.cumsum(np.diff(ag)/((gros(ag[1:])+gros(ag[:-1]))/2))]; s_=np.interp(xa,ag,av); per=(Y1-Y0-.012); m_=(s_/per); ii=np.floor(m_).astype(int); fr=m_-ii; fr=np.where(ii%2==0,fr,1-fr); yi=(1-fr*per/(Y1-Y0))*(NY-1)
def camp(M,yi,fi):
    fj=(fi/(2*math.pi)*NF)%NF; y0=np.clip(yi.astype(int),0,NY-2); f0=fj.astype(int)%NF; a_=(yi-y0); b_=fj-fj.astype(int); f1=(f0+1)%NF
    if M.ndim==3: a_,b_=a_[...,None],b_[...,None]
    return (M[y0,f0]*(1-a_)+M[y0+1,f0]*a_)*(1-b_)+(M[y0,f1]*(1-a_)+M[y0+1,f1]*a_)*b_
c_=tinta(camp(COL,yi,fi)); h_=camp(RIL,yi,fi)*gros(xa); GR=rng.random((64,64,2)); 
def rum(x,y,k=0): x,y=x%64,y%64; i,j=x.astype(int),y.astype(int); a_,b_=x-i,y-j; a_,b_=a_*a_*(3-2*a_),b_*b_*(3-2*b_); G=GR[...,k]; i1,j1=(i+1)%64,(j+1)%64; return (G[i,j]*(1-a_)+G[i1,j]*a_)*(1-b_)+(G[i,j1]*(1-a_)+G[i1,j1]*a_)*b_
dorso=ss(.75,1.5,np.minimum(fi,2*math.pi-fi)); cf=np.cos(fi)*2.2+20; mac=.6*rum(xa*1.5+3,cf)+.4*rum(xa*4+9,cf*2,1); scu=ss(.50,.66,mac)*dorso*ss(.3,1.2,xa); chi=ss(.60,.75,rum(xa*2.1+31,cf*1.3,1))*dorso; c_=c_*(1-.52*scu)[...,None]*np.array([1,.985,.98]); c_=c_*(1+.22*chi*(1-scu))[...,None]; c_=np.clip(c_*(.93+.14*rum(xa*9,cf*4))[...,None],0,1)
BC[co_]=c_[co_]; cav=ss(-.0045,.001,h_/gros(xa)); BC[co_]*=(.72+.28*cav[co_])[:,None]
dxu=(at[ce+1]-at[ce])/(CW-.012)/RIS; dyv=2*math.pi*.19*gros(xa)/SV/RIS; gx=(np.roll(h_,-1,1)-np.roll(h_,1,1))/(2*dxu); gy=(np.roll(h_,-1,0)-np.roll(h_,1,0))/(2*dyv); nn=np.stack([-np.clip(gx,-1.2,1.2),-np.clip(gy,-1.2,1.2),np.ones_like(gx)],-1); nn/=np.linalg.norm(nn,axis=-1,keepdims=True); NO[co_]=(nn*.5+.5)[co_]; OR[co_,0]=(.55+.45*cav)[co_]; OR[co_,1]=(.50+.10*rum(xa*20,cf*8)-.06*cav)[co_]
def ret(x0,y0,x1,y1): return (uu>=x0-.004)&(uu<x1+.004)&(vv>=y0-.004)&(vv<y1+.004)
SON=(.47,.80,.99,.985); PAL=(.47,.57,.70,.785); LIN=(.72,.57,.83,.785); DEN=(.85,.57,.97,.785); C3=lambda *c:np.array(c)/255
m=ret(*SON); u_=(uu-SON[0])/(SON[2]-SON[0]); g_=rum(u_*60,vv*90); BC[m]=((C3(176,136,86)*(1-ss(.55,1,u_)[...,None])+C3(206,170,112)*ss(.55,1,u_)[...,None])*(.86+.22*g_[...,None]))[m]; OR[m]=[1,.42,0]
m=ret(*PAL); g_=rum(uu*300,vv*160); BC[m]=(C3(196,104,104)*(.8+.3*g_[...,None]))[m]; OR[m]=[.8,.35,0]; m=ret(*LIN); BC[m]=C3(206,84,96)*.95; OR[m]=[1,.3,0]; m=ret(*DEN); BC[m]=C3(238,228,204); OR[m]=[1,.3,0]
def salva(a,n): i=bpy.data.images.new("w",RIS,RIS,alpha=False); i.colorspace_settings.name="Non-Color"; i.pixels.foreach_set(np.dstack([np.clip(a,0,1),np.ones((RIS,RIS))]).astype(np.float32).ravel()); i.filepath_raw=D+f"texture/T_Serpente_{n}.png"; i.file_format="PNG"; i.save(); bpy.data.images.remove(i)
salva(BC,"BaseColor"); salva(OR,"ORM"); salva(NO,"Normal_GL"); dico("texture")
# ---------- sonaglio, interno della bocca, denti, lingua
def rett(o,R):
    """UV del pezzo riportate nel rettangolo R (gia' 0..1)."""
    u=np.empty(len(o.data.loops)*2,np.float32); o.data.uv_layers[0].data.foreach_get("uv",u); u=u.reshape(-1,2); o.data.uv_layers[0].data.foreach_set("uv",(np.clip(u,0,1)*[R[2]-R[0],R[3]-R[1]]+[R[0],R[1]]).astype(np.float32).ravel())
def tubo(n,P,R,ng,lob=0,su=(0,0,1)):
    P=np.array(P,float); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; V=[];F=[];U=[]; m=len(P)
    for i in range(m):
        s=np.array(su,float)-T[i]*(np.array(su,float)@T[i]); s/=np.linalg.norm(s); x=np.cross(T[i],s)
        for k in range(ng): f=2*math.pi*k/ng; r=R[i]*np.array([1,1.]) if np.ndim(R[i])==0 else np.array(R[i]); q=1-lob*math.exp(-(((f%math.pi)-0)/.42)**2)-lob*math.exp(-(((f%math.pi)-math.pi)/.42)**2); V.append(P[i]+(x*math.sin(f)*r[0]-s*math.cos(f)*r[1])*q)
    for i in range(m-1):
        for k in range(ng): q=(k+1)%ng; F.append((i*ng+k,i*ng+q,(i+1)*ng+q,(i+1)*ng+k)); U+=[(i/(m-1),k/ng),(i/(m-1),(k+1)/ng),((i+1)/(m-1),(k+1)/ng),((i+1)/(m-1),k/ng)]
    V.append(P[-1]+T[-1]*np.mean(R[-1])*.4); e=(m-1)*ng
    for k in range(ng): F.append((e+k,e+(k+1)%ng,len(V)-1)); U+=[(1,k/ng),(1,(k+1)/ng),(1,(k+.5)/ng)]
    V.append(P[0]-T[0]*np.mean(R[0])*.2)
    for k in range(ng): F.append(((k+1)%ng,k,len(V)-1)); U+=[(0,(k+1)/ng),(0,k/ng),(0,(k+.5)/ng)]
    o=ogg(n,V,F,U); c=np.array(P); fuori(o,lambda p:c[np.argmin(np.linalg.norm(c-np.array(p),axis=1))]); return o
RB=[.135,.140,.132,.118,.102,.082]; ya=YC+LC-.05; P=[];R=[]; bordi=[]
for i,r in enumerate(RB):
    l=.150*r/.135+.035; bordi.append((ya,ya+l))
    for t in np.linspace(0,1,7): P.append((0,ya+l*(t*.94+.03),ZR)); q=.62+.38*math.sin(math.pi*(t*.80+.12))**.6; R.append((r*1.0*q,r*.80*q))
    ya+=l
SO=tubo("sonaglio",P,R,20,lob=.12); rett(SO,SON); YS=ya
NL=26; tt=np.linspace(.03,1,NL); bord=[]                                                       # labbro vero sul modello leggero, da sinistra
bl=BVHTree.FromPolygons([w.co[:] for w in B.data.vertices],[p.vertices[:] for p in B.data.polygons])
for t in tt:
    z=float(np.interp(t,np.linspace(0,1,NB),Lz))
    if t<.8: o0,d=Vector((.9,.02-.40*t/.8,z+.006)),Vector((-1,0,0))
    else: an=(t-.8)/.2*math.pi/2; o0,d=Vector((.9*math.cos(an),-.38-.9*math.sin(an),z+.006)),Vector((-math.cos(an),math.sin(an),0))
    h=bl.ray_cast(o0,d); q=np.array(h[0]) if h[0] else np.array(bord[-1]); bord.append(q+np.array(d)*.013)
bord=np.array(bord); bord[:,2]=np.interp(tt,np.linspace(0,1,NB),Lz)
def palato(n,su,prof):
    V=[];F=[];U=[]; M=13
    for i in range(NL):
        for j in range(M): x=1-2*j/(M-1); w=(1-x*x)**.6; e=ss(0,.25,i/(NL-1))*(1-ss(.80,1,i/(NL-1))*.75); V.append((bord[i,0]*x,bord[i,1],bord[i,2]+su*(.007+prof*w*e)))
    for i in range(NL-1):
        for j in range(M-1): F.append((i*M+j,(i+1)*M+j,(i+1)*M+j+1,i*M+j+1)); U+=[(i/(NL-1),j/(M-1)),((i+1)/(NL-1),j/(M-1)),((i+1)/(NL-1),(j+1)/(M-1)),(i/(NL-1),(j+1)/(M-1))]
    o=ogg(n,V,F,U); s=sum(p.normal.z*p.area for p in o.data.polygons)
    if s*su>0: o.data.flip_normals()
    rett(o,PAL); return o
PS,PG=palato("palato_su",1,.075),palato("palato_giu",-1,.050); den=[]
zi=float(np.interp(.72,np.linspace(0,1,NB),Lz))
for s in(1,-1): q=pz.linea([(s*.083,-.372,zi+.030),(s*.085,-.315,zi+.012),(s*.084,-.262,zi+.022)],8); o=tubo("dente",q,np.array([.019,.018,.0165,.0145,.012,.009,.0055,.0015]),9,su=(0,0,1)); rett(o,DEN); den.append(o)
yl,zl=-.10,float(np.interp(.9,np.linspace(0,1,NB),Lz))-.006; L1=tubo("lingua",[(0,yl-t*.27,zl) for t in np.linspace(0,1,10)],[(.021*q,.0075) for q in np.interp(np.linspace(0,1,10),[0,.6,1],[1,1,.85])],9); rett(L1,LIN); fo=[]
for s in(1,-1): q=pz.linea([(s*.006,yl-.262,zl),(s*.014,yl-.310,zl+.002),(s*.044,yl-.375,zl+.004)],8); o=tubo("forca",q,[(.0115*(1-.8*t),.007*(1-.65*t)) for t in np.linspace(0,1,8)],7); rett(o,LIN); fo.append(o)
# ---------- ossa: dalla coda alla testa
NO_=30; YT=YC+LC; YH=.13; sp=np.linspace(YT-.05,YH,NO_+1); OSSA={"root":(None,(0,0,0),(0,0,.1))}
for i in range(NO_): OSSA[f"corpo_{i+1:02d}"]=("root" if i==0 else f"corpo_{i:02d}",(0,sp[i],ZR),(0,sp[i+1],ZR))
OSSA.update({"testa":(f"corpo_{NO_:02d}",(0,YH,ZR),(0,-.45,ZR)),"zanne":("testa",(0,-.372,zi+.030),(0,-.262,zi+.022)),"mascella":("testa",(0,.02,float(Lz[0])),(0,-.42,float(Lz[-1]))),"lingua_1":("mascella",(0,yl,zl),(0,yl-.19,zl)),"lingua_2":("lingua_1",(0,yl-.19,zl),(0,yl-.38,zl)),"sonaglio_1":("corpo_01",(0,YT-.05,ZR),(0,(YT+YS)/2,ZR)),"sonaglio_2":("sonaglio_1",(0,(YT+YS)/2,ZR),(0,YS,ZR))})
RG=pz.scheletro("Serpente",OSSA); NM=[x.name for x in RG.data.bones]
def pesi(o,fn):
    P=co(o.data); L_=fn(P)
    for n,w in L_.items():
        ii=np.nonzero(w>.004)[0]
        if len(ii):
            g=o.vertex_groups.get(n) or o.vertex_groups.new(name=n); [g.add([int(i)],float(w[i]),"REPLACE") for i in ii]
passo=(sp[0]-sp[-1])/NO_
def w_corpo(P):
    x=(sp[0]-P[:,1])/passo-.5; L_={}; 
    for i in range(NO_+1): d=np.abs(np.clip(x,0,NO_)-i); w=np.where(d<.5,.75-d*d,np.where(d<1.5,.5*(1.5-d)**2,0)); L_[f"corpo_{i+1:02d}" if i<NO_ else "testa"]=w
    s=sum(L_.values()); return {k:q/s for k,q in L_.items()}
pesi(CO,w_corpo); mas=np.empty(len(B.data.vertices),np.int32); B.data.attributes["mascella"].data.foreach_get("value",mas); B.data.attributes.remove(B.data.attributes["mascella"]); B.vertex_groups.clear()
def w_testa(P):
    L_=w_corpo(P); k=ss(.20,.06,P[:,1]); L_={n:w*(1-k) for n,w in L_.items()}; L_["testa"]=L_.get("testa",0)+k; zl_=np.interp(np.clip((.02-P[:,1])/.40*.8,0,.8),np.linspace(0,1,NB),Lz); sotto=ss(.012,-.03,P[:,2]-zl_)
    j=np.where(mas==1,ss(.10,-.06,P[:,1]),0); j=np.where((mas==0)&(P[:,2]<zl_-.004)&(P[:,1]>-.02),ss(.10,-.06,P[:,1])*sotto,j); return {**{n:w*(1-j) for n,w in L_.items()},"mascella":j}
pesi(B,w_testa); uno=lambda n:(lambda P:{n:np.ones(len(P))}); pesi(PS,uno("testa")); pesi(PG,uno("mascella")); [pesi(o,uno("zanne")) for o in den]; pesi(L1,lambda P:{"lingua_1":ss(yl-.27,yl-.12,P[:,1]),"lingua_2":1-ss(yl-.27,yl-.12,P[:,1])}); [pesi(o,uno("lingua_2")) for o in fo]; ym=(YT+YS)/2; pesi(SO,lambda P:{"sonaglio_1":1-ss(ym-.10,ym+.10,P[:,1]),"sonaglio_2":ss(ym-.10,ym+.10,P[:,1])})
pt=[CO,B,PS,PG,SO,L1]+den+fo; [o.data.materials.clear() for o in pt]; bpy.data.objects.remove(A,do_unlink=True); bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in pt]; bpy.context.view_layer.objects.active=CO; CO.hide_render=False; bpy.ops.object.join(); CO.name=CO.data.name="SK_Serpente"; pz.vesti(CO,"Serpente","serpente"); CO.modifiers.new("Armature","ARMATURE").object=RG; CO.parent=RG
for i in list(bpy.data.images):
    if not i.name.startswith("T_Serpente"): bpy.data.images.remove(i)
r_g=[float(-(co_z)) for co_z in [ -raggio(x,0.) for x in np.maximum(sp-YC,0)]]; json.dump(dict(ossa=NO_,passo=float(passo),sotto=r_g,zr=ZR,yh=YH,sp=sp.tolist()),open(D+"forma.json","w")); n4=[len(w.groups) for w in CO.data.vertices]
print("SER ossa",len(NM),"tri",sum(len(p.vertices)-2 for p in CO.data.polygons),"max ossa",max(n4),"senza",n4.count(0),"lungo",round(YS+.5,2)); bpy.ops.wm.save_as_mainfile(filepath=D+"serpente_rig_v001.blend"); dico("FATTO")
