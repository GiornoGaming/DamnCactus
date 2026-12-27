"""Scheletro dell'armadillo e pesi. Base: metarig "Cat" di Rigify (dentro Blender) ridotto alle ossa da gioco e misurato sul nostro modello; nomi del manichino di Unreal dove esistono.
Ogni fascia della corazza e' rigida sul suo osso (spine_01..05); gli scudi su bacino e petto (spine_06). Da armadillo_leggero_v001.blend a armadillo_rig_v001.blend.
blender -b --factory-startup -P rig_armadillo.py"""
import bpy, math, numpy as np
from mathutils import Vector
D=(__import__("os").path.abspath(__file__).replace("\\","/").split("07_progetti")[0]+"07_progetti/blender/armadillo/"); bpy.ops.wm.open_mainfile(filepath=D+"armadillo_leggero_v001.blend"); A=np.load(D+"unito.npz")
ss=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1)); sc=bpy.context.scene
def co(o): P=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get("co",P); return P.reshape(-1,3)
# ---------- palpebre che si chiudono: due calotte appena piu' grandi dell'occhio, nascoste nella testa quando l'occhio e' aperto (a riposo aperte)
OCC={}; CAL=[]; APERTA=165
for su,l,q in(("_l","s",1),("_r","d",-1)):
    e=A["occhio_"+l].astype(float); c=e[:3]; g=e[7:]/np.linalg.norm(e[7:]); r=np.linalg.norm(co(bpy.data.objects["Armadillo_occhio_"+l])-c,axis=1).max(); ex=np.cross([0,0,1.],g); ex/=np.linalg.norm(ex); ey=np.cross(g,ex); OCC[su]=(c,g,r,ex)
    na,nr=24,8; v=[c+g*r*1.028]; uv=[]; U=np.array([d.uv[:] for d in bpy.data.objects["Armadillo_palpebra_"+l].data.uv_layers[0].data]); u0,u1=U.min(0),U.max(0); lungo=0 if (u1-u0)[0]>(u1-u0)[1] else 1
    for i in range(1,nr+1):
        t=math.radians(74)*i/nr
        for k in range(na): a=2*math.pi*k/na; v.append(c+r*1.028*(g*math.cos(t)+(ex*math.cos(a)+ey*math.sin(a))*math.sin(t)))
    an=math.radians(-APERTA); v=[c+(p-c)*math.cos(an)+np.cross(ex,p-c)*math.sin(an)+ex*((p-c)@ex)*(1-math.cos(an)) for p in v]      # a riposo sta su, dentro la testa
    f=[(0,1+k,1+(k+1)%na) for k in range(na)]+[(1+(i-1)*na+k,1+i*na+k,1+i*na+(k+1)%na,1+(i-1)*na+(k+1)%na) for i in range(1,nr) for k in range(na)]
    me=bpy.data.meshes.new("Armadillo_calotta_"+l); me.from_pydata([list(x) for x in v],[],f); ob=bpy.data.objects.new(me.name,me); sc.collection.objects.link(ob); ob.data.materials.append(bpy.data.materials["M_Armadillo"]); la=me.uv_layers.new(name="UVMap"); me.shade_smooth()
    CAL.append((ob,v,c,g,ex,ey,r,an,q))
