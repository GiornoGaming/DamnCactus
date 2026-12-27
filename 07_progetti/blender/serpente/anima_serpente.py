"""Movimenti del serpente: strisciata, attesa (arrotolato, testa alta, sonaglio che vibra, lingua), attacco (si carica, scatta, morde, torna).
Il corpo segue una linea: la linea si disegna a ogni fotogramma e le ossa ci si appoggiano sopra. blender -b serpente_rig_v001.blend -P anima_serpente.py"""
import bpy,sys,json; sys.path.insert(0,(__import__("os").path.abspath(__file__).replace("\\","/").split("07_progetti")[0]+"07_progetti/blender/_comuni")); from moto import *; import naturale as na, peso as pe
D=(__import__("os").path.abspath(__file__).replace("\\","/").split("07_progetti")[0]+"07_progetti/blender/serpente/"); FO=json.load(open(D+"forma.json")); ob=bpy.data.objects["SK_Serpente_Rig"]; rig=Rig(ob); NO_=FO["ossa"]; PA=FO["passo"]; SO=np.array(FO["sotto"]); ZR=FO["zr"]; TOT=PA*NO_; ls=lambda a,b,x:np.clip((x-a)/(b-a),0,1); ss=lambda a,b,x:(lambda q:q*q*(3-2*q))(ls(a,b,x)); SU=np.arange(NO_+1)*PA; RG=lambda s:np.interp(s,SU,SO[::-1])            # raggio sotto la pancia, s = distanza dalla testa
nz=lambda v:v/max(np.linalg.norm(v),1e-9)
def ruota(v,k,a): return v*math.cos(a)+np.cross(k,v)*math.sin(a)+k*(k@v)*(1-math.cos(a))
def lungo(pt):
    """Punti fitti dalla testa alla coda -> le NO_+1 giunture a passo costante (dalla testa)."""
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pt,axis=0),axis=1))]; return np.stack([np.interp(SU,s,pt[:,k]) for k in range(3)],1)
def matrici(J,testa=(0,0,0),bocca=0,zanne=0,ling=0,onda=0,vib=0,alza_s=0,fermo=10):
    """J: giunture dalla testa alla coda. testa = (beccheggio, rollio, imbardata) in gradi rispetto a -Y."""
    J=J[::-1]; d=np.array([nz(J[i+1]-J[i]) for i in range(NO_)]); Rt=R3(*testa); dt=np.array(Rt.to_3x3()@Vector((0,-1,0))); ut=np.array(Rt.to_3x3()@Vector((0,0,1))); U=[None]*NO_; U[fermo]=nz(np.array([0,0,1.])-d[fermo]*d[fermo][2])
    def porta(u,a,b): k=np.cross(a,b); n=np.linalg.norm(k); return nz(ruota(u,k/n,math.atan2(n,a@b))) if n>1e-7 else u
    for i in range(fermo+1,NO_): U[i]=porta(U[i-1],d[i-1],d[i])
    for i in range(fermo-1,-1,-1): U[i]=porta(U[i+1],d[i+1],d[i])
    u=porta(U[-1],d[-1],dt); tw=math.atan2(np.cross(u,ut)@dt,u@ut); Dm={"root":I4.copy()}
    for i in range(NO_):
        a=tw*ss(max(fermo,18),NO_-1,i); ui=ruota(U[i],d[i],a); x=np.cross(ui,-d[i]); x=nz(np.cross(-d[i],ui)); M=Matrix(((x[0],-d[i][0],ui[0],0),(x[1],-d[i][1],ui[1],0),(x[2],-d[i][2],ui[2],0),(0,0,0,1))); n=f"corpo_{i+1:02d}"; Dm[n]=Matrix.Translation(J[i]) @ M @ Matrix.Translation(-rig.H[n])
    Dm["testa"]=Matrix.Translation(J[-1]) @ Rt @ Matrix.Translation(-rig.H["testa"]); f=lambda n,pa,r,t=(0,0,0):Dm.__setitem__(n,Dm[pa] @ Matrix.Translation(t) @ attorno(rig.H[n],R3(*r)))
    f("mascella","testa",(bocca,0,0)); f("zanne","testa",(-zanne,0,0)); f("lingua_1","mascella",(-bocca*.7+onda*.4,0,0),(0,-ling,.012*min(1,ling*8))); f("lingua_2","lingua_1",(onda,0,0)); f("sonaglio_1","corpo_01",(alza_s,0,vib)); f("sonaglio_2","sonaglio_1",(alza_s*.6,0,vib*1.4)); return Dm
