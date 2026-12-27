"""Movimenti del cinghiale (60 fps, sul posto): attesa, parte, camminata, trotto, ferma, mangia. Il corpo lo muove il peso (_comuni/peso.py): zampe ferme sul terreno, bacino e spalle che cedono, pancia che balla, testa che compensa, orecchie e coda in ritardo.
blender -b --factory-startup cinghiale_rig_v001.blend -P anima_cinghiale.py"""
import bpy,sys; sys.path.insert(0,(__import__("os").path.abspath(__file__).replace("\\","/").split("07_progetti")[0]+"07_progetti/blender/_comuni")); from moto import *; import naturale as na, peso as pe
ob=bpy.data.objects["SK_Cinghiale_Rig"]; PU={"a":(.125,-.150,.0),"b":(.135,.365,.0)}; GA={}
for z,(a,b,c) in {"a":("upperarm","lowerarm","hand"),"b":("thigh","calf","foot")}.items():
    for su in("_l","_r"): p=list(PU[z]); p[0]*=1 if su=="_l" else -1; GA[z+su[1]]=(a+su,b+su,c+su,polo_a_riposo(ob,a+su,b+su,c+su),p)
rig=Rig(ob,GA)
def posa(p,G=None):
    """Da canali a ossa: giu' = testa verso terra (positivo), gira = verso sinistra."""
    g=lambda k:p.get(k,0); L={"pelvis":(g("pitch"),g("roll"),g("yaw"),g("px"),g("py"),g("pz")),"spine_01":(g("arco")*.3,g("torce")*.3,g("lato")*.3),"spine_02":(g("arco")*.35,g("torce")*.35,g("lato")*.35,0,0,g("pancia")),"spine_03":(g("arco")*.35,g("torce")*.35,g("lato")*.35,0,0,-g("pancia")),
     "neck_01":(g("giu")*.55,g("hr")*.4,g("gira")*.45),"head":(g("giu")*.45+g("hp"),g("hr")*.6,g("gira")*.55),"jaw":(g("bocca"),0,g("sposta")),"tail_01":(g("t1"),0,g("coda")*.5),"tail_02":(g("t2"),0,g("coda2")*.7),"tail_03":(g("t2"),0,g("coda3")*.8)}
    for su,q in(("_l",1),("_r",-1)):
        e,o=g("e"+su[1]),g("eo"+su[1]); L["ear_01"+su]=(e*.55,q*o*.6,0); L["ear_02"+su]=(g("f"+su[1])*.6,q*o*.5,0); L["eye"+su]=(g("occhiv"),0,g("occhi")); b=min(1,max(0,g("blink"))); ax=(rig.T["lid"+su]-rig.H["lid"+su]).normalized(); q_=Matrix.Rotation(G_(150*b),3,ax).to_euler("XYZ"); L["lid"+su]=tuple(math.degrees(v) for v in q_)
    return L,G or {}
def vesti(C,G,N,ciclo,vento=1.,seme=3):
    """Aggiunge cio' che arriva dopo: orecchie, punta delle orecchie, coda; poi fa i fotogrammi."""
    z=np.zeros(N+1); C={k:(np.asarray(v,float) if np.ndim(v) else np.full(N+1,float(v))) for k,v in C.items()}; g=lambda k:C.get(k,z); te=g("pitch")+g("arco")+g("giu")+g("hp")-150*g("pz"); fi=g("yaw")+g("lato")+g("gira"); ro=g("roll")+g("torce")+g("hr")
    d1=pe.dietro(te,3.4,.30,ciclo); d2=pe.dietro(te,2.5,.24,ciclo); r1=pe.dietro(ro,3.,.28,ciclo); y1=pe.dietro(fi,3.,.3,ciclo); lim=lambda x,m:m*np.tanh(x/m)
    for q,s in(("l",1),("r",-1)): C["e"+q]=g("e"+q)-lim(1.5*d1+s*.5*y1,26); C["f"+q]=C["e"+q]*.6-lim(1.6*d2+s*.7*y1,30); C["eo"+q]=g("eo"+q)+lim(1.1*s*r1,14)
    c=g("coda")-1.6*(g("yaw")-0)+1.0*g("roll"); C["coda"]=na.molla(c,2.6,.35,ciclo); C["coda2"]=na.molla(C["coda"],2.3,.32,ciclo); C["coda3"]=na.molla(C["coda2"],2.0,.3,ciclo); C["t1"]=g("t1")+lim(-1.2*pe.dietro(g("pitch")-200*g("pz"),2.4,.3,ciclo),14); C["t2"]=g("t2")+.7*na.molla(C["t1"]-g("t1"),2.,.4,ciclo)
    P=pe.quadri(C,N); return [posa(P[f],{k:tuple(v[f]) for k,v in G.items()}) for f in range(N+1)]
