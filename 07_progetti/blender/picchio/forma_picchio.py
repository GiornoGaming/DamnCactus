"""Picchio: blocco delle forme da script (testa a testa, scheda 03 passo B0).
Misure lette da picchio_tavola_fronte_it02.png (1 unita' = 1000 pixel dell'immagine a 1932); profilo da gioco_avanzato_it02.png.
Davanti = -Y. Si lancia nel Blender aperto: exec(open(...).read())."""
import bpy, math, random
from mathutils import Vector, Matrix, noise
random.seed(4)
SCURO=(.022,.022,.034); CREMA=(.76,.69,.56); ROSSO=(.55,.012,.012); GRIGIO=(.11,.115,.13); ZAMPE=(.13,.125,.14); GIALLO=(.86,.76,.38); NERO=(.004,.004,.005)
COL=bpy.data.collections.get("Picchio") or bpy.data.collections.new("Picchio")
if COL.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(COL)
for o in list(COL.objects): bpy.data.objects.remove(o,do_unlink=True)
def materiale(nome,ruv):
    m=bpy.data.materials.get(nome) or bpy.data.materials.new(nome); m.use_nodes=True; n=m.node_tree.nodes; b=next(x for x in n if x.type=="BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value=ruv
    a=next((x for x in n if x.type=="VERTEX_COLOR"),None) or n.new("ShaderNodeVertexColor"); a.layer_name="Col"; m.node_tree.links.new(a.outputs[0],b.inputs["Base Color"]); return m
OPACO=materiale("Picchio_opaco",.75); LUCIDO=materiale("Picchio_occhio",.12)
def oggetto(nome,v,f,col,mat=OPACO):
    me=bpy.data.meshes.new(nome); me.from_pydata([tuple(p) for p in v],[],f); me.update(); ca=me.color_attributes.new("Col","FLOAT_COLOR","POINT")
    for i,p in enumerate(v):
        c=col(p,i) if callable(col) else col; ca.data[i].color=(*c,1)
    for p in me.polygons: p.use_smooth=True
    me.materials.append(mat); o=bpy.data.objects.new(nome,me); COL.objects.link(o); return o
def interp(tab,t):
    """Hermite monotona su una tabella [(t, valori...)]."""
    t=max(tab[0][0],min(tab[-1][0],t)); k=next((i for i in range(len(tab)-1) if t<=tab[i+1][0]),len(tab)-2); a,b=tab[k],tab[k+1]; h=b[0]-a[0]; s=(t-a[0])/h; r=[]
    for j in range(1,len(a)):
        d=(b[j]-a[j])/h
        def m(i):
            if i<=0 or i>=len(tab)-1: return d
            p=(tab[i][j]-tab[i-1][j])/(tab[i][0]-tab[i-1][0]); q=(tab[i+1][j]-tab[i][j])/(tab[i+1][0]-tab[i][0]); return 0 if p*q<=0 else 2*p*q/(p+q)
        r.append((2*s**3-3*s*s+1)*a[j]+(s**3-2*s*s+s)*h*m(k)+(-2*s**3+3*s*s)*b[j]+(s**3-s*s)*h*m(k+1))
    return r
def griglia(righe,chiudi=True):
    n=len(righe[0]); v=[p for r in righe for p in r]; f=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(righe)-1) for j in range(n)]
    if chiudi: f+=[tuple(range(n))[::-1],tuple(range((len(righe)-1)*n,len(righe)*n))]
    return v,f
