"""Scheletro del picchio e pesi. Base: metarig "Bird" di Rigify (dentro Blender), ridotto alle ossa da gioco e misurato sul nostro modello;
nomi del manichino di Unreal dove esistono. Da picchio_leggero_v001.blend a picchio_rig_v001.blend. Nel Blender aperto: exec."""
import bpy, math, numpy as np
from mathutils import Vector
D=(__import__("os").path.abspath(__file__).replace("\\","/").split("07_progetti")[0]+r"07_progetti/blender/picchio/")
bpy.ops.wm.open_mainfile(filepath=D+"picchio_leggero_v001.blend"); W_=bpy.context.window_manager.windows[0]; A_=next(a for a in W_.screen.areas if a.type=="VIEW_3D"); ov=bpy.context.temp_override(window=W_,screen=W_.screen,area=A_,region=next(r for r in A_.regions if r.type=="WINDOW")); ov.__enter__()
ss=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1))
# ---------- ossa: nome, padre, testa, coda (lato sinistro = +X; il destro si specchia)
def braccio(t): return np.array([.15+.35*t,.03+.045*t,.835-.18*t+.025*math.sin(math.pi*t)])
ym=lambda x:.03+.09*np.clip((np.abs(x)-.15)/.62,-.2,1)
PT=[(.771,.288),(.711,.263),(.616,.293),(.526,.353),(.451,.408),(.391,.443),(.336,.473),(.286,.503),(.236,.538)]; CT=[(.576,.503),(.536,.498),(.496,.513),(.436,.545),(.386,.573),(.336,.583),(.286,.598),(.25,.618),(.22,.643)]
sul=lambda P:np.array([P[0],float(ym(P[0])),P[1]]); RA=np.array([braccio(1-k/8.6) for k in range(9)]); PR=np.array([sul(v) for v in PT]); CR=np.array([sul(v) for v in CT])
CEN=[("root",None,(0,0,0),(0,0,.12)),("pelvis","root",(0,.02,.45),(0,.01,.58)),("spine_01","pelvis",(0,.01,.58),(0,.01,.74)),("spine_02","spine_01",(0,.01,.74),(0,.02,.90)),("neck_01","spine_02",(0,.02,.90),(0,.01,1.04)),("head","neck_01",(0,.01,1.04),(0,0,1.40)),
 ("jaw","head",(0,-.13,1.10),(0,-.60,1.115)),("beak","head",(0,-.638,1.118),(0,-.70,1.118)),("crest_01","head",(0,.06,1.36),(0,.28,1.38)),("crest_02","crest_01",(0,.28,1.38),(0,.54,1.42)),("tail_01","pelvis",(0,.16,.41),(0,.29,.30)),("tail_02","tail_01",(0,.29,.30),(0,.46,.11))]
Z_=lambda k:((.30,-.06),(.225,-.165),(.115,-.19),(.10,.15))[k]
def dito(k):
    a=np.array([.132,0,.035]); b=np.array([Z_(k)[0],Z_(k)[1],.022]); m=(a+b)/2+np.array([0,0,.018]); return a,m,b+(b-a)*.12
LAT=[("upperarm","spine_02",braccio(0),braccio(.38)),("lowerarm","upperarm",braccio(.38),braccio(.72)),("hand","lowerarm",braccio(.72),braccio(1.05)),("feathers_a","upperarm",(CR[7]+RA[7])/2,PR[7]),("feathers_b","lowerarm",(CR[4]+RA[4])/2,PR[4]),("feathers_c","hand",(CR[1]+RA[1])/2,PR[1]),
 ("thigh","pelvis",(.095,.03,.46),(.112,0,.27)),("calf","thigh",(.112,0,.27),(.132,0,.035)),("foot","calf",(.132,0,.035),(.132,-.06,.012)),("eye","head",(.150,-.168,1.238),(.150+.6428*.09,-.168-.766*.09,1.238))]