def vivo(N,ciclo,seme,k=1.):
    r=na.rumore(N,.8,seme,6,ciclo); return dict(gira=1.6*k*r[:,0],giu=1.2*k*r[:,1],hr=1.3*k*r[:,2],lato=.8*k*r[:,3],eol=2*r[:,4],eor=2*r[:,5])
def occhi(C,N,volte): C["blink"]=np.array([max([battito(f,c) for c in volte]+[0]) for f in range(N+1)]); return C
# ---- camminata e trotto
FC={"bl":0,"al":.22,"br":.5,"ar":.72}; NC,DC,MC=46,.64,4; VC=.46; KC=dict(px=.020,roll=5.2,yaw=6.5,z=.016,nod=7.,passo=VC*DC*NC/120,lungo=.5,hz=60/NC,pancia=.9,arco=2.,spalle=1.1,becc=1.2)
AC_,TC,SC=pe.appoggi(NC,DC,FC,MC,VC,seme=5)
def camminata():
    s=np.arange(TC+1)*VC/60; G,W,Y=pe.zampe({z:pe.giro_intero(L,TC,SC) for z,L in AC_.items()},s,TC,{"a":.058,"b":.046},18,{"a":-30,"b":-16}); C=pe.dal_peso(W,Y,KC,True); r=na.rumore(TC,.7,8,3)
    # annusa andando: la testa sta bassa, ogni tanto la rialza e sbircia di lato
    a=pe.bersagli(TC,True,giu=(1.3,.8,[(0,9),(78,2),(128,11)]),gira=(1.5,.75,[(0,0),(74,-10),(122,4)]),occhi=(6,.9,[(0,0),(70,-9),(116,3)]),el=(4,.5,[(0,-4),(80,8),(130,-4)]),er=(4,.45,[(0,-4),(84,-12),(90,6),(134,-4)]))
    return occhi(pe.somma(C,a,vivo(TC,True,4),dict(pz=-.018,t1=3,coda=6*r[:,0],arco=1.)),TC,(68,71+52,170)),G
FT={"bl":0,"ar":.03,"br":.5,"al":.53}; NT,DT,MT=27,.44,6; VT=1.42; KT=dict(px=.008,roll=2.6,yaw=4.5,z=.030,nod=5.,passo=VT*DT*NT/120,lungo=.5,hz=60/NT,pancia=1.1,arco=3.4,volo=1,becc=.8)
AT_,TT,ST=pe.appoggi(NT,DT,FT,MT,VT,seme=9,jt=.02,jx=.03)
def trotto():
    s=np.arange(TT+1)*VT/60; G,W,Y=pe.zampe({z:pe.giro_intero(L,TT,ST) for z,L in AT_.items()},s,TT,{"a":.085,"b":.070},26,{"a":-46,"b":-30}); C=pe.dal_peso(W,Y,KT,True); r=na.rumore(TT,1.,12,3)
    a=pe.bersagli(TT,True,gira=(1.6,.8,[(0,0),(60,6),(110,-4)]),giu=(1.6,.8,[(0,8),(70,4),(120,10)])); return occhi(pe.somma(C,a,vivo(TT,True,14,.6),dict(pz=-.030,t1=-26,t2=-12,coda=9*r[:,0],el=-14,er=-14)),TT,(64,)),G
