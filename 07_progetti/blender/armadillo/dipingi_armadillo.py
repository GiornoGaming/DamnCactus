"""Dipinge le texture dell'armadillo leggero, un texel alla volta dal suo punto 3D: tinte della prova C, squame ricalcolate a piena risoluzione dai loro semi.
uv run --no-project --with numpy --with scipy --with pillow python dipingi_armadillo.py"""
import numpy as np, time
from concurrent.futures import ThreadPoolExecutor
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt, map_coordinates
from PIL import Image
t0=time.time(); T="texture/"; L_=lambda n:np.load(T+f"cotta_{n}.npy",mmap_mode="r"); dico=lambda *a:print(round(time.time()-t0),"s",*a,flush=True)
p2=np.array(L_("par2")); R=p2.shape[0]; M=p2[...,3]>.5; tipo=np.round(p2[M][:,0]).astype(int); ide=np.round(p2[M][:,1]).astype(int); pos=np.array(L_("pos")[M][:,:3]); par=np.array(L_("par")[M][:,:3]); ao=np.array(L_("ao")[M][:,0]); n=len(pos); A=np.load("unito.npz")
cl=lambda x,a=0.,b=1.:np.clip(x,a,b); ss=lambda a,b,x:(lambda q:q*q*(3-2*q))(cl((x-a)/(b-a))); mix=lambda a,b,k:a*(1-k[:,None])+b*k[:,None]; lin=lambda r,g,b:(np.array((r,g,b))/255)**2.2; rng=np.random.default_rng(11); G=[rng.random((96,96,96)).astype(np.float32) for _ in range(2)]
rum=lambda P,c,s=0,k=0:map_coordinates(G[k],((P/c+(s[:,None]*5.3 if np.ndim(s) else s))%96).T,order=1,mode="grid-wrap"); fbm=lambda P,c,s=0:(rum(P,c,s)+.5*rum(P,c/2,s+9)+.25*rum(P,c/4,s+21))/1.75
P5,P93,me=A["solco"],A["squama"],A["medio"]; lar=cKDTree(A["lar_p"]); larc=A["lar_c"]; SABBIA=lin(172,128,88)
semip=A["m_corpo|v"]; zv=np.concatenate([A[k] for k in A.files if k.startswith(("m_zampa","m_piede")) and k.endswith("|v")]); zv=zv[(zv[:,2]<.40)]; o=rng.permutation(len(zv)); SZ=[]; gr={}
for q in zv[o]:
    c=tuple(np.floor(q/.040).astype(int))
    if all(np.sum((q-w)**2)>.040**2 for i in(-1,0,1) for j in(-1,0,1) for l in(-1,0,1) for w in gr.get((c[0]+i,c[1]+j,c[2]+l),())): gr.setdefault(c,[]).append(q); SZ.append(q)
SZ=cKDTree(np.array(SZ)); gz=rng.uniform(.84,1.14,SZ.n); TV=A["testa|v"][:A["testa|n"][0]]; TC=A["testa|c"]; ok=(TC.max(1)<.42)&(TC.max(1)>.03)&(TV[:,1]>-.66); TT=cKDTree(TV[ok]); TCo=TC[ok]; occ=[A["occhio_d"],A["occhio_s"]]; dico("texel",n); assert set(range(9))==set(np.unique(tipo)),"mancano pezzi nelle cotture"
def tinta(P):
    D,I=lar.query(P,k=4); w=1/(D+.004); L=(larc[I]*w[...,None]).sum(1)/w.sum(1)[:,None]; return L*.72+me*.28