# --- corpo, collo, testa
S=[(.265,.02,.03,.03),(.30,.02,.13,.11),(.36,.02,.185,.155),(.46,.01,.212,.185),(.56,-.005,.221,.2),(.68,-.005,.212,.192),(.78,.005,.185,.165),(.86,.018,.150,.135),(.92,.025,.122,.114),(.96,.02,.115,.11),(1.0,.005,.128,.128),(1.05,-.008,.178,.168),(1.11,-.015,.226,.208),(1.19,-.015,.248,.232),(1.27,-.01,.247,.238),(1.34,-.005,.225,.222),(1.40,0,.18,.185),(1.44,.005,.12,.125),(1.465,.005,.03,.03)]
ROSSO_DA=[(0,1.245),(22,1.33),(45,1.40),(75,1.375),(100,1.30),(130,1.17),(180,1.10)]
GUANCIA=[(0,1.20),(58,1.185),(80,1.165),(98,1.12),(112,1.05),(122,.97),(130,.9),(180,.9)]
PANCIA=[(.26,100),(.45,86),(.6,70),(.8,54),(.9,58),(1.0,85),(1.05,122)]
def pelle(p,i):
    x,y,z=p; yc=interp([(s[0],s[1]) for s in S],z)[0]; phi=math.degrees(math.atan2(abs(x),-(y-yc)))
    d=5*noise.noise(Vector((x*14,y*14,z*14)))+2.2*noise.noise(Vector((x*45,y*45,z*18)))
    def mix(c1,c2,k): k=max(0,min(1,.5+k)); return tuple(q*(1-k)+w*k for q,w in zip(c1,c2))
    corpo=mix(CREMA,SCURO,(phi-interp(PANCIA,z)[0]-d*1.3)/2.5)
    if z<1.0: return corpo
    zr=interp(ROSSO_DA,phi)[0]+.0016*d; ciglio=max(0,.045-max(0,phi-78)*.0025)
    k=min((phi-60)/2.5,(z-interp(GUANCIA,phi)[0]-.0015*d)/.006,(zr-ciglio-z)/.006); testa=mix(CREMA,SCURO,k); testa=mix(testa,ROSSO,(z-zr)/.006)
    return mix(corpo,testa,(z-1.03)/.03-.5) if z<1.06 else testa
R=[]; N=300; M=340
for i in range(M+1):
    z=S[0][0]+(S[-1][0]-S[0][0])*(.5-.5*math.cos(math.pi*i/M)); yc,hx,hy=interp(S,z)
    r=[]
    for j in range(N):
        a=2*math.pi*j/N; q=Vector((hx*math.sin(a),yc-hy*math.cos(a),z)); q+=(q-Vector((0,yc,z)))*(.018*noise.noise(Vector((q.x*30,q.y*30,q.z*7)))); r.append(q)
    R.append(r)
oggetto("Picchio_corpo",*griglia(R),pelle)
# --- pezzi affusolati lungo una curva
def curva(P,t):
    a,b,c=(Vector(p) for p in P); return a*(1-t)**2+b*2*t*(1-t)+c*t*t
def punta(nome,P,prof,col,piatto=1.0,su=(0,0,1),n=18,m=26):
    rr=[]
    for i in range(m+1):
        t=i/m; c=curva(P,t); d=(curva(P,min(1,t+.01))-curva(P,max(0,t-.01))).normalized(); l=d.cross(Vector(su)).normalized(); u=l.cross(d).normalized(); r=interp(prof,t)[0]
        rr.append([c+l*(r*math.cos(2*math.pi*k/n))+u*(r*piatto*math.sin(2*math.pi*k/n)) for k in range(n)])
    return oggetto(nome,*griglia(rr),col)
CI=[(0,.75),(.22,1),(.5,.72),(.8,.30),(1,.015)]
def ciocca(k,a,b,c,r): punta(f"Picchio_ciuffo_{k}",(a,b,c),[(t,v*r) for t,v in CI],lambda p,i:tuple(q*(1+.22*noise.noise(Vector((p.x*60,p.y*8,p.z*60)))) for q in ROSSO),.8)
ciocca("1",(0,-.17,1.34),(0,.10,1.535),(.015,.47,1.565),.092)
ciocca("2",(0,.0,1.32),(0,.27,1.43),(-.01,.56,1.43),.10)
ciocca("3",(0,.08,1.20),(0,.27,1.27),(0,.50,1.20),.10)
ciocca("4",(0,.10,1.12),(0,.24,1.12),(0,.36,1.02),.08)
for s in(-1,1):
    ciocca(f"5{s}",(s*.075,-.10,1.34),(s*.10,.17,1.465),(s*.055,.47,1.505),.078)
    ciocca(f"6{s}",(s*.12,-.02,1.29),(s*.14,.22,1.36),(s*.075,.49,1.33),.082)
    ciocca(f"7{s}",(s*.115,.05,1.21),(s*.13,.21,1.22),(s*.055,.41,1.11),.075)
