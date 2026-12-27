"""Picchio rifinito. Pelle unica (corpo, cosce, spalle, base della coda, ciuffo) da un campo di distanze fuso e convertito in mesh;
occhi, becco, piume, zampe a parte. Misure da picchio_tavola_fronte_it02.png (1 unita' = 1000 px a 1932), profilo da gioco_avanzato_it02.png.
Davanti -Y, sinistra del picchio +X. Nel Blender aperto: exec(open(...).read())."""
import bpy, math, random, numpy as np
from mathutils import Vector, noise
random.seed(4); rng=np.random.default_rng(4)
BASSA=globals().get("BASSA",False)                                        # True: pezzi leggeri con i parametri per UV e pittura (leggero.py)
qt=lambda alta,bassa:bassa if BASSA else alta
DENTI=0. if BASSA else 1.                                                  # nella leggera i confini di colore li fanno i fili dipinti (dipingi_picchio.py)
SCURO=(.021,.021,.033); CREMA=(.74,.665,.53); ROSSO=(.56,.010,.010); GRIGIO=(.13,.14,.165); ZAMPE=(.12,.115,.13); GIALLO=(.88,.76,.36); NERO=(.003,.003,.004)
COL=bpy.data.collections.get("Picchio") or bpy.data.collections.new("Picchio")
if COL.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(COL)
for o in list(COL.objects):
    m=o.data; bpy.data.objects.remove(o,do_unlink=True); bpy.data.meshes.remove(m)
# ---------- materiali: colore dai vertici, filo delle piume dall'attributo "Filo" (x,y = di traverso, z = lungo)
def materiale(nome,ruv,rilievo,varia,scala=95,lungo=.09):
    m=bpy.data.materials.get(nome) or bpy.data.materials.new(nome); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; L=t.links.new
    out=N("ShaderNodeOutputMaterial"); b=N("ShaderNodeBsdfPrincipled"); L(b.outputs[0],out.inputs[0]); b.inputs["Roughness"].default_value=ruv
    c=N("ShaderNodeVertexColor"); c.layer_name="Col"
    if not rilievo: L(c.outputs[0],b.inputs["Base Color"]); return m
    a=N("ShaderNodeAttribute"); a.attribute_name="Filo"; mp=N("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(1,1,lungo); L(a.outputs["Vector"],mp.inputs["Vector"])
    n=N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=scala; n.inputs["Detail"].default_value=4; L(mp.outputs[0],n.inputs["Vector"])
    r=N("ShaderNodeMapRange"); r.inputs["From Min"].default_value=.3; r.inputs["From Max"].default_value=.7; r.inputs["To Min"].default_value=1-varia; r.inputs["To Max"].default_value=1+varia; L(n.outputs[0],r.inputs["Value"])
    v=N("ShaderNodeVectorMath"); v.operation="SCALE"; L(c.outputs[0],v.inputs[0]); L(r.outputs[0],v.inputs["Scale"]); L(v.outputs[0],b.inputs["Base Color"])
    bu=N("ShaderNodeBump"); bu.inputs["Strength"].default_value=rilievo; bu.inputs["Distance"].default_value=.006; L(n.outputs[0],bu.inputs["Height"]); L(bu.outputs[0],b.inputs["Normal"]); return m
PELLE=materiale("Picchio_pelle",.78,.10,.035,150,.45); PIUMA=materiale("Picchio_piuma",.70,.10,.05,120,.12); CORNO=materiale("Picchio_corno",.42,.12,.10); LUCIDO=materiale("Picchio_occhio",.08,0,0)
def oggetto(nome,v,f,col,filo=None,mat=PIUMA,par=None):
    me=bpy.data.meshes.new(nome); me.from_pydata(v if isinstance(v,np.ndarray) else [tuple(p) for p in v],[],f); me.update(); n=len(me.vertices)
    c=np.ones((n,4),np.float32); c[:,:3]=np.asarray(col,np.float32) if np.ndim(col)==2 else np.array(col,np.float32)
    me.color_attributes.new("Col","FLOAT_COLOR","POINT").data.foreach_set("color",c.ravel())
    if filo is not None: me.attributes.new("Filo","FLOAT_VECTOR","POINT").data.foreach_set("vector",np.asarray(filo,np.float32).ravel())
    if par is not None:                                                     # tipo, lunghezza, larghezza, seme, colonne; per vertice: di traverso e lungo
        for k_ in ("tipo","L","W","seme","n"): me["p_"+k_]=par[k_]
        me.attributes.new("Par","FLOAT_VECTOR","POINT").data.foreach_set("vector",np.asarray(par["v"],np.float32).ravel())
    me.polygons.foreach_set("use_smooth",[True]*len(me.polygons)); me.materials.append(mat); o=bpy.data.objects.new(nome,me); COL.objects.link(o); return o
def H(tab,t):
    """Hermite monotona, t scalare o vettore: restituisce una colonna per ogni valore della tabella."""
    T=np.array(tab,float); x=T[:,0]; t=np.clip(np.atleast_1d(t).astype(float),x[0],x[-1]); k=np.clip(np.searchsorted(x,t)-1,0,len(x)-2); h=np.diff(x); r=[]
    for j in range(1,T.shape[1]):
        y=T[:,j]; d=np.diff(y)/h; m=np.empty(len(x)); m[0],m[-1]=d[0],d[-1]; p,q=d[:-1],d[1:]; m[1:-1]=np.where(p*q<=0,0,2*p*q/np.where(p+q==0,1,p+q))
        s=(t-x[k])/h[k]; r.append((2*s**3-3*s*s+1)*y[k]+(s**3-2*s*s+s)*h[k]*m[k]+(-2*s**3+3*s*s)*y[k+1]+(s**3-s*s)*h[k]*m[k+1])
    return r
def griglia(righe,chiudi=True):
    n=len(righe[0]); v=[p for r in righe for p in r]; f=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(righe)-1) for j in range(n)]
    if chiudi: f+=[tuple(range(n))[::-1],tuple(range((len(righe)-1)*n,len(righe)*n))]
    return v,f