def squama(P,K,CE,g,fascia,seme):
    """Colore e rilievo fine di una squama: K fuori dal solco, CE vicinanza al centro."""
    h=ss(.0,.9,CE); ma=.50*rum(P,.05)+.28*rum(P,.021,7)+.22*rum(P,.008,3); po=ss(.56,.74,.6*rum(P,.10,5,1)+.4*rum(P,.03,11,1)); L=tinta(P)
    c=L/me*(me*(1.04 if fascia else .94)*(1-h)[:,None]+(P93*.64+me*.36)*h[:,None])*(.60+.80*ma)[:,None]*(g*g)[:,None]
    c=mix(c,c*np.array([1.28,1.22,1.08])+lin(120,92,58)*.25,po*(.25+.75*h)*.8)
    gra=rum(P,.0042,2,1); por=ss(.70,.86,rum(P,.0062,4)); cre=ss(.035,.0,np.abs(fbm(P,.034,seme)-.5))*ss(.35,.6,rum(P,.09,8,1)); an=.5+.5*np.sin(CE*21+3*rum(P,.03,6)); orlo=ss(.35,.75,K)*ss(.55,.15,CE)
    c=c*(1+.16*(gra-.5)-.20*por-.26*cre*h+.07*(an-.5)*h)[:,None]; c=mix(c,c*1.22+lin(110,88,66)*.10,orlo*.55*ss(.35,.7,ma))
    so=P5*(.72+.5*rum(P,.03,2))[:,None]*np.array([.9,.9,.95]); so=mix(so,SABBIA*.42,ss(.52,.80,fbm(P,.12,14))*.34)
    H=.0006*gra+.0005*an*h-.0011*por-.0016*cre*h; ru=.80-.20*K*(.35+.65*h)+.10*(gra-.5)+.10*por; return mix(so,c,cl(K)),H*cl(K),ru
