"""Movimenti del venditore (60 fps). Non cammina mai: compare gia' fermo e a mani vuote. Due clip: attesa (ciclo lungo) e vendita (quando chi gioca compra).
Corpo, gambe e testa vengono dalle attese recitate del Game Animation Sample di Epic, messe sulla sua figura curva. Le mani stanno raccolte davanti alla pancia e ogni tanto si strofinano: il ritmo e' quello di wash_hands (Motifect, Fab).
Una volta per giro si guarda intorno, prima a sinistra e poi a destra (look_around_idle di Mixamo: dall'attore solo tempi e giro di busto e testa).
Nella vendita la destra gira attorno al fianco, fruga dietro la vita sotto il mantello (che si scosta), poi porge. Le mani si toccano senza entrarsi dentro: si controlla con ../_comuni/compenetra.py.
blender -b --factory-startup venditore_rig_v001.blend -P anima_venditore.py   (prima, una volta: esporta_attese_gas.py e esporta_motifect.py in Unreal, poi leggi_mocap.py)"""
import bpy,sys; sys.path.insert(0,(__import__("os").path.abspath(__file__).replace("\\","/").split("07_progetti")[0]+"07_progetti/blender/_comuni")); from moto import *; import naturale as na
from mathutils import Quaternion
MO=(__import__("os").path.abspath(__file__).replace("\\","/").split("07_progetti")[0]+"05_animazioni/mocap/npz/"); ob=bpy.data.objects["SK_Venditore_Rig"]; rig=Rig(ob); H,T_=rig.H,rig.T; DITA=("index","middle","ring","pinky"); V3=lambda v:Vector([float(x) for x in v])
SCHIENA=["pelvis",*[f"spine_0{i}" for i in range(1,6)],"neck_01","neck_02","head","clavicle_l","clavicle_r"]
def leggi(n): z=np.load(MO+n+".npz"); q=list(z["nomi"]); return z["M"].astype(float),q
_,NOMI=leggi("M_Relaxed_Stand_Idle_Loop"); IX={n:i for i,n in enumerate(NOMI)}
DRITTO=na.raddrizza(leggi("M_Neutral_Stand_Idle_Loop")[0][:,:,:3,:3].mean(0))                           # l'attore in piedi, simmetrico: da qui si misura quanto si piega
def recita(pezzi,sfuma=26,lento=1.18,chiudi=True):
    """[(clip,da,a)] -> una ripresa sola, rallentata, che torna al punto di partenza."""
    S=[leggi(n)[0][a:b] for n,a,b in pezzi]; X=na.incolla(S,sfuma)
    if chiudi: t=np.linspace(0,1,sfuma).reshape(-1,1,1,1); t=t*t*(3-2*t); X=np.concatenate([X[sfuma:-sfuma],X[-sfuma:]*(1-t)+X[:sfuma]*t]); X=np.concatenate([X,X[:1]])
    n=int((len(X)-1)*lento); u=np.arange(n+1)/n*(len(X)-1); i=np.minimum(u.astype(int),len(X)-2); w=(u-i)[:,None,None,None]; Y=X[i]*(1-w)+X[i+1]*w; Y[...,:3,:3]=na.raddrizza(Y[...,:3,:3]); return Y
def cornice(f,n): f=Vector(f).normalized(); n=Vector(n); n=(n-f*n.dot(f)).normalized(); k=n.cross(f); return Matrix((f,n,k)).transposed()
RIP={"_l":cornice((.66,0,-.75),(.75,0,.66)),"_r":cornice((-.66,0,-.75),(-.75,0,.66))}
def mano_q(su,punta,dorso): return (cornice(punta,dorso)@RIP[su].transposed()).to_quaternion()
def arto(Dm,a,b,c,Rp,W,polo,Rf):
    """Due ossa verso il punto W; Rp e' la rotazione del padre, Rf quella dell'estremita'."""
    h,k,w=H[a],H[b],H[c]; l1,l2=(k-h).length,(w-k).length; s=Dm[rig.pa[a]]@h; v=V3(W)-s; d=min(v.length,(l1+l2)*.996); v.normalize(); p=V3(polo); p=(p-v*p.dot(v)).normalized(); x=(l1*l1-l2*l2+d*d)/(2*d); y=math.sqrt(max(0,l1*l1-x*x)); K=s+v*x+p*y; W=s+v*d
    Ra=rot_min(Rp @ (k-h),K-s) @ Rp.to_4x4(); Rb=rot_min(Ra.to_3x3() @ (w-k),W-K) @ Ra; Dm[a]=Matrix.Translation(s) @ Ra @ Matrix.Translation(-h); Dm[b]=Matrix.Translation(K) @ Rb @ Matrix.Translation(-k); Dm[c]=Matrix.Translation(W) @ Rf.to_4x4() @ Matrix.Translation(-w)
