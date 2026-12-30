"""Scheletro del venditore: nomi delle ossa del manichino di Unreal, piu' mantello (tre file da quattro), barattoli, pinzette e cannuccia. Pesi per zona, un pezzo di stoffa alla volta.
Dal 2026-12-29 parte da venditore_leggero_v002.blend (mani infittite, stoffe rifatte da stoffe_venditore.py) e le mani prendono qui le proporzioni nuove: ossa e superficie insieme, con gli stessi pesi.
blender -b --factory-startup venditore_leggero_v002.blend -P rig_venditore.py -> venditore_rig_v001.blend"""
import bpy, sys, numpy as np
from mathutils import Matrix
D=(__import__("os").path.abspath(__file__).replace("\\","/").split("07_progetti")[0]+"07_progetti/blender/venditore/"); sys.path.insert(0,D+"../_comuni"); import pezzi as pz, os, bmesh
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
co=bpy.data.objects["Venditore_corpo"]; bpy.context.view_layer.update()
# il naso rosso sta DENTRO il terzo barattolo, appoggiato sul fondo dal lato verso cui pende (richiesta dell'utente, 2026-12-29); li' niente acqua, che e' opaca e lo nasconderebbe
bpy.data.objects.remove(bpy.data.objects["Barattolo_3_acqua"]); ve=bpy.data.objects["Barattolo_3_vetro"]; pv=np.array([ve.matrix_world @ v.co for v in ve.data.vertices]); asse=np.array(Matrix.Rotation(np.radians(-6),3,"Y") @ Matrix.Rotation(np.radians(-5),3,"X"))[:,2]; q=(pv-pv.mean(0)) @ asse; fondo=pv[q<q.min()+.012].mean(0); fondo=fondo+asse*(q.min()-(fondo-pv.mean(0)) @ asse); giu=np.array((asse[0],asse[1],0)); giu=giu*0-giu; giu=giu-asse*(giu @ asse); giu/=np.linalg.norm(giu)
naso=fondo+asse*(.010+.0345)+giu*.014; bpy.data.objects["Pallina"].location=naso.tolist(); bpy.context.view_layer.update(); print("NASO",naso.round(3),"distanza dall'asse",round(float(np.linalg.norm(np.cross(naso-fondo,asse))),4),"vetro interno .052 meno raggio .0345")
def netto(o):
    """nel mondo, senza punti sciolti, con le trasformazioni e i modificatori applicati"""
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.transform(o.matrix_world); b=bmesh.new(); b.from_mesh(me); s=[v for v in b.verts if not v.link_faces]; n=len(s); bmesh.ops.delete(b,geom=s,context="VERTS"); b.to_mesh(me); b.free(); q=bpy.data.objects.new(o.name+"_n",me); return q,n
pezzi=[(o.name,*netto(o)) for o in bpy.data.objects if o.type=="MESH"]; print("RIG punti sciolti tolti",sum(p[2] for p in pezzi))
for o in list(bpy.context.scene.objects): bpy.data.objects.remove(o)
for _,q,_ in pezzi: bpy.context.scene.collection.objects.link(q)
o=next(q for n,q,_ in pezzi if n=="Venditore_corpo"); me=o.data
OSSA={"root":(None,(0,0,0),(0,0,.12)),"pelvis":("root",(0,0,.95),(0,0,1.05)),"spine_01":("pelvis",(0,0,1.05),(0,0,1.12)),"spine_02":("spine_01",(0,0,1.12),(0,0,1.20)),"spine_03":("spine_02",(0,0,1.20),(0,0,1.28)),"spine_04":("spine_03",(0,0,1.28),(0,0,1.36)),"spine_05":("spine_04",(0,0,1.36),(0,0,1.47)),
 "neck_01":("spine_05",(0,.01,1.47),(0,.01,1.52)),"neck_02":("neck_01",(0,.01,1.52),(0,0,1.57)),"head":("neck_02",(0,0,1.57),(0,0,1.86)),
 "clavicle_l":("spine_05",(.03,.02,1.42),(.19,.045,1.41)),"upperarm_l":("clavicle_l",(.19,.045,1.41),(.40,.065,1.18)),"lowerarm_l":("upperarm_l",(.40,.065,1.18),(.595,.012,.925)),"hand_l":("lowerarm_l",(.595,.012,.925),(.665,.015,.845)),
 "thigh_l":("pelvis",(.115,0,.92),(.138,-.014,.50)),"calf_l":("thigh_l",(.138,-.014,.50),(.140,.015,.10)),"foot_l":("calf_l",(.140,.015,.10),(.168,-.14,.03))}
