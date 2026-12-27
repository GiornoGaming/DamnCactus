"""Armadillo: blocco delle forme (testa a testa, scheda 03 passo B0). Calcola le superfici e le salva in blocco.npz; le monta monta_armadillo.py.
Misure dalle viste: profilo armadillo_lato_pro_it01.png (px,py), fronte armadillo_tavola_fronte_it01.png. 1 unita' = altezza della corazza. Davanti = -Y.
uv run --no-project --with numpy --with scipy python forma_armadillo.py"""
import numpy as np
from scipy.interpolate import PchipInterpolator as PC
from scipy.spatial import cKDTree
rng=np.random.default_rng(5); Y=lambda px:(1400-px)/1156; Z=lambda py:(1362-py)/1156; cl=np.clip
ss=lambda a,b,x:(lambda q:q*q*(3-2*q))(cl((x-a)/(b-a),0,1)); lin=lambda r,g,b:(np.array((r,g,b))/255)**2.2
SCUDO=lin(156,118,95); FASCIA=lin(158,122,104); SOLCO=lin(56,47,48); PELLE=lin(124,95,85); MUSO=lin(170,130,117); NASO=lin(196,108,102); OREC=lin(194,116,96); CIMA=lin(108,90,86); UNGHIA=lin(196,170,146)
G=rng.random((64,64,64))
from scipy.ndimage import map_coordinates
rum=lambda P,c,s=0:map_coordinates(G,((P/c+s)%64).reshape(-1,3).T,order=1,mode="grid-wrap").reshape(P.shape[:-1])
mix=lambda a,b,k:a*(1-k[...,None])+b*k[...,None]
T={}
def normali(P):
    a=np.gradient(P,axis=0); b=np.gradient(P,axis=1); n=np.cross(a,b); return n/(np.linalg.norm(n,axis=-1)[...,None]+1e-12)
def facce(r,c,giro=False,base=0):
    i,j=np.meshgrid(np.arange(r-1),np.arange(c if giro else c-1),indexing="ij"); j2=(j+1)%c; return (base+np.stack([i*c+j,i*c+j2,(i+1)*c+j2,(i+1)*c+j],-1)).reshape(-1,4)
def salva(nome,P,C,F): T[nome+"|v"]=P.reshape(-1,3).astype(np.float32); T[nome+"|c"]=np.broadcast_to(C,P.shape).reshape(-1,3).astype(np.float32); T[nome+"|f"]=F.astype(np.int32)
# --- corazza: sezione ad arco per ogni colonna del profilo
r_=lambda x:np.sqrt(np.maximum(x-621.9,0)); f_=lambda t,rad=True:(lambda g:(lambda x:g(r_(x) if rad else x)))(PC(*(lambda a:(r_(a[:,0]) if rad else a[:,0],a[:,1]))(np.array(t,float))))
alto=f_([(622,850),(630,780),(650,700),(700,600),(760,510),(850,410),(950,330),(1050,275),(1130,240),(1240,222),(1350,215),(1450,222),(1580,250),(1670,278),(1800,335),(1900,410),(2000,520),(2045,600)])
largo=f_([(622,0),(630,.075),(650,.135),(700,.215),(760,.28),(850,.345),(950,.395),(1050,.428),(1200,.45),(1400,.455),(1600,.452),(1700,.447),(1800,.43),(1900,.388),(1980,.315),(2020,.25),(2045,.20)])
giuR=f_([(622,850),(630,890),(660,945),(720,1010),(780,1060),(850,1095),(930,1108),(1050,1095),(1150,1055),(1260,1010)]); giuB=f_([(1100,1050),(1215,1032),(1300,1008),(1400,997),(1500,1000),(1600,1005)],False); giuF=f_([(1500,850),(1535,900),(1550,965),(1600,1020),(1700,1070),(1800,1085),(1900,1062),(1980,1000),(2020,900),(2045,800)],False)
def sezione(x,a,giu):
    w=largo(x); zt=Z(alto(x)); zb=Z(giu(x)); zc=zb+(zt-zb)*.34; s=np.sign(a); a=np.abs(a); up=a<=.62; an=cl(a/.62,0,1)*np.pi/2; u=cl((a-.62)/.38,0,1)
    return np.stack([s*np.where(up,w*np.sin(an),w*(1-.05*u-.12*u**3)),Y(x),np.where(up,zc+(zt-zc)*np.cos(an),zc-(zc-zb)*u)],-1)