# ---- parte e ferma: prima il peso, poi la zampa
NP=66
def parte():
    A,s,v=pe.partenza(AC_,TC,SC,VC,NP,14,50); G,W,Y=pe.zampe(A,s,NP,{"a":.058,"b":.046},18,{"a":-30,"b":-16}); C=pe.dal_peso(W,Y,KC,False); c0,_=camminata(); e=pe.na_dolce; q=np.array([e(18,NP,f) for f in range(NP+1)])
    b=pe.bersagli(NP,False,pitch=(2.4,.7,[(0,0),(2,-2.6),(16,2.2),(34,0)]),py=(2.2,.8,[(0,0),(2,.022),(14,-.012),(36,0)]),pz=(2.4,.7,[(0,0),(3,-.026),(18,-.010),(40,-.018)]),giu=(2.2,.65,[(0,0),(2,-9),(17,12),(40,9)]),el=(4,.45,[(0,0),(1,10),(20,-6),(44,-4)]),er=(4,.45,[(0,0),(4,10),(23,-6),(46,-4)]),t1=(3,.5,[(0,2),(4,-10),(30,3)]))
    X=pe.somma({k:v_*np.minimum(1,np.arange(NP+1)/16) for k,v_ in C.items()},b); return occhi(X,NP,(5,)),G,v
NF=70
def ferma():
    A,s,v=pe.arresto(AC_,TC,SC,VC,NF,2,44); G,W,Y=pe.zampe(A,s,NF,{"a":.050,"b":.042},14,{"a":-24,"b":-14}); C=pe.dal_peso(W,Y,KC,False)
    b=pe.bersagli(NF,False,pitch=(2.2,.55,[(0,0),(8,1.8),(30,-1.2),(44,0)]),py=(2.,.6,[(0,0),(10,-.020),(34,.006),(48,0)]),pz=(2.4,.6,[(0,-.018),(24,-.024),(42,0)]),giu=(1.9,.6,[(0,9),(14,14),(32,-4),(50,0)]),el=(4,.4,[(0,-4),(30,12),(52,0)]),er=(4,.4,[(0,-4),(34,12),(56,0)]),t1=(2,.6,[(0,3),(30,2)]))
    f=np.clip((NF-np.arange(NF+1))/18,0,1); X=pe.somma({k:v_*f for k,v_ in C.items()},b); return occhi(X,NF,(30,)),G,v
