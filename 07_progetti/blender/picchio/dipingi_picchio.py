"""Dipinge le texture del picchio leggero, un texel alla volta dal suo punto 3D (niente proiezione, niente luce).
Pelle: fili che seguono il verso delle piume; ogni filo porta il colore di dove nasce, quindi i confini diventano ciuffi.
uv run --no-project --with numpy --with scipy --with pillow python dipingi_picchio.py"""
import numpy as np, json, time
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt, map_coordinates, gaussian_filter
from PIL import Image
t0=time.time(); T="texture/"; L_=lambda n:np.load(T+f"cotta_{n}.npy")
pos=L_("pos"); R=pos.shape[0]; M=pos[...,3]>.5; P=pos[M][:,:3]; N=L_("norm")[M][:,:3]; N/=np.linalg.norm(N,axis=1)[:,None]+1e-9; par=L_("par")[M][:,:3]; p2=L_("par2")[M][:,:3]; ao=L_("ao")[M][:,0]; tipo=np.round(p2[:,0]).astype(int); n=len(P)
A=np.load(T+"alta.npz"); J=json.load(open("pittura.json")); rng=np.random.default_rng(7)
CREMA=np.array((.74,.665,.53)); SCURO=np.array((.024,.024,.036)); NERO=np.array((.004,.004,.005)); cl=lambda x,a=0.,b=1.:np.clip(x,a,b); ss=lambda a,b,x:(lambda q:q*q*(3-2*q))(cl((x-a)/(b-a)))
mix=lambda a,b,k:a*(1-k[:,None])+b*k[:,None]
# rumore di valori su reticolo, ripetuto ogni 128 celle
G=[rng.random((128,128,128)).astype(np.float32) for _ in range(2)]
def rum(P,cella,s=0,k=0): return map_coordinates(G[k],((P/cella+s)%128).T,order=1,mode="grid-wrap")
def fbm(P,c,s=0): return (rum(P,c,s)+.5*rum(P,c/2,s+9)+.25*rum(P,c/4,s+21))/1.75
def r1(x,s):                                                                  # rumore a una dimensione
    i=np.floor(x).astype(int); f=x-i; f=f*f*(3-2*f); h=lambda i:G[1].ravel()[(i*7919+(s*1000).astype(int)*104729)%G[1].size]; return h(i)*(1-f)+h(i+1)*f
# verso delle piume su un reticolo largo
pel=tipo==0; Pp=P[pel]; Np=N[pel]; passo=.012; lo=Pp.min(0)-.05; dim=np.ceil((Pp.max(0)+.05-lo)/passo).astype(int); q=np.stack(np.meshgrid(*[lo[i]+np.arange(dim[i])*passo for i in range(3)],indexing="ij"),-1).reshape(-1,3).astype(np.float32)
bz=[]; bt=[]
for a,b,c,d,r in J["CC"]:
    t=np.linspace(0,1,40)[:,None]; a,b,c,d=map(np.array,(a,b,c,d)); bz.append(a*(1-t)**3+3*b*t*(1-t)**2+3*c*t*t*(1-t)+d*t**3); v=np.gradient(bz[-1],axis=0); bt.append(v/np.linalg.norm(v,axis=1)[:,None])