# ---------- campo di distanze
VX=.003; LO=np.array([-.62,-.34,.17]); DIM=np.ceil((np.array([.62,.70,1.66])-LO)/VX).astype(int); AX=[(LO[i]+np.arange(DIM[i])*VX).astype(np.float32) for i in range(3)]
CORPO=np.ones(DIM,np.float32); CIUFFO=np.ones(DIM,np.float32)
def zona(lo,hi):
    s=[slice(max(0,int((lo[i]-LO[i])/VX)),max(0,min(DIM[i],int((hi[i]-LO[i])/VX)+2))) for i in range(3)]; return tuple(s),np.meshgrid(*[AX[i][s[i]] for i in range(3)],indexing="ij",sparse=True)
def fondi(F,s,d,k):
    a=F[s]; h=np.clip(.5+.5*(a-d)/k,0,1); F[s]=a*(1-h)+d*h-k*h*(1-h)
def fuso(F,pts,rag,k,nor=None,pi=1.0):
    """Catena di coni tondi lungo pts; nor e pi la schiacciano lungo una direzione."""
    pts=np.array(pts,float); rag=np.array(rag,float); g=max(rag)+k*1.5+4*VX; s,(X,Y,Z)=zona(pts.min(0)-g,pts.max(0)+g)
    M=np.eye(3)
    if nor is not None: n=np.array(nor,float); n/=np.linalg.norm(n); M+=np.outer(n,n)*(1/pi-1)
    P=[M[i,0]*X+M[i,1]*Y+M[i,2]*Z for i in range(3)]; Q=pts @ M.T; d=None
    for a,b,ra,rb in zip(Q[:-1],Q[1:],rag[:-1],rag[1:]):
        ab=b-a; w=[P[i]-a[i] for i in range(3)]; t=np.clip(sum(w[i]*ab[i] for i in range(3))/max(ab@ab,1e-12),0,1); e=np.sqrt(sum((w[i]-ab[i]*t)**2 for i in range(3)))-(ra+(rb-ra)*t); d=e if d is None else np.minimum(d,e)
    fondi(F,s,(d*(pi if nor is not None else 1)).astype(np.float32),k)
def uovo(F,c,r,k):
    c=np.array(c); r=np.array(r); s,(X,Y,Z)=zona(c-r-k*2-.02,c+r+k*2+.02); q=np.sqrt(((X-c[0])/r[0])**2+((Y-c[1])/r[1])**2+((Z-c[2])/r[2])**2); fondi(F,s,((q-1)*r.min()).astype(np.float32),k)
S=[(.235,.025,.02,.02),(.255,.025,.075,.065),(.29,.022,.128,.112),(.345,.018,.172,.150),(.40,.014,.196,.172),(.46,.01,.212,.188),(.56,-.008,.221,.206),(.68,-.010,.212,.2),(.78,.0,.185,.172),(.86,.016,.150,.138),(.92,.025,.122,.114),(.96,.02,.115,.11),(1.0,.005,.128,.128),(1.05,-.008,.178,.168),(1.11,-.015,.226,.208),(1.19,-.015,.248,.232),(1.27,-.01,.247,.238),(1.34,-.005,.225,.222),(1.40,0,.18,.185),(1.44,.005,.12,.125),(1.465,.005,.03,.03)]
s,(X,Y,Z)=zona((-.31,-.32,.18),(.31,.32,1.53)); yc,hx,hy=[q.reshape(1,1,-1).astype(np.float32) for q in H(S,Z.ravel())]
d=(np.sqrt((X/hx)**2+((Y-yc)/hy)**2)-1)*np.minimum(hx,hy); CORPO[s]=np.maximum(d,np.abs(Z-.853)-.615)
def sup(x,z,davanti=True,fuori=0):
    """Punto sulla superficie del corpo alla quota z."""
    y,a,b=[float(q[0]) for q in H(S,z)]; r=math.sqrt(max(0,1-(x/a)**2)); p=Vector((x,y+(-b if davanti else b)*r,z)); n=Vector((x/a**2,(p.y-y)/b**2,0)).normalized(); return p+n*fuori,n