def dita(L,su,m,q,p):
    """m, q, p: gradi alle nocche e al pollice; ogni dito e' un po' diverso dagli altri"""
    s=1 if su=="_l" else -1
    for i,d in enumerate(DITA): e=1+.12*(i-1.5); L[d+"_01"+su]=(0,s*m*e,0); L[d+"_02"+su]=(0,s*q*e,0); L[d+"_03"+su]=(0,s*q*.6*e,0)
    L["thumb_01"+su]=(0,s*p*.5,s*p*.9); L["thumb_02"+su]=(0,s*p*.5,s*p*.4); L["thumb_03"+su]=(0,s*p*.5,0)
# ---- la sua figura: schiena curva e testa bassa, aggiunte sopra l'attore
CURVA={"pelvis":2,"spine_01":3,"spine_02":5,"spine_03":7,"spine_04":9,"spine_05":11,"neck_01":13,"neck_02":15,"head":17,"clavicle_l":11,"clavicle_r":11}
KS=.95/.906
def corpo(Y,piu,forza):
    """Y: ripresa. piu [N+1, canali]: schiena, lato, torce, testa giu', gira, inclina, bacino x y z. forza: quanto si sente l'attore. -> matrici di schiena, gambe e testa per ogni fotogramma"""
    N=len(Y)-1; P=Y[:,:,:3,3]; piedi=(P[0,IX["foot_l"]]+P[0,IX["foot_r"]])/2; giu=np.zeros(N+1); COR=(H["calf_l"]-H["thigh_l"]).length+(H["foot_l"]-H["calf_l"]).length
    # il bacino scende quanto basta perche' nessuna gamba resti tesa come un bastone
    for f in range(N+1):
        d=Quaternion().slerp(Matrix((Y[f,IX["pelvis"],:3,:3]@DRITTO[IX["pelvis"]].T).tolist()).to_quaternion(),forza).to_matrix(); b=np.array(H["pelvis"])+piu[f,6:9]+(P[f,IX["pelvis"]]-piedi)*KS-np.array([0,.02,.95-H["foot_l"].z])
        for su in("_l","_r"): h=b+np.array(d@(H["thigh"+su]-H["pelvis"])); c="foot"+su; pf=(P[f,IX[c]]-piedi)*KS; w=np.array([pf[0]*.86,pf[1]*.9+.02,H[c].z+(P[f,IX[c],2]-P[0,IX[c],2])*KS]); o_=np.hypot(*(h-w)[:2]); giu[f]=max(giu[f],h[2]-w[2]-math.sqrt(max(0,(COR*.982)**2-o_*o_)))
    k=20; q=np.concatenate([giu[-k-1:-1],giu,giu[1:k+1]]) if abs(giu[0]-giu[-1])<1e-3 else np.pad(giu,k,mode="edge"); q=np.array([q[i:i+2*k+1].max() for i in range(N+1)]); q=np.concatenate([q[-k-1:-1],q,q[1:k+1]]) if abs(giu[0]-giu[-1])<1e-3 else np.pad(q,k,mode="edge"); w=np.hanning(2*k+3)[1:-1]; giu=np.convolve(q,w/w.sum(),"valid"); print("BACINO scende",giu.min().round(3),giu.max().round(3)); o=[]
    for f in range(N+1):
        s,la,to,gi,ga,hr,bx,by,bz=piu[f]; Dm={"root":I4.copy()}
        for n in SCHIENA:
            d=Quaternion(Matrix((Y[f,IX[n],:3,:3]@DRITTO[IX[n]].T).tolist()).to_quaternion()); d=Quaternion().slerp(d,forza); i=SCHIENA.index(n) if n in SCHIENA[:9] else 5; k=min(i,5)/5; t=max(0,i-5)/3
            R=(R3(CURVA[n]+s*k+gi*t,la*k+hr*t,to*k+ga*t).to_3x3())@d.to_matrix()
            h=H[n]; w=(Vector((bx,by,bz-giu[f]))+h+V3(((P[f,IX["pelvis"]]-piedi)*KS-np.array([0,.02,.95-H["foot_l"].z])))) if n=="pelvis" else Dm[rig.pa[n]]@h
            Dm[n]=Matrix.Translation(w)@R.to_4x4()@Matrix.Translation(-h)
        for su,q in(("_l",1),("_r",-1)):
            a,b,c="thigh"+su,"calf"+su,"foot"+su; pf=(P[f,IX[c]]-piedi)*KS; p0=(P[0,IX[c]]-piedi)*KS; v=P[f,IX["ball"+su]]-P[f,IX[c]]; v0=P[0,IX["ball"+su]]-P[0,IX[c]]
            yaw=math.atan2(v[0],-v[1])-math.atan2(H_P[su][0],-H_P[su][1]); alza=math.degrees(math.atan2(v0[2],np.hypot(*v0[:2]))-math.atan2(v[2],np.hypot(*v[:2]))); Rf=(Matrix.Rotation(yaw*.8,4,"Z")@R3(alza)).to_3x3()
            W=V3((pf[0]*.86,pf[1]*.9-.0+.02,H[c].z+(pf[2]-p0[2]))); g=P[f,IX[b]]-(P[f,IX[a]]+P[f,IX[c]])/2; arto(Dm,a,b,c,Dm["pelvis"].to_3x3(),W,(g[0],g[1]-.06,g[2]),Rf)
        o.append(Dm)
    return o
