"""Il corpo mosso dal peso. Prima si decide dove e quando ogni zampa poggia sul terreno (appoggi nel mondo, fermi davvero), poi da chi regge il peso vengono bacino, spalle, altezza, beccheggio e testa, ognuno con la sua molla.
Vale per quattro, sei o otto zampe. Chiavi delle zampe: <fila><l|r>, per esempio al, br, 3l. Misure in unita' del modello, davanti -Y."""
import math, numpy as np, naturale as na
mj=lambda t:t*t*t*(t*(6*t-15)+10)
def appoggi(NC,DC,fasi,m,v,seme=1,jt=.030,jx=.05,jl=.012):
    """m falcate tutte un po' diverse. v = unita' al secondo. -> {zampa:[(da,a,avanti,fuori,alzata)]}, durata, strada"""
    r=np.random.default_rng(seme); A=v*DC*NC/60; o={}
    for z,fa in fasi.items():
        L=[]
        for k in range(m): c=(k+fa+DC/2)*NC; t=c+r.normal()*jt*NC*.5; d=DC*NC*(1+r.normal()*.04); L.append((t-d/2,t+d/2,v*c/60+r.normal()*jx*A*.5,r.normal()*jl*.5,1+r.normal()*.14))
        o[z]=L
    return o,m*NC,v*m*NC/60
def giro_intero(L,T,D): return [(a+k*T,b+k*T,x+k*D,*q) for k in(-1,0,1) for a,b,x,*q in L]
def zampe(AP,s,N,alza,rul=0,pun=0,vie={}):
    """AP: appoggi per zampa (con quelli prima e dopo). s: strada del corpo [N+1]. vie: {(zampa,indice del volo):funzione(u)->(avanti,fuori,su)} per un gesto in aria. -> G {zampa:[N+1,5] fuori,y,z,punta,rullata}, carico {zampa:[N+1]}, passo {zampa:[N+1]} posizione rispetto al corpo"""
    G={};W={};Y={}
    for z,L in AP.items():
        al=alza[z[0]] if isinstance(alza,dict) else alza; pu=pun[z[0]] if isinstance(pun,dict) else pun; ru=rul[z[0]] if isinstance(rul,dict) else rul; L=sorted(L); g=np.zeros((N+1,5)); w=np.zeros(N+1)
        for f in range(N+1):
            i=next((j for j,c in enumerate(L) if f<=c[1]),len(L)-1); c=L[i]
            if f>=c[0] or i==0:
                u=(f-c[0])/max(1,c[1]-c[0]); x,la,h=c[2],c[3],0.; r_=ru*na_dolce(.34*min(34,c[1]-c[0]),0,c[1]-f)**1.4; p=0.; w[f]=na_dolce(0,min(.25,6/max(1,c[1]-c[0])),u)*na_dolce(1,1-min(.25,6/max(1,c[1]-c[0])),u)
            else:
                b=L[i-1]; u=(f-b[1])/max(1,c[0]-b[1]); e=mj(u)*.55+.45*(3*u*u-2*u**3); x=b[2]+(c[2]-b[2])*e+(c[2]-b[2])*.05*math.sin(math.pi*u)*u*u*2; la=b[3]+(c[3]-b[3])*e+.010*math.sin(math.pi*u); h=al*c[4]*math.sin(math.pi*u**.82)**1.25; r_=ru*(1-na_dolce(0,.4,u)); p=pu*math.sin(math.pi*u**.75)
                if (z,i-1) in vie: q=vie[(z,i-1)](u); x+=q[0]; la+=q[1]; h+=q[2]
            g[f]=(la,-(x-s[f]),h,p,r_)
        G[z]=g; W[z]=w; Y[z]=g[:,1]
    return G,W,Y
