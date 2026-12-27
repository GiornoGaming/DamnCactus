"""Movimenti dell'armadillo (60 fps, sul posto): attesa, parte, camminata, trotto, ferma, raccolta (butta le spine sulla schiena), scarico (si scrolla). Sempre di fretta, naso a terra; ogni tanto si alza sulle zampe dietro ad annusare l'aria. Il corpo lo muove il peso (_comuni/peso.py).
blender -b --factory-startup armadillo_rig_v001.blend -P anima_armadillo.py"""
import bpy,sys; D=(__import__("os").path.abspath(__file__).replace("\\","/").split("07_progetti")[0]+"07_progetti/blender/"); sys.path[:0]=[D+"_comuni",D+"armadillo"]; from moto import *; import naturale as na, peso as pe, pose_armadillo as PA
ob=bpy.data.objects["SK_Armadillo_Rig"]; rig=PA.Rig(ob); VERI=set(PA.BASE); Z4=("al","ar","bl","br")
def vesti(C,G,N,ciclo):
    z=np.zeros(N+1); C={k:(np.asarray(v,float) if np.ndim(v) else np.full(N+1,float(v))) for k,v in C.items()}; g=lambda k:C.get(k,z); C["neck"]=g("neck")+.55*g("giu"); C["hp"]=g("hp")+.45*g("giu"); C["nyaw"]=g("nyaw")+.45*g("gira"); C["hy"]=g("hy")+.55*g("gira")
    te=g("pitch")+g("arco")+C["neck"]+C["hp"]-190*g("pz"); fi=g("yaw")+g("lato")+C["nyaw"]+C["hy"]; ro=g("roll")+g("torce")+g("hr"); lim=lambda x,m:m*np.tanh(x/m); d=pe.dietro(te,3.8,.28,ciclo); y=pe.dietro(fi,3.4,.3,ciclo); r=pe.dietro(ro,3.4,.28,ciclo)
    for q,s in(("l",1),("r",-1)): C["e"+q]=g("e"+q)-lim(1.4*d+s*.6*y,22); C["eo"+q]=g("eo"+q)+lim(1.1*s*r,13)
    C["tyaw"]=na.molla(g("tyaw")-2.0*g("yaw")-.8*g("lato"),2.2,.4,ciclo); C["t1"]=g("t1")+lim(-1.*pe.dietro(g("pitch")-160*g("pz"),2.6,.3,ciclo),12); C["t2"]=g("t2")+1.1*na.molla(C["t1"]-g("t1"),2.,.4,ciclo)
    for q,v in G.items():
        for i,k in enumerate("xyzpr"): C[f"{q}_{k}"]=v[:,i]+g(f"{q}_{k}")
    C={k:v for k,v in C.items() if k in VERI}; return [rig.calcola(PA.P(**{k:float(v[f]) for k,v in C.items()})) for f in range(N+1)]
