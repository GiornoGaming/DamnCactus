"""Movimenti della formica (60 fps): attesa (si pulisce le antenne), camminata (corre, tasta, riparte), porta (la spina sopra la testa: pesa, il passo e' irregolare). Le antenne non stanno mai ferme e non battono mai insieme.
blender -b --factory-startup formica_rig_v001.blend -P anima_formica.py"""
import bpy,sys; sys.path.insert(0,(__import__("os").path.abspath(__file__).replace("\\","/").split("07_progetti")[0]+"07_progetti/blender/_comuni")); from moto import *; import naturale as na, peso as pe
ob=bpy.data.objects["SK_Formica_Rig"]; GA={}
for i in "123":
    for su in("_l","_r"): n=[x+i+su for x in("coscia_","stinco_","piede_")]; GA[i+su[1]]=(*n,polo_a_riposo(ob,*n),tuple(ob.data.bones[n[2]].tail_local))
rig=Rig(ob,GA); LATI=(("l",1),("r",-1)); F=lambda *q:[(-999,q[0][0],0,0,1.)]+[(a,b,x,l,h) for a,b,x,l,h in q[1:]]; FERMA=[(-999,9999,0,0,1.)]
def antenne(N,seme,k=1.):
    """Tastano a raffiche: un ondeggiare lento piu' colpetti rapidi che vanno e vengono, la punta in ritardo."""
    o={}
    for j,(su,q) in enumerate(LATI): a=na.rumore(N,1.1,seme+j,2); b=na.rumore(N,6.5,seme+7+j,2); e=.5+.5*np.tanh(2.5*na.rumore(N,.9,seme+13+j)[:,0]); x=k*(11*a[:,0]+9*e*b[:,0]); y=k*(9*a[:,1]+5*e*b[:,1]); o["a"+su]=x; o["b"+su]=y; o["c"+su]=1.1*na.molla(x,4.5,.35,True); o["d"+su]=.8*na.molla(y,4.5,.35,True)
    return o
def finisci(C,G,N):
    Q=pe.quadri(C,N); R=[]
    for f in range(N+1):
        g=lambda k:Q[f].get(k,0); L={"torace":(g("p"),g("roll"),g("yaw"),g("px"),g("y"),g("z")),"testa":(g("tp"),g("tr"),g("ty")),"addome":(g("ap"),g("ar"),g("ay"))}
        for su,q in LATI: L["antenna_1_"+su]=(g("a"+su),0,q*g("b"+su)); L["antenna_2_"+su]=(g("c"+su),0,q*g("d"+su)); L["mandibola_"+su]=(0,0,-q*(g("m")+g("m"+su)))
        R.append((L,{k:tuple(v[f]) for k,v in G.items()}))
    return R
NA=420
def attesa():
    f=np.arange(NA+1); A={i+s:FERMA for i in "123" for s in "lr"}; A.update({"1l":F((64,),(176,300,.0,.0,0),(308,1999,.0,0,1)),"1r":F((244,),(330,1999,0,0,0)),"2r":F((120,),(127,360,.03,.02,.8),(368,1999,0,0,.8)),"3l":F((196,),(203,380,-.03,.02,.8),(388,1999,0,0,.8))})
    def pulisce(n): return lambda u:(lambda i,t:(i*(.07+.03*math.sin(2*math.pi*t)),-i*.10,i*(.20+.045*math.cos(2*math.pi*t))))(pe.na_dolce(0,.13,u)*pe.na_dolce(1,.88,u),n*u)
    G,W,Y=pe.zampe(A,np.zeros(NA+1),NA,.07,vie={("1l",0):pulisce(6),("1r",0):pulisce(4.5)}); r=na.rumore(NA,.8,3,5); an=antenne(NA,20)
    il=np.array([pe.na_dolce(66,80,x)*pe.na_dolce(172,160,x) for x in f]); ir=np.array([pe.na_dolce(246,258,x)*pe.na_dolce(326,316,x) for x in f])
    for su,i,n,a,b in(("l",il,6,64,176),("r",ir,4.5,244,330)): t=2*np.pi*n*np.clip((f-a)/(b-a),0,1); an["a"+su]=an["a"+su]*(1-.8*i)+i*(26+9*np.sin(t)); an["c"+su]=an["c"+su]*(1-.8*i)+i*(22+12*np.sin(t-.8)); an["b"+su]=an["b"+su]*(1-.8*i)-6*i
    b=pe.bersagli(NA,True,ty=(3.4,.6,[(0,0),(22,18),(44,-14),(66,10),(172,-20),(206,6),(246,-10),(326,16),(362,0)]),tp=(3.4,.6,[(0,0),(22,-5),(66,12),(172,-8),(206,4),(246,11),(326,-6),(362,0)]),tr=(3.,.6,[(0,0),(66,-13),(172,4),(246,13),(326,0)]),roll=(3.,.6,[(0,0),(64,-3),(172,0),(246,3),(326,0)]),m=(8,.6,[(0,0),(182,18),(188,2),(196,20),(203,0),(340,14),(347,0)]),yaw=(3.,.6,[(0,0),(122,4),(200,-3),(364,0)]))
    return pe.somma(b,an,dict(p=1.4*r[:,0],z=.006*r[:,1],tp=1.8*r[:,2],ap=3.*na.respiro(NA,14,3)+2*r[:,3],ay=3*r[:,4])),G
