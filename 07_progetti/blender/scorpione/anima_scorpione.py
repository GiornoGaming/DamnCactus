"""Movimenti dello scorpione (60 fps): attesa, camminata (corre, si ferma, riparte), puntura (alza le chele, carica la coda e la scaglia davanti). Scatti secchi e pause vive, mai un ritmo regolare.
blender -b --factory-startup scorpione_rig_v001.blend -P anima_scorpione.py"""
import bpy,sys; sys.path.insert(0,(__import__("os").path.abspath(__file__).replace("\\","/").split("07_progetti")[0]+"07_progetti/blender/_comuni")); from moto import *; import naturale as na, peso as pe
ob=bpy.data.objects["SK_Scorpione_Rig"]; GA={}
for i in "1234":
    for su in("_l","_r"): n=[x+i+su for x in("coscia_","stinco_","piede_")]; GA[i+su[1]]=(*n,polo_a_riposo(ob,*n),tuple(ob.data.bones[n[2]].tail_local))
rig=Rig(ob,GA); CODA=[f"coda_0{i}" for i in range(1,7)]; PUNTA=Vector(rig.H["punta"]); LATI=(("l",1),("r",-1))
def posa(c,G):
    """c: p,q (davanti e dietro del corpo) roll yaw px y z; t0..t5 coda avanti, s0..s5 di lato; per lato al (chela in alto) ap (in fuori) ch (aperta) rit (ritirata)."""
    g=lambda k:c.get(k,0); L={"corpo_01":(g("p"),g("roll"),g("yaw"),g("px"),g("y"),g("z")),"corpo_02":(g("q"),-g("roll")*.5,g("torce"))}; L.update({n:(g(f"t{i}"),0,g(f"s{i}")) for i,n in enumerate(CODA)})
    for su,q in LATI: al,ap,ch,ri=g("al"+su),g("ap"+su),g("ch"+su),g("rit"+su); b="_"+su; L["braccio_01"+b]=(-al*.5,0,q*(ap*.6+ri*.8)); L["braccio_02"+b]=(-al*.5,0,q*(ap*.4-ri*1.3)); L["mano"+b]=(al*.35+g("ma"+su),0,q*(-ap*.3+ri*.4)); L["chela"+b]=(0,0,-q*ch)
    return L,G
def punta(a,c): return rig.calcola(*posa({**c,**{f"t{i}":a[i] for i in range(6)}},{}))["coda_06"]@PUNTA
def cerca(z,a0,c):
    a=np.array(a0,float)
    for _ in range(60):
        p=np.array(punta(a,c)); e=np.array(z)-p
        if np.linalg.norm(e)<.002: break
        J=np.stack([(np.array(punta(a+np.eye(6)[i],c))-p) for i in range(6)],1); a=np.clip(a+J.T @ np.linalg.solve(J @ J.T+1e-5*np.eye(3),e),-75,75)
    print("PUNTA",np.array(punta(a,c)).round(3),a.round(0)); return a
def coda_viva(N,ciclo,seme,k=1.):
    """La coda si arriccia e si srotola da sola, con l'onda che sale verso il pungiglione."""
    a=na.rumore(N,.55,seme,2,ciclo); o={}; x,y=a[:,0],a[:,1]
    for i in range(6): x=na.molla(x,1.5,.5,ciclo); y=na.molla(y,1.5,.5,ciclo); o[f"t{i}"]=k*(3.0+.7*i)*x; o[f"s{i}"]=k*(3.2+.8*i)*y
    return o