# ---- attesa: tredici secondi, mai fermo del tutto. Fruga con il grugno, si scrolla, raspa, cambia zampa
NA=780
def attesa():
    F=lambda *q:[(-999,q[0][0],0,0,1.)]+[(a,b,x,l,h) for a,b,x,l,h in q[1:]]; A={"al":F((556,),(640,1999,0,0,.2)),"ar":F((92,),(108,430,.055,.008,.7),(448,1999,0,0,.7)),"bl":F((300,),(322,700,-.060,.010,.6),(722,1999,0,0,.6)),"br":F((512,),(532,742,.040,0,.6),(760,1999,0,0,.6))}
    # tre raspate: avanti in aria, indietro strisciando
    def raspa(u): k=u*3; t=k-int(k) if u<1 else 0; i=pe.na_dolce(0,.06,u)*pe.na_dolce(1,.93,u); y=(.10*pe.na_dolce(0,.38,t) if t<.38 else .10-.19*pe.na_dolce(.38,.80,t)+.09*pe.na_dolce(.80,1,t)); return (y*i,0,(.055*math.sin(math.pi*min(1,t/.42)) if t<.42 else .010)*i)
    G,W,Y=pe.zampe(A,np.zeros(NA+1),NA,.05,0,{"a":-22,"b":-12},{("al",0):raspa}); K=dict(KC,hz=.8,px=.030,roll=5.,z=.0,nod=0,yaw=0,arco=0); C=pe.dal_peso(W,Y,K,True); C={k:C[k] for k in("px","roll","torce","hr")}; re=na.respiro(NA,8,4); r=na.rumore(NA,.45,6,6)
    gi=[(0,0),(26,15),(98,3),(170,0),(196,-9),(214,8),(232,-7),(250,5),(290,0),(326,-22),(404,-4),(470,-6),(560,0),(648,6),(690,20),(748,0)]; gg=[(0,0),(26,-3),(98,6),(150,42),(204,47),(216,43),(236,48),(262,40),(286,-7),(326,-5),(404,2),(548,10),(646,0),(690,-6),(748,0)]
    b=pe.bersagli(NA,True,gira=(1.7,.72,gi),lato=(.9,.85,[(f+5,v*.40) for f,v in gi]),occhi=(7,.9,[(max(0,f-5),max(-10,min(10,v*.6))) for f,v in gi]),giu=(1.5,.74,gg),arco=(1.0,.85,[(f+3,max(0,v)*.30) for f,v in gg]),pitch=(1.0,.85,[(f+3,max(0,v)*.10) for f,v in gg]),pz=(1.1,.8,[(f+2,-max(0,v)*.0011) for f,v in gg]),hp=(3,.7,[(0,0),(160,-8),(204,-13),(216,-5),(236,-14),(262,-8),(286,0)]),
      hr=(1.6,.7,[(0,0),(26,6),(98,0),(196,8),(214,-8),(232,7),(250,0),(326,-8),(404,0),(690,9),(748,0)]),el=(4.5,.38,[(0,0),(40,-16),(48,10),(54,0),(280,14),(330,8),(420,0),(690,12),(712,-14),(720,10),(748,0)]),er=(4.5,.38,[(0,0),(120,-14),(127,8),(134,0),(284,14),(352,-15),(360,12),(420,0),(694,12),(748,0)]),occhiv=(5,.9,[(0,0),(140,9),(275,0)]))
    # si scrolla: parte dalla testa, arriva al bacino, le orecchie sbattono
    f=np.arange(NA+1); en=lambda d:np.array([pe.na_dolce(438+d,450+d,x)*pe.na_dolce(492+d,470+d,x) for x in f]); w=lambda d:np.sin(2*np.pi*(f-438-d)/11.5); sc=dict(hr=24*en(0)*w(0),gira=7*en(0)*w(2),torce=-15*en(3)*w(3.5),roll=8*en(6)*w(6.5),px=.010*en(5)*w(6),pz=-.022*en(-4),giu=7*en(-6),coda=26*en(9)*w(9))
    su=np.array([pe.na_dolce(152,164,x)*pe.na_dolce(272,262,x) for x in f]); an=dict(giu=1.8*su*np.sin(2*np.pi*f/8.5),hp=1.3*su*np.sin(2*np.pi*f/8.5+1),bocca=2.2*su*(1+np.sin(2*np.pi*f/17)))
    vi=dict(arco=1.3*re,pz=.0055*re,giu=-1.4*re+1.6*r[:,0],pancia=.006*re,gira=1.8*r[:,1],hr=1.2*r[:,2],lato=.8*r[:,3],px=.004*r[:,4],bocca=.8*re,t1=2); co=np.array([sum(campana(x,c,22)*math.sin(2*math.pi*(x-c)/15) for c in(66,350,610,664)) for x in f])*30; X=pe.somma(C,b,sc,an,vi,dict(coda=co+5*r[:,5]))
    return occhi(X,NA,(22,102,168,282,292,398,452,560,574,686,744)),G