def na_dolce(a,b,x): q=max(0.,min(1.,(x-a)/(b-a))); return q*q*(3-2*q)
def dal_peso(W,Y,K,ciclo,righe=("a","b")):
    """Chi regge il peso -> canali del corpo. K: guadagni px roll yaw z nod coda, passo (mezza falcata), lungo (distanza fra le file), hz (falcate al secondo), volo (True = trotto: scende quando carica)."""
    a,b=righe; g=lambda k,d=0.:K.get(k,d); e=1e-3; A=g("passo",.1); hz=g("hz",1.2); m=lambda k:1/(1+0*k); wl,wr,bl,br=W[a+"l"],W[a+"r"],W[b+"l"],W[b+"r"]; so=wl+wr+bl+br+e
    lato=((wl+bl)-(wr+br))/np.maximum(so,1.); af=(wl-wr); ah=(bl-br); c=lambda y:1-np.clip(y/A,-1.2,1.2)**2
    def alt(p,q,yp,yq): t=p+q; return ((p*c(yp)+q*c(yq))/np.maximum(t,1e-2)*np.clip(t,0,1) if not g("volo",0) else -(p*c(yp)+q*c(yq)))
    zf,zb=alt(wl,wr,Y[a+"l"],Y[a+"r"]),alt(bl,br,Y[b+"l"],Y[b+"r"]); M=na.molla; f=lambda x,h,z=.7:M(x,max(h*hz,h),z,ciclo)
    zf,zb=f(zf,4.2,.75),f(zb,4.2,.75); zf=zf-zf.mean(); zb=zb-zb.mean(); ys=lambda l,r:np.clip((Y[l]-Y[r])/(2*A),-1.3,1.3)
    yb,ya=f(ys(b+"l",b+"r"),3.4),f(ys(a+"l",a+"r"),3.); rb,ra=f(-ah,3.2,.6),f(-af,3.,.6); C={}
    C["px"]=g("px")*f(lato,2.4,.75); C["pz"]=g("z")*(zf+zb)/2; C["pitch"]=np.degrees(g("z")*(zb-zf)/g("lungo",.5))*g("becc",1.); C["yaw"]=g("yaw")*yb; C["roll"]=g("roll")*rb; C["lato"]=g("yaw")*(ya*g("spalle",1.)-yb); C["torce"]=g("roll")*(ra*g("spalle",1.)-rb)
    te=C["pitch"]; C["gira"]=-.85*f(C["yaw"]+C["lato"],2.6,.6); C["hr"]=-.6*f(C["roll"]+C["torce"],2.6,.6); C["giu"]=-.7*te+g("nod")*f(-zf,1.7,.5); C["pancia"]=g("pancia")*np.clip(f(C["pz"],2.2,.28)-C["pz"],-.03,.03)
    C["arco"]=g("arco")*f(zb-zf,2.6,.5); return C
def dietro(x,hz,z,ciclo): return x-na.molla(x,hz,z,ciclo)
def somma(*C):
    o={}
    for c in C:
        for k,v in c.items(): o[k]=o.get(k,0)+np.asarray(v,float)
    return o
def bersagli(N,ciclo,**V):
    """nome=(hz, smorzamento, [(fotogramma,valore)...]): il bersaglio salta, la molla lo insegue."""
    return {k:na.molla(na.salti(L,N)[:,0],h,z,ciclo) for k,(h,z,L) in V.items()}
def quadri(C,N): return [{k:float(v[f]) if np.ndim(v) else float(v) for k,v in C.items()} for f in range(N+1)]
def partenza(AP,T,D,v,N,t1,t2,al_minimo=.02,volo=15):
    """Da fermo al ciclo: il corpo accelera fra t1 e t2; ogni zampa fa il primo passo dove il ciclo la vuole. -> appoggi, strada, velocita'"""
    vel=np.array([v*mj(min(1,max(0,(f-t1)/(t2-t1)))) for f in range(N+1)]); s=np.r_[0,np.cumsum((vel[1:]+vel[:-1])/2)/60]; S=s[-1]; o={}
    for z,L in AP.items():
        Q=[(a+N,b+N,x+S,*q) for a,b,x,*q in giro_intero(L,T,D)]; Q=[c for c in sorted(Q) if c[0]>=t1-4+volo and c[2]>al_minimo and c[0]<N+T]; pr=Q[0]; vo=max(8,min(volo,pr[0]-2)); o[z]=[(-999,pr[0]-vo,0.,0.,1.)]+Q
    return o,s,vel