bz=np.concatenate(bz); bt=np.concatenate(bt); D,I=cKDTree(bz).query(q,k=6,workers=-1); w=1/(D+.01)**3; ciu=(bt[I]*w[...,None]).sum(1)/w.sum(1)[:,None]
nz=lambda v:v/(np.linalg.norm(v,axis=1)[:,None]+1e-9)
corpo=np.tile([0,.18,-1.],(len(q),1)); x=np.abs(q[:,0]); k=ss(.19,.30,x)*(q[:,2]<.98); corpo=mix(corpo,np.stack([np.sign(q[:,0])*.75,x*0+.05,x*0-.66],1),k)
ph=np.degrees(np.arctan2(x,-(q[:,1]))); fu=ss(25,75,ph)*ss(150,105,ph)*(1-k)*ss(.24,.40,q[:,2]); tg=nz(np.stack([-q[:,1],q[:,0],x*0],1))*np.sign(q[:,0])[:,None]; corpo+=tg*(.62*fu)[:,None]          # sui fianchi le piume si aprono verso il dietro: il confine diventa a ciuffi
testa=nz(q-np.array([0,-.30,1.16])); testa[:,2]-=.25*ss(-.1,.15,q[:,1]); kr=ss(.13,.07,D[:,0])*ss(-.20,-.05,q[:,1])*ss(1.0,1.12,q[:,2]); testa=mix(testa,ciu,kr); V=nz(mix(corpo,nz(testa),ss(.96,1.09,q[:,2])))
Vg=V.reshape(*dim,3)
def verso(P,N=None): c=((P-lo)/passo).T; v=np.stack([map_coordinates(Vg[...,i],c,order=1,mode="nearest") for i in range(3)],1); v=v if N is None else v-N*(v*N).sum(1)[:,None]; return nz(v)
kd=cKDTree(A["p"]); dirP=verso(Pp,Np)
def filo(cella,lung,s,passi=15):
    """Media del rumore lungo il verso delle piume: strisce che curvano con la forma."""
    acc=rum(Pp,cella,s)*1.; peso=1.
    for se in(1,-1):
        Q=Pp.copy(); v=dirP*se
        for i in range(1,passi+1):
            Q=Q+v*(lung/passi); w=.5+.5*np.cos(np.pi*i/(passi+1)); acc+=w*rum(Q,cella,s); peso+=w
            if i%4==0: v=verso(Q,Np)*se
    a=acc/peso; m,d=a.mean(),a.std(); return cl(.5+(a-m)/d*.22)
import os; mt=os.path.getmtime; FF=T+"fili.npy"                              # i fili costano un minuto: si rifanno solo se cambia il modello (o si cancella fili.npy)
if os.path.exists(FF) and mt(FF)>mt(T+"cotta_pos.npy"): fine,medio,ciuf=np.load(FF)
else: fine=filo(.0026,.042,3); medio=filo(.0058,.070,31); ciuf=filo(.0150,.085,57); np.save(FF,np.stack([fine,medio,ciuf]).astype(np.float32))
print("fili",round(time.time()-t0),"s",len(Pp))
# colore di dove nasce il filo
viso=ss(1.0,1.10,Pp[:,2])*ss(.12,-.02,Pp[:,1]); lung=(.105-.080*viso)*(.62*ciuf+.26*medio+.12*fine-.30)
D,I=kd.query(Pp-dirP*lung[:,None],k=3,workers=-1); w=1/(D+1e-4)**2; w/=w.sum(1)[:,None]; c=(A["c"][I]*w[...,None]).sum(1); D0,I0=kd.query(Pp,workers=-1); cavo=A["cavo"][I0]; c0=A["c"][I0]
somma=c.sum(1); non=ss(.36,.20,c[:,1]); qr=ss(.20,.34,c[:,0]-1.1*c[:,1]); R_=non*qr; K_=non*(1-qr); oc,oa,ol=map(np.array,J["occhio"]); Q=Pp*np.array([1,1,1.]); Q[:,0]=np.abs(Q[:,0]); Q=Q-oc; ro=np.hypot(Q@ol,Q[:,2]); fr=ss(-.06,-.03,Q@oa); an=ss(.1035,.1020,ro)*fr; R_=R_*(1-fr*ss(.1455,.1437,ro+.008*(ciuf-.5)+.008*(medio-.5)+.004*(fine-.5)))      # rosso, scuro, anello dell'occhio
f_=.50*fine+.32*medio+.18*ciuf; cv=cl(cavo*1.2); mac=fbm(Pp,.09,5); mac=(mac-mac.mean())/mac.std()
ros=mix(np.tile([.33,.0060,.012],(len(Pp),1)),np.array([.66,.026,.016]),ss(.12,.86,f_)); ros=mix(ros,np.array([.86,.085,.030]),ss(.70,.92,.6*fine+.4*medio)*.45); ros*=(.50+.50*ss(.25,.95,cv))[:,None]*(1+.05*mac)[:,None]
cre=mix(np.tile([.615,.535,.415],(len(Pp),1)),np.array([.80,.735,.605]),ss(-.05,.80,f_)); bas_=ss(.75,.3,Pp[:,2]); cre*=(np.array([1,.965,.90])*bas_[:,None]+(1-bas_)[:,None])*(.70+.30*ss(.2,.9,cv))[:,None]*(1+.025*mac)[:,None]
scu=mix(np.tile([.0145,.0145,.0215],(len(Pp),1)),np.array([.041,.0425,.062]),ss(.12,.95,f_)); scu*=(.65+.35*ss(.2,.9,cv))[:,None]*(1+.08*mac)[:,None]
pelle=mix(cre,scu,K_); pelle=mix(pelle,ros,R_); pelle=mix(pelle,np.tile(NERO*2,(len(Pp),1)),an)
C=np.zeros((n,3)); H=np.zeros(n); RU=np.full(n,.7); C[pel]=pelle; H[pel]=(.0007*fine+.0012*medio+.0026*ciuf)*(1-.55*viso)*(1-an)*(1+.5*R_); RU[pel]=.80-.12*R_-.10*K_-.10*(fine-.5)-.25*an
# piume: rachide, barbe a spina di pesce, qualche fessura
for tp in(1,2,3):
    m=tipo==tp; u,t,se=par[m].T; L,W=p2[m,1],p2[m,2]; au=np.abs(u); s=t*L-.95*au*W*.9; la=(u>0)*3.1; b=.5+.62*(.5*r1(s/.0018,se+la)+.5*r1(s/.0050,se+la+5)-.5); ra=np.exp(-(u*W/.0021)**2)*ss(1,.82,t); orlo=np.maximum(ss(.80,1,au),ss(.92,1,t))
    fe=ss(.80,.90,r1(s/.013,se+la+11))*ss(.35,.95,au)*ss(.1,.4,t); g=1+.22*(r1(se*3.3,se)-.5); o=fbm(P[m],.05,3)
    if tp==2: a=mix(np.tile([.50,.42,.315],(m.sum(),1)),np.array([.80,.73,.60]),ss(.1,.75,b)); a*=(.66+.34*ss(.05,.55,t))[:,None]*(1-.45*fe)[:,None]; a=mix(a,np.array([.42,.34,.25]),ra*.7)
    else: a=mix(np.tile([.0095,.0095,.015],(m.sum(),1)),np.array([.052,.054,.078]),ss(.15,.9,b)); a*=(.65+.55*t)[:,None]*(1-.6*fe)[:,None]; a+=np.array([.030,.030,.040])*orlo[:,None]*(.4+.6*b)[:,None]; a=mix(a,np.array([.075,.072,.085]),ra*.75)
    C[m]=a*g[:,None]*(.88+.24*o)[:,None]; H[m]=.0008*b+.0020*ra-.0022*fe; RU[m]=.62-.14*(b-.5)-.12*ra