def lavora(ix):
    t=tipo[ix[0]]; P=pos[ix]; m=len(ix); C=np.zeros((m,3)); H=np.zeros(m); Ru=np.full(m,.7)
    if t in(1,2):
        nome=(["scudo_dietro"]+[f"fascia_{k}" for k in range(1,6)]+["scudo_davanti"])[ide[ix[0]]]; b=P0[ix]; og=OR[ix]; va=(b[:,3]>.5)&(og[:,0]>-1); Q=np.where(va[:,None],b[:,:3],P)
        if t==1:
            S=A[nome+"|semi"]; D,I=cKDTree(S[:,:3]).query(Q,k=2); e=(D[:,1]-D[:,0])/.0385; g=S[I[:,0],3]; orlo=np.where(va,np.minimum(og[:,0],og[:,2]),0); K=ss(.12,.36,e)*ss(.012,.024,orlo)+.55*(1-ss(.012,.026,orlo)); CE=(1-cl(D[:,0]/(.55*.0385)))*ss(.012,.026,orlo); C,H,Ru=squama(P,K,CE,g,False,I[:,0]%7)
        else:
            gs=A[nome+"|semi"]; s=np.where(va,og[:,1],0)/.060+.12*ide[ix]; i=np.floor(s).astype(int); bo=.060*np.minimum(s-i,1-(s-i)); bo=np.minimum(bo,np.where(va,np.minimum(og[:,0],og[:,2]),0)); K=ss(.001,.0085,bo)*ss(.0,.014,np.where(va,og[:,0],0)); C,H,Ru=squama(P,K,cl(bo/.028),gs[i],True,i%7)
    elif t==8: C=np.tile(P5*.95,(m,1))*(.7+.6*rum(P,.03))[:,None]; Ru[:]=.85
    elif t==3:
        q=par[ix,0]**.86*13; k=np.floor(q); fr=q-k; a=par[ix,1]*13+.5*(k%2); ce=1-np.abs((a%1)*2-1); K=ss(0,.11,fr)*ss(1,.95,fr); pl=ss(.02,.22,ce)*ss(.05,.3,fr); g=.88+.24*G[0].ravel()[((k*131+np.floor(a)%13)*977).astype(int)%G[0].size]; b=A["coda|c"]; D,I=CT.query(P,k=3); c=b[I].mean(1); lu=c.sum(1,keepdims=True); c=np.where(lu>.03,c,CM); gra=rum(P,.0042,2,1)
        c=CM*(.62+.42*(1-fr))[:,None]*(.72+.60*fbm(P,.03,3))[:,None]*g[:,None]; c=mix(c*.62,c,pl); C=mix(P5*np.ones((m,1)),c*(1+.16*(gra-.5))[:,None],K); H=.0016*pl*K+.0006*gra; Ru=.76-.14*K
    elif t==4: s=par[ix,0]; f=fbm(P,.010,4); st=.5+.5*np.sin(par[ix,1]*2*np.pi*9+4*rum(P,.02,2)); C=lin(164,136,104)*(.62+.42*ss(0,.5,s)+.45*(f-.5)+.10*(st-.5))[:,None]; C=mix(C,lin(74,54,42),ss(.16,.02,s)*.8); H=.0005*st+.0003*f; Ru=.46+.15*f
    elif t==5:
        D,I=PT[ide[ix[0]]].query(P,k=4); C=PC_[ide[ix[0]]][I].mean(1)*(.86+.28*rum(P,.009,3))[:,None]; H=.0007*rum(P,.005,2); Ru[:]=.62; C=mix(C,lin(60,38,34),ss(.10,.0,par[ix,0])*.7)
    elif t==6:
        e=occ[ide[ix[0]]]; gu=e[7:]/np.linalg.norm(e[7:]); d=(P-e[:3]); d/=np.linalg.norm(d,axis=1)[:,None]; an=np.degrees(np.arccos(cl(d@gu,-1,1))); ex=np.cross(gu,[0,0,1.]); ex/=np.linalg.norm(ex); ey=np.cross(ex,gu); te=np.arctan2(d@ey,d@ex); r1=lambda f,s:map_coordinates(G[1],np.stack([(np.cos(te)*f+s)%96,(np.sin(te)*f+s)%96,te*0+s]),order=1,mode="grid-wrap"); ra=.5+.45*(.6*r1(9,3)+.4*r1(24,9)-.5)
        C=np.tile(lin(236,231,222),(m,1))*(.96+.08*rum(P,.02))[:,None]; C=mix(C,lin(206,170,152),ss(48,72,an)*.55); ir=mix(np.tile(lin(112,60,28),(m,1)),lin(186,120,62),ss(.25,.75,ra)); ir=mix(ir,lin(200,140,76),ss(21,17,an)*.35); C=mix(C,ir,ss(27.4,26.4,an)); C=mix(C,lin(50,26,14),ss(27.2,26.4,an)*ss(23,26,an)); C=mix(C,np.array((.004,)*3),ss(15.5,14.8,an)); hi=gu+np.array((-.13,-.02,.17)); hi/=np.linalg.norm(hi); C=mix(C,np.array((1,1,1.)),ss(5.1,4.5,np.degrees(np.arccos(cl(d@hi,-1,1))))); Ru[:]=.08
    elif t==0:
        zb=A["zb"]; za=np.stack([np.interp(P[:,2],zb,A["zampe"][:,i]) for i in range(3)],1)*1.12; ax=np.abs(P[:,0]); kp=cl((.35-ax*1.6-np.maximum(0,.20-P[:,2])*3)/.10)*(np.abs(P[:,1])<.50); C=mix(za,A["pancia"]*.85+me*.36,kp); D,I=TT.query(P,k=10); w=1/(D+.006)**2; ct=(TCo[I]*w[...,None]).sum(1)/w.sum(1)[:,None]; kc=np.maximum(ss(.17,.02,D[:,0]),ss(-.36,-.46,P[:,1])*ss(.20,.30,P[:,2])*ss(.34,.24,ax)); C=mix(C,ct*.96,kc)
        D,I=SZ.query(P,k=2); e=(D[:,1]-D[:,0])/.040; z=ss(.36,.29,P[:,2])*ss(.045,.085,P[:,2])*ss(.10,.14,ax)*(1-kc); k=ss(.03,.24,e); C=C*(1-.42*z*(1-k)+.16*z*k*(1-cl(D[:,0]/.028)))[:,None]*(1+z*(gz[I[:,0]]-1))[:,None]
        gra=rum(P,.0045,2,1); por=ss(.68,.85,rum(P,.0068,4)); ru_=fbm(P*np.array([1,2.6,1.]),.040,12); C=C*(.82+.36*fbm(P,.05,6))[:,None]*(1+.14*(gra-.5)-.16*por)[:,None]; C=mix(C,SABBIA*.75,ss(.075,.0,P[:,2])*(.25+.35*fbm(P,.05,17))); H=.0034*z*k+.0007*gra-.0009*por+.0022*ru_*(1-z); Ru=.76-.08*z*k+.08*(gra-.5)
    elif t==7:
        C=np.array(TE[ix,:3]).astype(float); bu=TE[ix,3]<.5
        c0=np.abs(P-0); de=np.linalg.norm(np.c_[np.abs(P[:,0])-.158,P[:,1]+.625,P[:,2]-.705],axis=1); kb=np.maximum(np.maximum(ss(.050,.030,de),ss(.050,.032,np.linalg.norm(np.c_[np.abs(P[:,0])-.15,P[:,1]+.645,P[:,2]-.73],axis=1)))*.95,bu); kb=np.maximum(kb,.95*ss(.050,.028,np.linalg.norm(np.c_[np.abs(P[:,0])-.122,P[:,1]+.60,P[:,2]-.742],axis=1))); kb=np.maximum(kb,.97*ss(.046,.028,np.linalg.norm(np.c_[np.abs(P[:,0])-.125,P[:,1]+.625,P[:,2]-.690],axis=1))); kb=np.maximum(kb,ss(.58,.84,C[:,2]/(C[:,0]+1e-5))); D,I=TT2.query(P,k=40); C=mix(C,TC2[I].mean(1),kb)        # macchiette alla base delle orecchie e buchi: tinta di intorno
        naso=ss(1.9,2.8,C[:,0]/(C[:,1]+1e-4))*ss(-.93,-.98,P[:,1]); ore=ss(.73,.78,P[:,2])*ss(.12,.16,np.abs(P[:,0])); gra=rum(P,.0040,2,1); por=ss(.70,.92,rum(P,.0044,4)); C=C*(.93+.14*fbm(P,.03,6))[:,None]*(1+.13*(gra-.5)*(1-.5*ore)-.07*por*(1-ore)*(1-naso))[:,None]; vene=ss(.03,.0,np.abs(fbm(P*np.array([1,1,.45]),.045,31)-.5))*ore; C=mix(C,C*np.array([.86,.66,.64]),vene*.55); H=.0004*gra-.0003*por*(1-naso)+.0005*naso*rum(P,.004,9)+.0004*vene; Ru=.70-.24*naso-.06*ore+.08*(gra-.5)
    return ix,C.astype(np.float32),H.astype(np.float32),Ru.astype(np.float32)