B=[(622,622,622),(1135,1140,1215),(1235,1215,1270),(1335,1295,1330),(1440,1375,1400),(1565,1455,1460),(1670,1535,1545),(1998,2042,2036)]
def pezzo(nome,k,nu,na,giu,scudo):
    a=np.linspace(-1,1,na); A=(np.sqrt(a*a+.03)-.03**.5)/(1.03**.5-.03**.5); b0=PC([0,.6,1],B[k])(A); b1=PC([0,.6,1],B[k+1])(A)+(0 if k==6 else 16); u=np.linspace(0,1,nu); u=u**2 if k==0 else u
    x=b0+(b1-b0)*u[:,None]; P=sezione(x,np.broadcast_to(a,x.shape),giu); N=normali(P); N*=np.sign((N*(P-np.array([0,0,.5]))).sum(-1).mean())
    du=np.linalg.norm(np.diff(P,axis=0),axis=-1); su=np.vstack([np.zeros(na),np.cumsum(du,0)]); L=su[-1]; da=np.linalg.norm(np.diff(P,axis=1),axis=-1); sa=np.hstack([np.zeros((nu,1)),np.cumsum(da,1)]); W=sa[:,-1:]
    dietro=su if k else su*0+9; davanti=L-su; lato=np.minimum(sa,W-sa); orlo=np.minimum(np.minimum(dietro,davanti if k==6 else davanti*0+9),lato)
    if scudo:
        sp=.0385; S=[]
        for i,d in enumerate(np.arange(.03 if k else .012,np.median(L)-(.030 if k==6 else -.01),sp*.9)):
            q=np.abs(np.median(su,1)-d).argmin(); m=max(3,int(W[q,0]/sp)); t=(np.arange(m)+.5*(i%2)+rng.uniform(-.24,.24,m))/m*W[q,0]; ia=np.interp(t,sa[q],np.arange(na)); iu=np.full(m,q)+rng.uniform(-.20,.20,m)*sp/np.median(L)*nu; S.append(P[cl(np.round(iu).astype(int),0,nu-1),cl(np.round(ia).astype(int),0,na-1)])
        S=np.concatenate(S); D,I=cKDTree(S).query(P.reshape(-1,3),k=2); D=D.reshape(nu,na,2); e=(D[...,1]-D[...,0])/sp; gs=rng.uniform(.82,1.12,len(S)); g=gs[I[:,0]].reshape(nu,na); c=SCUDO; CE=1-cl(D[...,0]/(.55*sp),0,1)
        q=ss(.03,.50,e)*(1-.30*cl(D[...,0]/(.6*sp),0,1)**2); q=mix_(q,ss(.016,.030,orlo)); H=.0105*q; K=ss(.12,.42,e)*ss(.012,.026,orlo)+.55*(1-ss(.012,.026,orlo))
    else:
        t=sa/.060+.12*k; i=np.floor(t).astype(int); bo=.060*np.minimum(t-i,1-(t-i)); gs=rng.uniform(.86,1.10,400); g=gs[i]; bo=np.minimum(bo,np.minimum(dietro,lato)); q=ss(0,.011,bo); H=.0085*q; K=ss(.001,.010,bo)*ss(.0,.016,dietro); c=FASCIA; CE=cl(bo/.028,0,1)
    alza=.026*(1-ss(0,.080,dietro)) if k else 0; r=.011; tondo=r-np.sqrt(np.maximum(r*r-np.maximum(r-orlo,0)**2,0))
    n=rum(P,.05); col=mix(SOLCO,mix(np.broadcast_to(c,P.shape),CIMA,.6*ss(.62,.98,P[...,2]+.10*(rum(P,.16)-.5)))*(g*(.86+.28*n))[...,None],K*.95); E=P+N*(H+alza-tondo-(.030*(1-ss(0,.045,davanti)) if k<6 else 0)+.0025*(n-.5))[...,None]; J=P-N*(.016-(alza if k else 0)*.9)[...,None] if k else P-N*.016
    v=np.concatenate([E.reshape(-1,3),J.reshape(-1,3)]); cc=np.concatenate([col.reshape(-1,3),np.tile(PELLE*.5,(nu*na,1))]); F=[facce(nu,na),facce(nu,na,base=nu*na)[:,::-1]]; m=nu*na; idx=np.arange(m).reshape(nu,na)
    for l in(idx[0],idx[-1][::-1],idx[::-1,0],idx[:,-1]): F.append(np.stack([l[1:],l[:-1],l[:-1]+m,l[1:]+m],-1))
    salva(nome,v,cc,np.concatenate(F)); T[nome+"|q"]=np.concatenate([np.stack([K,CE,g],-1).reshape(-1,3),np.zeros((nu*na,3))-1]).astype(np.float32); T[nome+"|p0"]=P.reshape(-1,3).astype(np.float32); T[nome+"|o"]=np.stack([dietro,sa,np.minimum(lato,davanti if k==6 else 9)],-1).reshape(-1,3).astype(np.float32); T[nome+"|dim"]=np.array([nu,na]); T[nome+"|semi"]=np.c_[S,gs] if scudo else gs        # solco, centro della squama, tono della squama