DC=.56; L_=.24/DC; FASI={"1l":0,"2r":.03,"3l":.95,"1r":.5,"2l":.53,"3r":.45}
def passo(carica):
    N=192 if carica else 204; f=np.arange(N+1); r=na.rumore(N,1.6,5 if carica else 9,1)[:,0]; v=np.clip(1+.30*r,.5,1.5) if carica else (.03+np.array([pe.na_dolce(0,8,x)*pe.na_dolce(92,85,x)+.9*pe.na_dolce(118,126,x)*pe.na_dolce(199,192,x) for x in f])*(1+.22*r))
    n=9; D=n*L_; v,s=pe.strada(v,D); G,W,Y=pe.zampe(pe.appoggi_strada(s,L_,DC,FASI,6,seme=6,jx=.09,jl=.02),s,N,.080); ro,ya,so=pe.da_molte(W,Y,True,.12,6.); a=pe.spinta(v,True,3.6); q=na.rumore(N,1.1,33,5); w=lambda x,h=4.,z=.4:na.molla(x,h,z,True); k=1.35 if carica else 1.
    C=dict(p=-.7*a+1.2*q[:,0],roll=k*3.4*ro+1.4*q[:,1],yaw=4.*ya+3.*q[:,2],z=.016*(so-so.mean()),px=.012*k*q[:,1],tp=.5*w(a),ty=-3.5*w(ya)-2.*q[:,2]+5*q[:,3]*(0 if carica else 1),tr=-1.6*w(ro),ap=.9*w(a,3.,.3)+2.2*q[:,4]+22*w(so-so.mean(),3.2,.3),ay=-5.*w(ya,3.,.35)-3*w(q[:,2],2.5,.5),ar=-2.*w(ro,3.,.35))
    if carica:      # la spina e' lunga: sbilancia la testa e il corpo rincorre
        d=na.rumore(N,.9,41,2); C=pe.somma(C,dict(p=-5,z=-.02,tp=-16+2.6*d[:,0],tr=5.*d[:,1],roll=-2.2*w(d[:,1],2.2,.5),ap=4,m=10))
    else: C=pe.somma(C,pe.bersagli(N,True,ty=(3.6,.6,[(0,0),(92,20),(104,-18),(116,0)]),tp=(3.6,.6,[(0,-2),(90,8),(116,-2)]),m=(8,.6,[(0,3),(98,16),(105,3)])))
    return pe.somma(C,antenne(N,50 if carica else 60,.8 if carica else 1.)),G,v,N,D
if __name__=="__main__":
    a=attesa(); c=passo(False); p=passo(True); R=dict(attesa=(finisci(*a,NA),NA,None,None),camminata=(finisci(c[0],c[1],c[3]),c[3],c[4]/(c[3]/60),c[2]),porta=(finisci(p[0],p[1],p[3]),p[3],p[4]/(p[3]/60),p[2]))
    anima(rig,"Formica","formica",{n:((lambda f,n=n:R[n][0][f]),R[n][1],True,R[n][2]) for n in R},{n:dict(passi_v=[round(float(x),5) for x in R[n][3]]) for n in("camminata","porta")})