# ---- mangia: punta le zampe, scende sulla pala, la strappa, mastica con la mandibola che gira, manda giu'
NM=300; PRESA=44
def mangia():
    f=np.arange(NM+1); F=lambda *q:[(-999,q[0][0],0,0,1.)]+[(a,b,x,l,h) for a,b,x,l,h in q[1:]]; A={"al":F((6,),(20,92,.045,.012,.6),(108,1999,0,0,.6)),"ar":F((236,),(250,1999,0,0,.35)),"bl":F((1e3,)),"br":F((66,),(80,262,-.045,.006,.6),(280,1999,0,0,.6))}
    G,W,Y=pe.zampe(A,np.zeros(NM+1),NM,.045,0,{"a":-22,"b":-12}); C=pe.dal_peso(W,Y,dict(KC,hz=.8,px=.026,roll=4.,z=0,nod=0,yaw=0,arco=0),False); C={k:C[k] for k in("px","roll","torce")}
    b=pe.bersagli(NM,False,giu=(2.9,.78,[(0,0),(2,-6),(14,30),(24,50),(52,46),(56,-14),(72,2),(118,6),(180,1),(236,-13),(256,8),(282,0)]),hp=(3.2,.7,[(0,0),(14,-18),(34,-10),(54,-10),(70,0)]),bocca=(5,.8,[(0,0),(16,17),(38,2),(56,3),(72,1),(238,0)]),arco=(2.,.8,[(0,0),(8,10),(24,17),(54,-5),(74,0),(238,-3),(258,2),(280,0)]),pitch=(2.,.8,[(0,0),(8,5),(24,7),(54,-3),(74,0)]),pz=(2.2,.75,[(0,0),(8,-.035),(24,-.056),(52,-.050),(56,-.004),(72,-.012),(258,-.014),(280,0)]),py=(2.,.7,[(0,0),(8,-.02),(24,-.032),(46,.030),(66,0)]),hr=(4,.45,[(0,0),(43,14),(49,-14),(56,6),(66,0)]),gira=(2.2,.7,[(0,0),(43,6),(49,-6),(58,8),(150,-7),(222,0)]),
      el=(4,.42,[(0,0),(4,9),(20,-12),(56,12),(74,0),(150,-14),(157,8),(166,0)]),er=(4,.42,[(0,0),(7,9),(24,-12),(56,12),(76,0),(205,-14),(212,8),(220,0)]),occhiv=(6,.9,[(0,0),(6,10),(52,0),(238,-6),(256,0)]),t1=(2.5,.5,[(0,2),(20,-8),(60,4)]))
    # ogni boccone ha il suo ritmo
    ph=np.cumsum(np.r_[0,1/(25+3.2*na.rumore(NM,1.,5,1,False)[1:,0])]); m=np.array([pe.na_dolce(80,92,x)*pe.na_dolce(236,224,x) for x in f]); sf=.75+.25*na.rumore(NM,.7,6,1,False)[:,0]; w=2*np.pi*ph; ma=dict(bocca=m*sf*6.5*(1-np.cos(w))/1.2,sposta=m*sf*6.5*np.sin(w),giu=m*sf*2.6*np.sin(w+1.2),hr=m*sf*2.6*np.sin(w*.5),el=m*5*np.sin(w+.6),er=m*5*np.sin(w+.9),pancia=m*.003*np.sin(w)); co=np.array([sum(campana(x,c,22)*math.sin(2*math.pi*(x-c)/15) for c in(112,176)) for x in f])*30
    fi=np.minimum(1,(NM-f)/14); X=pe.somma(C,b,ma,{k:v*fi*np.minimum(1,f/14) for k,v in vivo(NM,False,17,.8).items()},dict(coda=co)); X=occhi(X,NM,(10,60,128,206,284)); X["blink"]=np.maximum(X["blink"],np.array([max(.55*pe.na_dolce(134,144,x)*pe.na_dolce(200,190,x),pe.na_dolce(240,247,x)*pe.na_dolce(264,256,x)) for x in f])); return X,G
if __name__=="__main__":
    Q={}; V={}
    for n,fn,N,ci in(("attesa",attesa,NA,True),("parte",parte,NP,False),("camminata",camminata,TC,True),("trotto",trotto,TT,True),("ferma",ferma,NF,False),("mangia",mangia,NM,False)):
        r=fn(); Q[n]=vesti(r[0],r[1],N,ci); V[n]=(N,ci,r[2] if len(r)>2 else None)
    ve={"camminata":VC,"trotto":VT}; anima(rig,"Cinghiale","cinghiale",{n:((lambda f,n=n:Q[n][f]),V[n][0],V[n][1],ve.get(n)) for n in Q},{**{n:dict(passi_v=[round(float(x),5) for x in V[n][2]]) for n in("parte","ferma")},"mangia":dict(presa_s=PRESA/60,morsi_s=[1.9,2.75,3.6],finita_s=3.95)})