for k in range(4): a,m,b=dito(k); LAT+=[(f"toe{k}_01","foot",a+(m-a)*.15,m),(f"toe{k}_02",f"toe{k}_01",m,b)]
CENTRALI={c[0] for c in CEN}; arm=bpy.data.armatures.new("SK_Picchio"); R=bpy.data.objects.new("SK_Picchio_Rig",arm); bpy.context.scene.collection.objects.link(R); bpy.context.view_layer.objects.active=R; bpy.ops.object.mode_set(mode="EDIT")
for n,p,a,b in CEN: e=arm.edit_bones.new(n); e.head=a; e.tail=b; e.parent=arm.edit_bones[p] if p else None
for su,q in(("_l",1),("_r",-1)):
    for n,p,a,b in LAT: e=arm.edit_bones.new(n+su); e.head=(a[0]*q,a[1],a[2]); e.tail=(b[0]*q,b[1],b[2]); e.parent=arm.edit_bones[p if p in CENTRALI else p+su]
for e in arm.edit_bones: e.use_connect=False
bpy.ops.object.mode_set(mode="OBJECT"); arm.display_type="STICK"; R.show_in_front=True
# ---------- pesi
SF=np.linspace(0,8,161); it=lambda T:np.stack([np.interp(SF,np.arange(9),T[:,i]) for i in range(3)],1); ra,pr=it(RA),it(PR)
def colonna(P):
    """s = colonna dell'ala (0 punta, 8 corpo), d = quanto si e' lontani dal braccio lungo la piuma."""
    p=np.stack([np.abs(P[:,0]),P[:,2]],1)[:,None]; a=ra[None][:,:,[0,2]]; v=pr[None][:,:,[0,2]]-a; t=((p-a)*v).sum(2)/(v*v).sum(2); t=np.clip(t,-.15,1.1); q=np.linalg.norm(p-a-v*t[...,None],axis=2); i=q.argmin(1); return SF[i],t[np.arange(len(P)),i]
def pesi_ala(s,d,su):
    h=ss(3.1,1.7,s); l=ss(6.0,4.6,s)*(1-h); u=1-h-l; f=ss(.42,.85,d); return {f"upperarm{su}":u*(1-f),f"lowerarm{su}":l*(1-f),f"hand{su}":h*(1-f),f"feathers_a{su}":u*f,f"feathers_b{su}":l*f,f"feathers_c{su}":h*f}
def coda(P): k=ss(.20,.42,P[:,1]); return {"tail_01":1-k,"tail_02":k}
def pesi_pelle(P):
    x,y,z=np.abs(P[:,0]),P[:,1],P[:,2]; w={}
    te=ss(.985,1.075,z); ne=ss(.875,.95,z)*(1-te); s2=ss(.69,.79,z)*(1-te-ne); s1=ss(.52,.62,z)*(1-te-ne-s2); pe=np.clip(1-te-ne-s2-s1,0,1)
    c1=ss(.10,.24,y)*ss(1.02,1.12,z+y*.25); c2=ss(.22,.40,y)*c1; w["crest_02"]=te*c2; w["crest_01"]=te*(c1-c2); w["head"]=te*(1-c1); sotto=(1-te)*c1; w["crest_01"]=w["crest_01"]+0*sotto
    ct=ss(.13,.24,y)*ss(.52,.40,z)*(z<.6); t2=ss(.22,.34,y)*ct; w["tail_01"]=ct-t2; w["tail_02"]=t2
    a,b=np.array([.095,.03,.44]),np.array([.112,0,.245]); p=np.stack([x,y,z],1); t=np.clip(((p-a)@(b-a))/((b-a)@(b-a)),0,1); dist=np.linalg.norm(p-a-(b-a)*t[:,None],axis=1); co=ss(.43,.31,z)*ss(.125,.07,dist)*(1-ct); al=ss(.170,.255,x+.10*np.clip(.80-z,-.1,.1))*(z<.95)*(z>.24)*(1-co)
    resto=(1-ct-co)*(1-al)
    for n,v in(("neck_01",ne),("spine_02",s2),("spine_01",s1),("pelvis",pe)): w[n]=v*resto
    s,d=colonna(P); w["head"]*=1
    for su,q in(("_l",1),("_r",-1)):
        lato=(P[:,0]*q>0); w["thigh"+su]=co*lato
        for n,v in pesi_ala(s,d,su).items(): w[n]=v*al*lato
    return w
