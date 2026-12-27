"""Corpo e corazza della A (blocco.npz) con muso, orecchie e texture della C (c.npz): scelta dell'utente del 2026-12-26. Scrive unito.npz e texture/c_colore.png.
Testa: geometria e texture della C. Corpo: tinte della C sfumate, piu' solchi e squame dorate con i suoi stessi contrasti, sulle squame vere della A.
uv run --no-project --with numpy --with scipy --with pillow python unisci.py"""
import numpy as np, os
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.ndimage import map_coordinates
from PIL import Image
cl=np.clip; ss=lambda a,b,x:(lambda q:q*q*(3-2*q))(cl((x-a)/(b-a),0,1)); rng=np.random.default_rng(3); G=[rng.random((64,64,64)) for _ in range(2)]
rum=lambda P,c,s=0,k=0:map_coordinates(G[k],((P/c+s)%64).T,order=1,mode="grid-wrap"); mix=lambda a,b,k:a*(1-k[:,None])+b*k[:,None]; lin=lambda r,g,b:(np.array((r,g,b))/255)**2.2
C=np.load("c.npz"); px=C["px"]; R=px.shape[0]; os.makedirs("texture",exist_ok=True); print("colore C: min",px.min(),"max",px.max(),"medio",px.mean((0,1)).round(3))
f0=C["f"]; uv=C["uv"].reshape(-1,3,2); u,inv=np.unique(np.round(C["v"],5),axis=0,return_inverse=True); f=inv.ravel()[f0]; v=u
tex=lambda q:np.stack([map_coordinates(px[...,i],[cl(q[:,1]*R-.5,0,R-1),cl(q[:,0]*R-.5,0,R-1)],order=1) for i in range(3)],1)
cv=np.zeros((len(v),3)); n=np.zeros(len(v)); cc=tex(uv.reshape(-1,2)); np.add.at(cv,f.ravel(),cc); np.add.at(n,f.ravel(),1); cv/=n[:,None]+1e-9; cv=np.where(cv<=.04045,cv/12.92,((cv+.055)/1.055)**2.4)   # pixel in sRGB -> luce
# --- testa della C
x,y,z=v.T; T_=-.523
m=((y<T_)&((z<.62)|(np.abs(x)<.30)))|((z>.66)&(y<-.485)&(np.abs(x)>.10)&(np.abs(x)<.32)&(y<-.485-.25*np.maximum(0,z-.78)*0)); m&=~((np.abs(x)>.205)&(z<.62)); fm=m[f].all(1); F=f[fm]; U=uv[fm]
g=connected_components(coo_matrix((np.ones(len(F)*2),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),shape=(len(v),)*2),directed=False)[1]; s=g[v[:,1].argmin()]; k=g[F[:,0]]==s; F=F[k]; U=U[k]; ce_=v[F].mean(1); sch=(ce_[:,1]>-.545)&(ce_[:,2]>.60)&(ce_[:,2]<.76)&(np.abs(ce_[:,0])<.165); F=F[~sch]; U=U[~sch]; g=connected_components(coo_matrix((np.ones(len(F)*2),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),shape=(len(v),)*2),directed=False)[1]; k=g[F[:,0]]==g[v[:,1].argmin()]; F=F[k]; U=U[k]; print("testa: triangoli",len(F))
E=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]); EU=np.concatenate([U[:,[0,1]],U[:,[1,2]],U[:,[2,0]]]); ch=np.sort(E,1); _,i,c=np.unique(ch,axis=0,return_index=True,return_counts=True); b=i[c==1]; B=E[b]; BU=EU[b]; q=np.unique(B); q_=q[v[q,2]<.5]; print("bordo: spigoli",len(B),"y",v[q,1].min().round(3),v[q,1].max().round(3),"x",np.abs(v[q,0]).max().round(3),"z",v[q,2].min().round(3),v[q,2].max().round(3))
o=np.unique(F); nu=np.full(len(v),-1); nu[o]=np.arange(len(o)); V=v[o]; nb=np.full(len(v),-1); nb[q]=len(o)+np.arange(len(q)); W=v[q].copy(); ce=np.array((0,0,.50)); W[:,0]*=.90; W[:,2]=.50+(W[:,2]-.50)*.88; al=v[q,2]>.70; W[al]=v[q][al]; W[:,1]=np.where(al,W[:,1]+.012,np.maximum(W[:,1],T_)+.10); V=np.concatenate([V,W]); a,b_=B.T
F2=np.concatenate([np.stack([nu[b_],nu[a],nb[a]],1),np.stack([nu[b_],nb[a],nb[b_]],1)]); U2=np.concatenate([np.stack([BU[:,1],BU[:,0],BU[:,0]],1),np.stack([BU[:,1],BU[:,0],BU[:,1]],1)])
# ciuffetti a punta alla base delle orecchie: lisciati
ed=np.unique(np.sort(np.concatenate([nu[F][:,[0,1]],nu[F][:,[1,2]],nu[F][:,[2,0]]]),1),axis=0); vo=V[:len(o)]; g_=np.bincount(ed.ravel(),minlength=len(o)); pz=np.maximum(ss(.050,.028,np.linalg.norm(vo-(-.15,-.645,.73),axis=1)),ss(.050,.028,np.linalg.norm(vo-(.15,-.645,.73),axis=1)))
for _ in range(60): sm=np.zeros_like(vo); np.add.at(sm,ed[:,0],vo[ed[:,1]]); np.add.at(sm,ed[:,1],vo[ed[:,0]]); vo=vo+(sm/g_[:,None]-vo)*(.5*pz)[:,None]
V[:len(o)]=vo; print("ciuffetti: punti lisciati",int((pz>.5).sum()))
O={"testa|n":np.array([len(o),len(F)]),"testa|bordo":nu[q],"testa|c":cv[o],"testa|v":V,"testa|f":np.concatenate([nu[F],F2]),"testa|uv":np.concatenate([U,U2])}
# --- occhi: sfera appoggiata a quella della C
for s_,l in((-1,"d"),(1,"s")):
    w=(cv.min(1)>.45)&(x*s_>.06)&(x*s_<.20)&(np.abs(y+.74)<.07)&(np.abs(z-.545)<.07); p=v[w]; A=np.c_[2*p,np.ones(len(p))]; r=np.linalg.lstsq(A,(p**2).sum(1),rcond=None)[0]; c_=r[:3]; ra=np.sqrt(r[3]+c_@c_); ir=(np.linalg.norm(v-c_,axis=1)<ra*1.12)&(cv.max(1)<.05)&(v[:,0]*s_>c_[0]*s_-.02)&(np.linalg.norm(v-p.mean(0),axis=1)<.045); d=(v[ir]-c_).mean(0) if ir.any() else np.zeros(3); print("occhio",l,"punti",w.sum(),"centro",c_.round(3),"raggio",ra.round(4),"scarto",np.abs(np.linalg.norm(p-c_,axis=1)-ra).max().round(4),"iride",ir.sum(),(d/(np.linalg.norm(d)+1e-9)).round(2)); O["occhio_"+l]=np.r_[c_,ra,p.mean(0),d]
    # palpebra: bordo misurato sulla testa (dove la pelle esce dalla sfera), lisciato
    ap=p.mean(0)-c_; ap/=np.linalg.norm(ap); su=np.array((0,0,1.))-ap*ap[2]; su/=np.linalg.norm(su); la=np.cross(ap,su); th_=v[np.unique(F)]; q=th_-c_; di=np.linalg.norm(q,axis=1); q=q/di[:,None]; an=np.arccos(cl(q@ap,-1,1)); az=np.arctan2(q@su,q@la); fu=(di>ra+.0022)&(di<ra+.03)&(an<np.radians(95)); zz=np.linspace(-np.pi,np.pi,48,endpoint=False); bo=np.array([np.percentile(an[fu&(np.abs((az-a_+np.pi)%(2*np.pi)-np.pi)<.16)],3) if (fu&(np.abs((az-a_+np.pi)%(2*np.pi)-np.pi)<.16)).sum()>3 else np.nan for a_ in zz]); bo=np.where(np.isnan(bo),np.nanmedian(bo),bo); Fo=np.fft.rfft(bo); Fo[4:]=0; print("  apertura gradi",np.degrees(np.fft.irfft(Fo,48))[::6].round())
    M_=192; a_=np.linspace(-np.pi,np.pi,M_,endpoint=False); bb=np.interp(a_,np.r_[zz,np.pi],np.r_[np.fft.irfft(Fo,48),np.fft.irfft(Fo,48)[0]])-np.radians(1.5); t=np.linspace(0,1,28)[:,None]; th=bb+np.radians(24)*t; rr=ra+.0004+.0062*np.sqrt(cl(1-(1-cl(t/.22,0,1))**2,0,1))-.013*ss(.30,1,t); PP=c_+rr[...,None]*(ap*np.cos(th)[...,None]+(la*np.cos(a_)[None,:,None]+su*np.sin(a_)[None,:,None])*np.sin(th)[...,None])
    qv=V-c_; dv=np.linalg.norm(qv,axis=1); uv_=qv/dv[:,None]; av=np.arccos(cl(uv_@ap,-1,1)); zv=np.arctan2(uv_@su,uv_@la); den=(dv<ra+.010)&(dv>ra*.5)&(av<np.interp(zv,a_,bb)+np.radians(5)); V[den]=c_+uv_[den]*(ra-.008); print("  pelle dietro l'occhio: punti",den.sum())
    i_,j_=np.meshgrid(np.arange(27),np.arange(M_),indexing="ij"); j2=(j_+1)%M_; O["palpebra_"+l+"|v"]=PP.reshape(-1,3).astype(np.float32); O["palpebra_"+l+"|f"]=np.stack([i_*M_+j_,i_*M_+j2,(i_+1)*M_+j2,(i_+1)*M_+j_],-1).reshape(-1,4).astype(np.int32)
    vt_=np.unique(F); ok=(cv[vt_].max(1)<.42)&(cv[vt_].max(1)>.05)&(di>ra+.004); tr=cKDTree(v[vt_][ok]); Do,Io=tr.query(PP.reshape(-1,3),k=24); O["palpebra_"+l+"|c"]=(cv[vt_][ok][Io].mean(1)*np.repeat(.62+.38*ss(0,.35,t[:,0]),M_)[:,None]).astype(np.float32)
