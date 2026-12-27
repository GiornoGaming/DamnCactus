"""Cio' che rende vivo un movimento: molle (ogni parte arriva con il suo ritardo e assesta), pendoli (lanterne, barattoli, stoffa), rumore lento che non si ripete a vista, tappe con partenza e arrivo dolci.
Tutto lavora su serie intere [fotogrammi, canali] a 60 fps; con ciclo=True la fine si attacca all'inizio."""
import math, numpy as np
FPS=60
def tappe(K,N):
    """K: [(fotogramma, valore o vettore)] -> [N+1, k]; tra due tappe il moto e' a strappo minimo, come un arto vero."""
    T=[k[0] for k in K]; V=np.array([np.atleast_1d(k[1]) for k in K],float); f=np.arange(N+1); i=np.clip(np.searchsorted(T,f,side="right")-1,0,len(K)-2); a=np.array(T)[i]; b=np.array(T)[i+1]; t=np.clip((f-a)/(b-a),0,1)[:,None]; s=t*t*t*(t*(6*t-15)+10); return V[i]*(1-s)+V[i+1]*s
def salti(K,N):
    """Bersagli che cambiano di colpo: la morbidezza la mette la molla."""
    T=[k[0] for k in K]; V=np.array([np.atleast_1d(k[1]) for k in K],float); return V[np.clip(np.searchsorted(T,np.arange(N+1),side="right")-1,0,len(K)-1)]
def molla(x,hz,z=.8,ciclo=False,sotto=4):
    """Insegue x con frequenza hz e smorzamento z (1 = nessun rimbalzo). hz puo' essere un numero per canale."""
    x=np.asarray(x,float); uno=x.ndim==1; x=x[:,None] if uno else x; w=2*math.pi*np.asarray(hz,float); n=len(x)-1 if ciclo else len(x); y=x[0].copy(); v=np.zeros_like(y); d=1/FPS/sotto; o=np.empty_like(x)
    for g in range(5 if ciclo else 1):
        for f in range(n):
            a=x[f-1] if (ciclo or f) else x[0]
            for s in range(sotto): q=a+(x[f]-a)*(s+1)/sotto; v+=(w*w*(q-y)-2*z*w*v)*d; y=y+v*d
            o[f]=y
    if ciclo: o[-1]=o[0]
    return o[:,0] if uno else o
def acc(p,ciclo=False):
    """Accelerazione di una traiettoria [N+1,k]."""
    q=np.vstack([p[-2:-1],p,p[1:2]]) if ciclo else np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); return (q[2:]-2*q[1:-1]+q[:-2])*FPS*FPS
def pendolo(p,lungo,z=.06,ciclo=False,g=9.81,sotto=6,giri=8):
    """Punto d'appoggio p [N+1,3] -> angoli (attorno a X, attorno a Y) in gradi di un peso appeso a distanza lungo."""
    A=acc(p,ciclo); w2=g/lungo; w=math.sqrt(w2); th=np.zeros(2); v=np.zeros(2); o=np.zeros((len(p),2)); n=len(p)-1 if ciclo else len(p); d=1/FPS/sotto
    for h in range(giri if ciclo else 1):
        for f in range(n):
            e=np.array([-A[f,1],A[f,0]])/lungo
            for s in range(sotto): v+=(-w2*np.sin(th)-2*z*w*v+e*np.cos(th))*d; th=th+v*d
            o[f]=th
    if ciclo: o[-1]=o[0]
    return np.degrees(o)
def rumore(N,hz,seme,canali=1,ciclo=True):
    """Ondeggiare irregolare fra -1 e 1 circa, fino a hz al secondo; con ciclo=True torna uguale dopo N fotogrammi."""
    r=np.random.default_rng(seme); L=N if ciclo else N*1.37+97; m=max(1,int(hz*L/FPS)); k=np.arange(1,m+1); a=r.normal(size=(canali,m))*(1/np.sqrt(k)); ph=r.uniform(0,2*math.pi,(canali,m)); t=np.arange(N+1)/L; y=(a[:,:,None]*np.sin(2*math.pi*k[None,:,None]*t+ph[:,:,None])).sum(1); return (y/np.maximum(1e-9,y.std(1,keepdims=True))*.55).T
def respiro(N,quanti,seme=1):
    """Respiri tutti un po' diversi: entra in fretta, esce piano, piccola pausa. Da 0 a 1; ciclico."""
    r=np.random.default_rng(seme); d=r.uniform(.85,1.18,quanti); T=np.r_[0,np.cumsum(d)/d.sum()*N]; amp=r.uniform(.8,1.1,quanti); f=np.arange(N+1); y=np.zeros(N+1)
    for a,b,k in zip(T[:-1],T[1:],amp): u=(f-a)/(b-a); w=(u>=0)&(u<=1); y=np.where(w,k*np.where(u<.4,.5-.5*np.cos(np.pi*u/.4),np.where(u<.88,.5+.5*np.cos(np.pi*(u-.4)/.48),0)),y)
    return y
def incolla(serie,sfuma):
    """Attacca piu' serie [n,...] sovrapponendo sfuma fotogrammi; somma pesata, da rimettere in forma se sono rotazioni."""
    o=serie[0]
    for s in serie[1:]: t=np.linspace(0,1,sfuma).reshape(-1,*[1]*(s.ndim-1)); t=t*t*(3-2*t); o=np.concatenate([o[:-sfuma],o[-sfuma:]*(1-t)+s[:sfuma]*t,s[sfuma:]])
    return o
def raddrizza(R):
    """Rotazioni quasi giuste [...,3,3] -> le rotazioni piu' vicine."""
    u,_,v=np.linalg.svd(R); d=np.sign(np.linalg.det(u@v)); u[...,:,2]*=d[...,None]; return u@v
def filo(K,N):
    """K: [(fotogramma, vettore)] -> [N+1,k]; passa per i punti senza fermarsi in ognuno (curva monotona a tratti, si ferma solo dove il verso cambia o il punto e' ripetuto): cosi' un braccio fa un arco solo."""
    T=np.array([k[0] for k in K],float); V=np.array([np.atleast_1d(k[1]) for k in K],float); h=np.diff(T)[:,None]; d=np.diff(V,axis=0)/h; m=np.zeros_like(V); a,b=d[:-1],d[1:]; w1=2*h[1:]+h[:-1]; w2=h[1:]+2*h[:-1]; ok=a*b>0; m[1:-1]=np.where(ok,(w1+w2)/(w1/np.where(ok,a,1)+w2/np.where(ok,b,1)),0)
    f=np.arange(N+1); i=np.clip(np.searchsorted(T,f,side="right")-1,0,len(T)-2); t=np.clip((f-T[i])/(T[i+1]-T[i]),0,1)[:,None]; H=h[i]; return (2*t**3-3*t*t+1)*V[i]+(t**3-2*t*t+t)*H*m[i]+(3*t*t-2*t**3)*V[i+1]+(t**3-t*t)*H*m[i+1]