DITA={"index":[(.688,-.048,.824),(.700,-.049,.786),(.706,-.050,.756),(.710,-.050,.720)],"middle":[(.688,.002,.832),(.701,.002,.783),(.713,.002,.745),(.726,.002,.702)],"ring":[(.692,.050,.832),(.703,.050,.787),(.711,.050,.752),(.720,.050,.712)],"pinky":[(.695,.091,.832),(.693,.091,.798),(.691,.092,.770),(.689,.093,.738)],"thumb":[(.588,-.045,.905),(.592,-.074,.860),(.594,-.076,.828),(.597,-.074,.787)]}
for d,J in DITA.items():
    for i in range(3): OSSA[f"{d}_0{i+1}_l"]=("hand_l" if i==0 else f"{d}_0{i}_l",J[i],J[i+1])
ZM=[1.40,1.08,.76,.43,.10]; XM={"dx":-.23,"c":0.,"sx":.23}; YM=[.17,.20,.215,.23,.24]
for k,x_ in XM.items():
    for i in range(4): OSSA[f"mantello_{k}_{i+1}"]=("spine_05" if i==0 else f"mantello_{k}_{i}",(x_,YM[i],ZM[i]),(x_,YM[i+1],ZM[i+1]))
APP={"barattolo_1":(-.19,-.05,1.025),"barattolo_2":(.137,-.125,1.028),"barattolo_3":(.236,.0,.99),"pinzetta":(-.091,-.21,1.035),"cannuccia":(.018,-.205,1.05)}
for n,p in APP.items(): OSSA[n]=("pelvis",p,(p[0],p[1],p[2]-.15))
Rg=pz.scheletro("Venditore",OSSA); NOMI=[b.name for b in Rg.data.bones]; IX={n:i for i,n in enumerate(NOMI)}
# ---------- pezzi di stoffa
n=len(me.vertices); P=np.empty(n*3); me.vertices.foreach_get("co",P); P=P.reshape(-1,3); E=np.empty(len(me.edges)*2,int); me.edges.foreach_get("vertices",E); E=E.reshape(-1,2); lab=np.arange(n)
while True:
    m=lab.copy(); np.minimum.at(m,E[:,0],lab[E[:,1]]); np.minimum.at(m,E[:,1],lab[E[:,0]]); m=m[m]
    if (m==lab).all(): break
    lab=m
IS={}
for u in np.unique(lab):
    w=lab==u; a,b=P[w].min(0),P[w].max(0)
    q="mantello" if a[1]>.05 else "gambe" if b[2]<.8 else "gonna" if b[2]<1 else "cappuccio" if b[2]>1.8 else "sciarpa" if b[2]>1.55 else "braccia" if abs(a[0]+b[0])>.3 else "mantellina" if a[2]>1.2 else "busto"; IS[q]=IS.get(q,np.zeros(n,bool))|w