# --- occhi
for s in(-1,1):
    ang=math.radians(40); c=Vector((s*.150,-.168,1.238)); av=Vector((s*math.sin(ang),-math.cos(ang),0)); la=Vector((math.cos(ang),s*math.sin(ang),0)); su=Vector((0,0,1)); dentro=-s
    def palla(rx,ry,cen,colf,nome,mat,seg=120,an=80):
        rr=[[cen+la*(rx*math.sin(math.pi*i/an)*math.cos(2*math.pi*k/seg))+su*(rx*math.sin(math.pi*i/an)*math.sin(2*math.pi*k/seg))+av*(ry*math.cos(math.pi*i/an)) for k in range(seg)] for i in range(1,an)]
        oggetto(nome,*griglia(rr),colf,mat)
    def iride(p,i):
        q=p-c; u=q.dot(la)*dentro; v=q.z
        if q.dot(av)<0: return GIALLO
        if math.hypot(u-.002,v-.03)<.0125: return (.95,.95,.95)
        return NERO if math.hypot(u-.022,v+.012)<.05 else GIALLO
    palla(.088,.072,c,iride,f"Picchio_occhio_{s}",LUCIDO); palla(.101,.055,c,NERO,f"Picchio_palpebra_{s}",OPACO,64,40)
# --- becco: sopra e sotto separati, chiuso
B=[(0,.104,.080,.062),(.12,.088,.070,.052),(.35,.056,.047,.035),(.65,.031,.027,.020),(.9,.012,.011,.009),(1,.002,.002,.002)]
for nome,seg in(("sopra",1),("sotto",-1)):
    rr=[]
    for i in range(41):
        t=i/40; w,h1,h2=interp(B,t); y=-.17-.47*t; zc=1.118-.004*t+.018*(1-t)**6; h=h1 if seg>0 else h2; w*=1 if seg>0 else .92; r=[]
        for k in range(24):
            a=math.pi*k/23; r.append(Vector((w*math.cos(a),y,zc+seg*(-.0015+h*math.sin(a)**1.25))))
        rr.append(r)
    oggetto("Picchio_becco_"+nome,*griglia(rr),tuple(q*(1 if seg>0 else .6) for q in GRIGIO))
# --- piume: foglia piatta con spessore
def piuma(nome,a,b,larg,nor,col,sp=.009,n=14,m=16):
    a,b=Vector(a),Vector(b); d=(b-a).normalized(); nor=Vector(nor); l=d.cross(nor).normalized(); nn=l.cross(d).normalized(); rr=[]
    for i in range(m+1):
        t=i/m; w=larg*interp([(0,.45),(.35,.9),(.7,1),(.9,.72),(1,.06)],t)[0]; c=a.lerp(b,t)+nn*(-.012*math.sin(math.pi*t)); e=sp*(1-.55*t)
        rr.append([c+l*(w*math.cos(2*math.pi*k/n))+nn*(e*math.sin(2*math.pi*k/n)) for k in range(n)])
    g=1+random.uniform(-.12,.12); return oggetto(nome,*griglia(rr),tuple(q*g for q in col))