def spl(K,n=26):
    K=np.array(K,float); Q=np.vstack([2*K[0]-K[1],K,2*K[-1]-K[-2]]); r=[]
    for i in range(1,len(Q)-2):
        for t in np.arange(n)/n: a,b,c,e=Q[i-1:i+3]; r.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-e)*t*t+(-a+3*b-3*c+e)*t**3))
    return np.array(r+[K[-1]])
# ---------- strisciata: tutto il corpo ripassa sulla stessa linea, che non e' mai due volte la stessa curva; accelera e rallenta
LA,TS=4.4,144; ST_=2*LA; _f=np.arange(TS+1); VS,SS=pe.strada(1+.24*na.rumore(TS,1.2,5)[:,0]+.10*np.sin(2*np.pi*4*_f/TS),ST_); V=ST_/(TS/60)
_t=pe.bersagli(TS,True,su=(1.1,.75,[(0,0),(66,.30),(104,.02)]),gira=(1.5,.7,[(0,0),(70,11),(92,-9),(112,0)]),p=(1.5,.7,[(0,-2),(66,-7),(104,-1)]))
def lingua(f,L):
    """L: [(centro, durata, quanto, colpi)] -> (quanto e' fuori, sventolio)."""
    l=o=0.
    for c,d,q,n in L:
        u=(f-c)/d+.5
        if 0<u<1: k=pe.na_dolce(0,.22,u)*pe.na_dolce(1,.80,u); l=max(l,k*q); o=30*k*math.sin(2*math.pi*n*u)
    return l,o
def linea_st(s):
    y=np.linspace(-1.2,TOT+.5,900); q=y-s; w=2*np.pi*q/ST_; A=.74*(.30+.70*ss(-1.2,1.6,y))*(1-.25*ss(6.5,9.5,y))*(1+.24*np.sin(w+.6)); return y,A*np.sin(2*np.pi*q/LA+.42*np.sin(w+2.1))
def strisciata(f,s=None):
    g=lambda k:float(_t[k][f%TS]) if s is None else float(_t[k][0]); y,x=linea_st(SS[f] if s is None else s); pt=np.stack([x,y,0*y],1); q=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pt,axis=0),axis=1))]; pt[:,2]=RG(q)+.13*(1-ss(.1,1.7,q))+g("su")*(1-ss(.2,2.4,q)); J=lungo(pt); d=J[0]-J[3]; im=math.degrees(math.atan2(d[0],-d[1]))
    l,o=lingua(f,[(24,20,.34,3),(76,26,.38,4),(97,16,.26,2)]) if s is None else (0,0); return matrici(J,(-3+g("p"),0,im*.42+g("gira")),bocca=16*l,ling=l,onda=o,vib=2*S(f/22) if s is None else 0,alza_s=6,fermo=14)
# ---------- arrotolato
R0,GI=.60,.74                                                                              # raggio di partenza della spirale e quanto si allarga a ogni giro
def rotolo(K,dz=0.,coda=0.):
    """K: punti del collo dalla testa in giu'; l'ultimo tratto entra nella spirale, che va dal centro verso fuori; la coda si alza."""
    a0=math.radians(75); a=np.linspace(0,2*math.pi*1.75,800); r=R0+GI*a/(2*math.pi); sp=np.stack([r*np.cos(a0+a),r*np.sin(a0+a)*.94,0*a],1); n=spl([*K,(R0*math.cos(a0-.55)*.93,R0*math.sin(a0-.55)*.90,.60),(sp[18]+[0,0,.40]).tolist()]); pt=np.vstack([n,sp[24:]]); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pt,axis=0),axis=1))]; ln=s[len(n)-1]; g=np.arange(len(pt))>=len(n)-1; h=RG(s); pt[g,2]=h[g]+(n[-1,2]-h[len(n)-1])*(1-ss(ln,ln+1.15,s[g])); pt[g,2]+=dz*h[g]*.05
    e=ss(TOT-1.75,TOT+.1,s); pt[:,2]+=(1.12+coda)*e*g; c=np.r_[0,0,0]; q=pt[:,:2]; pt[:,:2]=q*(1-.05*e*g)[:,None]; return lungo(pt)