# colore delle calotte: un pezzetto di guancia liscia, stesso ritaglio senza cuciture per tutta la calotta
from mathutils.bvhtree import BVHTree; from mathutils.interpolate import poly_3d_calc
te=bpy.data.objects["Armadillo_testa"].data; bt=BVHTree.FromPolygons([x.co[:] for x in te.vertices],[p.vertices[:] for p in te.polygons]); ut=te.uv_layers[0].data
im=next(i for i in bpy.data.images if "BaseColor" in i.name); PX=np.empty(im.size[0]*im.size[1]*4,np.float32); im.pixels.foreach_get(PX); PX=PX.reshape(im.size[1],im.size[0],4); tinta=lambda U:PX[(U[:,1]*im.size[1]).astype(int)%im.size[1],(U[:,0]*im.size[0]).astype(int)%im.size[0],:3]
def uv_in(p): l_,_,fi,_=bt.find_nearest(Vector(p)); f=te.polygons[fi]; w=poly_3d_calc([te.vertices[i].co for i in f.vertices],l_); return np.sum([np.array(ut[li].uv)*k for li,k in zip(f.loop_indices,w)],0)
for ob,v,c,g,ex,ey,r,an,q in CAL:
    me=ob.data; viso=tinta(np.array([uv_in(c+r*1.9*(ex*math.cos(a)+ey*math.sin(a))) for a in np.linspace(math.pi,2*math.pi,24)])).mean(0)     # pelle attorno all'occhio
    V0=[c+(np.array(p)-c)*math.cos(-an)+np.cross(ex,np.array(p)-c)*math.sin(-an)+ex*((np.array(p)-c)@ex)*(1-math.cos(-an)) for p in v]; best=None      # la calotta com'e' da chiusa
    for cx in(.09,.11,.13,.15,.165):
        for cy in(-.58,-.61,-.64,-.67,-.70,-.74,-.78):
            for cz in(.38,.41,.44,.47,.50):
                U=np.array([uv_in(np.array([q*cx,cy,cz])+.42*((p-c)@ex*np.array([0,q*1.,0])+(p-c)@ey*np.array([0,0,1.]))) for p in V0]); m=max(np.linalg.norm(U[a]-U[b]) for a,b in (e.vertices for e in me.edges))
                t_=tinta(U); pu=m*4096+400*np.abs(t_.mean(0)-viso).max()+300*t_.std(0).max()
                if best is None or pu<best[3]: best=(m,U,(cx,cy,cz),pu,t_.mean(0))
    print("RIG calotta",ob.name,"salto massimo in pixel",round(best[0]*4096,1),"guancia",best[2],"tinta",(best[4]*255).round(),"viso",(viso*255).round())
    for p in me.polygons:
        for li in p.loop_indices: me.uv_layers[0].data[li].uv=best[1][me.loops[li].vertex_index]
# ---------- foro dietro l'orecchio destro (il taglio della nuca ci passava dentro): si chiude con una toppa, colore preso dallo stesso punto dell'orecchio sinistro
import bmesh
def toppa():
    bm=bmesh.new(); bm.from_mesh(te); lu=bm.loops.layers.uv.active; vis=set(); fatto=0
    for e0 in [e for e in bm.edges if e.is_boundary]:
        if e0 in vis: continue
        l0=next(iter(e0.link_loops)); giro=[]; v=l0.link_loop_next.vert; e=e0; primo=l0.vert                      # percorre l'orlo
        while True:
            vis.add(e); giro.append(v); nx=[x for x in v.link_edges if x.is_boundary and x not in vis]
            if not nx: break
            e=nx[0]; v=e.other_vert(v)
        P=np.array([x.co[:] for x in giro])
        if not(len(giro)<60 and P[:,1].min()>-.60 and P[:,2].min()>.62): continue
        m=P.mean(0); anelli=[giro]
        for t in(.62,.28): anelli.append([bm.verts.new(m+(p-m)*t) for p in P])
        cen=bm.verts.new(m); n=len(giro); F=[]
        for A_,B_ in zip(anelli[:-1],anelli[1:]): F+=[(A_[(k+1)%n],A_[k],B_[k],B_[(k+1)%n]) for k in range(n)]
        F+=[(anelli[-1][(k+1)%n],anelli[-1][k],cen) for k in range(n)]; nuove=[bm.faces.new(x) for x in F]; fuori=np.array([0,1.,0]); bm.normal_update()
        if sum(x.normal.y*x.calc_area() for x in nuove)<0: [x.normal_flip() for x in nuove]
        orlo=tinta(np.array([lo[lu].uv[:] for x in giro for lo in x.link_loops if lo.face not in nuove])).mean(0); VV=list({x for g_ in nuove for x in g_.verts}); LL=[(a_.vert,a_.link_loop_next.vert) for g_ in nuove for a_ in g_.loops]; best=None
        for fc in list(te.polygons)[::5]:                                                      # ritaglio di pelle senza cuciture, del colore dell'orlo
            c_=np.array(fc.center[:])
            if c_[1]>-.50 or c_[2]<.40: continue
            nn=np.array(fc.normal[:]); a1=np.cross([0,0,1.],nn); a1/=max(np.linalg.norm(a1),1e-6); a2=np.cross(nn,a1); U={x:uv_in(c_+.45*(a1*(x.co.x-m[0]+x.co.y-m[1])+a2*(x.co.z-m[2]))) for x in VV}; sa=max(np.linalg.norm(U[p]-U[q]) for p,q in LL)*4096
            if sa>60 or np.ptp(np.array(list(U.values())),axis=0).min()*4096<25 or min(np.linalg.norm(U[p]-U[q]) for p,q in LL)*4096<.15: continue      # mai un ritaglio ridotto a un punto
            t_=tinta(np.array(list(U.values()))); pu=sa+500*np.abs(t_.mean(0)-orlo).max()+400*t_.std(0).max()
            if best is None or pu<best[0]: best=(pu,U,sa,c_)
        uv,salto=best[1],best[2]; print("RIG toppa pelle presa da",best[3].round(3),"colore orlo",(orlo*255).round())
        for g_ in nuove:
            g_.smooth=True; g_.material_index=0
            for lo in g_.loops: lo[lu].uv=uv[lo.vert]
        col=tinta(np.array(list(uv.values())))*255; fatto+=1; print("RIG toppa orlo",n,"facce",len(nuove),"salto uv in pixel",round(salto,1),"tinta",col.mean(0).round(),"variazione",col.std(0).round(1),"centro",m.round(3))
    bm.to_mesh(te); bm.free(); te.update(); return fatto