def finisci(C,G,N): Q=pe.quadri(C,N); return [posa(Q[f],{k:tuple(v[f]) for k,v in G.items()}) for f in range(N+1)]
F=lambda *q:[(-999,q[0][0],0,0,1.)]+[(a,b,x,l,h) for a,b,x,l,h in q[1:]]; FERMA=[(-999,9999,0,0,1.)]; TUTTE=[i+s for i in "1234" for s in "lr"]
NA=480
def attesa():
    A={z:FERMA for z in TUTTE}; A.update({"2l":F((108,),(117,330,.03,.02,1.),(341,1999,0,0,.8)),"3r":F((200,),(208,400,-.03,.02,1.),(410,1999,0,0,.8)),"1r":F((250,),(258,346,.04,.0,1.2),(356,1999,0,0,.8)),"4l":F((256,),(264,420,-.02,.02,.8),(430,1999,0,0,.8))}); G,W,Y=pe.zampe(A,np.zeros(NA+1),NA,.06); r=na.rumore(NA,.6,4,5)
    # al fotogramma 246 sente qualcosa: si gira di scatto e alza le chele, poi si rilassa a pezzi
    b=pe.bersagli(NA,True,yaw=(3.2,.6,[(0,0),(112,-4),(246,8),(352,3),(420,0)]),px=(2.6,.6,[(0,0),(112,.012),(246,-.014),(352,0)]),y=(3.,.6,[(0,0),(246,.045),(352,.01),(420,0)]),z=(3.,.55,[(0,0),(108,-.012),(246,.022),(360,-.006),(430,0)]),p=(3.,.55,[(0,0),(246,-5),(356,0)]),
      all=(4.,.55,[(0,3),(60,12),(98,2),(246,26),(300,18),(372,5),(440,3)]),alr=(4.,.55,[(0,3),(150,14),(196,4),(243,30),(290,14),(338,3)]),apl=(3.6,.6,[(0,0),(60,8),(98,-3),(246,14),(372,0)]),apr=(3.6,.6,[(0,0),(150,7),(196,-2),(243,16),(338,0)]),chl=(7,.6,[(0,5),(62,24),(70,6),(78,20),(85,4),(247,28),(306,8),(376,18),(384,5)]),chr=(7,.6,[(0,5),(152,22),(160,6),(172,24),(180,4),(244,30),(262,18),(268,30),(312,5),(448,16),(455,5)]))
    C=pe.somma(b,coda_viva(NA,True,11),dict(p=1.*r[:,0],q=-.9*r[:,0]+.9*na.respiro(NA,9,2),torce=1.6*r[:,1],all=2*r[:,2],alr=2*r[:,3])); su=na.molla(na.salti([(0,0),(246,1),(340,0)],NA)[:,0],2.6,.5,True)
    for i,q in enumerate((6,4,3,-3,-6,-6)): C[f"t{i}"]=C[f"t{i}"]+q*na.molla(su,3-.25*i,.5,True)
    return C,G
DC,L_=.60,.40; TC=186; FASI={f"{i+1}{s}":(q+.5*(i%2)-.07*i)%1 for i in range(4) for s,q in(("l",0),("r",.5))}; _f=np.arange(TC+1); _e=lambda a,b:np.array([pe.na_dolce(a,a+9,x)*pe.na_dolce(b,b-7,x) for x in _f]); VC,SC=pe.strada(.02+_e(6,74)*(1+.16*na.rumore(TC,2.5,3)[:,0])+.85*_e(96,140)*(1+.2*na.rumore(TC,2.5,6)[:,0])+.45*_e(150,176),5*L_)
def camminata():
    G,W,Y=pe.zampe(pe.appoggi_strada(SC,L_,DC,FASI,7,seme=4),SC,TC,.070); ro,ya,so=pe.da_molte(W,Y,True,.12); a=pe.spinta(VC,True,3.); m=na.molla(VC/VC.max(),4,.7,True); r=na.rumore(TC,1.,7,4)
    C=pe.somma(dict(p=-1.0*a+1.*r[:,0],q=.7*a,roll=3.2*ro,yaw=4.*ya+2.2*r[:,1],torce=-4.5*na.molla(ya,3,.6,True),z=.012*m+.018*(so-so.mean()),px=.010*r[:,2]),coda_viva(TC,True,15,.7),pe.bersagli(TC,True,chl=(7,.6,[(0,6),(80,20),(87,6)]),chr=(7,.6,[(0,6),(142,18),(149,6)])))
    for i in range(6): d=na.molla(a,2.6-.2*i,.35,True); C[f"t{i}"]=C[f"t{i}"]+2.+(3.2+.8*i)*np.tanh((1.2+.35*i)*d/9); C[f"s{i}"]=C[f"s{i}"]-(1.6+.5*i)*na.molla(ya,3-.25*i,.4,True)
    for su,q in LATI: C["al"+su]=9+7*m-1.6*na.molla(a,3,.4,True)+2*q*r[:,3]; C["ap"+su]=3*q*na.molla(ya,2.6,.5,True)+3*m
    return C,G,VC