def occhi(C,N,v): C["blink"]=np.maximum(C.get("blink",0),np.array([max([battito(f,c) for c in v]+[0]) for f in range(N+1)])); return C
def vivo(N,ciclo,seme,k=1.): r=na.rumore(N,1.,seme,6,ciclo); return dict(gira=1.8*k*r[:,0],giu=1.5*k*r[:,1],hr=1.6*k*r[:,2],lato=1.*k*r[:,3],eol=2.5*r[:,4],eor=2.5*r[:,5])
FC={"bl":0,"al":.21,"br":.5,"ar":.71}; NC,DC,MC=36,.64,5; VC=.50; AL={"a":.060,"b":.052}; RU={"a":24,"b":26}; PU={"a":-14,"b":-10}; KC=dict(px=.016,roll=4.4,yaw=5.,z=.013,nod=5.,passo=VC*DC*NC/120,lungo=.6,hz=60/NC,arco=1.6,becc=1.1); AC_,TC,SC=pe.appoggi(NC,DC,FC,MC,VC,seme=3)
def annusa(N,ciclo,seme): r=na.rumore(N,3.2,seme,2,ciclo); e=.5+.5*np.tanh(2*na.rumore(N,.8,seme+1,1,ciclo)[:,0]); return dict(hp=1.6*e*r[:,0],npz=.004*e*r[:,1])
def camminata():
    s=np.arange(TC+1)*VC/60; G,W,Y=pe.zampe({z:pe.giro_intero(L,TC,SC) for z,L in AC_.items()},s,TC,AL,RU,PU); C=pe.dal_peso(W,Y,KC,True); r=na.rumore(TC,.8,8,2)
    a=pe.bersagli(TC,True,giu=(1.5,.75,[(0,10),(58,14),(104,1),(140,11)]),gira=(1.6,.7,[(0,5),(42,-7),(98,6),(136,-3)]),eye=(6,.9,[(0,3),(92,7),(130,0)]),el=(4.5,.42,[(0,2),(100,-9),(142,3)]),er=(4.5,.42,[(0,2),(70,-11),(76,5),(106,-8),(146,3)])); return occhi(pe.somma(C,a,annusa(TC,True,5),vivo(TC,True,4,.8),dict(pz=-.012,t1=2,tyaw=6*r[:,0])),TC,(39,96,150)),G
FT={"bl":0,"ar":.04,"br":.5,"al":.54}; NT,DT,MT=21,.43,7; VT=1.62; KT=dict(px=.007,roll=2.6,yaw=4.,z=.026,nod=4.,passo=VT*DT*NT/120,lungo=.6,hz=60/NT,arco=3.6,volo=1,becc=.8); AT_,TT,ST=pe.appoggi(NT,DT,FT,MT,VT,seme=7,jt=.02,jx=.03)
def trotto():
    s=np.arange(TT+1)*VT/60; G,W,Y=pe.zampe({z:pe.giro_intero(L,TT,ST) for z,L in AT_.items()},s,TT,{"a":.080,"b":.070},{"a":30,"b":32},{"a":-20,"b":-14}); C=pe.dal_peso(W,Y,KT,True); r=na.rumore(TT,1.,3,1)
    a=pe.bersagli(TT,True,giu=(1.7,.75,[(0,-5),(66,-1),(112,-6)]),gira=(1.8,.7,[(0,0),(50,5),(100,-4)])); return occhi(pe.somma(C,a,vivo(TT,True,14,.6),dict(pz=-.026,t1=9,tyaw=6*r[:,0],el=-9,er=-9)),TT,(58,)),G
NP=52
def parte():
    A,s,v=pe.partenza(AC_,TC,SC,VC,NP,10,38,volo=12); G,W,Y=pe.zampe(A,s,NP,AL,RU,PU); C=pe.dal_peso(W,Y,KC,False)
    b=pe.bersagli(NP,False,pitch=(2.8,.65,[(0,0),(2,-2.2),(12,2.),(26,0)]),py=(2.6,.75,[(0,0),(2,.018),(11,-.010),(28,0)]),pz=(2.8,.65,[(0,0),(2,-.024),(14,-.006),(30,-.012)]),giu=(2.4,.6,[(0,0),(2,-8),(13,14),(32,10)]),el=(4.5,.42,[(0,0),(1,-10),(16,3)]),er=(4.5,.42,[(0,0),(3,-10),(19,3)]),t1=(3,.5,[(0,1),(3,10),(24,2)])); return occhi(pe.somma({k:x*np.minimum(1,np.arange(NP+1)/13) for k,x in C.items()},b),NP,(4,)),G,v