print("RIG pezzi",{k:int(v.sum()) for k,v in IS.items()}); Q=np.zeros((n,len(NOMI))); X=np.abs(P[:,0]); x,y,z=P.T
def catena(w,nomi,giunti,v,largo):
    """v scende o sale lungo i giunti: ogni osso prende la sua fascia, con passaggi morbidi"""
    k=[np.ones(n)]+[ss(g-l,g+l,v) for g,l in zip(giunti,largo)]+[np.zeros(n)]
    for i,nn in enumerate(nomi): Q[w,IX[nn]]+=((k[i]-k[i+1]))[w]
SP=["pelvis","spine_01","spine_02","spine_03","spine_04","spine_05"]; catena(IS["busto"],SP,[1.05,1.12,1.20,1.28,1.36],z,[.05]*5)
w=IS["cappuccio"]; catena(w,["neck_01","neck_02","head"],[1.47,1.53],z,[.04,.05])
w=IS["sciarpa"]; nk=ss(1.44,1.60,z)*.65; br=ss(.17,.32,X)*.45; Q[w,IX["neck_01"]]+=nk[w]
w=IS["sciarpa"]
for su,s in(("_l",1),("_r",-1)): q=w&(x*s>0); Q[q,IX["upperarm"+su]]+=(br*(1-nk))[q]; Q[q,IX["spine_05"]]+=((1-br)*(1-nk))[q]
w=IS["mantellina"]; br=ss(.16,.37,X)*.85; cl=ss(.05,.20,X)*.5
for su,s in(("_l",1),("_r",-1)): q=w&(x*s>0); Q[q,IX["upperarm"+su]]+=br[q]; Q[q,IX["clavicle"+su]]+=((1-br)*cl)[q]; Q[q,IX["spine_05"]]+=((1-br)*(1-cl))[q]
w=IS["gambe"]
for su,s in(("_l",1),("_r",-1)): catena(w&(x*s>0),["thigh"+su,"calf"+su,"foot"+su],[-.50,-.105],-z,[.07,.035])
w=IS["gonna"]; co_=ss(.90,.55,z)*.80; la=ss(-.09,.09,x); Q[w,IX["pelvis"]]+=(1-co_)[w]; Q[w,IX["thigh_l"]]+=(co_*la)[w]; Q[w,IX["thigh_r"]]+=(co_*(1-la))[w]
w=IS["mantello"]; r=[ss(1.43,1.36,z)]+[ss(g+.09,g-.09,z) for g in ZM[1:4]]+[np.zeros(n)]; cs=ss(.02,.21,x); cd=ss(-.02,-.21,x); cc=1-cs-cd; Q[w,IX["spine_05"]]+=(1-r[0])[w]
for k,c in(("sx",cs),("dx",cd),("c",cc)):
    for i in range(4): Q[w,IX[f"mantello_{k}_{i+1}"]]+=(c*(r[i]-r[i+1]))[w]
# braccia: distanza lungo la linea spalla, gomito, polso; poi le dita
PP=np.c_[X,y,z]; J=np.array([OSSA["upperarm_l"][1],OSSA["lowerarm_l"][1],OSSA["hand_l"][1],OSSA["hand_l"][2]]); S0=0.; best=np.full(n,9.); s_=np.zeros(n)
for a,b in zip(J[:-1],J[1:]):
    l=np.linalg.norm(b-a); t=((PP-a)@(b-a))/l; tt=np.clip(t,-.2 if S0==0 else 0,l+(.2 if b is J[-1] else 0)); d=np.linalg.norm(PP-a-tt[:,None]*(b-a)/l,axis=1); q=d<best; best[q]=d[q]; s_[q]=(S0+tt)[q]; S0+=l
L1=np.linalg.norm(J[1]-J[0]); L2=L1+np.linalg.norm(J[2]-J[1]); w=IS["braccia"]
for su,s in(("_l",1),("_r",-1)): catena(w&(x*s>0),["clavicle"+su,"upperarm"+su,"lowerarm"+su,"hand"+su],[.02,L1,L2],s_,[.07,.06,.035])
# ogni punto della mano va al dito piu' vicino, misurato lungo le sue tre falangi
def lontano(J_):
    d=np.full(n,9.)
    for a,b in zip(J_[:-1],J_[1:]): a,b=np.array(a),np.array(b); t=np.clip((PP-a)@(b-a)/((b-a)@(b-a)),0,1); d=np.minimum(d,np.linalg.norm(PP-a-t[:,None]*(b-a),axis=1))
    return d