assert toppa()==1
# ---------- ossa: nome, padre, testa, coda (lato sinistro = +X; il destro si specchia)
GY=[.20,.135,.06,-.02,-.105,-.19]; GZ=.45                                              # snodi tra bacino, cinque fasce e petto
C=[(0,.555,.335),(0,.70,.255),(0,.83,.135),(0,.965,.078),(0,1.115,.070)]
CEN=[("root",None,(0,0,0),(0,0,.12)),("pelvis","root",(0,.40,GZ),(0,GY[0],GZ))]+[(f"spine_0{i+1}","pelvis" if i==0 else f"spine_0{i}",(0,GY[i],GZ),(0,GY[i+1] if i<5 else -.38,GZ+(.04 if i==5 else 0))) for i in range(6)]
CEN+=[("neck_01","spine_06",(0,-.38,.50),(0,-.52,.56)),("head","neck_01",(0,-.52,.56),(0,-.80,.56)),("carico","spine_03",(0,-.01,1.02),(0,-.01,1.14))]+[(f"tail_0{i+1}","pelvis" if i==0 else f"tail_0{i}",C[i],C[i+1]) for i in range(4)]
c,g,r,ex=OCC["_l"]
LAT=[("upperarm","spine_06",(.205,-.245,.43),(.215,-.180,.245)),("lowerarm","upperarm",(.215,-.180,.245),(.192,-.292,.070)),("hand","lowerarm",(.192,-.292,.070),(.192,-.42,.02)),
 ("thigh","pelvis",(.230,.345,.43),(.285,.235,.275)),("calf","thigh",(.285,.235,.275),(.303,.342,.070)),("foot","calf",(.303,.342,.070),(.303,.20,.02)),
 ("ear_01","head",(.150,-.60,.690),(.205,-.575,.79)),("ear_02","ear_01",(.205,-.575,.79),(.238,-.55,.90)),("eye","head",tuple(c),tuple(c+g*.10)),("lid","head",tuple(c),tuple(c+ex*.08))]