NF=60
def ferma():
    A,s,v=pe.arresto(AC_,TC,SC,VC,NF,2,34,volo=12); G,W,Y=pe.zampe(A,s,NF,AL,RU,PU); C=pe.dal_peso(W,Y,KC,False); f=np.clip((NF-np.arange(NF+1))/15,0,1)
    b=pe.bersagli(NF,False,pitch=(2.6,.5,[(0,0),(6,2.2),(24,-1.4),(36,0)]),py=(2.4,.55,[(0,0),(8,-.018),(26,.005),(38,0)]),pz=(2.6,.55,[(0,-.012),(20,-.022),(34,0)]),giu=(2.2,.55,[(0,10),(10,15),(24,-7),(42,0)]),el=(4.5,.4,[(0,2),(24,-12),(44,0)]),er=(4.5,.4,[(0,2),(27,-12),(47,0)]),t1=(2.4,.5,[(0,2),(24,1)])); return occhi(pe.somma({k:x*f for k,x in C.items()},b),NF,(25,)),G,v
# ---- attesa: dieci secondi. Fruga, si alza sulle zampe dietro, ascolta, ricade, si gratta
NA=640
def attesa():
    f=np.arange(NA+1); F=lambda *q:[(-999,q[0][0],0,0,1.)]+[(a,b,x,l,h) for a,b,x,l,h in q[1:]]; A={"al":F((40,),(52,470,.05,.005,.6),(530,1999,0,0,.5)),"ar":F((96,),(108,452,-.03,.004,.5),(466,1999,0,0,.6)),"bl":F((196,),(208,560,-.055,.018,.5),(572,1999,0,0,.5)),"br":F((216,),(228,584,-.045,.018,.5),(596,1999,0,0,.5))}
    def gratta(u): t=u*4.5; i=pe.na_dolce(0,.08,u)*pe.na_dolce(1,.9,u); return (.075*i*math.cos(2*math.pi*t),0,i*(.030+.028*math.sin(2*math.pi*t)))
    G,W,Y=pe.zampe(A,np.zeros(NA+1),NA,.05,{"a":18,"b":14},{"a":-12,"b":-10},{("al",1):gratta}); C=pe.dal_peso(W,Y,dict(KC,hz=.9,px=.024,z=0,nod=0,yaw=0,arco=0),True); C={k:C[k] for k in("px","roll","torce","hr")}; re=na.respiro(NA,10,4)
    su=na.molla(na.salti([(0,0),(238,-.10),(246,1),(300,.86),(338,1.03),(378,0)],NA)[:,0],1.35,.72,True); pi=-31*su
    # ricade: il tonfo passa dal petto alla testa
    tonfo=na.molla(na.salti([(0,0),(394,1),(402,0)],NA)[:,0],3.2,.35,True)
    gi=[(0,0),(18,14),(70,-10),(118,6),(166,-8),(206,0),(262,16),(296,-18),(340,4),(378,0),(424,-14),(482,-6),(548,10),(604,0)]; gg=[(0,2),(18,34),(118,38),(166,30),(206,0),(240,14),(248,16),(300,6),(338,20),(378,8),(400,-2),(424,-6),(474,26),(544,4),(604,2)]
    b=pe.bersagli(NA,True,gira=(1.9,.7,gi),lato=(1.1,.8,[(x+4,v*.45) for x,v in gi]),eye=(7,.9,[(max(0,x-5),max(-9,min(9,v*.6))) for x,v in gi]),giu=(1.9,.7,gg),arco=(1.2,.8,[(x+2,max(0,v)*.32 if x<206 or x>400 else 0) for x,v in gg]),pz=(1.4,.75,[(0,0),(18,-.030),(206,-.004),(236,-.040),(248,0),(424,0),(472,-.020),(544,0)]),py=(1.35,.75,[(0,0),(238,.03),(246,.075),(378,0)]),hr=(1.9,.6,[(0,0),(18,7),(70,-6),(166,5),(262,10),(300,-11),(340,0),(424,9),(482,0)]),el=(4.8,.38,[(0,0),(60,-13),(66,8),(72,0),(256,-10),(300,8),(312,-12),(320,4),(400,0),(430,-14),(437,8),(450,0)]),er=(4.8,.38,[(0,0),(130,-13),(136,8),(142,0),(252,-10),(330,-15),(337,6),(400,0),(560,-13),(566,7),(574,0)]))
    n=na.rumore(NA,4.,6,2); av=np.array([max(pe.na_dolce(22,34,x)*pe.na_dolce(204,192,x),pe.na_dolce(262,274,x)*pe.na_dolce(372,360,x)) for x in f]); sn=dict(hp=1.9*av*np.sin(2*np.pi*f/7.5)*(.6+.6*n[:,0]),npy=-.005*av*np.sin(2*np.pi*f/7.5)); r=na.rumore(NA,.5,16,5)
    X=pe.somma(C,b,sn,dict(pitch=pi+3.2*tonfo,pz=.0045*re-.020*tonfo,giu=-pi*.42*0+4*tonfo-1.2*re+1.5*r[:,0],arco=1.*re-.16*pi*0-7*su,t1=1-24*su*0+16*su,gira=1.8*r[:,1],hr=1.4*r[:,2],lato=.9*r[:,3],tyaw=9*r[:,4],eyep=5*av))
    # quando si alza le zampe davanti pendono dal petto
    H=rig.H["pelvis"]
    for z in("al","ar"):
        p=PA.PUNTA["a"]; dy,dz=p.y-H.y,p.z-H.z; a=np.radians(X["pitch"]); w=np.clip(su*1.25,0,1); w=w*w*(3-2*w); k=1 if z=="al" else -1; o=na.rumore(NA,1.4,21+k,2); G[z][:,1]=G[z][:,1]*(1-w)+w*(dy*np.cos(a)-dz*np.sin(a)-dy+.075+.012*o[:,0]+X["py"]); G[z][:,2]=G[z][:,2]*(1-w)+w*(dy*np.sin(a)+dz*np.cos(a)-dz+.055+.012*o[:,1]+.012*k+X["pz"]); G[z][:,0]=G[z][:,0]-.03*w; G[z][:,3]=G[z][:,3]+38*w
    X=posato(X,G,NA,ciclo=True); return occhi(X,NA,(16,68,164,204,250,294,336,398,404,470,546,602)),G