ND=list(DITA); DI=np.stack([lontano(DITA[d]) for d in ND],1); quale=DI.argmin(1)
for h_,d in enumerate(ND):
    Jd=np.array(DITA[d]); a=Jd[0]; dirz=(Jd[3]-a)/np.linalg.norm(Jd[3]-a); t=(PP-a)@dirz; q=w&(quale==h_)&(t>-.02)&(s_>L2-.02)&(DI[:,h_]<(.034 if d=="thumb" else .045))
    j=[0,(Jd[1]-a)@dirz,(Jd[2]-a)@dirz]; k=[ss(j[0]-.014,j[0]+.010,t),ss(j[1]-.011,j[1]+.011,t),ss(j[2]-.011,j[2]+.011,t),np.zeros(n)]
    for su,s in(("_l",1),("_r",-1)):
        qq=q&(x*s>0); Q[qq]*=(1-k[0][qq])[:,None]
        for i in range(3): Q[qq,IX[f"{d}_0{i+1}{su}"]]+=(k[i]-k[i+1])[qq]
# due passate di media con i vicini, solo sulle mani
gr=np.maximum(np.bincount(E.ravel(),minlength=n),1)[:,None]; ma=w&(s_>L2-.02)
for _ in range(2): S_=np.zeros_like(Q); np.add.at(S_,E[:,0],Q[E[:,1]]); np.add.at(S_,E[:,1],Q[E[:,0]]); Q[ma]=(.6*Q+.4*S_/gr)[ma]
v=np.sort(Q,1)[:,-4][:,None]; Q=np.where(Q>=v,Q,0); Q[Q<.004]=0; Q/=Q.sum(1)[:,None]
# ---------- proporzioni delle mani (2026-12-29): erano lunghe 26 cm e spesse 11 su 189 di altezza. Ogni osso porta con se' la sua parte, piu' corta e piu' snella; dove i pesi si sfumano si sfuma anche la forma
KF,KW,KN=.80,.58,.60; KL=dict(index=.80,middle=.77,ring=.78,pinky=.82,thumb=.80); KR=(.62,.60,.56); VEN=dict(index=-4,middle=-1,ring=2.5,pinky=7,thumb=-14); POLSO=.70      # palmo: lungo, largo, spesso; dita: lunghezza, raggio per falange, ventaglio in gradi; polso
W0=np.array(OSSA["hand_l"][1]); GO=np.array(OSSA["lowerarm_l"][1]); f_=np.array(DITA["middle"][0])-W0; f_/=np.linalg.norm(f_); w_=np.array((0,1.,0)); w_-=f_*(w_ @ f_); w_/=np.linalg.norm(w_); n_=np.cross(f_,w_); FR_=np.stack([f_,w_,n_],1); AF=FR_ @ np.diag([KF,KW,KN]) @ FR_.T
palmo=lambda p:W0+(p-W0)@AF.T
def gira(v,k,g): g=np.radians(g); return v*np.cos(g)+np.cross(k,v)*np.sin(g)+k*(v@k)*(1-np.cos(g))
sg=1 if gira(f_,n_,10)@w_>0 else -1; DN={}; spost=[(("hand",),palmo(PP))]
for d,J_ in DITA.items():
    J_=[np.array(q) for q in J_]; K_=[palmo(J_[0])]
    for a,b in zip(J_[:-1],J_[1:]): K_.append(K_[-1]+gira(b-a,n_,sg*VEN[d])*KL[d])
    DN[d]=K_
    for i in range(3):
        a=J_[i+1]-J_[i]; a=a/np.linalg.norm(a); v=PP-J_[i]; t=v@a; ra=v-t[:,None]*a; q=t[:,None]*a*KL[d]+ra*KR[i]; q=np.stack([gira(x_,n_,sg*VEN[d]) for x_ in q]) if False else q*np.cos(np.radians(sg*VEN[d]))+np.cross(n_,q)*np.sin(np.radians(sg*VEN[d]))+np.outer(q@n_,n_)*(1-np.cos(np.radians(sg*VEN[d]))); spost.append(((f"{d}_0{i+1}",),K_[i]+q))