CENTRALI={x[0] for x in CEN}; arm=bpy.data.armatures.new("SK_Armadillo"); R=bpy.data.objects.new("SK_Armadillo_Rig",arm); sc.collection.objects.link(R); bpy.context.view_layer.objects.active=R; bpy.ops.object.mode_set(mode="EDIT")
for n,p,a,b in CEN: e=arm.edit_bones.new(n); e.head=a; e.tail=b; e.parent=arm.edit_bones[p] if p else None
for su,q in(("_l",1),("_r",-1)):
    for n,p,a,b in LAT:
        if n in("eye","lid"): c,g,r,ex=OCC[su]; a=c; b=c+(g*.10 if n=="eye" else ex*.08); k=1
        else: k=q
        e=arm.edit_bones.new(n+su); e.head=(a[0]*k,a[1],a[2]); e.tail=(b[0]*k,b[1],b[2]); e.parent=arm.edit_bones[p if p in CENTRALI else p+su]
for e in arm.edit_bones: e.use_connect=False
bpy.ops.object.mode_set(mode="OBJECT"); arm.display_type="STICK"; R.show_in_front=True
# ---------- pesi
NOMI=[b.name for b in arm.bones]; IX={n:i for i,n in enumerate(NOMI)}; H={b.name:np.array(b.head_local) for b in arm.bones}; T={b.name:np.array(b.tail_local) for b in arm.bones}
def tronco(P,Q):
    y=P[:,1]; resto=np.ones(len(P)); he=ss(-.425,-.490,y); ne=ss(-.33,-.41,y)*(1-he); Q[:,IX["head"]]+=he; Q[:,IX["neck_01"]]+=ne; resto-=he+ne
    k=[ss(g+.032,g-.032,y) for g in GY]; Q[:,IX["pelvis"]]+=resto*(1-k[0])
    for i in range(6): Q[:,IX[f"spine_0{i+1}"]]+=resto*(k[i]-(k[i+1] if i<5 else 0))
def pelle(P):
    n=len(P); Q=np.zeros((n,len(NOMI))); tronco(P,Q); x,y,z=np.abs(P[:,0]),P[:,1],P[:,2]
    for (a,b,c_),(cx,cy),yy in((("upperarm","lowerarm","hand"),(.192,-.290),(-.60,-.04)),(("thigh","calf","foot"),(.303,.325),(.04,.70))):
        dd=np.hypot((x-cx),(y-cy)); basso=ss(.150,.120,z); g=np.maximum(basso,ss(.36,.21,z)*ss(.165,.085,dd))*((y>yy[0])&(y<yy[1])); ze=H[b+"_l"][2]
        lo=ss(ze+.045,ze-.045,z); pi=ss(.105,.060,z); Q*=(1-g)[:,None]
        for su,q in(("_l",1),("_r",-1)): m=g*(P[:,0]*q>0); Q[:,IX[a+su]]+=m*(1-lo); Q[:,IX[b+su]]+=m*lo*(1-pi); Q[:,IX[c_+su]]+=m*lo*pi
    return Q
def testa(P):
    Q=np.zeros((len(P),len(NOMI)))
    for su,q in(("_l",1),("_r",-1)):
        a,b=H["ear_01"+su],T["ear_02"+su]; u=(b-a)/np.linalg.norm(b-a); t=(P-a)@u/np.linalg.norm(b-a); la=(P[:,0]*q>.095)&(P[:,2]>.64); w=ss(.02,.26,t)*la; w2=ss(.35,.68,t)*w; Q[:,IX["ear_01"+su]]+=w-w2; Q[:,IX["ear_02"+su]]+=w2
    Q[:,IX["head"]]=1-Q.sum(1); return Q
