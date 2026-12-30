"""Stoffe del venditore (2026-12-29): ogni pezzo ha la sua materia. Parte dal modello scolpito (alta) e da venditore_leggero.blend (bassa), infittisce le mani e cuoce le texture a 4096.
  tela   = mantello, cappuccio, mantellina: sacco grosso, trama in vista, opaco, pelucco sui bordi
  lana   = sciarpa: filo grosso e morbido, nero freddo
  panno  = busto e gonna: fitto e liscio, unto dall'uso, l'unico che prende un po' di luce
  benda  = braccia, mani, gambe, piedi: garza piu' chiara, sporca nei solchi, polvere del deserto in basso
Scrive T_Venditore_{BaseColor,Normal_GL,ORM,Pelo}.png e venditore_leggero_v002.blend. Le texture restano ferme se si lancia di nuovo rig_venditore.py.
blender -b --factory-startup -P stoffe_venditore.py -- [lato texture]"""
import bpy,bmesh,sys,os,math,time,numpy as np
from mathutils.bvhtree import BVHTree
QUI=os.path.dirname(os.path.abspath(__file__)).replace("\\","/")+"/"; ALTA=QUI.split("DamnCactus")[0]+"_sandbox/VenditoreBlender/venditore_scolpito.blend"; LATO=int(sys.argv[-1]) if sys.argv[-1].isdigit() else 4096; t0=time.time()
PARTI=dict(Mantello="tela",Cappuccio="tela",Mantellina="tela2",Sciarpa="lana",Busto="panno",Gonna="panno2",Braccio_L="benda",Braccio_R="benda",Gamba_L="benda",Gamba_R="benda")
bpy.ops.wm.open_mainfile(filepath=QUI+"venditore_leggero.blend"); sc=bpy.context.scene; low=bpy.data.objects["Venditore_corpo"]
with bpy.data.libraries.load(ALTA) as (a,b): b.objects=[n for n in a.objects if n in PARTI]
alte={o.name.split(".")[0]:o for o in b.objects}; [sc.collection.objects.link(o) for o in alte.values()]

bpy.context.view_layer.update(); punti=lambda me:(lambda v:(me.vertices.foreach_get("co",v),v.reshape(-1,3))[1])(np.empty(len(me.vertices)*3))
# ---- le mani della bassa: una suddivisione, poi ogni punto torna sulla scultura
b=bmesh.new(); b.from_mesh(low.data); n0=len(b.faces); ed={e for f in b.faces if min(abs(v.co.x) for v in f.verts)>.565 for e in f.edges}; bmesh.ops.subdivide_edges(b,edges=list(ed),cuts=1,use_grid_fill=True); bmesh.ops.triangulate(b,faces=[f for f in b.faces if len(f.verts)>3])
for s,k in((1,"Braccio_L"),(-1,"Braccio_R")):
    T=BVHTree.FromObject(alte[k],bpy.context.evaluated_depsgraph_get())
    for v in b.verts:
        if v.co.x*s>.575: p=T.find_nearest(v.co,.02)[0]; v.co=p if p else v.co
b.to_mesh(low.data); b.free(); print("MANI facce",n0,"->",len(low.data.polygons))
# ---- UV: le stesse isole, incastrate meglio (da un terzo a meta' della texture)
bpy.ops.object.select_all(action="DESELECT"); low.select_set(True); bpy.context.view_layer.objects.active=low; bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=.0008,margin_method="FRACTION",rotate=True,shape_method="CONCAVE"); bpy.ops.object.mode_set(mode="OBJECT")
# ---- la bassa divisa nei suoi pezzi: ognuno si cuoce solo dal suo originale, cosi' una stoffa non macchia l'altra
P=punti(low.data); E_=np.empty(len(low.data.edges)*2,int); low.data.edges.foreach_get("vertices",E_); E_=E_.reshape(-1,2); lab=np.arange(len(P))
while True:
    q=lab.copy(); np.minimum.at(q,E_[:,0],lab[E_[:,1]]); np.minimum.at(q,E_[:,1],lab[E_[:,0]]); q=q[q]
    if (q==lab).all(): break
    lab=q