H_P={"_l":(T_["foot_l"]-H["foot_l"]),"_r":(T_["foot_r"]-H["foot_r"])}
SU_=(0,0,1)
def tra(a,b,t): return a.slerp(b,t)
def scena(Y,piu,sx,dx,dsx,ddx,spalle,ciclo,forza=1.,vento=1.):
    """sx, dx: (polso [N+1,3], verso della mano [quaternioni], gomito [N+1,3], quanto il braccio pende 0-1) come se il petto restasse nella prima posa; dsx, ddx: gradi delle dita; spalle [N+1,4]: quanto salgono e vanno indietro, sinistra e destra. Le parti appese seguono da sole."""
    N=len(Y)-1; DD=corpo(Y,piu,forza); f_=range(N+1); c0=DD[0]["spine_05"].copy(); PO=np.empty((N+1,2,3)); GI=[]; SEG=.88
    # le due mani seguono il petto insieme, quasi del tutto: cosi' quando si toccano restano a contatto
    for f in f_:
        M=DD[f]["spine_05"]@c0.inverted(); r=Quaternion().slerp(M.to_quaternion(),SEG); GI.append(r); p0=DD[0]["spine_05"]@H["spine_04"]; p1=DD[f]["spine_05"]@H["spine_04"]
        for j,(pt,su) in enumerate(((sx,"_l"),(dx,"_r"))):
            a=V3(pt[0][f]); s_=H["upperarm"+su]; k=float(pt[3][f]); an_=(DD[f]["pelvis"]@H["pelvis"]).x-(DD[0]["pelvis"]@H["pelvis"]).x-(DD[f]["clavicle"+su]@s_-DD[0]["clavicle"+su]@s_).x; an_=max(0,an_) if j==0 else min(0,an_)      # se il fianco sporge, la mano gli sta fuori
            PO[f,j]=np.array((p0+(p1-p0)*SEG+r@(a-p0))*(1-k)+(a+DD[f]["clavicle"+su]@s_-DD[0]["clavicle"+su]@s_+Vector((an_,0,0)))*k)     # un braccio che pende resta a piombo sotto la spalla
    PO=na.molla(PO.reshape(N+1,6),4.5,.9,ciclo).reshape(N+1,2,3)
    for f in f_:
        Dm=DD[f]; L={}; dita(L,"_l",*dsx[f]); dita(L,"_r",*ddx[f])
        for j,(su,s,(p,q,g,k)) in enumerate((("_l",1,sx),("_r",-1,dx))):
            c="clavicle"+su; Dm[c]=Dm[c]@attorno(H[c],R3(0,-s*spalle[f][2*j],s*spalle[f][2*j+1])); arto(Dm,"upperarm"+su,"lowerarm"+su,"hand"+su,Dm[c].to_3x3(),PO[f,j],GI[f]@V3(g[f]),(Quaternion().slerp(GI[f],1-.85*float(k[f]))@q[f]).to_matrix())
        for n in rig.ordine:
            if n.split("_")[0] in(*DITA,"thumb"): Dm[n]=Dm[rig.pa[n]]@attorno(H[n],R3(*L[n]))
    # barattoli, pinzetta e cannuccia: pendoli corti alla cintura; verso il corpo si fermano
    for i,n in enumerate(("barattolo_1","barattolo_2","barattolo_3","pinzetta","cannuccia")):
        pt=np.array([DD[f]["pelvis"]@H[n] for f in f_]); an=na.pendolo(pt,.085+.012*i,.10,ciclo); nx,ny=H[n].x,H[n].y; m=math.hypot(nx,ny); nx,ny=nx/m,ny/m
        for f in f_:
            b=DD[f]["pelvis"].to_euler("XYZ"); ax,ay=an[f]; fuori=ay*-nx+ax*ny; ri=max(0,-(fuori+3)) if False else 0
            DD[f][n]=Matrix.Translation(DD[f]["pelvis"]@H[n])@Matrix.Rotation(b.z,4,"Z")@R3(ax*1.3,ay*1.3)@Matrix.Translation(-H[n])
    # mantello: ogni fila pende dal petto, ogni pezzo piu' in basso arriva piu' tardi
    w=na.rumore(N,.55,11,2,ciclo)*vento
    for k,x_ in(("dx",-1),("c",0),("sx",1)):
        pt=np.array([DD[f]["spine_05"]@H[f"mantello_{k}_1"] for f in f_]); im=na.molla(np.unwrap([DD[f]["spine_05"].to_euler("XYZ").z for f in f_]),1.6,.6,ciclo); pa=None
        for i in range(4):
            pt_=na.molla(pt,3.2/(1+.55*i),.55,ciclo); an=na.pendolo(pt_,.22+.16*i,.22,ciclo); n=f"mantello_{k}_{i+1}"; im=na.molla(im,1.9-.25*i,.6,ciclo); s=max(1,int(5+5*i)); q=np.roll(w[:-1],s,0) if ciclo else np.vstack([np.repeat(w[:1],s,0),w[:-s]])[:N]; q=np.vstack([q,q[:1] if ciclo else q[-1:]])
            for f in f_:
                h=(DD[f]["spine_05"] if i==0 else DD[f][f"mantello_{k}_{i}"])@H[n]; ax=1.5+.6*i+an[f,0]*1.6+q[f,0]*(.5+.45*i); ay=an[f,1]*1.6+q[f,1]*(.4+.4*i)+x_*.6; ax=max(ax,-.5)
                Rm=(Matrix.Rotation(im[f],4,"Z")@R3(ax,ay)).to_3x3(); l=T_[n]-H[n]; ta=h+Rm@l
                # la stoffa si posa sul corpo: in parte lo segue, e non ci entra mai
                for co,mi in(APPOGGIO[i]+([(g_,0.) for g_,k_ in(("thigh_l",1),("thigh_r",-1)) if x_*k_>=0] if i>1 else [])):
                    B=DD[f][co]; q_=B@T_[n]; ta=ta.lerp(q_,mi); no=(B.to_3x3()@Vector((0,1,0))).normalized(); no.z=0; no.normalize(); de=.012+(q_-ta).dot(no); ta+=no*max(0,de)
                # la mano che fruga dietro il fianco solleva il lembo: il pezzo di stoffa le passa sempre dietro
                for su,k_ in(("_r","dx"),("_l","sx")):
                    if k not in(k_,"c"): continue
                    for o_,p_,ra in(("hand",H["hand"+su],.100),("hand",(H["hand"+su]+H["middle_01"+su])/2,.102),("middle_02",H["middle_02"+su],.085),("lowerarm",H["lowerarm"+su].lerp(H["hand"+su],.65),.118),("lowerarm",H["lowerarm"+su].lerp(H["hand"+su],.25),.112),("lowerarm",H["lowerarm"+su],.085)):
                        p=DD[f][o_+su]@p_; t=(h.z-p.z)/max(.05,h.z-ta.z); vic=dolce(.36,.26,abs(p.x-(h.x+(ta.x-h.x)*min(1,max(0,t)))))*dolce(-.30,.0,t)*dolce(1.75,1.35,t)
                        if vic>0: t_=min(1,max(.40,t)); ta.y+=vic*max(0,p.y+ra-(h.y+(ta.y-h.y)*t_))/t_
                DD[f][n]=Matrix.Translation(h)@(rot_min(Rm@l,ta-h)@Rm.to_4x4())@Matrix.Translation(-H[n])
    return DD