NP=132; COLPO=50
def puntura():
    f=np.arange(NP+1); giu=dict(p=5,q=6,y=-.10,z=-.015); ACOL=cerca((0,-.86,.10),(30,28,18,5,-20,-30),giu); ACAR=np.array([-14,-10,-6,4,10,12.]); t=lambda a:{f"t{i}":float(x) for i,x in enumerate(a)}
    K=[(0,{},cos),(18,t(ACAR*.8),cos),(42,t(ACAR*1.35),cos),(COLPO,t(ACOL),scatto),(COLPO+4,t(ACOL+[2,2,1,0,3,4]),cos),(COLPO+10,t(ACOL+[0,0,0,0,-4,-6]),cos),(COLPO+14,t(ACOL+[1,1,1,0,2,3]),cos),(84,t(ACAR*.9),cos),(NP,{},cos)]; X=pe.stacca(lambda x:chiavi(K,x),NP,{f"t{i}":(1.8-.7*i,10,.62) for i in range(6)})
    c=[(0,{},cos),(16,dict(p=-5,y=.05,z=.02),cos),(42,dict(p=-9,y=.09,z=.03),cos),(COLPO,dict(p=5,q=6,y=-.10,z=-.015),scatto),(COLPO+12,dict(p=5,q=6,y=-.10,z=-.018),cos),(80,dict(p=-4,y=.03,z=.012),cos),(NP,{},cos)]; X.update(pe.stacca(lambda x:chiavi(c,x),NP,{k:(1.5,8,.7) for k in "pqyz"}))
    b=pe.bersagli(NP,False,all=(4.5,.5,[(0,3),(3,30),(30,38),(43,8),(66,20),(98,3)]),alr=(4.5,.5,[(0,3),(8,28),(33,40),(44,6),(70,18),(104,3)]),apl=(4,.55,[(0,0),(3,18),(30,24),(43,32),(68,10),(98,0)]),apr=(4,.55,[(0,0),(8,18),(33,22),(44,32),(72,10),(104,0)]),chl=(7,.5,[(0,5),(4,28),(20,14),(26,32),(46,8),(72,22),(82,6)]),chr=(7,.5,[(0,5),(9,30),(24,12),(30,32),(47,8),(78,20),(88,6)]),ritl=(8,.8,[(0,0),(45,4),(62,0)]),ritr=(8,.8,[(0,0),(45,4),(62,0)]),yaw=(3,.6,[(0,0),(6,-4),(30,3),(44,0)]))
    tr=np.array([pe.na_dolce(20,28,x)*pe.na_dolce(46,41,x) for x in f]); r=na.rumore(NP,9,5,6,False); fi=np.minimum(1,(NP-f)/14)
    X=pe.somma(X,b,{f"s{i}":tr*(1+.9*i)*r[:,i] for i in range(6)},dict(chl=5*tr*np.sin(f),chr=5*tr*np.sin(f+1.3))); X={k:(v*fi if k[0] in "tspqyzr" else v) for k,v in X.items()}
    A={z:FERMA for z in TUTTE}; A.update({"1l":F((5,),(13,70,.05,.03,1.1),(82,999,0,0,.8)),"1r":F((10,),(18,78,.05,.03,1.1),(90,999,0,0,.8)),"4l":F((14,),(22,86,-.05,.03,.8),(97,999,0,0,.8)),"4r":F((19,),(27,94,-.05,.03,.8),(105,999,0,0,.8)),"2r":F((COLPO+1,),(COLPO+8,102,.03,.01,.6),(112,999,0,0,.8))}); G,W,Y=pe.zampe(A,np.zeros(NP+1),NP,.06); return X,G
if __name__=="__main__":
    R={n:fn() for n,fn in(("attesa",attesa),("camminata",camminata),("puntura",puntura))}; NN=dict(attesa=NA,camminata=TC,puntura=NP); Q={n:finisci(r[0],r[1],NN[n]) for n,r in R.items()}
    anima(rig,"Scorpione","scorpione",{n:((lambda f,n=n:Q[n][f]),NN[n],n!="puntura",5*L_/(TC/60) if n=="camminata" else None) for n in Q},dict(puntura=dict(colpo_s=COLPO/60),camminata=dict(passi_v=[round(float(x),5) for x in VC])))