di=np.empty(len(P),object)
for u in np.unique(lab):
    w=lab==u; a,b=P[w].min(0),P[w].max(0); di[w]="Mantello" if a[1]>.05 else ("Gamba_L" if a[0]+b[0]>0 else "Gamba_R") if b[2]<.8 else "Gonna" if b[2]<1 else "Cappuccio" if b[2]>1.8 else "Sciarpa" if b[2]>1.55 else ("Braccio_L" if a[0]+b[0]>0 else "Braccio_R") if abs(a[0]+b[0])>.3 else "Mantellina" if a[2]>1.2 else "Busto"
primo=np.empty(len(low.data.polygons),int); low.data.polygons.foreach_get("loop_start",primo); vl=np.empty(len(low.data.loops),int); low.data.loops.foreach_get("vertex_index",vl); df=di[vl[primo]]; basse={}
for k in PARTI:
    o=low.copy(); o.data=low.data.copy(); o.name="B_"+k; sc.collection.objects.link(o); b=bmesh.new(); b.from_mesh(o.data); b.faces.ensure_lookup_table(); bmesh.ops.delete(b,geom=[f for f in b.faces if df[f.index]!=k],context="FACES"); b.to_mesh(o.data); b.free(); basse[k]=o; assert len(o.data.polygons),k
# ---- coordinate della trama: u gira attorno al pezzo, v lo percorre (metri)
def trama(n,P):
    x,y,z=P.T
    if n=="Mantello": return x,z
    if n.startswith("Braccio"):
        a=np.array((.150,.03,1.36)); c=np.array((.595,.012,.925)); d=(c-a)/np.linalg.norm(c-a); Q=np.c_[np.abs(x),y,z]-a; v=Q@d; e=np.array((0,1.,0)); e-=d*(e@d); e/=np.linalg.norm(e); g=np.cross(d,e); return np.arctan2(Q@g,Q@e)*.055,v
    if n.startswith("Gamba"): cx=.140*np.sign(x.mean()); pie=(z<.085)&(y<-.05); t=np.arctan2(x-cx,-(y-.0)); return np.where(pie,x,t*.06),np.where(pie,y,z)
    R=dict(Cappuccio=.14,Sciarpa=.24,Mantellina=.27,Busto=.18,Gonna=.21)[n]; return np.arctan2(x,-y)*R,z
for n,o in alte.items():
    u,v=trama(n,punti(o.data))
    for k,q in(("tr_u",u),("tr_v",v)): a=o.data.attributes.new(k,"FLOAT","POINT"); a.data.foreach_set("value",q.astype("f4"))
    if "usura" not in o.data.attributes: a=o.data.attributes.new("usura","FLOAT","POINT")
# ---- le materie
lin=lambda h:tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in(0,2,4))+(1,)
#          scuro    medio    chiaro   bordo    filo   rilievo ruvido(basso,alto) pelo  polvere
MAT=dict(tela=("191615","2c2622","3f362f","74665a",.0068,.0019,(.88,.97),.75,.80),tela2=("1d1a19","332d2a","453c35","7d6f60",.0060,.0016,(.86,.96),.65,.45),lana=("101114","1c1e23","2b2e35","50525a",.0095,.0026,(.84,.93),1.,.25),
 panno=("0d0c0d","181615","252120","4d443d",.0021,.0004,(.46,.70),.12,.25),panno2=("171515","292524","3a332f","6b5e51",.0036,.0009,(.58,.80),.2,.80),benda=("1b1714","322b26","473d35","62564a",.0030,.0006,(.72,.92),.35,.55))