# ---- raccolta: affonda il muso, spinge, butta all'indietro sopra la testa; le spine atterrano sulla schiena e il peso lo schiaccia
me_=bpy.data.objects["SK_Armadillo"]; ih=me_.vertex_groups["head"].index; TESTA=[v.co.copy() for v in me_.data.vertices if v.co.y<-.56 and any(g.group==ih and g.weight>.98 for g in v.groups)][::9]
def basso(p): M=rig.calcola(p,False)["head"]; return min((M@v).z for v in TESTA)
def PR(t,X): print("PUNTA",t,[(x,round(basso(P(**{q:float(v[x]) for q,v in X.items() if q in VERI})),3),round(float(X["neck"][x]),1)) for x in(12,18,22,26,30,34)])
def posato(X,G,N,mi=.004,ciclo=False):
    """Il muso tocca e non entra nella sabbia: dove servirebbe entrare il collo si alza quanto basta, con dolcezza."""
    X={k:(np.asarray(v,float) if np.ndim(v) else np.full(N+1,float(v))) for k,v in X.items()}; z=np.zeros(N+1); al=np.zeros(N+1); g=lambda k,x:float(X.get(k,z)[x])
    for x in range(N+1):
        q={k:float(v[x]) for k,v in X.items() if k in VERI}; q["neck"]=g("neck",x)+.55*g("giu",x); q["hp"]=g("hp",x)+.45*g("giu",x); q["nyaw"]=g("nyaw",x)+.45*g("gira",x); q["hy"]=g("hy",x)+.55*g("gira",x)
        if q["neck"]+q["hp"]+q.get("arco",0)<14 or basso(PA.P(**q))>=mi: continue
        lo,hi=0.,45.
        for _ in range(12): m=(lo+hi)/2; lo,hi=(lo,m) if basso(PA.P(**{**q,"neck":q["neck"]-m}))>=mi else (m,hi)
        al[x]=hi
    w=4; mx=np.array([max(al[(x+d)%N] if ciclo else al[min(N,max(0,x+d))] for d in range(-w,w+1)) for x in range(N+1)]); k=np.hanning(2*w+3)[1:-1]; k/=k.sum(); so=np.array([sum(k[d+w]*(mx[(x+d)%N] if ciclo else mx[min(N,max(0,x+d))]) for d in range(-w,w+1)) for x in range(N+1)]); X["neck"]=X.get("neck",z)-so; return X