a=(W0-GO)/np.linalg.norm(W0-GO); v_=PP-GO; t=v_@a; k=1-(1-POLSO)*ss(.10,1.,t/np.linalg.norm(W0-GO)); spost.append((("lowerarm",),GO+t[:,None]*a+(v_-t[:,None]*a)*k[:,None]))
N_=np.zeros_like(PP); r_=np.ones(n)
for (b,),q in spost: h=Q[:,IX[b+"_l"]]+Q[:,IX[b+"_r"]]; N_+=h[:,None]*q; r_-=h
N_+=r_[:,None]*PP; muove=IS["braccia"]; P2=P.copy(); P2[muove]=np.c_[N_[:,0]*np.sign(x),N_[:,1:]][muove]; me.vertices.foreach_set("co",P2.ravel()); me.update()
bpy.context.view_layer.objects.active=Rg; bpy.ops.object.mode_set(mode="EDIT")
for su,s in(("_l",1),("_r",-1)):
    q=lambda p:(p[0]*s,p[1],p[2]); e=Rg.data.edit_bones; e["hand"+su].tail=q(palmo(np.array(OSSA["hand_l"][2])))
    for d,K_ in DN.items():
        for i in range(3): e[f"{d}_0{i+1}{su}"].head=q(K_[i]); e[f"{d}_0{i+1}{su}"].tail=q(K_[i+1])
bpy.ops.object.mode_set(mode="OBJECT"); print("MANO lunga",round(float(np.linalg.norm(DN["middle"][3]-W0)),3),"larga alle nocche",round(float(np.linalg.norm(DN["index"][0]-DN["pinky"][0])),3))
for i,nn in enumerate(NOMI):
    ii=np.nonzero(Q[:,i])[0]
    if len(ii):
        g=o.vertex_groups.new(name=nn)
        for j_ in ii: g.add([int(j_)],float(Q[j_,i]),"REPLACE")
# ---------- texture: la stoffa ha la sua, i pezzetti prendono un quadretto di colore a testa, il vetro e' a parte
T=D+"texture/"; os.makedirs(T,exist_ok=True)
def leggi(f): i=bpy.data.images.load(f,check_existing=False); i.colorspace_settings.name="Non-Color"; w_,h=i.size; q=np.empty(w_*h*4,"f4"); i.pixels.foreach_get(q); return q.reshape(h,w_,4)
def salva(q,nome): h,w_=q.shape[:2]; i=bpy.data.images.new(nome,w_,h,alpha=False); i.colorspace_settings.name="Non-Color"; i.pixels.foreach_set(q.astype("f4").ravel()); i.filepath_raw=T+f"T_Venditore_{nome}.png"; i.file_format="PNG"; i.save()
# colore, normali, ORM e pelo della stoffa li scrive stoffe_venditore.py
PAL={"Sughero":((150,98,58),.85,0),"Bende":((104,98,92),.95,0),"Acqua":((112,158,170),.06,0),"Acciaio":((168,170,174),.28,1),"Ottone":((196,142,40),.30,1),"Pallina":((190,14,12),.22,0)}; KP=list(PAL); a=np.ones((64,64*len(KP),4)); b_=a.copy()
for i,k in enumerate(KP): col,ro,mt=PAL[k]; a[:,i*64:(i+1)*64,:3]=np.array(col)/255; b_[:,i*64:(i+1)*64,:3]=(1,ro,mt)
salva(a,"Pezzi_BC"); salva(b_,"Pezzi_ORM")
def mate(nome,bc,orm=None,vetro=False):
    m=bpy.data.materials.new(nome); m.use_nodes=True; t=m.node_tree; b=next(x_ for x_ in t.nodes if x_.type=="BSDF_PRINCIPLED")
    if vetro: b.inputs["Base Color"].default_value=(.75,.88,.9,1); b.inputs["Alpha"].default_value=.08; b.inputs["Roughness"].default_value=.08; m.surface_render_method="BLENDED"; return m
    i=t.nodes.new("ShaderNodeTexImage"); i.image=bpy.data.images.load(T+bc); t.links.new(i.outputs[0],b.inputs["Base Color"]); i=t.nodes.new("ShaderNodeTexImage"); i.image=bpy.data.images.load(T+orm); i.image.colorspace_settings.name="Non-Color"; s=t.nodes.new("ShaderNodeSeparateColor"); t.links.new(i.outputs[0],s.inputs[0]); t.links.new(s.outputs[1],b.inputs["Roughness"]); t.links.new(s.outputs[2],b.inputs["Metallic"]); return m