# ---- posizioni delle mani (nel mondo, con il corpo nella prima posa)
def pq(N,K):
    """Verso della mano lungo tappe passanti, senza fermarsi in ognuna."""
    Q=[np.array(K[0][1])]
    for _,q in K[1:]: q=np.array(q); Q.append(q if q@Q[-1]>0 else -q)
    return [Quaternion(x).normalized() for x in na.filo([(k[0],q) for k,q in zip(K,Q)],N)]
APPOGGIO=[[("spine_03",.65)],[("pelvis",.60)],[("pelvis",.40)],[("pelvis",.22)]]
# raccolte: la sinistra davanti alla pancia, il palmo verso di se'; la destra le sta sopra, posata sul dorso
FL,NL=Vector((-1,-.10,-.20)).normalized(),Vector((-.10,-.78,.62)); NL=(NL-FL*NL.dot(FL)).normalized(); QL=mano_q("_l",FL,NL); FR=Vector((1,-.06,-.30)).normalized(); NR=(NL-FR*NL.dot(FR)).normalized(); QR=mano_q("_r",FR,NR)
CEN=Vector((-.010,-.440,1.085)); SPESSO=.088                                                                    # punto dove si toccano; quanto e' spessa una mano
WL=np.array(CEN-FL*.090); WR=np.array(CEN+NL*SPESSO-FR*.072+Vector((0,0,.008))); GR=[(1.05,.40,-.42),(-.9,.55,-.45)]
PL,PR=np.array([.420,-.05,.835]),np.array([-.420,-.05,.835]); QPL=mano_q("_l",(.10,-.12,-1),(1,-.25,.10)); QPR=mano_q("_r",(-.10,-.12,-1),(-1,-.25,.10)); GP=[(1,.55,-.1),(-1,.55,-.1)]
DL,DR,MOL=(20,28,12),(-16,6,2),(20,28,10)
def strofina(N,tratti):
    """Il movimento relativo delle mani dell'attore che se le lava, preso dove si toccano e rallentato: [N+1,3] metri (lungo le dita, di traverso, rotazione in gradi)."""
    M,q=leggi("wash_hands"); p=lambda s:(M[:,q.index(s+"Hand"),:3,3]+M[:,q.index(s+"HandMiddle1"),:3,3])/2; d=(p("Right")-p("Left"))[95:415]; d=na.molla(d-d.mean(0),5,1.); o=np.zeros((N+1,3))
    for a,b,k in tratti:
        n=b-a; u=np.linspace(0,len(d)-1,n+1); i=np.minimum(u.astype(int),len(d)-2); w=(u-i)[:,None]; x=d[i]*(1-w)+d[i+1]*w; fi=np.array([dolce(0,40,f)*dolce(n,n-50,f) for f in range(n+1)])[:,None]; o[a:b+1]+=x[:,[1,2,0]]*fi*k*np.array([.92,.80,260])
    return o