RIP=np.array([(0,-1.02,1.52),(0,-.52,1.62),(0,-.02,1.50),(0,.20,1.12),(.02,-.02,.80)]); CAR=np.array([(0,-.42,1.70),(0,.06,1.86),(0,.46,1.62),(0,.44,1.14),(.02,.05,.80)]); COL=np.array([(0,-3.05,1.02),(0,-2.30,1.12),(0,-1.45,1.06),(.02,-.72,.92),(.10,-.38,.74)])
# il collo insegue la testa: ogni punto con il suo ritardo
PESI=np.array([1,.8,.45,.15,0]); HZ=(1.25,1.05,.85,.7,.7)
def collo(N,ciclo,x,y,z,k=1.):
    r=na.rumore(N,.55,31,3,ciclo)*np.array([.050,.035,.030])*k; B=np.stack([na.salti(q,N)[:,0] for q in(x,y,z)],1); return np.stack([(na.molla(B,np.full(3,HZ[i]*(1.6 if k<1 else 1)),.68,ciclo)+r)*PESI[i] for i in range(5)],1)
def trema(f,k): return 13*k*(1 if f%4<2 else -1)
NA=600; _n=na.rumore(NA,2.2,9,2); _re=na.respiro(NA,7,3)
_K=collo(NA,True,[(0,0),(40,.20),(132,-.04),(176,-.26),(300,-.10),(338,.05),(470,.24),(556,0)],[(0,0),(60,-.10),(176,.02),(300,.30),(344,.16),(420,-.12),(520,0)],[(0,0),(60,-.06),(176,.10),(300,.16),(344,.10),(430,-.05),(520,0)])
_T=pe.bersagli(NA,True,g=(1.5,.7,[(0,2),(36,13),(128,-4),(172,-15),(298,-3),(334,5),(466,14),(552,2)]),p=(1.4,.7,[(0,4),(56,8),(172,-2),(300,10),(344,6),(424,9),(520,4)]),r=(1.2,.7,[(0,0),(172,5),(300,0),(466,-6),(552,0)]),v=(2.2,.8,[(0,.12),(94,.02),(166,.45),(296,1.15),(392,.6),(436,.04),(540,.12)]))
def attesa(f):
    K=RIP+_K[f]; r=_re[f]; K[:,2]+=.05*r*np.array([.6,.8,1,.8,.3]); l,o=lingua(f,[(58,30,.36,4),(92,18,.26,2),(204,34,.38,5),(262,18,.24,2),(372,22,.34,3),(486,32,.38,4),(520,16,.24,2)]); t={k:float(v[f]) for k,v in _T.items()}
    return matrici(rotolo(K,1.6*r-.6),(t["p"]-2*r,t["r"],t["g"]+3*_n[f,0]),bocca=18*l,ling=l,onda=o,vib=trema(f,max(0,t["v"])*(.8+.35*_n[f,1])),alza_s=26+8*min(1,max(0,t["v"])))
NC=126; SCA=30; MOR=39; _w=na.rumore(NC,1.,12,2,False)
def _ck(f): k=chiavi([(0,{},cos),(18,dict(c=.92),cos),(SCA,dict(c=1.12),cos),(MOR,dict(k=1),scatto),(MOR+5,dict(k=.95),cos),(64,dict(c=.62,k=.02),cos),(88,dict(c=.42),cos),(NC,{},cos)],max(0,min(NC,f))); return k.get("c",0),k.get("k",0)
def attacco(f):
    K=np.empty((5,3)); tr=dolce(8,20,f)*dolce(NC,NC-40,f)
    for i,l in enumerate((0,.4,1.,1.6,2.)):
        q=f-l*(1. if SCA<f<MOR+6 else 2.5)*dolce(0,10,f)*dolce(NC,NC-10,f); c,s_=_ck(q); K[i]=RIP[i]*(1-c-s_)+CAR[i]*c+COL[i]*s_
    # prima di scattare ondeggia; dopo il morso il collo sbanda e si riprende
    fi=dolce(0,12,f)*dolce(NC,NC-20,f); t=max(0,f-MOR-3); K[:,0]+=PESI*(.10*math.sin(2*math.pi*f/23)*dolce(4,14,f)*dolce(SCA+3,SCA-6,f)+.26*math.exp(-t/20)*math.sin(2*math.pi*t/33)*(t>0)+.05*_w[f,0]*fi); K[:,2]+=PESI*(.16*math.exp(-t/18)*math.sin(2*math.pi*t/27)*(t>0)+.03*_w[f,1]*fi)
    p=chiavi([(0,dict(p=4),cos),(16,dict(p=9,b=3),cos),(SCA,dict(p=13,b=18),cos),(MOR-3,dict(p=-22,b=64,z=84),frena),(MOR,dict(p=-10,b=50,z=80),cos),(MOR+3,dict(p=6,b=8,z=40),cos),(MOR+9,dict(p=5,b=13,z=25),cos),(62,dict(p=12,b=20,z=10),cos),(76,dict(p=6,b=3),cos),(NC,dict(p=4),cos)],f); c,s_=_ck(f); l,o=lingua(f,[(96,24,.36,3)])
    ro=11*math.exp(-t/14)*math.sin(2*math.pi*t/19)*(t>0); return matrici(rotolo(K,-.6),(p.get("p",0),ro,2+K[0,0]*22*fi),bocca=max(p.get("b",0),18*l),zanne=p.get("z",0),ling=l,onda=o,vib=trema(f,.12+1.0*tr),alza_s=26+8*tr)
