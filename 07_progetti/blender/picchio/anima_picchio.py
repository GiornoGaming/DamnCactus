"""Cinque animazioni del picchio a 60 fps, sul posto: volo (ciclo), posa, attesa (ciclo), beccata, decollo. Chiavi su ogni fotogramma.
Il cactus sta davanti, piano a y=TRONCO. Nel Blender aperto o in background; salva picchio_anim_v001.blend."""
import bpy, math, sys, json, importlib, numpy as np
D=(__import__("os").path.abspath(__file__).replace("\\","/").split("07_progetti")[0]+r"07_progetti/blender/picchio/"); sys.path.insert(0,D); import pose_picchio; importlib.reload(pose_picchio); from pose_picchio import *
ob=bpy.data.objects["SK_Picchio_Rig"]; rig=Rig(ob); sc=bpy.context.scene; sc.render.fps=60
cos=lambda t:.5-.5*math.cos(math.pi*t); scatto=lambda t:t**2.4; frena=lambda t:1-(1-t)**2.2; piu=lambda a,**k:{**a,**{n:a[n]+v for n,v in k.items()}}
def chiavi(K,f):
    """K = [(fotogramma, posa, andamento per arrivarci)]"""
    for (a,A,_),(b,B,e) in zip(K[:-1],K[1:]):
        if f<=b: return misto(A,B,e((f-a)/(b-a)))
    return dict(K[-1][1])
# colpo giusto: la punta del becco tocca il cactus e non oltre
lo,hi=0.,1.
for _ in range(30): m=(lo+hi)/2; (lo,hi)=(m,hi) if punta(rig.calcola(misto(CARICA,COLPO,m)),rig).y>TRONCO-.012 else (lo,m)
TOCCA=misto(CARICA,COLPO,lo)
def ali(ph,A=48,c=5):
    """Un battito: ph 0 = ali in alto; scende a braccio teso, risale con l'ala mezza chiusa, le piume restano indietro."""
    k=max(0,math.sin(2*math.pi*(ph-.5)))if ph>.5 else 0; s=math.sin(2*math.pi*ph); g=14*s if s>0 else 7*s
    return dict(flap=c+A*math.cos(2*math.pi*ph),elb=VOLO["elb"]+16*k,wri=VOLO["wri"]+26*k,drop=VOLO["drop"]+12*k,fea=g*.6,feb=g*.9,fec=g*1.3,twist=-6*s)
def volo(f,N=80,B=14,nb=4):
    f=f%N; u=f/N; p=dict(VOLO)
    if f<B*nb: a=ali((f%B)/B); p.update(a); p["pz"]=-.018*math.cos(2*math.pi*(f%B)/B)
    else:
        t=(f-B*nb)/(N-B*nb); b=cos(min(1,t/.32))*cos(min(1,(1-t)/.34)); a=ali(0); p.update(a); p["pz"]=-.018; p=misto(p,dict(p,flap=0,drop=0,elb=0,wri=0),b); p["fold"]=.94*b
    p["pz"]+=.10*math.cos(2*math.pi*(u-.80)); p["pitch"]+=9*math.sin(2*math.pi*(u-.80)); p["hp"]-=6*math.sin(2*math.pi*(u-.80)); p["t1"]+=6*math.sin(2*math.pi*(u-.72)); return p
def posa(f):
    V=volo(0); fr=dict(ali(0),drop=-22)
    K=[(0,piu(V,py=1.15,pz=-.50),cos),(7,piu(dict(V,**ali(.5),fz=.07,fy=-.05,fpitch=30,curlb=35),py=.74,pz=-.36,pitch=-16),cos),(14,dict(P(**{**VOLO,**ali(0,52,8)}),pitch=16,py=.38,pz=-.16,neck=-8,hp=-8,t1=8,fworld=.35,fy=-.12,fz=.20,fpitch=-20,curl=-14,curlb=25,c1=0,c2=0),cos),
       (21,dict(APPESO,fold=0,**{**ali(.5,30,8)},pitch=-8,py=.035,pz=-.02,t1=-2,curl=-18,curlb=-14,hp=8),cos),(25,dict(APPESO,fold=0,**{**ali(.75,40,0)},pitch=-10,py=.0,pz=-.03,t1=-14,curl=10,curlb=8,neck=2,hp=10),frena),
       (31,dict(APPESO,fold=.15,flap=26,elb=6,wri=12,pitch=-12,py=-.045,pz=-.065,t1=-34,neck=8,sp2=4,hp=12,curl=20,curlb=20),frena),(45,dict(APPESO,fold=.96,pitch=-18,py=.03,pz=.008),cos),(56,APPESO,cos)]
    return chiavi(K,f)
def attesa(f,N=180):
    f=f%N; p=dict(APPESO); r=math.sin(2*math.pi*f/60); p["sp1"]+=.9*r; p["sp2"]-=.7*r; p["pz"]+=.004*r; p["feb"]=1.5*r; p["t1"]+=1.2*math.sin(2*math.pi*(f/90))
    T=[(0,0,0,0,0),(22,0,0,0,0),(27,30,6,-3,9),(58,30,6,-3,9),(63,-22,-14,2,-8),(80,-22,-14,2,-8),(85,-34,4,-6,-10),(118,-34,4,-6,-10),(125,4,0,-5,0),(150,4,0,-5,0),(156,0,0,0,0),(180,0,0,0,0)]
    for (a,*A),(b,*B) in zip(T[:-1],T[1:]):
        if f<=b: t=cos((f-a)/(b-a)); v=[x*(1-t)+y*t for x,y in zip(A,B)]; break
    p["hy"]+=v[0]*.65; p["nyaw"]+=v[0]*.35; p["hr"]+=v[1]; p["hp"]+=v[2]; p["eye"]=v[3]; s=max(0,1-abs(f-90)/22); p["c1"]-=10*cos(s); p["c2"]-=8*cos(s); return p