def materia(n):
    sc_,me_,ch_,bo_,filo,ril,(r0,r1),pelo,pol=MAT[n]; m=bpy.data.materials.new("V_"+n); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; bs=next(x for x in N if x.type=="BSDF_PRINCIPLED"); out=next(x for x in N if x.type=="OUTPUT_MATERIAL"); lana=n=="lana"
    def met(op,a,b=None,c=None):
        x=N.new("ShaderNodeMath"); x.operation=op
        for i,q in enumerate((a,b,c)):
            if q is None: continue
            if isinstance(q,(int,float)): x.inputs[i].default_value=q
            else: L.new(q,x.inputs[i])
        return x.outputs[0]
    def passa(q,a,b,c=0.,d=1.): x=N.new("ShaderNodeMapRange"); x.interpolation_type="SMOOTHSTEP"; [setattr(x.inputs[i+1],"default_value",w) for i,w in enumerate((a,b,c,d))]; L.new(q,x.inputs[0]); return x.outputs[0]
    def mix(k,a,b,modo="MIX"):
        x=N.new("ShaderNodeMix"); x.data_type="RGBA"; x.blend_type=modo
        for i,q in((0,k),(6,a),(7,b)):
            if isinstance(q,(int,float)): x.inputs[i].default_value=q
            elif isinstance(q,str): x.inputs[i].default_value=lin(q)
            else: L.new(q,x.inputs[i])
        return x.outputs[2]
    att=lambda k:(lambda x:(setattr(x,"attribute_name",k),x.outputs["Fac"])[1])(N.new("ShaderNodeAttribute")); co=N.new("ShaderNodeTexCoord").outputs["Object"]; se=N.new("ShaderNodeSeparateXYZ"); L.new(co,se.inputs[0]); z=se.outputs[2]
    def rum(sca,sx=1.,sz=1.,det=5.,vett=None): p=N.new("ShaderNodeMapping"); p.inputs["Scale"].default_value=(sx,sx,sz); L.new(vett or co,p.inputs[0]); t=N.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value=sca; t.inputs["Detail"].default_value=det; L.new(p.outputs[0],t.inputs["Vector"]); return t.outputs[0]
    U,V=att("tr_u"),att("tr_v"); w1,w2=rum(22,det=2),rum(19,sx=1.3,det=2); u=met("DIVIDE",met("ADD",U,met("MULTIPLY",met("SUBTRACT",w1,.5),filo*2.2)),filo); v=met("DIVIDE",met("ADD",V,met("MULTIPLY",met("SUBTRACT",w2,.5),filo*2.2)),filo)
    # tela semplice: un filo sopra e uno sotto; la lana e' a coste, con i giri inclinati
    pu,pv=met("ABSOLUTE",met("SINE",met("MULTIPLY",u,math.pi))),met("ABSOLUTE",met("SINE",met("MULTIPLY",v,math.pi)))
    if lana: k=met("ABSOLUTE",met("SUBTRACT",met("FRACT",u),.5)); h=met("MULTIPLY",pu,met("ABSOLUTE",met("SINE",met("MULTIPLY",met("ADD",v,met("MULTIPLY",k,1.6)),math.pi))))
    else: par=met("PINGPONG",met("ADD",met("FLOOR",u),met("FLOOR",v)),1.); h=met("ADD",met("MULTIPLY",par,met("MULTIPLY",pu,met("ADD",.45,met("MULTIPLY",pv,.55)))),met("MULTIPLY",met("SUBTRACT",1.,par),met("MULTIPLY",pv,met("ADD",.45,met("MULTIPLY",pu,.55)))))
    def caso(q,s): x=N.new("ShaderNodeTexWhiteNoise"); x.noise_dimensions="1D"; L.new(met("ADD",met("FLOOR",q),s),x.inputs["W"]); return x.outputs[0]
    fili=met("MULTIPLY",met("ADD",caso(u,3.),caso(v,71.)),.5); us=att("usura")
    macchie=passa(rum(5.5),.34,.68); lunghe=passa(rum(30,1,.08),.46,.72); fini=passa(rum(70),.55,.78); chiazze=passa(rum(3.1,1.4),.50,.70)
    ao=N.new("ShaderNodeAmbientOcclusion"); ao.samples=3; ao.inputs["Distance"].default_value=.05; ac=ao.outputs["AO"]; sp=N.new("ShaderNodeAmbientOcclusion"); sp.inside=True; sp.samples=3; sp.inputs["Distance"].default_value=.004; spig=passa(sp.outputs["AO"],.62,.30); solco=passa(ac,.80,.35)
    c=mix(macchie,sc_ if n!="benda" else "2a2420",me_); c=mix(met("MULTIPLY",met("SUBTRACT",1.,lunghe),.45),c,ch_)
    c=mix(met("MULTIPLY",passa(fili,.45,.85),{"tela":.62,"tela2":.55,"benda":.20,"lana":.30}.get(n,.22)),c,ch_); c=mix(met("MULTIPLY",met("SUBTRACT",1.,passa(h,.05,.55)),.55 if filo>.0028 else .2),c,sc_)
    if n=="benda": fascia=passa(rum(1.,vett=(lambda q:(L.new(met("MULTIPLY",V,16.),q.inputs[0]),L.new(met("MULTIPLY",U,3.),q.inputs[1]),q.outputs[0])[2])(N.new("ShaderNodeCombineXYZ")),det=1),.40,.60); c=mix(met("MULTIPLY",fascia,.50),c,"221d1a"); c=mix(met("MULTIPLY",chiazze,.45),c,"211a15")
    if n.startswith("panno"): c=mix(met("MULTIPLY",chiazze,.5),c,"0f0e0f")
    c=mix(met("MULTIPLY",solco,.70),c,sc_); logoro=met("MAXIMUM",met("MULTIPLY",us,met("MULTIPLY",passa(rum(38),.42,.62),.45) if n=="benda" else .75),met("MULTIPLY",spig,met("MULTIPLY",passa(rum(24),.38,.66),.60))); c=mix(logoro,c,bo_)
    # polvere: piedi e orli, piu' un velo dove la stoffa guarda in su
    no=N.new("ShaderNodeNewGeometry"); sn=N.new("ShaderNodeSeparateXYZ"); L.new(no.outputs["Normal"],sn.inputs[0]); su=passa(sn.outputs[2],.35,.95); basso=passa(met("ADD",z,met("MULTIPLY",met("SUBTRACT",rum(7,1,.5),.5),.5)),.50,.02); po=met("MULTIPLY",met("MINIMUM",1.,met("ADD",met("MULTIPLY",basso,met("ADD",.45,met("MULTIPLY",fini,.55))),met("MULTIPLY",su,met("MULTIPLY",passa(rum(12),.40,.70),.40)))),pol); c=mix(po,c,"79624d")
    c=mix(1.,c,(lambda q:(L.new(passa(ac,.10,.90,.60,1.04),q.inputs[0]),L.new(q.inputs[0].links[0].from_socket,q.inputs[1]),L.new(q.inputs[0].links[0].from_socket,q.inputs[2]),q.outputs[0])[3])(N.new("ShaderNodeCombineColor")),"MULTIPLY")
    ru=met("ADD",r0,met("MULTIPLY",met("ADD",met("MULTIPLY",macchie,.6),met("MULTIPLY",met("SUBTRACT",1.,h),.4)),r1-r0)); ru=met("SUBTRACT",ru,met("MULTIPLY",chiazze,.14 if n.startswith(("panno","benda")) else .0)); ru=met("ADD",met("MULTIPLY",ru,met("SUBTRACT",1.,po)),met("MULTIPLY",po,.97)); pe=met("MULTIPLY",pelo,met("ADD",.55,met("MULTIPLY",met("MAXIMUM",us,fini),.45)))
    alt=met("ADD",met("MULTIPLY",h,met("ADD",.65,met("MULTIPLY",fili,.7))),met("MULTIPLY",fini,.25)); bu=N.new("ShaderNodeBump"); bu.inputs["Strength"].default_value=1.; bu.inputs["Distance"].default_value=ril; L.new(alt,bu.inputs["Height"]); L.new(bu.outputs[0],bs.inputs["Normal"])
    e=N.new("ShaderNodeEmission"); L.new(e.outputs[0],out.inputs[0]); cc=N.new("ShaderNodeCombineColor"); L.new(passa(ac,.0,1.,.25,1.),cc.inputs[0]); L.new(ru,cc.inputs[1]); L.new(pe,cc.inputs[2]); m["x"]=0
    return dict(m=m,L=L,e=e,out=out,bs=bs,col=c,dati=cc.outputs[0])