# ---------- si srotola e si riarrotola: si mescolano le curve della linea, non le rotazioni delle ossa, cosi' non passa mai sotto la sabbia
NS=126; PARTE=62        # da quando il corpo comincia ad andare avanti
def _posa(fn):
    global matrici
    vera=matrici; matrici=lambda J,testa=(0,0,0),**k:(np.array(J),np.array(testa,float),k)
    try: return fn(0)
    finally: matrici=vera
def _linea(J):
    d=np.diff(J[::-1],axis=0); return np.unwrap(np.arctan2(d[:,1],d[:,0])),J[::-1][:,2],J[:,:2].mean(0)                   # dalla coda alla testa
mj=pe.mj
_v=np.array([VS[0]*mj(max(0,min(1,(f-PARTE)/(NS-PARTE)))) for f in range(NS+1)]); _s=np.r_[0,np.cumsum((_v[1:]+_v[:-1])/2)/60]; _c=None
def passa(f,s,vm):
    """f=0 arrotolato, f=NS in cammino; s = a che punto della strada e' la strisciata."""
    global _c
    if _c is None: A=_posa(attesa); _c=(A,_linea(A[0]))
    A,a=_c; B_=_posa(lambda _:strisciata(0,s)); b=_linea(B_[0]); b=(b[0]+_giro(a,b)*2*math.pi,b[1],b[2]); t=f/NS; k=mj(t); t0=np.linspace(0,1,NO_); k_=np.array([mj(x) for x in np.clip(t*1.45-.45*(1-t0),0,1)])          # prima la testa, la coda segue
    th=a[0]*(1-k_)+b[0]*k_; h_=np.linspace(0,1,NO_+1); ku=np.array([mj(x) for x in np.clip(t*1.45-.45*(1-h_),0,1)]); z=a[1]*(1-ku)+b[1]*ku; dz=np.diff(z); h=np.sqrt(np.maximum(PA*PA-dz*dz,(.25*PA)**2)); q=np.vstack([[0,0],np.cumsum(np.stack([np.cos(th)*h,np.sin(th)*h],1),axis=0)]); q+=a[2]*(1-k)+b[2]*k-q.mean(0); J=np.column_stack([q,z])[::-1]
    x,y=A[2],B_[2]; kt=mj(min(1,t*1.45)); g=lambda n:x.get(n,0)*(1-k)+y.get(n,0)*k; l,o=lingua(f,[(34,26,.34,3),(84,22,.30,3)]); w=math.sin(math.pi*t); return matrici(J,A[1]*(1-kt)+B_[1]*kt+np.array([-5*w,0,9*w*math.sin(2*math.pi*f/70)]),bocca=18*l,ling=l,onda=o,vib=trema(f,.30*(1-dolce(10,NS-16,f))),alza_s=g("alza_s"),fermo=10)
_g=None
def _giro(a,b):
    global _g
    if _g is None: _g=round((a[0][-1]-b[0][-1])/(2*math.pi))
    return _g
srotola=lambda f:passa(f,_s[f]-_s[-1],1)
arrotola=lambda f:passa(NS-f,_s[-1]-_s[NS-f],-1)
if __name__=="__main__": pv=lambda v:dict(passi_v=[round(float(x),5) for x in v]); anima(rig,"Serpente","serpente",dict(attesa=(attesa,NA,True,None),strisciata=(strisciata,TS,True,V),attacco=(attacco,NC,False,None),srotola=(srotola,NS,False,None),arrotola=(arrotola,NS,False,None)),dict(attacco=dict(morso_s=MOR/60),strisciata=pv(VS),srotola=pv(_v),arrotola=pv(_v[::-1])))