# becco: strie lungo la punta, base piu' chiara, taglio scuro della bocca
for tp in(4,5):
    m=tipo==tp; u,t,z=par[m].T; X=P[m]; s=.6*r1(u*70+3*fbm(X,.08,2),u*0+tp)+.4*r1(u*190,u*0+tp+3); f=fbm(X*np.array([1,.35,1]),.03,8); a=mix(np.tile([.070,.074,.088],(m.sum(),1)),np.array([.225,.232,.262]),ss(.1,.95,.45*s+.55*f)); a*=(1.12-.62*ss(.1,1,t))[:,None]*(.72 if tp==5 else 1); a=mix(a,np.array([.20,.165,.160]),ss(.20,0,t)*.35); a=mix(a,np.array([.018,.018,.022]),np.exp(-(z/.0045)**2)*.9); gr=ss(.86,.93,r1(u*45+t*9,u*0+20))*ss(.5,.8,rum(X,.03,4)); a=mix(a,np.array([.30,.305,.33]),gr*.35); C[m]=a; H[m]=.0009*s+.0010*f-.0012*gr; RU[m]=.40+.16*f+.10*gr
# zampe: anelli di squame davanti, squamette sui lati
m=tipo==6
if m.any():
    X=P[m]; t=par[m][:,1]; L=p2[m,1]; se=par[m][:,2]; naric=L<.06; q=t*L/.0135+.25*fbm(X,.03,1); an_=1-np.abs((q%1)*2-1); so=rng.uniform(X.min(0),X.max(0),(60000,3)); so=so[cKDTree(X[::7]).query(so,workers=-1)[0]<.004]; D,I=cKDTree(so).query(X,k=2,workers=-1); sq=ss(0,.0022,D[:,1]-D[:,0]); alto=ss(-.1,.35,N[m][:,2]-N[m][:,1]*.8); b=ss(.0,.35,an_)*alto+sq*(1-alto); g=.8+.4*r1(np.floor(q),se); a=mix(np.tile([.030,.028,.034],(m.sum(),1)),np.array([.165,.158,.178]),b)*(g*(.85+.3*fbm(X,.02,6)))[:,None]; a[naric]=NERO; C[m]=a; H[m]=.0022*b; RU[m]=.60-.12*b