# --- tinte della C, sfumate per non portarsi dietro strisce e chiazze
A=np.load("blocco.npz"); gu=(y>-.56)&(z>.24)&~((y>.70)&(z<.47))&~((np.abs(x)<.30)&(z<.36)); vg,cg=v[gu],cv[gu]; t=cKDTree(vg); D,I=t.query(vg,k=260,workers=-1); w=np.exp(-(D/.055)**2); lar=(cg[I]*w[...,None]).sum(1)/w.sum(1)[:,None]
sp=vg*np.array([-1,1,1]); lar=.5*lar+.5*lar[t.query(sp,workers=-1)[1]]
fi=(np.abs(vg[:,0])>.36)&(vg[:,2]>.32)&(vg[:,2]<.62); P5,P50,P93=[np.percentile(cg[fi],p,axis=0) for p in(6,50,93)]; me=cg[fi].mean(0); print("fianchi C: solco",(P5**(1/2.2)*255).round(),"medio",(me**(1/2.2)*255).round(),"squama",(P93**(1/2.2)*255).round())
for nome in [k[:-2] for k in A.files if k.endswith("|v")]:
    if nome.split("_")[0] in("testa","naso","occhio","palpebra","orecchio"): continue
    p=A[nome+"|v"].astype(float); O[nome+"|v"]=A[nome+"|v"]; O[nome+"|f"]=A[nome+"|f"]
    if nome.startswith(("scudo","fascia")):
        qq=A[nome+"|q"]; K,CE,g=qq.T; D,I=t.query(p,k=4,workers=-1); w=1/(D+.004); L=(lar[I]*w[...,None]).sum(1)/w.sum(1)[:,None]; L=L*.72+me*.28
        fa=nome.startswith("fascia"); h=ss(.0,.9,CE); ma=.55*rum(p,.05)+.30*rum(p,.021,7)+.15*rum(p,.009,3); po=ss(.56,.74,.6*rum(p,.10,5,1)+.4*rum(p,.03,11,1)); sq=L/me*(me*(1.02 if fa else .92)*(1-h)[:,None]+(P93*.62+me*.38)*h[:,None])*(.62+.76*ma)[:,None]*(g*g)[:,None]
        sq=mix(sq,sq*np.array([1.28,1.22,1.08])+lin(120,92,58)*.25,po*(.25+.75*h)*.8); so=P5*(.75+.5*rum(p,.03,2))[:,None]*np.array([.9,.9,.95]); co=mix(so,sq,cl(K,0,1)); co[K<0]=P5*.8
    elif nome=="coda":
        K,CE,_=A[nome+"|q"].T; ct=(y>.72)&(z<.47)&(x>.02); vt=v[ct].copy(); yb=np.linspace(.72,1.12,12); cx=np.interp(vt[:,1],yb,[np.median(vt[np.abs(vt[:,1]-q)<.04][:,0]) if (np.abs(vt[:,1]-q)<.04).any() else 0 for q in yb]); vt[:,0]-=cx; tt=cKDTree(vt); D,I=tt.query(vt,k=60); lt=cv[ct][I].mean(1); L=lt[tt.query(p)[1]]; print("coda C",(L.mean(0)**(1/2.2)*255).round()); co=mix(P5*np.ones((len(p),1)),L*(1.0+.55*CE)[:,None]*(.65+.8*rum(p,.03))[:,None],cl(K,0,1))
    elif nome.startswith("unghia"): co=lin(168,138,104)*(A[nome+"|c"]/A[nome+"|c"].max(0))*(.8+.35*rum(p,.02))[:,None]
    else: co=np.zeros_like(p)
    for s_ in("p0","o","dim","semi","q"):
        if nome+"|"+s_ in A.files: O[nome+"|"+s_]=A[nome+"|"+s_]
    O[nome+"|c"]=cl(co,0,1).astype(np.float32)
za=(z<.24)&(y<.70); zb=np.linspace(0,.30,13); O["collo"]=np.median(cv[q_],0); O["zampe"]=np.stack([cv[(np.abs(z-q)<.018)&(y<.70)&(np.abs(x)>.10)].mean(0) for q in zb]); pa=(np.abs(x)<.12)&(z<.30)&(np.abs(y)<.35); O["pancia"]=cv[pa].mean(0); O["solco"]=P5; O["squama"]=P93; O["medio"]=me; O["lar_p"]=vg; O["lar_c"]=lar; O["zb"]=zb; print("zampe C",(O["zampe"][[1,5,9]]**(1/2.2)*255).round().tolist(),"pancia",(O["pancia"]**(1/2.2)*255).round())
Image.fromarray((cl(px,0,1)*255+.5).astype(np.uint8)[::-1]).save("texture/c_colore.png"); np.savez("unito.npz",**O); print("FATTO")