def raccolte(N,sf,re=0):
    """Polsi e versi con le mani raccolte; sf e' lo strofinare."""
    wl=np.repeat(WL[None],N+1,0); wr=wl*0+WR; T=np.array(FL.cross(NL)); wr=wr+sf[:,:1]*np.array(FR)+sf[:,1:2]*T; wl=wl-.35*sf[:,:1]*np.array(FR)-.25*sf[:,1:2]*T; z=np.zeros((N+1,3)); z[:,2]=re
    return wl+z,wr+z,[Quaternion(NL,G_(-.3*s))@QL for s in sf[:,2]],[Quaternion(NL,G_(s))@QR for s in sf[:,2]]
def sguardo(N,da):
    """Il giro di busto e testa dell'attore che si guarda intorno, ridotto e senza strappi, dal fotogramma da: (petto, testa) in gradi; parte e finisce a zero."""
    z=np.load(MO+"mixamo_look_around_idle.npz"); X,RI,q=z["M"].astype(float),z["R"].astype(float),list(z["nomi"]); o=[]
    for b,k,l in(("Spine2",.55,42),("Head",.75,88)):
        D=X[:,q.index(b),:3,:3]@RI[q.index(b),:3,:3].T; g=np.degrees(np.unwrap(np.arctan2(D[:,1,0],D[:,0,0]))); g=l*np.tanh((g-g[0])*k/l); g-=np.linspace(0,g[-1],len(g)); o.append(np.interp((np.arange(N+1)-da)/1.3,np.arange(len(g)),g,left=0,right=0))
    return o