def mix_(q,k): return .55*(1-k)+q*k
pezzo("scudo_dietro",0,460,900,giuR,True)
for k in range(1,6): pezzo(f"fascia_{k}",k,64,1100,giuB,False)
pezzo("scudo_davanti",6,380,900,giuF,True)
# --- tubi a sezione ellittica lungo il corpo: (px, semilargo, sopra, sotto)
def tronco(tab,n,m,centro):
    t=np.array(tab,float); s=np.linspace(0,1,n); s=.5-.5*np.cos(np.pi*s); x=t[0,0]+(t[-1,0]-t[0,0])*s; w,zt,zb=[PC(t[:,0],t[:,i])(x) for i in(1,2,3)]; th=np.linspace(0,2*np.pi,m,endpoint=False); zc=zb+(zt-zb)*centro; c=np.cos(th)[None]; h=np.where(c>0,(zt-zc)[:,None],(zc-zb)[:,None])
    return np.stack([w[:,None]*np.sin(th),np.broadcast_to(Y(x)[:,None],(n,m)),zc[:,None]+h*c],-1),x
def chiudi(n,m): return facce(n,m,True)
P,_=tronco([(655,.02,.47,.42),(700,.12,.55,.36),(760,.19,.62,.30),(900,.29,.75,.24),(1200,.35,.88,.205),(1400,.36,.90,.20),(1600,.35,.86,.208),(1800,.30,.78,.245),(1930,.215,.69,.325),(1985,.170,.71,.355),(2030,.13,.68,.41)],160,160,.45); salva("m_corpo",P,PELLE,chiudi(160,160))
# --- testa
n,m=620,620; P,x=tronco([(1960,.10,.60,.40),(1985,.15,.655,.37),(2050,.180,.700,.357),(2150,.196,.7165,.354),(2250,.194,.692,.348),(2350,.158,.616,.338),(2450,.110,.512,.327),(2500,.088,.466,.331),(2540,.070,.436,.345),(2572,.048,.415,.362),(2588,.012,.395,.385)],n,m,.45)
X=np.broadcast_to(x[:,None],(n,m)); N=normali(P); N*=np.sign((N*(P-P.mean(1,keepdims=True))).sum(-1).mean()); z=P[...,2]
cap=PC([1960,2090,2130,2162,2205,2262,2312,2352,2402,2470,2520,2600],[Z(v) for v in(560,600,640,672,650,642,690,762,803,850,858,858)])(X); xc=PC([.40,.475,.53,.60,.635,.66,.70,.80],[.035,.060,.092,.100,.135,.19,.30,.40])(cl(z,.40,.80)); d=np.where(X>2205,np.minimum(z-cap,xc-np.abs(P[...,0])),z-cap); d=d*ss(2540,2500,X)-.03*ss(2500,2530,X); al=ss(-.001,.007,d)
S=P[(d>.004)]; ord_=rng.permutation(len(S)); keep=[]; gr={}
for q in S[ord_[:60000]]:                                                       # semi a distanza minima: placche irregolari come nel disegno
    c=tuple(np.floor(q/.034).astype(int)); 
    if all(np.sum((q-w)**2)>.034**2 for i in(-1,0,1) for j in(-1,0,1) for l in(-1,0,1) for w in gr.get((c[0]+i,c[1]+j,c[2]+l),())): gr.setdefault(c,[]).append(q); keep.append(q)