m=tipo==7; t=par[m][:,1]; f=fbm(P[m],.008,4); C[m]=np.array([.030,.029,.034])*(1.5-.9*t+.5*(f-.5))[:,None]; H[m]=.0005*f; RU[m]=.34+.1*f
# occhio: iride a raggi, bordo scuro, pupilla, riflesso del disegno
m=tipo==8; X=par[m]; u=-X[:,0]; h=X[:,1]; r=np.hypot(u,h); te=np.arctan2(h+.006,u-.019); rp=np.hypot(u-.019,h+.006); ra=.6*r1(te*26,te*0+2)+.4*r1(te*70,te*0+4); a=mix(np.tile([.80,.60,.20],(m.sum(),1)),np.array([.93,.82,.44]),ss(.1,.9,ra)); a=mix(a,np.array([.97,.90,.62]),ss(.088,.058,rp)*.55*ss(.05,.062,rp)); a*=(1-.50*ss(.064,.090,r))[:,None]; a=mix(a,np.array([.22,.11,.03]),ss(.0585,.0545,rp)*.8); a=mix(a,NERO,ss(.0552,.0538,rp)); a=mix(a,np.array([.95]*3),ss(.0142,.0128,np.hypot(u+.001,h-.020))); C[m]=a; RU[m]=.07
m=tipo==9; f=fbm(P[m],.02,4); C[m]=np.array([.010,.010,.013])*(.8+.5*f)[:,None]; H[m]=.0006*f; RU[m]=.45
print("pittura",round(time.time()-t0),"s")
# uscite: colore, occlusione+ruvidita', normali (cotte dalla forma + rilievo dipinto)
# dove la zampa entra nella pancia la cottura legge l'interno della zampa: in volo la zampa si sposta e resterebbe una macchia
buco=(tipo==0)*ss(.040,.026,np.hypot(np.abs(P[:,0])-.112,P[:,1]))*(P[:,2]<.34); ao=np.maximum(ao,.86*buco); print("texel sotto le zampe",int((buco>.5).sum()))
idx=distance_transform_edt(~M,return_distances=False,return_indices=True)
def riempi(v): a=np.zeros((R,R)+v.shape[1:],np.float32); a[M]=v; return a[idx[0],idx[1]]
srgb=lambda a:np.where(a<=.0031308,a*12.92,1.055*np.maximum(a,1e-6)**(1/2.4)-.055)
salva=lambda a,nome:Image.fromarray((cl(a)*255+.5).astype(np.uint8)[::-1]).save(T+nome)
salva(srgb(cl(riempi(C))),"T_Picchio_BaseColor.png"); salva(riempi(np.stack([.35+.65*ao,cl(RU),ao*0],1)),"T_Picchio_ORM.png")
h=riempi(H); Pf=riempi(P); du=np.linalg.norm(np.roll(Pf,-1,1)-np.roll(Pf,1,1),axis=2); dv=np.linalg.norm(np.roll(Pf,-1,0)-np.roll(Pf,1,0),axis=2); md=np.median(du[M]); du=cl(du,md*.4,md*1.6); dv=cl(dv,md*.4,md*1.6)
gx=(np.roll(h,-1,1)-np.roll(h,1,1))/du; gy=(np.roll(h,-1,0)-np.roll(h,1,0))/dv; nb=L_("nor"); ok=(nb[...,3]>.5)&(np.abs(nb[...,:3].sum(2)-0)>.3); bn=np.where(ok[...,None],nb[...,:3]*2-1,np.array([0,0,1.])); bb=np.zeros((R,R)); bb[M]=buco; bn=bn*(1-bb[...,None])+np.array([0,0,1.])*bb[...,None]; bn[...,2]=np.maximum(bn[...,2],.2); F=1.0
nn=np.stack([bn[...,0]/bn[...,2]-cl(gx*F,-1.2,1.2),bn[...,1]/bn[...,2]-cl(gy*F,-1.2,1.2),np.ones((R,R))],-1); nn/=np.linalg.norm(nn,axis=2)[...,None]; nn=nn[M]; salva(riempi(nn)*.5+.5,"T_Picchio_Normal_GL.png")
print("FATTO",R,"texel",n,"mm/texel",round(float(md)*500,3),round(time.time()-t0),"s")