PT=[(.771,.288),(.711,.263),(.616,.293),(.526,.353),(.451,.408),(.391,.443),(.336,.473),(.286,.503),(.236,.538)]
CT=[(.576,.503),(.536,.498),(.496,.513),(.436,.545),(.386,.573),(.336,.583),(.286,.598),(.25,.618),(.22,.643)]
def braccio(t): return Vector((.15,.03,.835)).lerp(Vector((.50,.075,.655)),t)+Vector((0,0,.025*math.sin(math.pi*t)))
for s in(-1,1):
    def sp(v): return Vector((v[0]*s,v[1],v[2]))
    rr=[]
    for i in range(33):
        t=i/32; c=braccio(-.12+1.2*t); r=interp([(0,.075),(.2,.07),(.6,.05),(.9,.036),(1,.01)],t)[0]
        rr.append([sp(c+Vector((.35*r*math.cos(a),r*.72*math.sin(a),r*math.cos(a)))) for a in(2*math.pi*k/20 for k in range(20))])
    oggetto(f"Picchio_braccio_{s}",*griglia(rr),SCURO)
    for k in range(9):
        u=1-k/8.6; ra=braccio(u); y=.03+.06*u; pr=Vector((PT[k][0],y+.02,PT[k][1])); cr=Vector((CT[k][0],y+.005,CT[k][1])); w=.034+.006*(k<5)
        nm=lambda q:f"Picchio_ala{s}_{q}{k}"
        piuma(nm("penna"),sp(ra),sp(pr),w,(0,1,0),SCURO,.011)
        for lato,off in((-1,"davanti"),(1,"dietro")):
            sh=lambda q,d:sp(q+Vector((0,lato*d,0)))
            if lato>0:
                piuma(nm("chiara2"),sh(ra,.012),sh(cr.lerp(pr,.52),.016),w*.95,(0,1,0),CREMA)
                piuma(nm("scura2"),sh(ra,.022),sh(cr.lerp(pr,.27),.026),w,(0,1,0),SCURO)
            q=.012 if lato<0 else .032
            piuma(nm("chiara_"+off),sh(ra,q),sh(cr,q+.004),w*.95,(0,1,0),CREMA)
            piuma(nm("copre_"+off),sh(ra,q+.01),sh(ra.lerp(cr,.62),q+.014),w,(0,1,0),SCURO)
# --- coda biforcuta
for k,x in enumerate((-.165,-.115,-.065,-.022,.022,.065,.115,.165)):
    f=abs(x); piuma(f"Picchio_coda_{k}",(x*.35,.13+.01*(k%2),.40),(x*1.05,.34+1.1*f,.215-.75*f),.036,(0,.7,.7),SCURO,.012)
# --- zampe
for s in(-1,1):
    punta(f"Picchio_coscia_{s}",((s*.10,.02,.42),(s*.115,.0,.30),(s*.112,.0,.225)),[(0,.07),(.35,.082),(.75,.05),(1,.03)],CREMA,1,(0,1,0))
    punta(f"Picchio_zampa_{s}",((s*.112,0,.26),(s*.12,.006,.14),(s*.132,0,.03)),[(0,.023),(.5,.021),(.9,.024),(1,.026)],lambda p,i:tuple(q*(.8 if (p.z*38)%1<.16 else 1) for q in ZAMPE),1,(0,1,0))
    for k,(x,y) in enumerate(((.30,-.06),(.225,-.165),(.115,-.19),(.10,.15))):
        a=Vector((s*.132,0,.035)); b=Vector((s*x,y,.022)); d=(b-a).normalized()
        punta(f"Picchio_dito{s}_{k}",(a,a.lerp(b,.5)+Vector((0,0,.035)),b),[(0,.024),(.5,.021),(.85,.024),(1,.017)],ZAMPE,.9)
        punta(f"Picchio_artiglio{s}_{k}",(b-d*.008+Vector((0,0,.004)),b+d*.03+Vector((0,0,.012)),b+d*.05+Vector((0,0,-.018))),[(0,.016),(.5,.011),(1,.001)],tuple(q*.45 for q in ZAMPE),1)
tri=sum(len(p.vertices)-2 for o in COL.objects for p in o.data.polygons)
for w in bpy.context.window_manager.windows:
    for a in w.screen.areas:
        if a.type=="VIEW_3D":
            sh=a.spaces.active.shading; sh.type="SOLID"; sh.light="STUDIO"; sh.color_type="VERTEX"; r3=a.spaces.active.region_3d; r3.view_location=(0,0,.75); r3.view_distance=3.2; r3.view_rotation=Vector((-.8,1,-.18)).to_track_quat("-Z","Y")
result={"oggetti":len(COL.objects),"tri":tri}
