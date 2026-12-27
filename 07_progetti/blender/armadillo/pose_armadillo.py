"""Pose dell'armadillo da pochi parametri. D_osso = D_padre * T(testa) R T(-testa), con R negli assi del modello a riposo:
davanti -Y, sinistra +X; pitch > 0 = in avanti. La schiena si piega in sei snodi uguali (una fascia per snodo). Quattro zampe con IK verso un punto nel mondo."""
import bpy, math
from mathutils import Matrix, Vector, Euler
G=math.radians; APERTA=165; ZAMPE=("al","ar","bl","br")                                 # a = davanti, b = dietro; l = sinistra (+X)
BASE=dict(px=0,py=0,pz=0,pitch=0,yaw=0,roll=0, arco=0,lato=0,torce=0, neck=0,nyaw=0,npy=0,npz=0,hp=0,hy=0,hr=0, t1=0,t2=0,tyaw=0, eye=0,eyep=0,blink=0,blr=0, el=0,er=0,eol=0,eor=0, gx=0,gy=0,gz=0)
for z in ZAMPE:
    for k in("x","y","z","p","r"): BASE[f"{z}_{k}"]=0.                                 # spostamento del piede, sua inclinazione, rullata sulla punta
PUNTA={"a":Vector((.192,-.462,.008)),"b":Vector((.303,.176,.008))}                       # punta delle unghie: li' la zampa rulla
def P(**k): d=dict(BASE); assert not set(k)-set(d),set(k)-set(d); d.update(k); return d
def misto(a,b,t): return {k:a[k]*(1-t)+b[k]*t for k in a}
def piu(a,**k): return {**a,**{n:a[n]+v for n,v in k.items()}}
def R3(rx=0,ry=0,rz=0): return Euler((G(rx),G(ry),G(rz)),"XYZ").to_matrix().to_4x4()
def attorno(h,R): return Matrix.Translation(h) @ R @ Matrix.Translation(-Vector(h))
def rot_min(a,b): return a.rotation_difference(b).to_matrix().to_4x4()
class Rig:
    def __init__(s,ob):
        s.ob=ob; B=ob.data.bones; s.H={b.name:b.head_local.copy() for b in B}; s.T={b.name:b.tail_local.copy() for b in B}; s.M={b.name:b.matrix_local.copy() for b in B}; s.pa={b.name:(b.parent.name if b.parent else None) for b in B}; s.ordine=[b.name for b in B]; s.manca={}
        for b in ob.pose.bones: b.rotation_mode="QUATERNION"
    def gamba(s,Dm,z,p):
        davanti=z[0]=="a"; su="_"+z[1]; q=1 if z[1]=="l" else -1; A,B,C=(("upperarm","lowerarm","hand") if davanti else ("thigh","calf","foot")); A+=su; B+=su; C+=su; H=s.H; DP=Dm[s.pa[A]]
        sp=Matrix.Translation((q*p[z+"_x"],p[z+"_y"]+p["gy"],p[z+"_z"]+p["gz"])); pu=PUNTA[z[0]].copy(); pu.x*=q; Rf=sp@attorno(pu,R3(p[z+"_r"]))@attorno(H[C],R3(p[z+"_p"])); t=Rf@H[C]
        h,k,a=H[A],H[B],H[C]; l1,l2=(k-h).length,(a-k).length; hh=DP@h; v=t-hh; di=max(min(v.length,(l1+l2)*.997),abs(l1-l2)*1.05); s.manca[z]=v.length-di; v=v.normalized(); t=hh+v*di
        polo=DP.to_3x3()@(Vector((q*.15,1,.1)) if davanti else Vector((q*.45,-1,.1))); polo=(polo-v*polo.dot(v)).normalized(); x=(l1*l1-l2*l2+di*di)/(2*di); y=math.sqrt(max(0,l1*l1-x*x)); K=hh+v*x+polo*y
        # riposo: il piano dell'arto e' lo stesso, quindi la rotazione minima basta
        Rt=rot_min(DP.to_3x3()@(k-h),K-hh)@DP.to_3x3().to_4x4(); Rc=rot_min(Rt.to_3x3()@(a-k),t-K)@Rt
        Dm[A]=Matrix.Translation(hh) @ Rt @ Matrix.Translation(-h); Dm[B]=Matrix.Translation(K) @ Rc @ Matrix.Translation(-k); Dm[C]=Matrix.Translation(t) @ Rf.to_3x3().to_4x4() @ Matrix.Translation(-a)
    def calcola(s,p,coda=True):
        H=s.H; L={}; Dm={}; I=Matrix.Identity(4)
        L["pelvis"]=Matrix.Translation((p["px"],p["py"],p["pz"]))@attorno(H["pelvis"],R3(p["pitch"],p["roll"],p["yaw"]))
        for i in range(6): L[f"spine_0{i+1}"]=attorno(H[f"spine_0{i+1}"],R3(p["arco"]/6,p["torce"]/6,p["lato"]/6))
        L["neck_01"]=Matrix.Translation((0,p["npy"],p["npz"]))@attorno(H["neck_01"],R3(p["neck"],0,p["nyaw"])); L["head"]=attorno(H["head"],R3(p["hp"],p["hr"],p["hy"]))
        for i in range(4): L[f"tail_0{i+1}"]=attorno(H[f"tail_0{i+1}"],R3(p["t1"] if i==0 else p["t2"]/3,0,p["tyaw"]*(.55 if i==0 else .5)))
        for su,q in(("_l",1),("_r",-1)):
            e=p["e"+su[1]]+1.1*max(0,q*(p["nyaw"]+p["hy"])); o=p["eo"+su[1]]-.3*max(0,q*(p["nyaw"]+p["hy"]))      # verso la corazza l'orecchio si piega avanti
            for n,k in(("ear_01",.65),("ear_02",.6)): L[n+su]=attorno(H[n+su],R3(e*k,q*o*k,0))                    # e > 0 orecchio in avanti, eo > 0 in fuori
            ax=(s.T["lid"+su]-H["lid"+su]).normalized(); L["eye"+su]=attorno(H["eye"+su],R3(p["eyep"],0,p["eye"])); b=min(1,p["blink"]+(p["blr"] if q<0 else 0)); L["lid"+su]=attorno(H["lid"+su],Matrix.Rotation(G(APERTA*b),4,ax))
        for n in s.ordine:
            if n[:-2] in("upperarm","lowerarm","hand","thigh","calf","foot"): continue
            pa=s.pa[n]; Dm[n]=(Dm[pa] if pa else I)@L.get(n,I)
        for z in ZAMPE: s.gamba(Dm,z,p)
        if coda:                                                                       # la coda sfiora terra e non ci entra
            for _ in range(8):
                basso=min((Dm[f"tail_0{i}"]@s.T[f"tail_0{i}"]).z-m for i,m in((2,.075),(3,.042),(4,.024)))
                if basso>=0: break
                h=Dm["tail_01"]@s.H["tail_01"]; g=min(6,-basso*110+.3); R_=attorno(h,Matrix.Rotation(G(g),4,(Dm["pelvis"].to_3x3()@Vector((1,0,0)))))
                for i in range(1,5): Dm[f"tail_0{i}"]=R_@Dm[f"tail_0{i}"]
        return Dm
    def applica(s,p,frame=None,prec=None):
        Dm=s.calcola(p); q={}
        for n in s.ordine:
            pa=s.pa[n]; loc=(Dm[pa].inverted() if pa else Matrix.Identity(4)) @ Dm[n]; B=s.M[n].inverted() @ loc @ s.M[n]; b=s.ob.pose.bones[n]; b.location=B.to_translation(); r=B.to_quaternion()
            if prec and n in prec and prec[n].dot(r)<0: r.negate()
            b.rotation_quaternion=r; q[n]=r.copy()
            if frame is not None: b.keyframe_insert("rotation_quaternion",frame=frame); b.keyframe_insert("location",frame=frame)
        return q
NASO=Vector((0,-1.035,.50))
def naso(Dm): return Dm["head"]@NASO
FERMO=P()
GIU=P(pz=.0,pitch=4,arco=14,neck=24,hp=16,el=10,er=10,eyep=8,t1=-6)
SU=P(pitch=-3,arco=-10,neck=-10,hp=-14,el=-8,er=-8)
GIRA=P(lato=26,nyaw=16,hy=20,hr=6,eye=8,tyaw=-18,el=6,er=-14)
PASSO=P(al_y=-.10,al_p=-6,ar_y=.10,ar_r=22,bl_y=.10,bl_r=22,br_y=-.05,br_z=.05,br_p=14,torce=4,roll=-3)
SCROLLA=P(roll=10,torce=-22,hr=16,pz=-.03,tyaw=20,blink=1,el=-10,er=12)
CHIUSI=P(blink=1); MEZZI=P(blink=.45)