def braccio(t): return Vector((.15,.03,.835)).lerp(Vector((.50,.075,.655)),t)+Vector((0,0,.025*math.sin(math.pi*t)))
PT=[(.771,.288),(.711,.263),(.616,.293),(.526,.353),(.451,.408),(.391,.443),(.336,.473),(.286,.503),(.236,.538)]
CT=[(.576,.503),(.536,.498),(.496,.513),(.436,.545),(.386,.573),(.336,.583),(.286,.598),(.25,.618),(.22,.643)]
ym=lambda x:.03+.09*np.clip((np.abs(x)-.15)/.62,-.2,1)                                  # piano di mezzo dell'ala
sulP=lambda P:Vector((P[0],float(ym(P[0])),P[1]))
RA=[braccio(1-k/8.6) for k in range(9)]; PR=[sulP(v) for v in PT]; CR=[sulP(v) for v in CT]
def ala(F,q,k):
    m=lambda v:(v[0]*q,v[1],v[2])
    fuso(F,[m(braccio(t)) for t in np.linspace(-.25,1.05,8)],[.085,.082,.072,.064,.056,.048,.038,.02],k,(0,1,0),.62)
    for j in range(9): fuso(F,[m(RA[j]),m(RA[j].lerp(CR[j],.6)),m(CR[j]),m(CR[j].lerp(PR[j],.12))],[.030,.045,.034,.016],.016,(0,1,0),.17)
occ={}
for q in(-1,1):
    m=lambda *p:(p[0]*q,p[1],p[2])
    fuso(CORPO,[m(.095,.03,.44),m(.108,.01,.33),m(.112,.0,.245)],[.085,.072,.034],.05)
    ala(CORPO,q,.045)
    uovo(CORPO,m(.135,-.135,1.105),(.085,.075,.062),.05)                    # guancia
    ang=math.radians(40); c=Vector((q*.150,-.168,1.238)); av=Vector((q*math.sin(ang),-math.cos(ang),0)); la=Vector((math.cos(ang),q*math.sin(ang),0)); su=Vector((0,0,1)); occ[q]=(c,av,la)
    A=np.linspace(0,2*math.pi,29); fuso(CORPO,[c+av*.012+la*(.098*math.cos(a))+su*(.098*math.sin(a)) for a in A],[.0165]*29,.022)
    A=np.linspace(.12*math.pi,.93*math.pi,14); fuso(CORPO,[c+av*(.020)+la*(-q*.113*math.cos(a)*-1)+su*(.111*math.sin(a)) for a in A],[.004+.020*max(0,math.sin(math.pi*i/13))**.8 for i in range(14)],.022)   # sopracciglio
fuso(CORPO,[(0,.10,.42),(0,.20,.355),(0,.27,.31)],[.105,.075,.04],.07,(0,.55,.83),.75)   # base della coda
uovo(CORPO,(0,-.205,1.125),(.140,.045,.10),.035)                             # attacco del becco
# ciuffetti: petto, pancia, schiena, orlo delle cosce, guance
def ciuffetto(x,z,l,r,dav,apri=.0):
    a,n=sup(x,z,dav,-.013); b,_=sup(x*(1+.1*apri)+apri*.01,z-l*.55,dav,.004); c,_=sup(x+apri*.02,z-l,dav,.0075); fuso(CORPO,[a,b,c],[r,r*.85,.0025],.007,n,.42)
for x,z,l in () if BASSA else ((-.05,.80,.075),(.012,.775,.085),(.062,.80,.07),(-.022,.725,.07),(.05,.715,.075),(-.075,.735,.06),(.10,.745,.06),(.015,.66,.06),(-.055,.655,.055)): ciuffetto(x,z,l,.021,True)
for i in range(26): ciuffetto(rng.uniform(-.13,.13),rng.uniform(.47,.86),rng.uniform(.06,.09),.022,False)
for q in(-1,1):
    for k in range(11):
        a=2*math.pi*k/11+.2; p=Vector((q*.111,.004,.268)); e=Vector((math.cos(a),math.sin(a),0)); fuso(CORPO,[p+e*.030+Vector((0,0,.03)),p+e*.040,p+e*.043-Vector((0,0,.034+.008*(k%2)))],[.019,.015,.0025],.008,e,.5)
# ciuffo della testa: massa piu' ciocche a S, radici davanti e punte all'indietro
def bez(P,n=15):
    a,b,c,d=[np.array(p,float) for p in P]; t=np.linspace(0,1,n)[:,None]; return a*(1-t)**3+3*b*t*(1-t)**2+3*c*t*t*(1-t)+d*t**3
def ciocca(P,r,pi=.72):
    p=bez(P); t=np.linspace(0,1,len(p)); g=H([(0,.35),(.22,.95),(.45,1),(.7,.62),(.88,.27),(1,.03)],t)[0]*r; fuso(CIUFFO,p,g,.016,(1,0,.15*np.sign(P[0][0]+1e-9)),pi)