def coda(P):
    J=np.array(C); d=np.stack([np.linalg.norm(P-(J[i]+np.clip((P-J[i])@(J[i+1]-J[i])/((J[i+1]-J[i])@(J[i+1]-J[i])),0,1)[:,None]*(J[i+1]-J[i])),axis=1) for i in range(4)],1); i=d.argmin(1); L=np.linalg.norm(np.diff(J,axis=0),axis=1); s=np.array([np.clip((p-J[k])@(J[k+1]-J[k])/L[k]**2,-.5,1.5)+k for p,k in zip(P,i)]); Q=np.zeros((len(P),len(NOMI))); k=[ss(b-.32,b+.32,s) for b in(1,2,3)]; k0=ss(-.05,.25,s)
    Q[:,IX["pelvis"]]=1-k0; Q[:,IX["tail_01"]]=k0*(1-k[0]); Q[:,IX["tail_02"]]=k0*(k[0]-k[1]); Q[:,IX["tail_03"]]=k0*(k[1]-k[2]); Q[:,IX["tail_04"]]=k0*k[2]; return Q
def liscia(o,Q,giri):
    E=np.empty(len(o.data.edges)*2,int); o.data.edges.foreach_get("vertices",E); E=E.reshape(-1,2); gr=np.maximum(np.bincount(E.ravel(),minlength=len(Q)),1)[:,None]
    for _ in range(giri): S=np.zeros_like(Q); np.add.at(S,E[:,0],Q[E[:,1]]); np.add.at(S,E[:,1],Q[E[:,0]]); Q=.5*Q+.5*S/gr
    return Q
tutti=[]; obs=[o for o in bpy.data.objects if o.type=="MESH" and o.name.startswith("Armadillo")]
def osso(o,n): Q=np.zeros((len(o.data.vertices),len(NOMI))); Q[:,IX[n]]=1; return Q
for o in obs:
    N=o.name[10:]; P=co(o)
    if N=="pelle": Q=liscia(o,pelle(P),5); f=P[:,1]<-.49; Q[f]=0; Q[f,IX["head"]]=1
    elif N=="testa": Q=liscia(o,testa(P),3)
    elif N=="coda": Q=coda(P)
    elif N.startswith("fascia"): Q=osso(o,"spine_0"+N[-1])
    elif N=="scudo_dietro": Q=osso(o,"pelvis")
    elif N=="scudo_davanti": Q=osso(o,"spine_06")
    elif N.startswith(("occhio","calotta")): Q=osso(o,("eye" if N[0]=="o" else "lid")+("_l" if N[-1]=="s" else "_r"))
    elif N.startswith("palpebra"): Q=osso(o,"head")
    elif N.startswith("unghia"): Q=osso(o,("hand" if N[7]=="a" else "foot")+("_l" if N[8]=="s" else "_r"))
    else: raise SystemExit("pezzo senza osso: "+N)
    v=np.sort(Q,1)[:,-4][:,None]; Q=np.where(Q>=v,Q,0); Q[Q<.004]=0; Q/=Q.sum(1)[:,None]; tutti.append((o,Q))
for o,Q in tutti:
    o.vertex_groups.clear()
    for i,n in enumerate(NOMI):
        ii=np.nonzero(Q[:,i])[0]
        if len(ii):
            gr=o.vertex_groups.new(name=n)
            for j in ii: gr.add([int(j)],float(Q[j,i]),"REPLACE")
for a in("Par","Par2","Col"):
    for o in obs:
        if a in o.data.attributes: o.data.attributes.remove(o.data.attributes[a])
for o in bpy.context.scene.objects: o.select_set(o in obs)
pel=bpy.data.objects["Armadillo_pelle"]; bpy.context.view_layer.objects.active=pel; bpy.ops.object.join(); pel.name="SK_Armadillo"; pel.data.name="SK_Armadillo"; m=pel.modifiers.new("Armature","ARMATURE"); m.object=R; pel.parent=R
me=pel.data; n4=[len([g for g in v.groups if g.weight>0]) for v in me.vertices]; so=[sum(g.weight for g in v.groups) for v in me.vertices]
print("RIG ossa",len(NOMI),"tri",sum(len(p.vertices)-2 for p in me.polygons),"vertici",len(me.vertices),"max ossa",max(n4),"senza peso",n4.count(0),"somma",round(min(so),4),round(max(so),4),"uv",[l.name for l in me.uv_layers],"materiali",[x.name for x in me.materials])
bpy.ops.wm.save_as_mainfile(filepath=D+"armadillo_rig_v001.blend")