def attesa():
    A,R_="M_Relaxed_Stand_Idle_",lambda n:len(leggi("M_Relaxed_Stand_Idle_"+n)[0]); Y=recita([(A+"Loop",0,430),(A+"Break_v02",0,R_("Break_v02")),(A+"Loop",120,430),(A+"Loop",90,390),(A+"Break_v12",0,R_("Break_v12")),(A+"Loop",200,440)]); N=len(Y)-1; re=na.respiro(N,11,3); r=na.rumore(N,.35,7,6); v12=int((404+R_("Break_v02")-26+310-26+300-26)*1.18); SG=v12-int(300*1.18)+34; f12=v12+int(R_("Break_v12")*1.18); print("ATTESA",N,"sguardo",SG,SG+312,"v12",v12,f12)
    piu=np.zeros((N+1,9)); piu[:,0]=-1.8*re+1.0*r[:,0]; piu[:,3]=1.2*re+2.0*r[:,1]; piu[:,4]=2.5*r[:,2]; piu[:,5]=1.6*r[:,3]
    # guarda le mani mentre le strofina, poi alza la testa verso l'orizzonte
    F2=N-312; ST=[(150,520,1.),(F2,F2+270,.8)]; sg=na.salti([(0,(0,0)),(140,(7,-3)),(380,(3,2)),(500,(-8,-14)),(640,(-5,-10)),(720,(0,0)),(v12+150,(-9,13)),(v12+330,(-7,-4)),(v12+430,(0,0)),(F2,(6,4)),(N-111,(0,0))],N); piu[:,3:5]+=na.molla(sg,.6,.85,True)
    pe_,te_=sguardo(N,SG); ap=np.abs(pe_)/42; piu[:,2]+=pe_; piu[:,4]+=te_-pe_; piu[:,6]+=.018*np.sin(np.radians(pe_)); piu[:,0]+=4*ap; piu[:,3]-=7*np.abs(te_)/88; piu[:,5]-=.07*te_
    sf=strofina(N,ST); a=na.rumore(N,.6,31,4); wl,wr,ql,qr=raccolte(N,sf,.006*re+.003*a[:,0]); gs=np.clip(pe_/30,0,1)[:,None]*np.array([.006,-.022,.004]); wl=wl+gs; wr=wr+gs      # girando a sinistra le mani si staccano un poco dalla pancia, insieme
    # a meta' lascia cadere le braccia, cambia gamba, si guarda intorno; poi le mani si ritrovano, prima una e poi l'altra
    P=Y[:,:,:3,3]; T0,T1=v12+20,f12-250; o={}; di=na.molla(na.salti([(0,0.),(T0+160,1.),(T0+176,.1),(T0+190,.8),(T0+206,0)],N),3,.8,True)[:,0]
    for su,s,w,q,pe,qp,D0,rit,g0,gp in(("_l",1,wl,ql,PL,QPL,DL,9,GR[0],GP[0]),("_r",-1,wr,qr,PR,QPR,DR,0,GR[1],GP[1])):
        t=na.filo([(0,0.),(T0+rit,0.),(T0+64+rit,1.),(T1-rit,1.),(T1+82-rit,0.),(N,0.)],N)[:,0]; b=P[:,IX["hand"+su]]-P[:,IX["upperarm"+su]]; h=pe+(b-b[T0+100])*np.array([.55,.75,.8]); h[:,0]=s*np.maximum(s*h[:,0],.40); arco=np.sin(np.pi*t)[:,None]; tm=np.maximum(0,np.minimum(1,t))
        p=w*(1-t[:,None])+h*t[:,None]+arco*np.array([s*.150,-.105,.035]); lat=np.minimum(1,tm*1.5)*0
        R=Y[:,IX["hand"+su],:3,:3]; qd=[tra(q[f],Quaternion().slerp(Matrix((R[f]@R[T0+100].T).tolist()).to_quaternion(),.6)@qp,float(tm[f])) for f in range(N+1)]; go=np.array(g0)*(1-t[:,None])+np.array(gp)*t[:,None]
        e=np.array(D0)*(1-t[:,None])+np.array(MOL)*t[:,None]+np.array([14,18,4])*arco*-.6+np.array([10,12,4])*ap[:,None]; e[:,0]+=3*a[:,1]+abs(sf[:,0])*160; e[:,1]+=4*a[:,2]+(26*di if s<0 else 0); e[:,0]+=22*di if s<0 else 0; o[su]=((p,qd,go,tm),e)
    sp=np.zeros((N+1,4)); sp[:,0]=sp[:,2]=1.5*re+3*ap; return scena(Y,piu,o["_l"][0],o["_r"][0],o["_l"][1],o["_r"][1],sp,True,.68)