uovo(CIUFFO,(0,.055,1.30),(.205,.215,.17),.03)
CC=[((0,-.185,1.375),(0,-.02,1.50),(0,.22,1.52),(.035,.50,1.60),.068),((.0,-.06,1.40),(0,.10,1.46),(0,.30,1.44),(-.055,.555,1.505),.076),((0,.08,1.33),(0,.22,1.37),(0,.36,1.33),(.06,.555,1.395),.082),
    ((0,.13,1.25),(0,.25,1.27),(0,.36,1.22),(-.055,.51,1.265),.08),((0,.14,1.18),(0,.24,1.18),(0,.32,1.12),(.045,.43,1.135),.07),((0,.13,1.11),(0,.20,1.10),(0,.25,1.05),(-.02,.315,1.03),.052)]
for q in(-1,1): sf=.03*q; CC+=[((q*.06,-.16,1.37),(q*.085,0,1.475),(q*.075,.20,1.49),(q*.07,.45,1.55+sf),.056),((q*.10,-.08,1.36),(q*.13,.08,1.42),(q*.10,.27,1.39),(q*.095,.48,1.435-sf),.064),
    ((q*.13,.0,1.31),(q*.165,.13,1.34),(q*.12,.28,1.30),(q*.10,.46,1.32+sf),.064),((q*.14,.06,1.24),(q*.165,.17,1.24),(q*.12,.27,1.19),(q*.085,.41,1.19-sf),.06),((q*.13,.09,1.17),(q*.14,.17,1.15),(q*.10,.23,1.10),(q*.06,.335,1.075+sf*.6),.05)]
for *P,r in CC: ciocca(P,r)
TUTTO=np.minimum(CORPO,1).copy(); h=np.clip(.5+.5*(TUTTO-CIUFFO)/.014,0,1); TUTTO=TUTTO*(1-h)+CIUFFO*h-.014*h*(1-h)
for q in(-1,1):                                                            # incavo dell'occhio
    c,av,la=occ[q]; s,(X,Y,Z)=zona(np.array(c)-.13,np.array(c)+.13); w=[X-c.x,Y-c.y,Z-c.z]; u=w[0]*la.x+w[1]*la.y; v=w[2]; n=w[0]*av.x+w[1]*av.y
    e=(np.sqrt((u/.0885)**2+(v/.0885)**2+(n/.074)**2)-1)*.074; TUTTO[s]=np.maximum(TUTTO[s],np.where(n>-.03,-e,-1).astype(np.float32))
import openvdb
g=openvdb.FloatGrid(1.0); g.copyFromArray(TUTTO,tolerance=0.0); p,_,quad=(lambda r:(r[0],None,r[-1]))(g.convertToQuads(isovalue=0.0)); p=np.asarray(p,float)*VX+LO; quad=np.asarray(quad)
# ---------- colori della pelle
def rumore(P,sx,sz,off=0): return np.array([noise.noise(Vector((x*sx+off,y*sx,z*sz))) for x,y,z in P])
def mix(a,b,k): k=np.clip(k,0,1)[:,None]; return a*(1-k)+b*k
def campione(F): i=np.clip(np.round((p-LO)/VX).astype(int),0,DIM-1); return F[i[:,0],i[:,1],i[:,2]]
x,y,z=p.T; ycv=H(S,z)[0]; phi=np.degrees(np.arctan2(np.abs(x),-(y-ycv))); n1=rumore(p,16,10); n2=rumore(p,55,14,7)
sega=lambda q:np.abs((q%1)-.5)*2
tacca=lambda f:(lambda q:np.where(q<.78,q/.78,(1-q)/.22))((z*f+.6*n1)%1)                                               # denti a punta verso il basso
PANCIA=[(.2,104),(.3,100),(.45,87),(.6,70),(.8,54),(.9,58),(1.0,86),(1.05,122)]
co=lambda c:np.array(c,float)[None,:].repeat(len(p),0)
bordo=H(PANCIA,z)[0]+5*n1+DENTI*9*(tacca(17)-.5)
pelle=mix(co(CREMA),co(SCURO),.5+(phi-bordo)/2.6)
dg=np.hypot(np.abs(x)-.108,y-.008); k=np.clip(.5+(.082+DENTI*.012*(tacca(17)-.5)-dg)/.006,0,1)*np.clip((.40-z)/.03,0,1); pelle=mix(pelle,co(CREMA),k)
pelle=mix(pelle,co(SCURO),np.clip((y-.125-.02*sega(np.abs(x)*14))/.006,0,1)*(z<.6))
ROSSO_DA=[(0,1.245),(14,1.29),(28,1.355),(45,1.385),(70,1.375),(95,1.315),(115,1.235),(140,1.14),(180,1.09)]
SOTTO=[(0,1.2),(50,1.185),(75,1.165),(95,1.125),(110,1.06),(122,.97),(130,.9),(180,.9)]; SOPRA=[(0,1.12),(40,1.14),(52,1.25),(62,1.262),(75,1.284),(90,1.314),(105,1.345),(180,1.4)]
zr=H(ROSSO_DA,phi)[0]+.006*n1+DENTI*.007*(sega(phi*.16+n1)-.5); st=H(SOTTO,phi)[0]+.005*n1+DENTI*.010*(sega(phi*.13+n1)-.5); so=H(SOPRA,phi)[0]+.004*n1
testa=mix(co(CREMA),co(SCURO),.5+np.minimum((z-st)/.007,(np.minimum(so,zr)-z)/.007)); testa=mix(testa,co(ROSSO),.5+(z-zr)/.007)
col=mix(pelle,testa,(z-1.0)/.04)
dc=campione(CIUFFO); db=campione(CORPO); col=mix(col,co(ROSSO),np.where((z>zr-.05)|(y>.2),.5+(db-dc-.004)/.006,0))
arto=(np.abs(x)>.17)&(z<.92)&(z>.55)&(np.abs(x)>np.interp(z,[.55,.7,.83,.9],[.225,.215,.16,.15])); col[arto]=SCURO; lama=(np.abs(x)>.232)&(z<.95); col[lama]=SCURO
for q in(-1,1):
    c,av,la=occ[q]; w=p-np.array(c); r=np.hypot(w @ np.array(la),w[:,2]); dav=w @ np.array(av)>-.035
    ros=(col[:,0]>col[:,1]*4)*np.clip((.146-r)/.006,0,1)*(w @ np.array(av)>-.06); col=mix(col,co(CREMA),ros)                   # niente rosso sul sopracciglio
    col=np.where((dav&(r<.095))[:,None],np.array(NERO),mix(col,co(NERO),np.where(dav,.5-(r-.096)/.003,0)))