P0=np.array(L_("p0")[M]); OR=np.array(L_("org")[M][:,:3]); TE=np.array(L_("tes")[M]); cc=A["coda|c"]; CM=cc[cc.sum(1)>np.percentile(cc.sum(1),60)].mean(0); CT=cKDTree(A["coda|v"][::4]); PT=[cKDTree(A[f"palpebra_{l}|v"]) for l in "ds"]; PC_=[A[f"palpebra_{l}|c"] for l in "ds"]
ok2=(TC.max(1)<.42)&(TC.max(1)>.04)&(TC[:,2]/(TC[:,0]+1e-6)<.60)&(np.linalg.norm(np.c_[np.abs(TV[:,0])-.15,TV[:,1]+.645,TV[:,2]-.73],axis=1)>.045)&(np.linalg.norm(np.c_[np.abs(TV[:,0])-.122,TV[:,1]+.60,TV[:,2]-.742],axis=1)>.040)&(np.linalg.norm(np.c_[np.abs(TV[:,0])-.125,TV[:,1]+.625,TV[:,2]-.690],axis=1)>.042); TT2=cKDTree(TV[ok2]); TC2=TC[ok2]; L=[]
for t in range(9):
    for i in np.unique(ide[tipo==t]): q=np.where((tipo==t)&(ide==i))[0]; L+=[q[a:a+200000] for a in range(0,len(q),200000)]