# ---- vendita: alza la testa e ti guarda, la destra va dietro il fianco sotto il mantello e fruga mentre lui continua a guardarti, torna davanti e porge, aspetta, chiude la mano su cio' che riceve e se la riporta alla pancia, contento
NV=520; PORGE,CHIUDE=212,306
def vendita():
    Y=recita([("M_Relaxed_Stand_Idle_Loop",26,26+int(NV/1.18)+60)],lento=1.18,chiudi=False)[:NV+1]; N=NV; r=na.rumore(N,.5,9,6,False); en=na.tappe([(0,0.),(40,1.),(N-50,1.),(N,0.)],N); fine=na.tappe([(0,1.),(N-40,1.),(N,0.)],N)
    #      schiena lato torce giu' gira incl   bx    by    bz
    K=[(0,(0,0,0,0,0,0,0,0,0)),(6,(-3,0,2,-10,2,-4,0,.004,0)),(34,(0,2,-5,-4,-8,2,.022,-.004,-.004)),(62,(5,5,-17,9,-15,3,.040,.006,-.012)),(98,(4,6,-19,-2,7,-4,.042,.008,-.014)),(118,(5,5,-17,-1,8,-6,.038,.006,-.016)),(140,(3,3,-9,2,2,-2,.022,-.004,-.008)),(168,(10,-2,14,-10,-6,3,-.024,-.046,-.016)),(PORGE+22,(11,-2,14,-13,-5,-6,-.028,-.050,-.018)),(PORGE+52,(13,-3,16,-12,-6,-8,-.030,-.056,-.020)),(CHIUDE-12,(11,-2,13,-2,-4,-3,-.024,-.050,-.018)),(CHIUDE+16,(4,0,3,10,1,0,-.004,-.020,-.008)),(CHIUDE+64,(6,1,-1,13,3,2,.006,-.010,-.008)),(CHIUDE+108,(2,0,0,-6,-1,-3,.004,-.004,-.002)),(CHIUDE+132,(8,0,1,12,0,0,0,-.010,-.008)),(CHIUDE+162,(1,0,0,0,0,0,0,0,0)),(N-34,(0,0,0,0,0,0,0,0,0))]
    t=na.salti(K,N); piu=na.molla(t,np.array([1.15,1.05,1.2,1.8,1.7,1.5,1.0,1.0,1.1]),np.array([.86,.86,.84,.74,.76,.74,.9,.9,.9])); piu[:,3]+=(r[:,1:2]*1.4*en)[:,0]; piu[:,5]+=(r[:,2:3]*1.4*en)[:,0]; piu*=fine
    sf=strofina(N,[(CHIUDE+58,N-40,.9)]); wl,wr,ql,qr=raccolte(N,sf)
    # la destra: un arco solo attorno al fianco, tre piccole ricerche, fuori, avanti
    PA_,DE=np.array([-.405,-.150,1.045]),np.array([-.270,.165,1.000]); OF=np.array([-.205,-.640,1.150]); WR0=WR
    p=na.filo([(0,WR0),(26,WR0+[-.004,-.006,.006]),(52,(-.300,-.330,1.060)),(66,PA_),(80,(-.410,.045,1.020)),(98,DE),(108,DE+[.022,.004,-.030]),(118,DE+[-.012,.004,.012]),(130,DE+[.028,.008,-.024]),(138,DE+[.010,.004,.0]),(154,(-.405,.060,1.020)),(168,PA_+[.0,-.02,.02]),(188,(-.300,-.440,1.105)),(PORGE,OF),(PORGE+30,OF+[.004,.010,-.014]),(PORGE+46,OF+[-.004,-.030,.008]),(PORGE+66,OF+[0,.004,-.008]),(CHIUDE-14,OF+[.0,.008,-.012]),(CHIUDE+6,OF+[0,.040,-.022]),(CHIUDE+32,(-.245,-.545,1.150)),(CHIUDE+48,WR0+[-.030,-.050,.030]),(CHIUDE+64,WR0),(N,WR0)],N)
    st=np.array([dolce(CHIUDE+44,CHIUDE+66,f) for f in range(N+1)])[:,None]; p=p+(wr-WR0)*st; p=na.molla(p,5.5,.85); WD=[]
    qs,qd_,qo,qt=mano_q("_r",(.05,-.35,-.94),(-1,-.10,.05)),mano_q("_r",(.62,.10,-.78),(.10,1,.20)),mano_q("_r",(.14,-1,.05),(-.20,-.05,-1)),mano_q("_r",(.55,-.80,.05),(-.75,-.35,-.35))
    qk=pq(N,[(0,QR),(24,QR),(60,qs),(76,mano_q("_r",(.12,-.05,-1),(-1,.25,.05))),(96,qd_),(138,qd_),(158,mano_q("_r",(.12,-.05,-1),(-1,.25,.05))),(172,qs),(PORGE-14,qo),(CHIUDE-4,qo),(CHIUDE+28,qt),(CHIUDE+56,QR),(N,QR)]); qk=[tra(qk[f],qr[f],float(st[f,0])) for f in range(N+1)]
    G=lambda *x:x; po=na.filo([(0,GR[1]),(30,GR[1]),(66,(-.8,.75,-.2)),(96,(-1,.50,.0)),(138,(-1,.50,.0)),(168,(-.8,.75,-.3)),(PORGE-10,(-.75,.35,-.8)),(CHIUDE,(-.75,.35,-.8)),(CHIUDE+56,GR[1]),(N,GR[1])],N)
    di=na.molla(na.salti([(0,DR),(30,(12,18,6)),(82,(14,14,6)),(98,(34,34,12)),(108,(14,18,4)),(118,(38,36,16)),(128,(18,20,6)),(136,(58,58,26)),(PORGE-34,(46,44,20)),(PORGE-16,(6,10,-12)),(PORGE+38,(24,28,-4)),(PORGE+48,(5,9,-12)),(PORGE+60,(22,26,-4)),(PORGE+72,(6,10,-12)),(CHIUDE-6,(64,62,28)),(CHIUDE+24,DR)],N),np.array([3.4,2.8,3.6]),.75); r2=na.rumore(N,.9,41,3,False)*en; di+=1.8*r2
    # la sinistra resta alla pancia, cede un poco mentre l'altra e' via, poi le va incontro
    q=na.molla(na.salti([(0,(0,0,0)),(30,(.012,-.008,-.004)),(66,(.022,-.014,-.010)),(150,(.028,-.024,.004)),(CHIUDE+18,(.012,-.022,.008)),(CHIUDE+50,(0,0,0))],N),1.5,.85)*fine+.003*r[:,3:6]*en; dl=na.molla(na.salti([(0,DL),(36,(40,46,20)),(CHIUDE+14,(14,20,4)),(CHIUDE+52,DL)],N),2.4,.8)
    sp=na.molla(na.salti([(0,(0,0,0,0)),(28,(0,0,5,4)),(54,(2,0,9,15)),(140,(1,0,4,4)),(166,(0,0,2,-9)),(CHIUDE+8,(0,0,0,0)),(CHIUDE+108,(3,0,3,0)),(CHIUDE+134,(0,0,0,0))],N),1.7,.8)
    return scena(Y,piu,(wl+q,ql,[GR[0]]*(N+1),np.zeros(N+1)),(p,qk,po,np.zeros(N+1)),dl,di,sp,False)
if __name__=="__main__":
    a=attesa(); v=vendita(); anima(rig,"Venditore","venditore",dict(attesa=(lambda f:a[f],len(a)-1,True,None),vendita=(lambda f:v[f],len(v)-1,False,None)),dict(vendita=dict(porge_s=round(PORGE/60,3),riceve_s=round(CHIUDE/60,3))))