CLASSI=col.copy(); rosso=np.clip((col[:,0]-col[:,1]*2)*3,0,1); fondo=np.clip(campione(CIUFFO)*0+.5+n2*.5,0,1)
col*= (1+.05*n1+.02*n2)[:,None]
sotto=np.clip((.62-z)/.35,0,1)*(phi<100)*(z<.9); col*=(1-.14*sotto)[:,None]                                                 # pancia un po' piu' calda in basso
gx=np.stack([campione(np.roll(TUTTO,-1,i))-campione(np.roll(TUTTO,1,i)) for i in range(3)],1); gx/=np.linalg.norm(gx,axis=1)[:,None]+1e-9
def in_(d): i=np.clip(np.round((p+gx*d-LO)/VX).astype(int),0,DIM-1); return np.clip(TUTTO[i[:,0],i[:,1],i[:,2]]/d,0,1)
ao=(in_(.012)+in_(.024)+in_(.04))/3; CAVO=ao.copy(); NORM=gx.copy(); PUNTI=p.copy(); col*=(.42+.58*np.clip(ao*1.25,0,1))[:,None]
dd=np.hypot(x,y-ycv)+1e-6; filo=np.stack([x/dd*.2,(y-ycv)/dd*.2,z],1); cr=(rosso>.5)&(y>-.1); filo[cr]=np.stack([x[cr],z[cr],y[cr]],1)
oggetto("Picchio_pelle",p,quad[:,::-1].tolist(),col,filo,PELLE)
# ---------- pezzi affusolati
def tubo(nome,P,tab,col,piatto=1.0,su=(0,0,1),n=20,m=34,mat=CORNO,tipo=6):
    if BASSA: n,m=(8,max(5,m//5))
    c=bez(P,m+1) if len(P)==4 else np.array([(1-t)**2*np.array(P[0],float)+2*t*(1-t)*np.array(P[1],float)+t*t*np.array(P[2],float) for t in np.linspace(0,1,m+1)]); T=np.gradient(c,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; r=H(tab,np.linspace(0,1,m+1))[0]; rr=[]; fl=[]
    for i in range(m+1):
        l=np.cross(T[i],su); l/=np.linalg.norm(l); u=np.cross(l,T[i]); a=np.linspace(0,2*math.pi,n,endpoint=False); rr.append(c[i]+l*(r[i]*np.cos(a))[:,None]+u*(r[i]*piatto*np.sin(a))[:,None]); fl+=[(l[0]*r[i]*math.cos(q),r[i]*math.sin(q),i/m*.3) for q in a]
    v,f=griglia([list(q) for q in rr]); v=np.array(v); cc=np.array([col(i/m) if callable(col) else col for i in range(m+1) for _ in range(n)]); return oggetto(nome,v,f,cc,fl,mat,dict(tipo=tipo,L=float(np.linalg.norm(np.diff(c,axis=0),axis=1).sum()),W=float(r.max()),seme=float(rng.uniform(0,40)),n=n,v=[(2*k/n-1,i/m,r[i]) for i in range(m+1) for k in range(n)]))
# ---------- occhi
for q in(-1,1):
    c,av,la=occ[q]; seg,an=qt((300,200),(28,18)); rr=[]
    for i in range(1,an):
        a=math.pi*i/an; rr.append([c+la*(.088*math.sin(a)*math.cos(2*math.pi*k/seg))+Vector((0,0,1))*(.088*math.sin(a)*math.sin(2*math.pi*k/seg))+av*(.072*math.cos(a)) for k in range(seg)])
    v,f=griglia(rr); v=np.array(v); w=v-np.array(c); u=w @ np.array(la)*-q; h=w[:,2]; r=np.hypot(u-.019,h+.006); cc=np.array(GIALLO)[None].repeat(len(v),0)*(1-.35*np.clip((np.hypot(u,h)-.060)/.028,0,1))[:,None]
    k=np.clip(.5-(r-.054)/.0014,0,1)[:,None]; cc=cc*(1-k)+np.array(NERO)*k; k=np.clip(.5-(np.hypot(u+.001,h-.020)-.0135)/.0014,0,1)[:,None]; cc=cc*(1-k)+.95*k; cc[w @ np.array(av)<0]=GIALLO; oggetto(f"Picchio_occhio_{'S' if q>0 else 'D'}",v,f,cc,None,LUCIDO,dict(tipo=8,L=.18,W=.088,seme=0.,n=seg,v=[(a_ @ np.array(la),a_[2],a_ @ np.array(av)) for a_ in w]))
for q in(-1,1):
    c,av,la=occ[q]; rr=[]; seg=qt(128,32); mm=qt(24,8)
    for i in range(mm):
        a=2*math.pi*i/mm; R_=.0935+.0115*math.cos(a); rr.append([c+av*(.018+.0125*math.sin(a)-.10*(R_-.0935))+la*(R_*math.cos(2*math.pi*k/seg))+Vector((0,0,1))*(R_*math.sin(2*math.pi*k/seg)) for k in range(seg)])
    v=[u_ for r_ in rr for u_ in r_]; f=[(i*seg+j,i*seg+(j+1)%seg,((i+1)%mm)*seg+(j+1)%seg,((i+1)%mm)*seg+j) for i in range(mm) for j in range(seg)]; oggetto(f"Picchio_palpebra_{'S' if q>0 else 'D'}",np.array([list(u_) for u_ in v]),f,(.008,.008,.011),[list(u_) for u_ in v],CORNO,dict(tipo=9,L=.07,W=.09,seme=0.,n=seg,v=[(0,0,0)]*len(v)))
# ---------- becco: due pezzi, chiuso
B=[(0,.118,.090,.066),(.17,.108,.086,.064),(.34,.074,.064,.049),(.62,.038,.033,.025),(.88,.014,.013,.010),(1,.002,.002,.002)]
for nome,sg in(("sopra",1),("sotto",-1)):
    rr=[]; cc=[]; fl=[]; M=qt(70,18); K=qt(40,16); T=np.linspace(0,1,M+1); w,h1,h2=H(B,T)
    for i,t in enumerate(T):
        yy=-.165-(.475 if sg>0 else .462)*t; zc=1.118+.004*math.sin(math.pi*t)+.016*(1-t)**5; h=h1[i] if sg>0 else h2[i]; ww=w[i]*(1 if sg>0 else .93)
        a=np.linspace(0,math.pi,K); X=ww*np.sign(np.cos(a))*np.abs(np.cos(a))**.92; Zz=h*(np.sin(a)**1.35); Zz+=.006*np.exp(-(X/.012)**2)*(1-t)*(sg>0)
        su_=.024*np.abs(X/ww)**2.2*(1-t)**3; rr.append([(X[k],yy,zc+su_[k]+sg*(Zz[k]-.0012)) for k in range(K)]); s0=(.62 if sg<0 else 1)*(1.25-.75*t); cc+=[tuple(g_*s0*(1-.55*math.exp(-(Zz[k]/.006)**2)) for g_ in GRIGIO) for k in range(K)]; fl+=[(X[k],Zz[k],yy) for k in range(K)]
    v,f=griglia(rr); oggetto("Picchio_becco_"+nome,v,f,cc,fl,CORNO,dict(tipo=4 if sg>0 else 5,L=.475,W=.11,seme=0.,n=K,v=[(X_/.11,t_,z_) for (X_,z_,_),t_ in zip(fl,np.repeat(T,K))]))
for q in(-1,1): tubo(f"Picchio_narice_{'S' if q>0 else 'D'}",((q*.047,-.225,1.172),(q*.044,-.245,1.169),(q*.040,-.264,1.163)),[(0,.002),(.3,.0065),(.7,.006),(1,.001)],NERO,.7)
# ---------- piume: foglia con rachide, bordo chiaro, leggera curva
passi_=lambda m:np.array({6:[0,.34,.66,.84,.93,.98,1],8:[0,.2,.42,.62,.78,.88,.95,.985,1]}[m]) if BASSA else np.linspace(0,1,m+1)   # nella leggera i lati stanno dove la punta curva
def piuma(nome,a,b,larg,nor,col,sp=.008,n=22,m=26,curva=.012,punta=0,bordo=.045):
    if BASSA: n,m=6,8
    a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); d=(b-a)/L; l=np.cross(d,nor); l/=np.linalg.norm(l); nn=np.cross(l,d); T=passi_(m); w=H([(0,.42),(.3,.86),(.68,1),(.86,.84),(.95,.5),(1,.04)] if not punta else [(0,.4),(.35,.9),(.62,1),(.8,.72),(.93,.32),(1,.03)],T)[0]*larg
    g=1+rng.uniform(-.14,.14); sb=rng.uniform(-.006,.006); rr=[]; cc=[]; fl=[]; A=np.linspace(0,2*math.pi,n,endpoint=False); idp=rng.uniform(0,40)
    for i,t in enumerate(T):
        e=sp*(1-.6*t); c=a+(b-a)*t+nn*(-curva*math.sin(math.pi*t))+l*(sb*math.sin(math.pi*t)); u=np.cos(A); s_=np.sin(A); V=c+l*(w[i]*u)[:,None]+nn*((e*np.sign(s_)*np.abs(s_)**.8*(1-.45*np.abs(u)**2)+.0035*np.sign(s_)*np.exp(-(u*w[i]/.0045)**2)*(1-t)))[:,None]; rr.append(list(V))
        orlo=np.maximum(np.abs(u)**5,max(0,(t-.86)/.14)**2)
        for k in range(n): q=np.array(col)*g*(.72+.42*t); q=q+bordo*orlo[k]*np.array((1,.93,.85))+.02*math.exp(-(u[k]*w[i]/.004)**2); cc.append(q); fl.append((u[k]*w[i]*1.0+idp,s_[k]*.002,t*L-1.1*abs(u[k])*w[i]))
    v,f=griglia(rr); return oggetto(nome,v,f,cc,fl,PIUMA,dict(tipo=3,L=float(L),W=float(larg),seme=float(idp),n=n,v=[(math.cos(a_),t_,w_) for t_,w_ in zip(T,w) for a_ in A]))
SOLO=np.ones(DIM,np.float32); ala(SOLO,1,.02); dentro=SOLO<0; vuoto=~dentro.any(1); XX=AX[0][:,None]; ma=ym(XX)
def mappa(lato):
    """Quota y della superficie dell'ala, davanti o dietro, su ogni (x,z); fuori dalla lama scende al piano delle penne."""
    i=(DIM[1]-1-np.argmax(dentro[:,::-1],1)) if lato>0 else np.argmax(dentro,1); Y=np.where(vuoto,ma+lato*.004,AX[1][i]); Y=np.maximum(Y,ma+lato*.004) if lato>0 else np.minimum(Y,ma+lato*.004)
    for _ in range(14): Y[1:-1,1:-1]=(Y[1:-1,1:-1]*2+Y[2:,1:-1]+Y[:-2,1:-1]+Y[1:-1,2:]+Y[1:-1,:-2])/6
    return Y
MAPPA={1:mappa(1),-1:mappa(-1)}
def quota(lato,x,z):
    u=np.clip((x-LO[0])/VX,0,DIM[0]-2); v=np.clip((z-LO[2])/VX,0,DIM[2]-2); i=u.astype(int); j=v.astype(int); fu,fv=u-i,v-j; M=MAPPA[lato]; return (M[i,j]*(1-fu)+M[i+1,j]*fu)*(1-fv)+(M[i,j+1]*(1-fu)+M[i+1,j+1]*fu)*fv
def penna(nome,q,lato,A_,B_,larg,col,sp,giu,su_,bordo=.03,incl=.13,n=24,m=30):
    """Piuma stesa sull'ala: lato 0 = penna lunga sul piano di mezzo; altrimenti segue la superficie, radice a 'giu', punta a 'su_'."""
    if BASSA: n,m=6,(8 if lato==0 else 6)
    a,b=np.array(A_,float),np.array(B_,float); d=np.array([b[0]-a[0],b[2]-a[2]]); L=np.hypot(*d); d/=L; l=np.array([d[1],-d[0]]); T=passi_(m); w=H([(0,.42),(.3,.86),(.68,1),(.86,.84),(.95,.5),(1,.04)],T)[0]*larg
    g=1+rng.uniform(-.10,.10); sb=rng.uniform(-.005,.005); A=np.linspace(0,2*math.pi,n,endpoint=False); u=np.cos(A); h=np.sin(A); idp=rng.uniform(0,40); rr=[]; cc=[]; fl=[]; se=lato or 1
    for i,t in enumerate(T):
        c=a[[0,2]]+d*L*t+l*sb*math.sin(math.pi*t); X=c[0]+l[0]*w[i]*u; Z_=c[1]+l[1]*w[i]*u; e=sp*(1-.55*t)*np.sign(h)*np.abs(h)**.8*(1-.45*u*u)
        Y=(quota(lato,X,Z_) if lato else ym(X))+se*(giu+(su_-giu)*t**.8+e+incl*w[i]*u); rr.append([(X[k]*q,Y[k],Z_[k]) for k in range(n)])
        orlo=np.maximum(np.abs(u)**6,max(0,(t-.88)/.12)**2)
        for k in range(n): cc.append(np.array(col)*g*(.78+.34*t)+bordo*orlo[k]*np.array((1,.93,.85))+.012*math.exp(-(u[k]*w[i]/.004)**2)); fl.append((u[k]*w[i]+idp,h[k]*.002,t*L-1.1*abs(u[k])*w[i]))
    v,f=griglia(rr); return oggetto(nome,v,f,cc,fl,PIUMA,dict(tipo=2 if col is CREMA else 1,L=float(L),W=float(larg),seme=float(idp),n=n,v=[(u_,t_,w_) for t_,w_ in zip(T,w) for u_ in u]))
for q in(-1,1):
    lt="S" if q>0 else "D"
    def fila(tipo,lato,radice,punta,larg,col,sf=0,bo=.03):
        for k in range(9):
            j=min(8,k+1); penna(f"Picchio_ala{lt}_{tipo}_{k}",q,lato,radice(k).lerp(radice(j),sf),punta(k).lerp(punta(j),sf),larg,col,.0052,-.0035,.0098,bo)
    tr=lambda f_:(lambda k:RA[k].lerp(CR[k],f_)); gi=lambda f_:(lambda k:CR[k].lerp(PR[k],f_))
    for k in range(9): penna(f"Picchio_ala{lt}_penna_{k}",q,0,RA[k].lerp(CR[k],.4),PR[k],.036+.007*(k<5),SCURO,.0075,0,0,.05,.11)
    fila("dietro_chiara2",1,tr(.80),gi(.52),.034,CREMA); fila("dietro_scura2",1,tr(.55),gi(.27),.036,SCURO,.5); fila("dietro_chiara1",1,tr(.30),gi(0),.034,CREMA); fila("dietro_copre1",1,tr(.10),tr(.72),.037,SCURO,.5,.045); fila("dietro_copre2",1,tr(.0),tr(.44),.035,SCURO,0,.045)
    fila("davanti_chiara",-1,tr(.30),gi(0),.034,CREMA); fila("davanti_copre1",-1,tr(.10),tr(.70),.037,SCURO,.5,.045); fila("davanti_copre2",-1,tr(.0),tr(.42),.035,SCURO,0,.045)
# ---------- coda biforcuta, penne lunghe e appuntite
for k,xx in enumerate((-.15,-.10,-.05,.05,.10,.15)):
    f_=abs(xx); piuma(f"Picchio_coda_{k}",(xx*.55,.185+.028*(k%2)+.12*f_,.385),(xx*1.2,.345+.95*f_,.185-.85*f_),.046,(0,.75,.66),SCURO,.024,curva=.03,punta=1)
for k,xx in enumerate((-.075,-.025,.025,.075)): piuma(f"Picchio_coda_copre_{k}",(xx*.8,.17,.46),(xx*1.1,.315-.4*abs(xx),.315),.038,(0,.75,.66),SCURO,.018)
# ---------- zampe
for q in(-1,1):
    lt="S" if q>0 else "D"; an=lambda t:tuple(c*(1.15-.35*(((t*11)%1)<.18)) for c in ZAMPE)
    tubo(f"Picchio_zampa_{lt}",((q*.112,0,.27),(q*.12,.010,.14),(q*.132,0,.028)),[(0,.022)]+[(.12+i*.075,.0215+.0022*(i%2)+.004*(i>8)) for i in range(11)]+[(1,.029)],an,1,(0,1,0),24,60)
    for k,(xx,yy) in enumerate(((.30,-.06),(.225,-.165),(.115,-.19),(.10,.15))):
        a=Vector((q*.132,0,.035)); b=Vector((q*xx,yy,.022)); d=(b-a).normalized()
        tubo(f"Picchio_dito{lt}_{k}",(a,a.lerp(b,.5)+Vector((0,0,.036)),b),[(0,.026),(.2,.022),(.36,.0255),(.5,.021),(.68,.0245),(.84,.020),(.94,.021),(1,.013)],lambda t:tuple(c*(1.1-.3*(((t*7)%1)<.2)) for c in ZAMPE),.9,n=22,m=44)
        tubo(f"Picchio_artiglio{lt}_{k}",(b-d*.010+Vector((0,0,.006)),b+d*.03+Vector((0,0,.016)),b+d*.052+Vector((0,0,-.019))),[(0,.0165),(.5,.011),(1,.001)],tuple(c*.35 for c in ZAMPE),1,n=16,m=18,tipo=7)
import bmesh                                                              # facce verso l'esterno: decide il volume con segno
for o in COL.objects:
    b=bmesh.new(); b.from_mesh(o.data)
    if b.calc_volume(signed=True)<0: bmesh.ops.reverse_faces(b,faces=b.faces[:]); b.to_mesh(o.data); o.data.update()
    b.free()
for w in bpy.context.window_manager.windows:
    for a in w.screen.areas:
        if a.type=="VIEW_3D":
            sh=a.spaces.active.shading; sh.type="MATERIAL"; a.spaces.active.overlay.show_overlays=False; r3=a.spaces.active.region_3d; r3.view_location=(0,.05,.78); r3.view_distance=3.0; r3.view_rotation=Vector((-.8,1,-.16)).to_track_quat("-Z","Y")
result={"oggetti":len(COL.objects),"tri":sum(len(q.vertices)-2 for o in COL.objects for q in o.data.polygons),"pelle":len(p)}