MM={n:materia(n) for n in MAT}; vu=bpy.data.materials.new("V_vuoto"); vu.use_nodes=True; N=vu.node_tree.nodes; e=N.new("ShaderNodeEmission"); vb=next(x for x in N if x.type=="BSDF_PRINCIPLED"); vo=next(x for x in N if x.type=="OUTPUT_MATERIAL")
for n,o in alte.items(): o.data.materials[0]=MM[PARTI[n]]["m"]; (o.data.materials.__setitem__(1,vu) if n=="Cappuccio" else None)
def fase(f):
    for d in MM.values():
        if f=="nor": d["L"].new(d["bs"].outputs[0],d["out"].inputs[0])
        else: d["L"].new(d["col" if f=="bc" else "dati"],d["e"].inputs[0]); d["L"].new(d["e"].outputs[0],d["out"].inputs[0])
    e.inputs[0].default_value=lin("020203") if f=="bc" else (.25,1,0,1); vu.node_tree.links.new((vb if f=="nor" else e).outputs[0],vo.inputs[0])
# ---- cottura
sc.render.engine="CYCLES"; pr=bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type="OPTIX"; pr.get_devices(); [setattr(d,"use",True) for d in pr.devices]; sc.cycles.device="GPU"
for o in bpy.data.objects: o.hide_render=o.type=="MESH" and o not in alte.values() and o not in basse.values()
low.hide_render=True; m=low.data.materials[0]; nt=m.node_tree; nt.nodes.clear(); ou=nt.nodes.new("ShaderNodeOutputMaterial"); bs=nt.nodes.new("ShaderNodeBsdfPrincipled"); nt.links.new(bs.outputs[0],ou.inputs[0]); k=sc.render.bake; k.use_selected_to_active=True; k.cage_extrusion=.012; k.max_ray_distance=.03; k.margin=0; k.use_clear=False; os.makedirs(QUI+"texture",exist_ok=True); Q={}
for o in basse.values(): o.hide_render=True
def allarga(q,giri):
    """i bordi delle isole si allungano nel vuoto, senza toccare le isole vicine"""
    w=q[...,3]>.5
    for _ in range(giri):
        for ax,d in((0,1),(0,-1),(1,1),(1,-1)): n=np.roll(w,d,ax)&~w; q[n]=np.roll(q,d,ax)[n]; w=w|n
    return q