NOMI=[b.name for b in arm.bones]; IX={n:i for i,n in enumerate(NOMI)}; tutti=[]; obs=[o for o in bpy.data.objects if o.type=="MESH" and o.name.startswith("Picchio")]
for o in obs:
    me=o.data; n=len(me.vertices); P=np.empty(n*3); me.vertices.foreach_get("co",P); P=P.reshape(-1,3); N=o.name; Q=np.zeros((n,len(NOMI))); su="_r" if ("alaD" in N or N.endswith("_D") or "ditoD" in N or "artiglioD" in N) else "_l"
    if N=="Picchio_pelle":
        for k,v in pesi_pelle(P).items(): Q[:,IX[k]]+=v
        E=np.empty(len(me.edges)*2,int); me.edges.foreach_get("vertices",E); E=E.reshape(-1,2); gr=np.bincount(E.ravel(),minlength=n)[:,None]
        for _ in range(8): S=np.zeros_like(Q); np.add.at(S,E[:,0],Q[E[:,1]]); np.add.at(S,E[:,1],Q[E[:,0]]); Q=.5*Q+.5*S/np.maximum(gr,1)
    elif "_ala" in N:
        k=int(N.rsplit("_",1)[1]); T=N.split("_")[2:-1]; T="_".join(T); s=np.full(n,k+(.5 if T in("dietro_scura2","dietro_copre1","davanti_copre1") else 0.)); _,d=colonna(P)
        for b,v in pesi_ala(s,d,su).items(): Q[:,IX[b]]=v
    elif "coda" in N:
        for b,v in coda(P).items(): Q[:,IX[b]]=v
    elif "becco_sotto" in N: Q[:,IX["jaw"]]=1
    elif "occhio" in N: Q[:,IX["eye"+su]]=1
    elif "zampa" in N: k=ss(.285,.235,P[:,2]); f=ss(.065,.030,P[:,2]); Q[:,IX["thigh"+su]]=1-k; Q[:,IX["calf"+su]]=k*(1-f); Q[:,IX["foot"+su]]=k*f
    elif "dito" in N or "artiglio" in N:
        k=int(N[-1]); a,m,b=dito(k); q=1 if su=="_l" else -1; d=((P*np.array([q,1,1])-a)@(b-a))/((b-a)@(b-a)); w2=ss(.42,.60,d) if "dito" in N else np.ones(n); f=ss(.16,.05,d)*(1-w2); Q[:,IX[f"toe{k}_02{su}"]]=w2; Q[:,IX["foot"+su]]=f; Q[:,IX[f"toe{k}_01{su}"]]=1-w2-f
    else: Q[:,IX["head"]]=1
    v=np.sort(Q,1)[:,-4][:,None]; Q=np.where(Q>=v,Q,0); Q[Q<.004]=0; Q/=Q.sum(1)[:,None]; tutti.append((o,Q))
for o,Q in tutti:
    o.vertex_groups.clear()
    for i,n in enumerate(NOMI):
        ii=np.nonzero(Q[:,i])[0]
        if not len(ii): continue
        g=o.vertex_groups.new(name=n)
        for j in ii: g.add([int(j)],float(Q[j,i]),"REPLACE")
for a in ("Par","Par2","Filo"):
    for o in obs:
        if a in o.data.attributes: o.data.attributes.remove(o.data.attributes[a])
bpy.ops.object.select_all(action="DESELECT")
for o in obs: o.select_set(True)
pel=bpy.data.objects["Picchio_pelle"]; bpy.context.view_layer.objects.active=pel; bpy.ops.object.join(); pel.name="SK_Picchio"; pel.data.name="SK_Picchio"
m=pel.modifiers.new("Armature","ARMATURE"); m.object=R; pel.parent=R
me=pel.data; c=[len([g for g in v.groups if g.weight>0]) for v in me.vertices]; so=[sum(g.weight for g in v.groups) for v in me.vertices]
bpy.ops.wm.save_as_mainfile(filepath=D+"picchio_rig_v001.blend")
result={"ossa":len(NOMI),"tri":sum(len(p.vertices)-2 for p in me.polygons),"vertici":len(me.vertices),"max_ossa":max(c),"senza_peso":c.count(0),"somma":[round(min(so),4),round(max(so),4)]}
ov.__exit__(None,None,None)