def arresto(AP,T,D,v,N,t1,t2,volo=15,scala={}):
    """Dal ciclo a fermo: rallenta fra t1 e t2 e chiude i passi con le zampe sotto il corpo."""
    vel=np.array([v*(1-mj(min(1,max(0,(f-t1)/(t2-t1))))) for f in range(N+1)]); s=np.r_[0,np.cumsum((vel[1:]+vel[:-1])/2)/60]; S=s[-1]; o={}; ord_=[]
    for z,L in AP.items():
        Q=[c for c in sorted(giro_intero(L,T,D)) if c[1]>-T and c[0]<t2 and c[2]<S-.03]; u=Q[-1]; o[z]=Q; ord_.append((u[1],z))
    ul=t1
    for off,z in sorted(ord_): u=o[z][-1]; a=max(off,ul+3,u[0]+4); a=min(a,N-volo-10); ul=a; o[z][-1]=(u[0],a,*u[2:]); o[z].append((a+volo,N+999,S,0.,.8))
    return o,s,vel
# ---- sei e otto zampe: corrono e si fermano. I passi seguono la strada, non l'orologio
def strada(vel,D):
    """Andatura [N+1] (forma libera, ciclica) -> velocita' in unita' al secondo che copre D, e strada percorsa."""
    v=np.asarray(vel,float); a=(v[1:]+v[:-1])/2; k=D/(a.sum()/60); return v*k,np.r_[0,np.cumsum(a*k)/60]
def appoggi_strada(s,L,DC,fasi,volo=7,ciclo=True,seme=1,jx=.05,jl=.01):
    """Una zampa si stacca quando il corpo l'ha superata e torna giu' in fretta anche se il corpo si ferma. L = strada di una falcata."""
    N=len(s)-1; D=s[-1]; r=np.random.default_rng(seme); m=int(round(D/L)); T=np.arange(-N,2*N+1); E=np.r_[s[:-1]-D,s[:-1],s+D] if ciclo else np.r_[np.full(N,s[0]),s[:-1],np.full(N+1,s[-1])]; E=E+np.linspace(0,1e-6,len(E)); q=lambda x:float(np.interp(x,E,T,left=-9e3,right=9e3)); o={}
    for z,fa in fasi.items():
        jj=r.normal(size=(m,3)); c=[]
        for k in range(-m-1,2*m+2):
            j=jj[k%m]; x0=(k+fa)*L; giu=q(x0); prima=q(x0-L+DC*L); su=q(x0+DC*L); giu=min(giu,prima+volo) if prima>-9e3 else giu; c.append((giu,max(su,giu+2),x0+DC*L/2+j[0]*jx*L*DC,j[1]*jl,1+j[2]*.15))
        o[z]=[a for a in c if a[1]>-N*.6 and a[0]<N*1.6]
    return o
def da_molte(W,Y,ciclo,A,hz=5.):
    """Dondolio del corpo dalle zampe che reggono: roll e yaw fra -1 e 1 circa."""
    l=[z for z in W if z[-1]=="l"]; r=[z for z in W if z[-1]=="r"]; n=len(l); f=lambda x:na.molla(x,hz,.6,ciclo); return f(sum(W[z] for z in r)/n-sum(W[z] for z in l)/n),f((sum(W[z]*Y[z] for z in l)-sum(W[z]*Y[z] for z in r))/n/A),f(sum(W.values())/(2*n))
def spinta(v,ciclo,hz=2.5): return na.molla(np.gradient(na.molla(v,6,1.,ciclo))*60,hz,.45,ciclo)
def stacca(fn,N,R,norma=(0,5.,.7)):
    """Una posa a tappe -> canali che non partono insieme. R: {canale:(anticipo in fotogrammi, hz, smorzamento)}."""
    ks=set().union(*[fn(f).keys() for f in range(0,N+1,2)]); o={}
    for k in ks: a,h,z=R.get(k,norma); d=z/(math.pi*h)*60; o[k]=na.molla(np.array([fn(min(N,max(0,f+d+a))).get(k,0) for f in range(N+1)]),h,z)
    return o