MP_=mate("Pezzi","T_Venditore_Pezzi_BC.png","T_Venditore_Pezzi_ORM.png"); MV=mate("Vetro",None,vetro=True); uvn=me.uv_layers[0].name
for nome,q_,_ in pezzi:
    if q_ is o: continue
    mt=q_.data.materials[0].name.split(".")[0]; os_="_".join(nome.split("_")[:2]).lower() if nome.startswith("Barattolo") else "pinzetta" if nome.startswith("Pinzetta") else "cannuccia" if nome=="Cannuccia" else "barattolo_3"
    q_.vertex_groups.new(name=os_).add(list(range(len(q_.data.vertices))),1.,"REPLACE")
    while q_.data.uv_layers: q_.data.uv_layers.remove(q_.data.uv_layers[0])
    u=q_.data.uv_layers.new(name=uvn); q_.data.materials.clear(); q_.data.materials.append(MV if mt=="Vetro" else MP_)
    if mt!="Vetro": u.data.foreach_set("uv",np.tile([(KP.index(mt)+.5)/len(KP),.5],len(u.data)).astype("f4"))
pz.vesti(o,"Venditore","venditore"); t_=o.data.materials[0].node_tree; i_=t_.nodes.new("ShaderNodeTexImage"); i_.image=bpy.data.images.load(T+"T_Venditore_Pelo.png"); i_.image.colorspace_settings.name="Non-Color"; b_s=next(x_ for x_ in t_.nodes if x_.type=="BSDF_PRINCIPLED"); t_.links.new(i_.outputs[0],b_s.inputs["Sheen Weight"]); b_s.inputs["Sheen Roughness"].default_value=.45; b_s.inputs["Sheen Tint"].default_value=(.16,.145,.13,1); b_s.inputs["Specular IOR Level"].default_value=.3      # il pelucco della stoffa
bpy.ops.object.select_all(action="DESELECT"); [q_.select_set(True) for _,q_,_ in pezzi]; bpy.context.view_layer.objects.active=o; bpy.ops.object.join(); o.name="SK_Venditore"; o.data.name="SK_Venditore"; o.modifiers.new("Armature","ARMATURE").object=Rg; o.parent=Rg
n4=[len(v_.groups) for v_ in o.data.vertices]; print("RIG ossa",len(NOMI),"tri",sum(len(p.vertices)-2 for p in o.data.polygons),"max ossa",max(n4),"senza peso",n4.count(0),"materiali",[m.name for m in o.data.materials])
bpy.ops.wm.save_as_mainfile(filepath=D+"venditore_rig_v001.blend")