K_=np.array(keep); D,I=cKDTree(K_).query(P.reshape(-1,3),k=2); e=((D[:,1]-D[:,0])/.036).reshape(n,m); g=rng.uniform(.88,1.10,len(K_))[I[:,0]].reshape(n,m); pl=ss(.0,.30,e)
zm=PC([2270,2320,2400,2460,2500],[Z(v) for v in(888,915,945,962,968)])(cl(X,2270,2500)); bo=np.exp(-((z-zm)/.0042)**2)*ss(2272,2300,X)*ss(2510,2490,X); guan=np.exp(-((X-2262)/26)**2-((z-Z(884))/.018)**2)
E=P+N*(al*(.007+.0055*pl)-.0085*bo+.006*guan+.002*(rum(P,.03)-.5))[...,None]; col=mix(MUSO*(.90+.2*rum(P,.06))[...,None],mix(SOLCO*1.5,SCUDO*1.12*g[...,None],ss(.03,.20,e)),al); col=mix(col,SOLCO*.35,cl(bo*1.1,0,1)); col=mix(col,PELLE,ss(2110,2010,X)*(1-al)*.7)
for s in(-1,1):                                                                   # occhiaie
    di=np.linalg.norm(E-np.array((s*.140,Y(2262),.545)),axis=-1); E=E-N*(.060*ss(.078,.052,di))[...,None]; col=mix(col,MUSO*.55,ss(.080,.062,di))
salva("testa",E,col,chiudi(n,m))
# --- palla, tubo, occhi, orecchie, naso
def palla(c,r,n=60,m=80,R=None):
    a=np.linspace(.001,np.pi-.001,n)[:,None]; b=np.linspace(0,2*np.pi,m,endpoint=False)[None]; q=np.stack([np.sin(a)*np.cos(b),np.sin(a)*np.sin(b),np.broadcast_to(np.cos(a),(n,m))],-1); p=q*np.array(r); p=p if R is None else p @ R.T; return p+np.array(c),q