def a_terra(p,z=.010):
    lo,hi=-20.,55.
    for _ in range(20):
        m=(lo+hi)/2; q=PA.piu(p,neck=m*.75,hp=m*.25); lo,hi=(m,hi) if basso(q)>z else (lo,m)
    return q
NR=108; PRESA,LANCIO,ARRIVO=30,40,57; P=PA.P
def raccolta():
    pronto=P(pz=-.026,py=.02,pitch=-1,arco=-5,neck=-12,hp=-9,eyep=6,t1=5); giu=a_terra(P(py=.030,pz=-.018,pitch=2,arco=5,hp=8,eyep=10,t1=4)); spinge=a_terra(P(py=-.050,pz=-.026,pitch=3,arco=7,hp=8,eyep=10,t1=12,blink=.35),.004); alza=P(py=-.02,pz=.004,pitch=-5,arco=-10,neck=-20,hp=-24,eyep=-12,t1=-4); guarda=P(py=-.005,pz=-.006,pitch=-3,arco=-6,neck=-12,hp=-14,hr=9,eyep=-14,t1=-2); colpo=P(pz=-.070,pitch=2,arco=9,neck=10,hp=4,blink=.9,t1=12); su=P(pz=.012,pitch=-1,arco=-3,neck=-5,hp=-4)
    K=[(0,PA.FERMO,cos),(8,pronto,cos),(20,giu,cos),(PRESA,spinge,cos),(LANCIO,alza,scatto),(46,PA.piu(alza,hp=3),cos),(ARRIVO-3,guarda,cos),(ARRIVO+4,colpo,frena),(72,su,cos),(88,PA.piu(PA.FERMO,pz=-.003),cos),(NR,PA.FERMO,cos)]
    X=pe.stacca(lambda f:chiavi(K,f),NR,{"pitch":(2,4.6,.75),"py":(2,4.6,.75),"pz":(1,5,.6),"arco":(1,5,.7),"neck":(0,6.5,.72),"hp":(-1.5,7,.62),"hr":(-2,5,.6),"eyep":(3,8,.9),"blink":(0,14,1.),"t1":(-3,3.5,.5)}); X={k:v for k,v in X.items() if "_" not in k}
    for k in X: X[k]=X[k]*np.minimum(1,(NR-np.arange(NR+1))/8)
    F=lambda *q:[(-999,q[0][0],0,0,1.)]+[(a,b,x,l,h) for a,b,x,l,h in q[1:]]; A={"al":F((4,),(13,76,.055,.014,.6),(88,999,0,0,.6)),"ar":F((60,),(68,92,-.02,.026,.5),(102,999,0,0,.4)),"bl":F((26,),(34,96,.03,.0,.4),(104,999,0,0,.3)),"br":F((999,))}; G,W,Y=pe.zampe(A,np.zeros(NR+1),NR,.045,16,-10); f=np.arange(NR+1); g=np.array([pe.na_dolce(19,23,x)*pe.na_dolce(33,28,x) for x in f]); k=np.array([pe.na_dolce(66,70,x)*pe.na_dolce(98,80,x) for x in f]); w=2*np.pi*(f-66)/9
    X=pe.somma(X,dict(hy=6*g*np.sin(2*np.pi*(f-19)/8.5),hr=4*g*np.sin(2*np.pi*(f-17)/8.5),torce=7*k*np.sin(w),roll=-3*k*np.sin(w-.7),px=.006*k*np.sin(w-.4),tyaw=12*k*np.sin(w-1.6),nyaw=4*k*np.sin(w+.6))); X=occhi(X,NR,(5,84)); X["_"]=0
    PR('prima',X); X=posato(X,G,NR); PR('dopo',X)
    return X,G