dico("lotti",len(L)); C=np.zeros((n,3),np.float32); H=np.zeros(n,np.float32); RU=np.zeros(n,np.float32)
with ThreadPoolExecutor(12) as ex:
    for ix,c,h,r in ex.map(lavora,L): C[ix]=c; H[ix]=h; RU[ix]=r
dico("pittura"); idx=distance_transform_edt(~M,return_distances=False,return_indices=True)
def riempi(v): a=np.zeros((R,R)+v.shape[1:],np.float32); a[M]=v; return a[idx[0],idx[1]]
srgb=lambda a:np.where(a<=.0031308,a*12.92,1.055*np.maximum(a,1e-6)**(1/2.4)-.055)
def salva(a,nome): Image.fromarray((cl(a)*255+.5).astype(np.uint8)[::-1]).save(T+nome,compress_level=3)
def colore(): salva(srgb(cl(riempi(C))),"T_Armadillo_BaseColor.png")
def orm(): salva(riempi(np.stack([.35+.65*ao,cl(RU),ao*0],1)),"T_Armadillo_ORM.png")
def pos_testa(): a=np.zeros((R,R,3),np.float32); a[M]=np.c_[np.abs(pos[:,0]),pos[:,1:]]; return a
def normali():
    h=riempi(H); Pf=riempi(pos); du=np.linalg.norm(np.roll(Pf,-1,1)-np.roll(Pf,1,1),axis=2); dv=np.linalg.norm(np.roll(Pf,-1,0)-np.roll(Pf,1,0),axis=2); md=np.median(du[M]); du=cl(du,md*.4,md*1.6); dv=cl(dv,md*.4,md*1.6); gx=(np.roll(h,-1,1)-np.roll(h,1,1))/du; gy=(np.roll(h,-1,0)-np.roll(h,1,0))/dv; nb=np.array(L_("nor")); ok=(nb[...,3]>.5)&(nb[...,2]>.52); bn=np.where(ok[...,None],nb[...,:3]*2-1,np.array([0,0,1.],np.float32)); bn[...,2]=np.maximum(bn[...,2],.2)
    te=np.zeros((R,R),bool); te[M]=tipo==7; pt=te[...,None]*pos_testa(); dd=np.minimum(np.linalg.norm(pt-np.array([.122,-.60,.70],np.float32),axis=2),np.linalg.norm(pt-np.array([.15,-.62,.72],np.float32),axis=2))
    k=np.where(te,ss(.80,.93,bn[...,2])*(1-.85*ss(.055,.030,dd)),1).astype(np.float32); bn[...,:2]*=k[...,None]; bn[...,2]=np.where(te,np.sqrt(np.maximum(1-bn[...,0]**2-bn[...,1]**2,.04)),bn[...,2])      # testa: via il rilievo preso per sbaglio dall'orecchio o dalla piega vicina
    nn=np.stack([bn[...,0]/bn[...,2]-cl(gx,-1.2,1.2),bn[...,1]/bn[...,2]-cl(gy,-1.2,1.2),np.ones((R,R),np.float32)],-1); nn/=np.linalg.norm(nn,axis=2)[...,None]; salva(riempi(nn[M])*.5+.5,"T_Armadillo_Normal_GL.png"); return float(md)
with ThreadPoolExecutor(3) as ex: a=ex.submit(colore); b=ex.submit(orm); c=ex.submit(normali); a.result(); b.result(); md=c.result()
for t in(1,2,3,0,7): q=tipo==t; print("tipo",t,"texel",int(q.sum()),"senza cottura",round(100*float((np.array(L_("nor")[M][:,3])[q]<.5).mean()),2),"%","colore medio",(C[q].mean(0)**(1/2.2)*255).round())
dico("FATTO",R)