def rx(g): g=np.radians(g); return np.array([[1,0,0],[0,np.cos(g),-np.sin(g)],[0,np.sin(g),np.cos(g)]])
c=(0,Y(2548),Z(918)); P,q=palla(c,(.0625,.040,.047),200,260,rx(-16)); k=0
for s in(-1,1): k=k+np.exp(-(((q[...,0]-s*.44)/.125)**2+((q[...,2]+.06)/.17)**2)**2)*(q[...,1]<0)
Nq=(P-np.array(c)); Nq/=np.linalg.norm(Nq,axis=-1)[...,None]; salva("naso",P-Nq*(.009*cl(k,0,1))[...,None],mix(NASO*(.92+.16*rum(P,.04))[...,None],lin(70,20,22),cl(k*1.1,0,1)),chiudi(200,260))
for s,l in((-1,"d"),(1,"s")):
    c=np.array((s*.140,Y(2262),.545)); r=.060; g=np.radians(33); gu=np.array((s*np.sin(g),-np.cos(g),.02)); gu/=np.linalg.norm(gu); P,q=palla(c,(r,r,r),220,260); an=np.degrees(np.arccos(cl(q@gu,-1,1))); C=mix(np.tile(lin(240,236,228),an.shape+(1,)),lin(150,86,40),ss(34.5,33,an)); C=mix(C,lin(60,30,14),ss(33,31.5,an)*ss(29,32,an)); C=mix(C,np.array((.004,.004,.004)),ss(21,20,an))
    ri=np.array((s*.40,-.80,.30)); ri/=np.linalg.norm(ri); C=mix(C,np.array((1,1,1.)),ss(6.5,5.5,np.degrees(np.arccos(cl(q@ri,-1,1))))); salva("occhio_"+l,P,C,chiudi(220,260))
    # palpebre: guscio poco piu' grande, aperto verso dove guarda l'occhio
    ap=np.array((s*np.sin(np.radians(50)),-np.cos(np.radians(50)),-.02)); ap/=np.linalg.norm(ap); su=np.array((0,0,1.))-ap*ap[2]; su/=np.linalg.norm(su); la=np.cross(ap,su); t=np.linspace(0,1,40)[:,None]; b=np.linspace(0,2*np.pi,160,endpoint=False)[None]; bordo=np.radians(60-17*cl(np.sin(b),0,1)**.8-5*cl(-np.sin(b),0,1)); th=bordo+(np.radians(100)-bordo)*t; rr=r+.0008+.0105*np.sqrt(cl(1-(1-cl(t/.16,0,1))**2,0,1))-.012*ss(.35,1,t)
    P=c+rr[...,None]*(ap*np.cos(th)[...,None]+(la*np.cos(b)[...,None]+su*np.sin(b)[...,None])*np.sin(th)[...,None]); salva("palpebra_"+l,P,mix(np.tile(MUSO*.62,(40,160,1)),MUSO*.95,np.broadcast_to(ss(.05,.5,t),(40,160))),facce(40,160,True))
    # orecchio: foglia a coppa
    n,m=90,80; t=np.linspace(0,1,n)[:,None]; a=np.linspace(-1,1,m)[None]; A0,A1,A2=np.array((s*.128,Y(2078),.625)),np.array((s*.190,Y(2068),.77)),np.array((s*.262,Y(2052),.905)); ax=A0*(1-t[...,None])**2+A1*2*t[...,None]*(1-t[...,None])+A2*t[...,None]**2
    no=np.array((s*.60,-.80,-.20)); no/=np.linalg.norm(no); asse=(A2-A0)/np.linalg.norm(A2-A0); no-=asse*(no@asse); no/=np.linalg.norm(no); fi=np.cross(asse,no); W=.086*PC([0,.12,.4,.7,.9,1],[.42,.66,1,.76,.36,.03])(t); co=PC([0,.3,1],[1.45,1.08,.45])(t); ang=a*(co*1.35); 
    P=ax+fi*(W*np.sin(ang)/np.sin(co*1.35))[...,None]+no*(W*(1-np.cos(ang))/np.sin(co*1.35)*.95)[...,None]; N=normali(P); N*=np.sign((N@no).mean()); sp=.0095*np.sqrt(cl(1-a**4,0,1))*(1-.5*t)
    v=np.concatenate([(P+N*sp[...,None]).reshape(-1,3),(P-N*sp[...,None]).reshape(-1,3)]); i=mix(np.tile(OREC,(n,m,1)),OREC*.42,cl(ss(.60,.0,t)*.75+ss(.75,.0,np.abs(a))*ss(1,.55,t)*.55,0,1)); f=np.tile(MUSO*.86,(n,m,1)); i=mix(i,MUSO*.95,np.broadcast_to(ss(.90,.99,np.abs(a)),(n,m)))
    F=[facce(n,m),facce(n,m,base=n*m)[:,::-1]]; idx=np.arange(n*m).reshape(n,m)
    for q in(idx[0],idx[-1][::-1],idx[::-1,0],idx[:,-1]): F.append(np.stack([q[1:],q[:-1],q[:-1]+n*m,q[1:]+n*m],-1))
    salva("orecchio_"+l,v,np.concatenate([i.reshape(-1,3),f.reshape(-1,3)]),np.concatenate(F))