def beccata(f):
    m=lambda k,**x:piu(misto(TOCCA,CARICA,k),**x); K=[(0,APPESO,cos),(9,m(.42,hr=5,hy=4),cos),(17,CARICA,frena),(22,TOCCA,scatto),(24,TOCCA,cos),(31,m(.78),frena),(36,TOCCA,scatto),(38,TOCCA,cos),(45,m(.85),frena),(50,piu(TOCCA,jaw=9),scatto),(55,piu(TOCCA,jaw=2),cos),
        (62,m(.10,hr=9,jaw=2,py=.006),cos),(68,m(.13,hr=-10,jaw=2,py=.008),cos),(74,m(.18,hr=8,jaw=2,py=.012),cos),(79,m(1.18,hr=-4,jaw=2,py=.015,pitch=-2),frena),(90,m(.72,jaw=2,hr=3),cos),(108,APPESO,cos)]
    return chiavi(K,f)
def decollo(f):
    V=volo(0); K=[(0,APPESO,cos),(9,dict(APPESO,fold=.92,py=-.055,pz=-.075,pitch=-8,sp2=5,neck=6,hp=10,t1=-34),cos),(16,dict(APPESO,fold=0,**ali(0,50,6),py=.03,pz=.015,pitch=-20,neck=-10,hp=14,t1=-20),frena),(23,dict(P(**{**VOLO,**ali(.5)}),py=.42,pz=.22,pitch=-4,yaw=50,roll=-14,fworld=.0,neck=-6,hp=-6,t1=-22),cos),
        (30,dict(P(**{**VOLO,**ali(1)}),py=.74,pz=.30,pitch=26,yaw=120,roll=-16,neck=-14,hp=-20),cos),(37,dict(P(**{**VOLO,**ali(.5)}),py=1.12,pz=.27,pitch=52,yaw=165,roll=-6),cos),(44,piu(V,py=1.55,pz=.22,yaw=180),cos)]
    return chiavi(K,f)
def scosta(p):
    """Se la punta del becco entra nel cactus, il collo si tira indietro quanto basta."""
    if punta(rig.calcola(p),rig).y>=TRONCO+.008: return p
    q=lambda k:piu(p,neck=-34*k,hp=26*k,npy=.07*k); lo,hi=0.,1.6
    for _ in range(18): m=(lo+hi)/2; lo,hi=(lo,m) if punta(rig.calcola(q(m)),rig).y>=TRONCO+.008 else (m,hi)
    return q(hi)
CLIP=dict(volo=(volo,80,True),posa=(posa,56,False),attesa=(attesa,180,True),beccata=(beccata,108,False),decollo=(decollo,44,False)); eta={}
def molla(serie,ciclo,k=.10,s=.62):
    """Il ciuffo insegue la testa in ritardo: molla smorzata sull'inclinazione, in gradi."""
    x=serie[0]; v=0; o=[]
    for g in range(3 if ciclo else 1):
        o=[]
        for a in serie: v=v*s+(a-x)*k*2.2; x+=v; o.append(max(-20,min(20,x-a)))
    return o
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
if ob.animation_data is None: ob.animation_data_create()
g=bpy.data.objects["SK_Picchio"].data; esito={}
for nome,(fn,N,ciclo) in CLIP.items():
    pp=[fn(f) for f in range(N+1)]
    if ciclo: pp[N]=dict(pp[0])
    ang=[p["pitch"]+p["sp1"]+p["sp2"]+p["neck"]+p["hp"] for p in pp]; m=molla(ang[:N] if ciclo else ang,ciclo); m=m+[m[0]] if ciclo else m
    if nome=="posa": m=[x*min(1,(N-i)/8) for i,x in enumerate(m)]
    if nome in("beccata",): m=[x*min(1,i/4,(N-i)/8) for i,x in enumerate(m)]
    act=bpy.data.actions.new("A_Picchio_"+nome); act.use_fake_user=True; ob.animation_data.action=act; q=None; manca=0; bec=[]
    for f,p in enumerate(pp):
        p=scosta(p) if nome in("posa","decollo","attesa") else p; p["c1"]+=.45*m[f]; p["c2"]+=.75*m[f]; qn=rig.applica(p,f,q); q=qn
        if p["fworld"]>.99: manca=max(manca,rig.tirata)
        bec.append(punta(rig.calcola(p),rig).y)
    esito[nome]={"fotogrammi":N,"secondi":round(N/60,2),"gamba_manca":round(manca,4)}
    if nome!="volo": esito[nome]["becco_oltre_il_cactus"]=round(TRONCO-min(bec),4)
json.dump({"tronco_y":TRONCO,"becco_al_colpo":list(punta(rig.calcola(TOCCA),rig)),"clip":esito},open(D+"animazioni.json","w"),indent=1)
sc.frame_start=0; sc.frame_end=80; ob.animation_data.action=bpy.data.actions["A_Picchio_volo"]; bpy.ops.wm.save_as_mainfile(filepath=D+"picchio_anim_v001.blend"); result=esito; print("CLIP",json.dumps(esito))
