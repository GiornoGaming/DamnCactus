"""Pose del picchio da pochi parametri. D_osso = D_padre * T(testa) R T(-testa), con R negli assi del modello a riposo:
davanti -Y, sinistra +X; pitch > 0 = in avanti. Gambe con IK a due ossa verso un punto nel mondo o legato al bacino."""
import bpy, math, numpy as np
from mathutils import Matrix, Vector, Euler, Quaternion
G=math.radians
BASE=dict(px=0,py=0,pz=0,pitch=0,yaw=0,roll=0, sp1=0,sp2=0,neck=0,nyaw=0,npy=0, hp=0,hy=0,hr=0,jaw=0,c1=0,c2=0,t1=0,t2=0,tyaw=0, eye=0,
  flap=0,drop=0,back=0,out=0,elb=0,wri=0,twist=0,fea=0,feb=0,fec=0,fold=0, asim=0,
  fx=.132,fy=0,fz=.035,fpitch=0,fworld=1,fspread=0, curl=0,curlb=0)
# ali chiuse contro il fianco: valori della posa fold=1, sommati agli altri
FOLD=dict(back=78,drop=13,out=.075,elb=13,wri=19,twist=0)
def P(**k): d=dict(BASE); d.update(k); return d
def misto(a,b,t): return {k:a[k]*(1-t)+b[k]*t for k in a}
def R3(rx=0,ry=0,rz=0): return Euler((G(rx),G(ry),G(rz)),"XYZ").to_matrix().to_4x4()
def attorno(h,R): return Matrix.Translation(h) @ R @ Matrix.Translation(-h)
def rot_min(a,b): return a.rotation_difference(b).to_matrix().to_4x4()
class Rig:
    def __init__(s,ob):
        s.ob=ob; s.H={b.name:b.head_local.copy() for b in ob.data.bones}; s.T={b.name:b.tail_local.copy() for b in ob.data.bones}; s.M={b.name:b.matrix_local.copy() for b in ob.data.bones}; s.pa={b.name:(b.parent.name if b.parent else None) for b in ob.data.bones}; s.ordine=[b.name for b in ob.data.bones]
        for b in ob.pose.bones: b.rotation_mode="QUATERNION"
    def calcola(s,p):
        L={}; H=s.H; Dm={}
        L["pelvis"]=Matrix.Translation((p["px"],p["py"],p["pz"]))@attorno(H["pelvis"],R3(p["pitch"],p["roll"],p["yaw"]))
        for n,v in(("spine_01",(p["sp1"],0,0)),("spine_02",(p["sp2"],0,0)),("neck_01",(p["neck"],0,p["nyaw"])),("head",(p["hp"],p["hr"],p["hy"])),("jaw",(p["jaw"],0,0)),("crest_01",(p["c1"],0,0)),("crest_02",(p["c2"],0,0)),("tail_01",(p["t1"],0,p["tyaw"])),("tail_02",(p["t2"],0,p["tyaw"]*.5))): L[n]=attorno(H[n],R3(*v))
        L["neck_01"]=Matrix.Translation((0,p["npy"],0))@L["neck_01"]
        f=p["fold"]; w={k:p[k]+f*FOLD.get(k,0) for k in("flap","drop","back","out","elb","wri","twist")}
        for su,q in(("_l",1),("_r",-1)):
            fl=w["flap"]+q*p["asim"]; rot=R3(0,0,q*(w["back"]+fl))@R3(0,q*w["drop"],0)@R3(w["twist"],0,0)
            L["upperarm"+su]=Matrix.Translation((q*w["out"],0,0))@attorno(H["upperarm"+su],rot); L["lowerarm"+su]=attorno(H["lowerarm"+su],R3(0,q*w["elb"],0)); L["hand"+su]=attorno(H["hand"+su],R3(0,q*w["wri"],0))
            for n,k in(("feathers_a","fea"),("feathers_b","feb"),("feathers_c","fec")):                                     # le piume cedono attorno al loro bordo d'attacco
                a=(s.T[n+su]-H[n+su]).normalized(); ax=a.cross(Vector((0,1,0))).normalized(); L[n+su]=attorno(H[n+su],Matrix.Rotation(G(p[k]),4,ax))
            L["eye"+su]=attorno(H["eye"+su],R3(0,0,p["eye"]))
            for k in range(4):
                a=H[f"toe{k}_01{su}"]; b=s.T[f"toe{k}_02{su}"]; d=Vector((b.x-a.x,b.y-a.y,0)).normalized(); ax=d.cross(Vector((0,0,1))); c=-(p["curl"] if k<3 else p["curlb"])
                L[f"toe{k}_01{su}"]=attorno(a,Matrix.Rotation(G(c*.6),4,ax)); L[f"toe{k}_02{su}"]=attorno(H[f"toe{k}_02{su}"],Matrix.Rotation(G(c),4,ax))
        for n in s.ordine:
            if n.split("_")[0] in("thigh","calf","foot","toe0","toe1","toe2","toe3"): continue
            pa=s.pa[n]; Dm[n]=(Dm[pa] if pa else Matrix.Identity(4))@L.get(n,Matrix.Identity(4))
        DP=Dm["pelvis"]
        for su,q in(("_l",1),("_r",-1)):
            t=Vector((q*(p["fx"]+p["fspread"]),p["fy"],p["fz"])); Rf=R3(p["fpitch"]); A=t*p["fworld"]+(DP@t)*(1-p["fworld"]); Rl=(DP.to_3x3().to_4x4()@Rf).to_quaternion().slerp(Rf.to_quaternion(),p["fworld"]).to_matrix().to_4x4()
            h,k,a=H["thigh"+su],H["calf"+su],H["foot"+su]; l1,l2=(k-h).length,(a-k).length; hh=DP@h; v=A-hh; di=min(v.length,(l1+l2)*.999); di=max(di,abs(l1-l2)*1.02); v=v.normalized(); A=hh+v*di
            polo=(DP.to_3x3()@Vector((0,.8,-.45))); polo=(polo-v*polo.dot(v)).normalized(); x=(l1*l1-l2*l2+di*di)/(2*di); y=math.sqrt(max(0,l1*l1-x*x)); K=hh+v*x+polo*y
            Rt=rot_min(DP.to_3x3()@(k-h),K-hh)@DP.to_3x3().to_4x4(); Rc=rot_min(Rt.to_3x3()@(a-k),A-K)@Rt
            Dm["thigh"+su]=Matrix.Translation(hh) @ Rt @ Matrix.Translation(-h); Dm["calf"+su]=Matrix.Translation(K) @ Rc @ Matrix.Translation(-k); Dm["foot"+su]=Matrix.Translation(A) @ Rl @ Matrix.Translation(-a); s.tirata=(t*p["fworld"]+(DP @ t)*(1-p["fworld"])-A).length
            for i in range(4):
                for j in("01","02"): n=f"toe{i}_{j}{su}"; Dm[n]=Dm[s.pa[n]]@L[n]
        return Dm
    def applica(s,p,frame=None,prec=None):
        Dm=s.calcola(p); q={}
        for n in s.ordine:
            pa=s.pa[n]; loc=(Dm[pa].inverted() if pa else Matrix.Identity(4)) @ Dm[n]; B=s.M[n].inverted() @ loc @ s.M[n]; b=s.ob.pose.bones[n]; b.location=B.to_translation(); r=B.to_quaternion()
            if prec and n in prec and prec[n].dot(r)<0: r.negate()
            b.rotation_quaternion=r; q[n]=r.copy()
            if frame is not None: b.keyframe_insert("rotation_quaternion",frame=frame); b.keyframe_insert("location",frame=frame)
        return q
def punta(Dm,rig): return Dm["beak"]@rig.H["beak"]
# ---------- pose base
TRONCO=-.40                                                                                       # piano del cactus davanti al picchio appeso
FERMO=P(fold=1,t1=-8)
VOLO=P(pitch=66,sp1=-3,sp2=-5,neck=-22,hp=-34,drop=-34,elb=-6,wri=-6,t1=-34,t2=-8,c1=-10,c2=-6,fworld=0,fx=.10,fy=-.03,fz=.17,fpitch=70,curl=45,curlb=35)
APPESO=P(pitch=-16,py=.02,sp1=-2,sp2=-3,neck=-6,hp=16,npy=.03,fold=1,t1=-26,t2=-10,fx=.135,fy=TRONCO+.035,fz=.40,fpitch=-90,curl=16,curlb=16)
COLPO=dict(APPESO,sp1=5,sp2=7,neck=10,hp=-2,npy=-.03,c1=8,c2=10)
CARICA=dict(APPESO,pitch=-19,sp1=-9,sp2=-12,neck=-27,hp=41,npy=.06,c1=-6,c2=-8)