for f,tipo,ca in(("bc","EMIT",16),("dati","EMIT",16),("nor","NORMAL",6)):
    fase(f); sc.cycles.samples=ca; im=bpy.data.images.new(f,LATO,LATO,alpha=True,is_data=f!="bc",float_buffer=True); im.generated_color=(0,0,0,0); x=nt.nodes.new("ShaderNodeTexImage"); x.image=im; nt.nodes.active=x
    for n in PARTI:
        for o in bpy.data.objects: o.select_set(o is alte[n] or o is basse[n])
        basse[n].hide_render=False; bpy.context.view_layer.objects.active=basse[n]; bpy.ops.object.bake(type=tipo); basse[n].hide_render=True
    nt.nodes.remove(x); q=np.empty(LATO*LATO*4,"f4"); im.pixels.foreach_get(q); q=q.reshape(LATO,LATO,4); print("COTTA",f,round(time.time()-t0,1),"s coperto",(q[...,3]>.5).mean().round(3)); Q[f]=allarga(q,8)
def salva(q,n): i=bpy.data.images.new(n,LATO,LATO,alpha=False); i.colorspace_settings.name="Non-Color"; i.pixels.foreach_set(np.clip(q,0,1).astype("f4").ravel()); i.filepath_raw=QUI+f"texture/T_Venditore_{n}.png"; i.file_format="PNG"; i.save()
q=Q["bc"].copy(); c=np.clip(q[...,:3],0,1); q[...,:3]=np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055); q[...,3]=1; salva(q,"BaseColor"); q=Q["nor"]; q[...,3]=1; salva(q,"Normal_GL"); d=Q["dati"]; q=np.ones_like(d); q[...,:2]=d[...,:2]; q[...,2]=0; salva(q,"ORM"); q=np.ones_like(d); q[...,:3]=d[...,2:3]; salva(q,"Pelo")
# ---- densita': millimetri per punto di texture
me=low.data; A=sum(p.area for p in me.polygons); uv=np.empty(len(me.loops)*2); me.uv_layers[0].data.foreach_get("uv",uv); uv=uv.reshape(-1,3,2); a,b=uv[:,1]-uv[:,0],uv[:,2]-uv[:,0]; au=np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0]).sum()/2; print("DENSITA mm/punto",round(1000*math.sqrt(A/(au*LATO*LATO)),2),"coperto",round(au,2),"area",round(A,2))
for o in list(alte.values())+list(basse.values()): bpy.data.objects.remove(o)
for o in bpy.data.objects: o.hide_render=False
bpy.data.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=QUI+"venditore_leggero_v002.blend"); print("FATTO",round(time.time()-t0,1),"s")