# ---- scarico: si scrolla come un cane bagnato; l'onda parte dalla testa e arriva alla coda, forte in mezzo e stanca alla fine
NS=132
def scarico():
    K=[(0,{},cos),(12,dict(pz=-.060,pitch=3,arco=8,neck=8,hp=3,el=8,er=8,t1=8),cos),(20,dict(pz=-.030,arco=1,t1=14),cos),(70,dict(pz=-.022,arco=-1,neck=-1,t1=12),cos),(82,dict(pz=.014,pitch=-2,arco=-6,neck=-11,hp=-9,el=-6,er=-6,t1=2),cos),(104,dict(neck=-5,hp=-4,el=2,er=2),cos),(NS,{},cos)]; X=pe.stacca(lambda f:chiavi(K,f),NS,{"pitch":(2,4,.65),"pz":(2,4,.5),"hp":(-3,5,.55),"neck":(-1,5,.6)}); f=np.arange(NS+1); fi=2*np.pi*np.cumsum(np.interp(f,[0,14,40,78],[1/15,1/13,1/11.2,1/15])); w=lambda d:np.interp(f-d,f,np.sin(fi)); am=np.interp(f,[0,24,38,52,74],[.7,1.,1.12,.95,.45]); en=lambda d:am*np.array([pe.na_dolce(11+d,24+d,x)*pe.na_dolce(80+d,58+d,x) for x in f])
    X=pe.somma({k:v*np.minimum(1,(NS-f)/10) for k,v in X.items()},dict(hr=24*en(0)*w(0),hy=7*en(0)*w(1),neck=3*en(0)*w(3),torce=17*en(2)*w(2.2)-13*en(4)*w(5),roll=14*en(4)*w(5),yaw=2.4*en(4)*w(6.5),px=.014*en(3)*w(4),tyaw=30*en(7)*w(8.5),eol=12*en(1),eor=12*en(1))); X["blink"]=np.array([pe.na_dolce(8,13,x)*pe.na_dolce(80,70,x) for x in f])
    F=lambda *q:[(-999,q[0][0],0,0,1.)]+[(a,b,x,l,h) for a,b,x,l,h in q[1:]]; G,_,_=pe.zampe({"al":F((6,),(15,96,.02,.030,.4),(108,999,0,0,.5)),"ar":F((82,),(92,999,0,0,.4)),"bl":F((10,),(18,106,-.02,.024,.4),(118,999,0,0,.5)),"br":F((999,))},np.zeros(NS+1),NS,.04,14,-8); return occhi(X,NS,(90,122)),G
Q={}; V={}
for n,fn,N,ci in(("attesa",attesa,NA,True),("parte",parte,NP,False),("camminata",camminata,TC,True),("trotto",trotto,TT,True),("ferma",ferma,NF,False),("raccolta",raccolta,NR,False),("scarico",scarico,NS,False)):
    r=fn(); Q[n]=vesti(r[0],r[1],N,ci); V[n]=(N,ci,r[2] if len(r)>2 else None)
ve={"camminata":VC,"trotto":VT}; anima(rig,"Armadillo","armadillo",{n:((lambda f,n=n:Q[n][f]),V[n][0],V[n][1],ve.get(n)) for n in Q},{**{n:dict(passi_v=[round(float(x),5) for x in V[n][2]]) for n in("parte","ferma")},"raccolta":dict(presa_s=PRESA/60,lancio_s=(LANCIO-4)/60,arrivo_s=ARRIVO/60),"scarico":dict(volano_da_s=20/60,volano_a_s=66/60)})