def tubo(pt,ra,n=70,m=48,schiaccia=1.,sega=0,largh=None):
    pt=np.array(pt,float); k=np.linspace(0,1,len(pt)); t=np.linspace(0,1,n); c=np.stack([PC(k,pt[:,i])(t) for i in range(3)],-1); d=np.gradient(c,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; l=np.cross(d,[0,.3,1.]) if abs(d[:,2]).mean()<.8 else np.cross(d,[0,1.,0]); l/=np.linalg.norm(l,axis=1)[:,None]; u=np.cross(l,d); r=PC(k,np.array(ra,float))(t)
    r=r*np.sqrt(cl(1-(1-cl(np.minimum(t,1-t)/.04,0,1))**2,.02,1)); th=np.linspace(0,2*np.pi,m,endpoint=False); return c[:,None]+r[:,None,None]*(l[:,None]*np.cos(th)[None,:,None]+u[:,None]*np.sin(th)[None,:,None]*schiaccia),t,th
for s,l in((-1,"d"),(1,"s")):
    for q,xs,pt,ra in(("a",1745,[(.205,1725,.44),(.200,1730,.28),(.192,1735,.15),(.190,1742,.075),(.190,1752,.03)],[.088,.082,.062,.057,.05]),("b",1000,[(.255,1130,.40),(.285,1085,.27),(.303,1020,.165),(.303,1000,.08),(.303,1010,.03)],[.105,.102,.062,.053,.05])):
        cx=pt[-1][0]; P,_,_=tubo([(s*a,Y(b),c) for a,b,c in pt],ra); salva(f"m_zampa_{q}{l}",P,PELLE,chiudi(70,48)); P,_=palla((s*cx,Y(xs+45),.036),(.064,.072,.040)); salva(f"m_piede_{q}{l}",P,PELLE,chiudi(60,80))
        for j in(-1,0,1):
            o=np.array((s*cx+j*.043,Y(xs+100-14*abs(j)),.030)); P,_=palla(o,(.0255,.043,.030)); salva(f"m_dito_{q}{l}{j}",P,PELLE,chiudi(60,80)); dr=np.array((j*.14,-1,0.)); a=o+dr*.018+np.array((0,0,.008)); P,t,_=tubo([a,a+dr*.030+np.array((0,0,.002)),a+dr*.056+np.array((0,0,-.012)),a+dr*.072+np.array((0,0,-.031))],[.019,.0195,.0125,.002],40,32,.82); salva(f"unghia_{q}{l}{j}",P,UNGHIA*(.72+.4*t)[:,None,None],chiudi(40,32))
# --- coda ad anelli accavallati
P,t,th=tubo([(0,Y(a),Z(b)) for a,b in((760,925),(700,985),(640,1050),(560,1130),(450,1212),(330,1262),(200,1288),(108,1276))],[.074,.070,.064,.056,.046,.034,.0225,.009],520,120); q=(t**.86)*13; fr=q-np.floor(q); H=.0075*(1-fr)*(1-.6*t)*ss(0,.10,fr); N=normali(P); ce=P.mean(1,keepdims=True); N*=np.sign((N*(P-ce)).sum(-1).mean()); so=np.minimum(fr,1-fr*1.0); k=ss(.0,.13,fr)*ss(1,.95,fr)
salva("coda",P+N*H[:,None,None],mix(np.tile(SOLCO*1.2,(520,120,1)),PELLE*1.12*(.85+.3*rum(P,.04))[...,None],np.broadcast_to(k[:,None],(520,120))),chiudi(520,120)); T["coda|q"]=np.stack([np.broadcast_to(k[:,None],(520,120)),np.broadcast_to((1-fr)[:,None],(520,120)),np.ones((520,120))],-1).reshape(-1,3).astype(np.float32)
np.savez("blocco.npz",**T); print("pezzi",len(T)//3,"vertici",sum(len(v) for k,v in T.items() if k.endswith("|v")))
