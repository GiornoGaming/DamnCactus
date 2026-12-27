"""Versione leggera dell'armadillo: pezzi con pochi lati, UV in un atlante solo, cotture dal modello pesante (normali, coordinate delle squame, colore della testa).
Le 12 unghie usano le stesse UV. blender -b --factory-startup -P leggero.py [-- ris=4096]"""
import bpy, bmesh, math, sys, time, os, numpy as np
from mathutils.kdtree import KDTree
D=(__import__("os").path.abspath(__file__).replace("\\","/").split("07_progetti")[0]+"07_progetti/blender/armadillo/"); RIS=int(next((a[4:] for a in sys.argv if a.startswith("ris=")),4096)); t0=time.time(); dico=lambda *a:print("LEG",round(time.time()-t0),"s",*a,flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
bpy.ops.import_scene.gltf(filepath=(__import__("os").path.abspath(__file__).replace("\\","/").split("07_progetti")[0]+"../_sandbox/Gara3D/uscita/pixal4_armapari_r1536_s7.glb")); i=bpy.data.images["Image_2"]; NC=np.array(i.pixels[:],np.float32); RN=i.size[0]
for o in list(sc.objects): bpy.data.objects.remove(o,do_unlink=True)
g={"__file__":D+"monta_unito.py","__name__":"m"}; exec(compile(open(D+"monta_unito.py",encoding="utf-8").read(),"monta","exec"),g); A=g["A"]; ALTA=bpy.data.collections["Armadillo"]; ALTA.name="ALTA"
for o in ALTA.objects: o.name=o.name.replace("Armadillo_","ALTA_")
COL=bpy.data.collections.new("Armadillo"); sc.collection.children.link(COL); dico("alta pronta")
def attiva(*os_):
    bpy.ops.object.select_all(action="DESELECT")
    for o in os_: o.hide_set(False); o.select_set(True)
    bpy.context.view_layer.objects.active=os_[0]
def fai(nome,v,f,tipo,ide=0,par=None):
    me=bpy.data.meshes.new(nome); me.from_pydata([tuple(map(float,p)) for p in v],[],[tuple(int(j) for j in q) for q in f]); me.update(); o=bpy.data.objects.new(nome,me); COL.objects.link(o); me.uv_layers.new(name="UVMap"); me.shade_smooth(); segna(o,tipo,ide,par); return o
def segna(o,tipo,ide=0,par=None):
    me=o.data; n=len(me.vertices)
    for k in("Par","Par2"):
        if k in me.attributes: me.attributes.remove(me.attributes[k])
    q=np.zeros((n,3),np.float32); q[:]=(tipo,ide,0); me.attributes.new("Par2","FLOAT_VECTOR","POINT").data.foreach_set("vector",q.ravel()); q=np.zeros((n,3),np.float32)
    if par is not None: q[:]=par
    me.attributes.new("Par","FLOAT_VECTOR","POINT").data.foreach_set("vector",q.ravel())
def griglia(r,c,giro=False): return [(i*c+j,i*c+(j+1)%c,(i+1)*c+(j+1)%c,(i+1)*c+j) for i in range(r-1) for j in range(c if giro else c-1)]
def uv(o): a=np.empty(len(o.data.loops)*2,np.float32); o.data.uv_layers[0].data.foreach_get("uv",a); return a.reshape(-1,2).astype(float)
def metti(o,a): o.data.uv_layers[0].data.foreach_set("uv",np.asarray(a,np.float32).ravel())
def co(o): a=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get("co",a); return a.reshape(-1,3).astype(float)
def area_uv(o):
    a=uv(o); s=0
    for p in o.data.polygons: q=a[p.loop_start:p.loop_start+p.loop_total]; s+=abs(np.sum(q[:,0]*np.roll(q[:,1],-1)-np.roll(q[:,0],-1)*q[:,1]))/2
    return s
def scala_vera(o,k): metti(o,uv(o)*k*math.sqrt(sum(p.area for p in o.data.polygons)/max(area_uv(o),1e-9)))
def uv_loop(o,fn): metti(o,[fn(p,l) for p in o.data.polygons for l in p.loop_indices])
def stendi(o,modo,k):
    attiva(o); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    if modo=="smart": bpy.ops.uv.smart_project(angle_limit=math.radians(68),island_margin=0,area_weight=.3)
    else: bpy.ops.uv.unwrap(method="CONFORMAL" if modo=="c" else "MINIMUM_STRETCH",margin=0)
    bpy.ops.object.mode_set(mode="OBJECT"); scala_vera(o,k)
def riduci(o,tri): n=sum(len(p.vertices)-2 for p in o.data.polygons); m=o.modifiers.new("d","DECIMATE"); m.ratio=min(1,tri/n); attiva(o); bpy.ops.object.modifier_apply(modifier="d")
def riduci_orlo(o,tri):
    """Come riduci, ma il bordo del guscio tiene molti piu' punti: niente angoli sulla nuca."""
    me=o.data; b=bmesh.new(); b.from_mesh(me); bv=[v.index for v in b.verts if v.is_boundary]; b.free(); g_=o.vertex_groups.new(name="orlo"); g_.add(bv,1.0,"REPLACE"); n=sum(len(p.vertices)-2 for p in me.polygons); best=None
    for fa in(.02,.1,.4):
        c=o.copy(); c.data=me.copy(); COL.objects.link(c); m=c.modifiers.new("d","DECIMATE"); m.ratio=tri/n; m.vertex_group="orlo"; m.invert_vertex_group=True; m.vertex_group_factor=fa; attiva(c); bpy.ops.object.modifier_apply(modifier="d"); b=bmesh.new(); b.from_mesh(c.data); k=sum(e.is_boundary for e in b.edges); b.free(); dico("  orlo",o.name,fa,"spigoli",k)
        if best is None or abs(k-260)<abs(best[0]-260):
            if best: bpy.data.objects.remove(best[1],do_unlink=True)
            best=(k,c)
        else: bpy.data.objects.remove(c,do_unlink=True)
    o.data=best[1].data; bpy.data.objects.remove(best[1],do_unlink=True); o.vertex_groups.clear()
def fuori(o):
    """Normali verso l'esterno rispetto all'asse del corpo."""
    c=np.array([p.center for p in o.data.polygons]); n=np.array([p.normal for p in o.data.polygons]); d=c-np.array([0,0,.5]); d[:,1]*=.3
    if (n*d).sum(1).mean()<0: o.data.flip_normals()
GUSCI=["scudo_dietro"]+[f"fascia_{k}" for k in range(1,6)]+["scudo_davanti"]; est=[]; interni=[]; bordi=[]
for ide,nome in enumerate(GUSCI):
    nu,na=A[nome+"|dim"]; V=A[nome+"|v"].astype(float); E=V[:nu*na].reshape(nu,na,3); J=V[nu*na:].reshape(nu,na,3); O_=A[nome+"|o"].reshape(nu,na,3); scudo=nome.startswith("scudo"); bordi+=[E[:,0],E[:,-1]]
    if scudo:
        i,j=np.meshgrid(np.arange(nu-1),np.arange(na-1),indexing="ij"); q=np.stack([i*na+j,i*na+j+1,(i+1)*na+j+1,(i+1)*na+j],-1).reshape(-1,4).astype(np.int32); me=bpy.data.meshes.new("t"); me.vertices.add(nu*na); me.vertices.foreach_set("co",E.astype(np.float32).ravel()); me.loops.add(q.size); me.loops.foreach_set("vertex_index",q.ravel()); me.polygons.add(len(q)); me.polygons.foreach_set("loop_start",np.arange(0,q.size,4,dtype=np.int32)); me.update(calc_edges=True)
        o=bpy.data.objects.new("Armadillo_"+nome,me); COL.objects.link(o); b=bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5); b.to_mesh(me); b.free(); riduci_orlo(o,9000 if ide==0 else 8000); fuori(o); o.data.uv_layers.new(name="UVMap"); o.data.shade_smooth(); segna(o,1,ide); stendi(o,"s",1.0)
    else:
        su=O_[:,:,0].mean(1); L=su[-1]; rr=sorted({int(np.abs(su-d).argmin()) for d in(0,.003,.011,.028,.060,L*.62,L-.048,L-.022,L)}); W=O_[:,-1,1]; s=np.sort(np.concatenate([.060*(np.arange(80)-.12*ide)+d for d in(-.0095,0,.0095)])); s=np.concatenate([[0],s[(s>.012)&(s<W.min()-.012)]]); mz=np.abs(s-W.mean()/2).argmin(); P=[];U=[]
        for r in rr:
            t=np.concatenate([s,[W[r]]]); c=np.interp(t,O_[r,:,1],np.arange(na)); P.append(np.stack([np.interp(c,np.arange(na),E[r,:,i]) for i in range(3)],1)); U.append(np.stack([t-W[r]/2,np.full(len(t),su[r])],1))
        n=len(s)+1; P=np.concatenate(P); U=np.concatenate(U); o=fai("Armadillo_"+nome,P,griglia(len(rr),n),2,ide); fuori(o); me=o.data
        uv_loop(o,lambda p,l:(lambda v:(U[v,0]+(3 if min(me.loops[x].vertex_index%n for x in p.loop_indices)>=mz else 0),U[v,1]))(me.loops[l].vertex_index))
    est.append(o)
    # orlo e faccia di sotto: pochi lati, poca texture
    P0=A[nome+"|p0"].reshape(nu,na,3).astype(float); passo=(6,10) if scudo else (4,10); kd=KDTree(len(range(0,nu,passo[0]))*len(range(0,na,passo[1]))); h=0
    for i in range(0,nu,passo[0]):
        for j in range(0,na,passo[1]): kd.insert(E[i,j],h); h+=1
    kd.balance(); DIF=(J-E)[::passo[0],::passo[1]].reshape(-1,3); me=o.data; b=bmesh.new(); b.from_mesh(me); b.verts.ensure_lookup_table(); mp={}; vv=[]; ff=[]
    def nuovo(v):
        if v.index not in mp: d=DIF[kd.find(v.co)[1]]; mp[v.index]=len(vv); vv.append(np.array(v.co)); vv.append(np.array(v.co)+d*.95)
        return mp[v.index]
    for e in b.edges:
        if e.is_boundary: l=e.link_loops[0]; a,c=nuovo(l.vert),nuovo(l.link_loop_next.vert); ff.append((c,a,a+1,c+1))
    b.free(); r=np.unique(np.linspace(0,nu-1,9 if scudo else 4).astype(int)); c=np.unique(np.linspace(0,na-1,34).astype(int)); h=len(vv); vv+=list(J[np.ix_(r,c)].reshape(-1,3)); gr=griglia(len(r),len(c)); q=[tuple(h+x for x in f) for f in gr]; t=fai("t",vv,q,8,ide); fuori(t); gir=np.dot(np.array(t.data.polygons[len(q)//2].normal),np.cross(np.array(vv[q[len(q)//2][1]])-np.array(vv[q[len(q)//2][0]]),np.array(vv[q[len(q)//2][2]])-np.array(vv[q[len(q)//2][0]])))>0; bpy.data.objects.remove(t,do_unlink=True)
    q=[f[::-1] for f in q] if gir else q; w=fai("Interno_"+nome,vv,ff+q,8,ide); stendi(w,"smart",.30); interni.append(w)
dico("gusci",sum(len(p.vertices)-2 for o in est for p in o.data.polygons),"interni",sum(len(p.vertices)-2 for o in interni for p in o.data.polygons))
# coda: gli anelli restano nella forma
V=A["coda|v"].reshape(520,120,3).astype(float); t=np.linspace(0,1,520); q=(t**.86)*13; fr=q-np.floor(q); rr=[0]+[int(np.where(np.floor(q)==k)[0][np.abs(fr[np.floor(q)==k]-d).argmin()]) for k in range(13) for d in(.02,.13,.55,.97)]+[519]; rr=sorted(set(rr)); P=V[rr][:,::6]; n=20; ce=P.mean(1); ar=np.r_[0,np.cumsum(np.linalg.norm(np.diff(ce,axis=0),axis=1))]; ra=np.linalg.norm(P-ce[:,None],axis=2).mean(1); par=np.stack([np.repeat(t[rr],n),np.tile(np.arange(n)/n,len(rr)),np.zeros(len(rr)*n)],1)
coda=fai("Armadillo_coda",P.reshape(-1,3),griglia(len(rr),n,True),3,0,par); me=coda.data
c0=P[len(rr)//2].mean(0); p=me.polygons[len(me.polygons)//2]
if np.dot(np.array(p.normal),np.array(p.center)-ce[p.vertices[0]//n])<0: me.flip_normals()
def f_(p,l):
    v=me.loops[l].vertex_index; k=v%n; ks=[me.loops[x].vertex_index%n for x in p.loop_indices]; k=n if(k==0 and n-1 in ks) else k; return((k/n-.5)*2*math.pi*ra[v//n],ar[v//n])
uv_loop(coda,f_)
# unghie: una dipinta, dodici usate
un=[k[:-2] for k in A.files if k.startswith("unghia") and k.endswith("|v")]; UNG=[]; rr=[0,2,6,13,22,30,36,39]; n=8; tt=np.linspace(0,1,40)[rr]
for nome in un:
    P=A[nome+"|v"].reshape(40,32,3)[rr][:,::4].astype(float); o=fai("Armadillo_"+nome,P.reshape(-1,3),griglia(len(rr),n,True),4,0,np.stack([np.repeat(tt,n),np.tile(np.arange(n)/n,len(rr)),np.zeros(len(rr)*n)],1)); me=o.data; p=me.polygons[len(me.polygons)//2]
    if np.dot(np.array(p.normal),np.array(p.center)-P[p.vertices[0]//n].mean(0))<0: me.flip_normals()
    if not UNG: ce=P.mean(1); ar=np.r_[0,np.cumsum(np.linalg.norm(np.diff(ce,axis=0),axis=1))]; ra=np.linalg.norm(P-ce[:,None],axis=2).mean(1)
    uv_loop(o,lambda p,l:f_(p,l)); metti(o,uv(o)*1.3); UNG.append(o)
# occhi e palpebre
OCC=[]
for ide,l in enumerate("ds"):
    e=A["occhio_"+l]; gu=e[7:]/np.linalg.norm(e[7:]); r=e[3]+.0014; ex=np.cross(gu,[0,0,1.]); ex/=np.linalg.norm(ex); ey=np.cross(ex,gu); an=np.radians([0,9,16,22,27,40,58,80,105]); m=28; b=np.arange(m)/m*2*np.pi; P=[e[:3]+r*gu]; U=[(0,0)]; F=[(0,1+j,1+(j+1)%m) for j in range(m)]
    for a in an[1:]: P+=list(e[:3]+r*(gu*np.cos(a)+(ex*np.cos(b)[:,None]+ey*np.sin(b)[:,None])*np.sin(a))); U+=list(np.c_[np.cos(b),np.sin(b)]*a*r)
    F+=[(1+i*m+j,1+(i+1)*m+j,1+(i+1)*m+(j+1)%m,1+i*m+(j+1)%m) for i in range(len(an)-2) for j in range(m)]; o=fai("Armadillo_occhio_"+l,P,F,6,ide); me=o.data
    if np.dot(np.array(me.polygons[0].normal),gu)<0: me.flip_normals()
    U=np.array(U); uv_loop(o,lambda p,k:U[me.loops[k].vertex_index]*1.9); OCC.append(o)
    V=A["palpebra_"+l+"|v"].reshape(28,192,3).astype(float); rr=[0,1,2,4,6,9,14,20,27]; P=V[rr][:,::4]; n=48; o=fai("Armadillo_palpebra_"+l,P.reshape(-1,3),griglia(len(rr),n,True),5,ide,np.stack([np.repeat(np.linspace(0,1,28)[rr],n),np.tile(np.arange(n)/n,len(rr)),np.zeros(len(rr)*n)],1)); me=o.data; p=me.polygons[6*n]
    if np.dot(np.array(p.normal),np.array(p.center)-e[:3])<0: me.flip_normals()
    ar=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=2).mean(1))]; uv_loop(o,lambda p,l:(lambda v:((n if(v%n==0 and n-1 in [me.loops[x].vertex_index%n for x in p.loop_indices]) else v%n)/n*2*math.pi*.050*1.6,ar[v//n]*1.6))(me.loops[l].vertex_index)); OCC.append(o)
# pelle: si tolgono le parti che nessuno vede (sotto la corazza, dentro la testa)
def copia(n0,n1): o=ALTA.objects[n0].copy(); o.data=o.data.copy(); o.name=n1; COL.objects.link(o); o.data.materials.clear(); return o
bo=np.concatenate(bordi); ys=np.linspace(-.56,.66,60); zb=np.array([np.median(bo[np.abs(bo[:,1]-y)<.035][:,2]) if (np.abs(bo[:,1]-y)<.035).any() else 0 for y in ys]); pel=copia("ALTA_pelle","Armadillo_pelle"); tor=copia("ALTA_pelle","Interno_corpo")
sotto=lambda c:-.38<c.y<.52 and c.z>np.interp(c.y,ys,zb)+.075; muso=lambda c:c.y<-.575
for o,fv in((pel,lambda c:sotto(c) or muso(c)),(tor,lambda c:muso(c) or not(-.43<c.y<.57 and c.z>np.interp(c.y,ys,zb)+.045))): b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b,geom=[f for f in b.faces if fv(f.calc_center_median())],context="FACES"); b.to_mesh(o.data); b.free()
riduci(tor,1200); tor.data.uv_layers.new(name="UVMap"); segna(tor,8,20); stendi(tor,"smart",.22)       # torace sotto la corazza: chiude le fessure tra le fasce, poca texture
v_=co(tor); v_=v_-np.array([v.normal[:] for v in tor.data.vertices])*.004; tor.data.vertices.foreach_set("co",v_.astype(np.float32).ravel()); tor.data.update()
from mathutils.bvhtree import BVHTree
gv=[];gf=[]
for o in COL.objects:
    if o.name.startswith(("Armadillo_scudo","Armadillo_fascia")): k_=len(gv); gv+=[v.co[:] for v in o.data.vertices]; gf+=[[k_+i for i in p.vertices] for p in o.data.polygons]
assert gf; bg=BVHTree.FromPolygons(gv,gf)
v0=co(tor); lim=np.interp(v0[:,1],ys,zb); pz=np.clip((v0[:,2]-lim-.12)/.12,0,1)*np.clip((v0[:,1]+.40)/.08,0,1)*np.clip((.50-v0[:,1])/.08,0,1)      # solo in alto sotto le fasce: i bordi, le spalle e il retro restano fermi
from mathutils import Vector as Ve
def limite(p):                                                                      # raggio, dall'asse del corpo, a cui comincia la corazza nella direzione del punto (e poco avanti e dietro)
    ra=np.array([p[0],0,p[2]-.35]); r=np.linalg.norm(ra); ra/=r; h=[bg.ray_cast(Ve((0,p[1]+dy,.35)),Ve(ra))[3] for dy in(-.05,-.035,-.02,-.01,0,.01,.02,.035,.05)]; h=[x for x in h if x is not None]; return ra,r,(min(h) if h else None)
v1=v0.copy()
for i_,p in enumerate(v0):
    if pz[i_]>0:
        ra,r,R_=limite(p)
        if R_ is not None: v1[i_]=p+ra*(max(R_-.008-r,0)*pz[i_] if R_-.008>r else R_-.008-r)
SP=[tuple(e_.vertices) for e_ in tor.data.edges if min(pz[e_.vertices[0]],pz[e_.vertices[1]])>0]; TR=[(a_,b_,q_) for a_,b_ in SP for q_ in(.25,.5,.75)]
for giro in range(12):                                                              # anche lungo gli spigoli: dove un tratto e' troppo vicino si tirano indietro i due estremi
    ma_=[]; giu={}
    for a_,b_,q_ in TR:
        ra,r,R_=limite(v1[a_]*(1-q_)+v1[b_]*q_); m_=R_-r if R_ is not None else 1; ma_.append(m_)
        if m_<.004: giu[a_]=max(giu.get(a_,0),.005-m_); giu[b_]=max(giu.get(b_,0),.005-m_)
    if not giu: break
    for i_,x in giu.items(): ra=limite(v1[i_])[0]; v1[i_]=v1[i_]-ra*x
tor.data.vertices.foreach_set("co",v1.astype(np.float32).ravel()); tor.data.update(); sp=np.linalg.norm(v1-v0,axis=1)
dico("torace: mossi",int((sp>.001).sum()),"di",len(sp),"spostamento massimo",round(float(sp.max()),3),"margine a meta' spigolo min/mediana",round(min(ma_),4),round(float(np.median(ma_)),4)); assert sp[pz==0].max()<1e-5 and min(ma_)>0,("torace fuori dalla corazza",min(ma_)); dico("torace: giri",giro)
if "solo_torace" in sys.argv: sys.exit()
riduci(pel,9500); pel.data.uv_layers.new(name="UVMap"); segna(pel,0); stendi(pel,"smart",1.0)
tes=copia("ALTA_testa","Armadillo_testa"); tes.data.uv_layers[0].name="UVMap"; riduci(tes,13000); segna(tes,7); stendi(tes,"smart",1.55); dico("pelle e testa")
base=est+interni+[coda,UNG[0]]+OCC+[pel,tor,tes]
attiva(*base); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.pack_islands(rotate=True,rotate_method="ANY",scale=True,margin_method="FRACTION",margin=.0014,shape_method="CONCAVE"); bpy.ops.object.mode_set(mode="OBJECT"); usata=sum(area_uv(o) for o in base)
for o in UNG[1:]: metti(o,uv(UNG[0]))
dens=RIS*math.sqrt(area_uv(est[0])/sum(p.area for p in est[0].data.polygons)); dico("atlante usato",round(usata,3),"texel per unita'",round(dens))
# ---------- cotture
sc.render.engine="CYCLES"; pr=bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type="OPTIX"; pr.get_devices()
for d in pr.devices: d.use=d.type=="OPTIX"
sc.cycles.device="GPU"; sc.cycles.samples=1; sc.cycles.use_denoising=False; os.makedirs(D+"texture",exist_ok=True)
def img(n):                                                                       # colore e spazio si danno solo alla nascita: ridarli azzera i pixel
    i=bpy.data.images.get(n)
    if i is None: i=bpy.data.images.new(n,RIS,RIS,alpha=True,float_buffer=True); i.colorspace_settings.name="Non-Color"; i.generated_color=(0,0,0,0)
    return i
def mat(nome):
    m=bpy.data.materials.new(nome); m.use_nodes=True; T=m.node_tree; T.nodes.clear(); out=T.nodes.new("ShaderNodeOutputMaterial"); em=T.nodes.new("ShaderNodeEmission"); T.links.new(em.outputs[0],out.inputs[0]); return m,T,em,out
M,T,em,_=mat("Cotta"); ti=T.nodes.new("ShaderNodeTexImage"); T.nodes.active=ti; ge=T.nodes.new("ShaderNodeNewGeometry"); at=T.nodes.new("ShaderNodeAttribute"); at.attribute_name="Par"; at2=T.nodes.new("ShaderNodeAttribute"); at2.attribute_name="Par2"
for o in base+UNG[1:]: o.data.materials.clear(); o.data.materials.append(M)
unito=[]
for o in base: c=o.copy(); c.data=o.data.copy(); COL.objects.link(c); unito.append(c)
attiva(*unito); bpy.ops.object.join(); U=bpy.context.view_layer.objects.active; U.name="UNITO"
def salva(n): a=np.empty(RIS*RIS*4,np.float32); img(n).pixels.foreach_get(a); np.save(D+f"texture/cotta_{n}.npy",a.reshape(RIS,RIS,4)); assert a.any(),"cotta vuota: "+n
tutti=list(ALTA.objects)+list(COL.objects)
def visibili(f):
    for o in tutti: o.hide_render=not f(o)
visibili(lambda o:o is U)
for n,s in(("pos",ge.outputs["Position"]),("norm",ge.outputs["Normal"]),("par",at.outputs["Vector"]),("par2",at2.outputs["Vector"])): ti.image=img(n); T.links.new(s,em.inputs[0]); attiva(U); bpy.ops.object.bake(type="EMIT",margin=0,use_clear=True); salva(n)
sc.world=bpy.data.worlds.new("w"); sc.world.light_settings.distance=.13; visibili(lambda o:o is U or o in UNG[1:]); ti.image=img("ao"); sc.cycles.samples=32; attiva(U); bpy.ops.object.bake(type="AO",margin=0,use_clear=True); salva("ao"); sc.cycles.samples=1; dico("cotture proprie")
# dal pesante al leggero, un pezzo alla volta
MA,TA,ea,oa=mat("Alta"); a0=TA.nodes.new("ShaderNodeAttribute"); bs=TA.nodes.new("ShaderNodeBsdfPrincipled")
MT,TT,et,ot=mat("AltaTesta"); it=TT.nodes.new("ShaderNodeTexImage"); it.image=bpy.data.images.load(D+"texture/c_colore.png",check_existing=True); inn=TT.nodes.new("ShaderNodeTexImage"); i=bpy.data.images.new("nc",RN,RN,float_buffer=True); i.colorspace_settings.name="Non-Color"; i.pixels.foreach_set(NC); inn.image=i; nm=TT.nodes.new("ShaderNodeNormalMap"); bt=TT.nodes.new("ShaderNodeBsdfPrincipled"); TT.links.new(inn.outputs[0],nm.inputs["Color"]); TT.links.new(nm.outputs[0],bt.inputs["Normal"]); TT.links.new(it.outputs[0],et.inputs[0])
for n in("nor","p0","org","tes"): img(n)
def passa(alta,bassa,n,tipo,gab,dist): ti.image=img(n); visibili(lambda o:o in(alta,bassa)); attiva(alta,bassa); bpy.context.view_layer.objects.active=bassa; bpy.ops.object.bake(type=tipo,margin=0,use_clear=False,use_selected_to_active=True,cage_extrusion=gab,max_ray_distance=dist,normal_space="TANGENT")
for nome,o in list(zip(GUSCI,est))+[("coda",coda),("pelle",pel),("testa",tes)]:
    h=ALTA.objects["ALTA_"+nome]; h.data.materials.clear(); h.data.materials.append(MT if nome=="testa" else MA)
    if nome in GUSCI:
        n=len(h.data.vertices)
        for k,s in(("P0","p0"),("Org","o")): q=np.full((n,3),-9,np.float32); w=A[nome+"|"+s]; q[:len(w)]=w; h.data.attributes.new(k,"FLOAT_VECTOR","POINT").data.foreach_set("vector",q.ravel())
        TA.links.new(ea.outputs[0],oa.inputs[0]); TA.links.new(a0.outputs["Vector"],ea.inputs[0])
        for k,s in(("P0","p0"),("Org","org")): a0.attribute_name=k; passa(h,o,s,"EMIT",.014,.034)
    if nome=="testa": TT.links.new(et.outputs[0],ot.inputs[0]); passa(h,o,"tes","EMIT",.006,.02); TT.links.new(bt.outputs[0],ot.inputs[0])
    else: TA.links.new(bs.outputs[0],oa.inputs[0])
    passa(h,o,"nor","NORMAL",.014 if nome in GUSCI else .007,.034 if nome in GUSCI else .02)
for n in("nor","p0","org","tes"): salva(n)
dico("cotture dal pesante")
bpy.data.objects.remove(U,do_unlink=True)
for o in list(ALTA.objects): bpy.data.objects.remove(o,do_unlink=True)
bpy.data.collections.remove(ALTA)
for o,w in zip(est+[pel],interni+[tor]): attiva(o,w); bpy.ops.object.join()
for i in list(bpy.data.images): bpy.data.images.remove(i)
for o in COL.objects: o.hide_render=False
bpy.data.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=D+"armadillo_leggero_v001.blend",compress=True)
dico("FATTO triangoli",{o.name[10:]:sum(len(p.vertices)-2 for p in o.data.polygons) for o in COL.objects if "unghia" not in o.name},"totale",sum(len(p.vertices)-2 for o in COL.objects for p in o.data.polygons))
