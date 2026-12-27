"""Movimenti comuni: ossa ruotate negli assi del modello a riposo (davanti -Y, sinistra +X), zampe con IK verso un punto nel mondo, chiavi su ogni fotogramma a 60 fps.
Una posa e' (L,G): L {osso:(rx,ry,rz[,tx,ty,tz])} in gradi e unita'; G {zampa:(x,y,z[,punta,rullata])} spostamento del piede (x verso l'esterno)."""
import bpy, math, json, numpy as np
from mathutils import Matrix, Vector, Euler
G_=math.radians; S=lambda u:math.sin(2*math.pi*u); C=lambda u:math.cos(2*math.pi*u); I4=Matrix.Identity(4)
dolce=lambda a,b,x:(lambda q:q*q*(3-2*q))(max(0,min(1,(x-a)/(b-a)))); campana=lambda f,c,l:dolce(c-l,c,f)*dolce(c+l,c,f); cos=lambda t:.5-.5*math.cos(math.pi*t); scatto=lambda t:t**2.2; frena=lambda t:1-(1-t)**2.4
def battito(f,c,ch=3,ap=5): return dolce(c-ch,c,f)*dolce(c+ap+1,c+1,f)
def R3(rx=0,ry=0,rz=0): return Euler((G_(rx),G_(ry),G_(rz)),"XYZ").to_matrix().to_4x4()
def attorno(h,R): return Matrix.Translation(h) @ R @ Matrix.Translation(-Vector(h))
def rot_min(a,b): return a.rotation_difference(b).to_matrix().to_4x4()
def chiavi(K,f):
    """K: [(fotogramma, dict, andamento)]; le voci che mancano valgono 0."""
    for (a,A,_),(b,B,e) in zip(K[:-1],K[1:]):
        if f<=b: t=e((f-a)/(b-a)); return {k:A.get(k,0)*(1-t)+B.get(k,0)*t for k in {**A,**B}}
    return dict(K[-1][1])
def zampa(ph,du,A,alza,rul=0,pun=0):
    """y, z, punta, rullata: in appoggio il piede arretra a velocita' costante, in volo raccorda le due velocita'."""
    ph%=1
    if ph<du: t=ph/du; return -A/2+A*t,0.,0.,rul*dolce(.62,1,t)**1.5
    t=(ph-du)/(1-du); v=A/du*(1-du); h0,h1,h2,h3=2*t**3-3*t*t+1,t**3-2*t*t+t,-2*t**3+3*t*t,t**3-t*t; return h0*A/2+h1*v-h2*A/2+h3*v,alza*math.sin(math.pi*t**.85)**1.3,pun*math.sin(math.pi*dolce(.05,1,t)),rul*(1-dolce(0,.45,t))
class Rig:
    def __init__(s,ob,gambe={}):
        """gambe: {chiave:(coscia,stinco,piede,polo,punta)}; polo e' la direzione del ginocchio nel corpo, punta il punto su cui rulla il piede."""
        s.ob=ob; B=ob.data.bones; s.H={b.name:b.head_local.copy() for b in B}; s.T={b.name:b.tail_local.copy() for b in B}; s.M={b.name:b.matrix_local.copy() for b in B}; s.pa={b.name:(b.parent.name if b.parent else None) for b in B}; s.ordine=[b.name for b in B]; s.gambe=gambe; s.manca={}; s.ik={x for g in gambe.values() for x in g[:3]}
        for b in ob.pose.bones: b.rotation_mode="QUATERNION"
    def gamba(s,Dm,z,g):
        A,B,C_,polo,pu=s.gambe[z]; H=s.H; q=1 if A.endswith("_l") else -1; x,y,zz,p,r=(*g,0,0,0)[:5]; DP=Dm[s.pa[A]]
        sp=Matrix.Translation((q*x,y,zz)); Rf=sp@attorno(Vector(pu),R3(r))@attorno(H[C_],R3(p)); t=Rf@H[C_]; h,k,a=H[A],H[B],H[C_]; l1,l2=(k-h).length,(a-k).length; hh=DP@h; v=t-hh; di=max(min(v.length,(l1+l2)*.998),abs(l1-l2)*1.05); s.manca[z]=v.length-di; v=v.normalized(); t=hh+v*di
        polo=DP.to_3x3()@Vector(polo); polo=(polo-v*polo.dot(v)).normalized(); xx=(l1*l1-l2*l2+di*di)/(2*di); yy=math.sqrt(max(0,l1*l1-xx*xx)); K=hh+v*xx+polo*yy
        Rt=rot_min(DP.to_3x3() @ (k-h),K-hh) @ DP.to_3x3().to_4x4(); Rc=rot_min(Rt.to_3x3() @ (a-k),t-K) @ Rt; Dm[A]=Matrix.Translation(hh) @ Rt @ Matrix.Translation(-h); Dm[B]=Matrix.Translation(K) @ Rc @ Matrix.Translation(-k); Dm[C_]=Matrix.Translation(t) @ Rf.to_3x3().to_4x4() @ Matrix.Translation(-a)
    def calcola(s,L,G):
        Dm={}
        for n in s.ordine:
            if n in s.ik: continue
            pa=s.pa[n]; e=L.get(n); M=Dm[pa] if pa else I4
            if e is not None: e=(*e,0,0,0)[:6]; M=M @ Matrix.Translation(e[3:6]) @ attorno(s.H[n],R3(*e[:3]))
            Dm[n]=M
        for z in s.gambe: s.gamba(Dm,z,G.get(z,(0,0,0,0,0)))
        for n in s.ordine:
            if n not in Dm: Dm[n]=Dm[s.pa[n]]
        return Dm
    def scrivi(s,Dm,frame=None,prec=None):
        q={}
        for n in s.ordine:
            pa=s.pa[n]; loc=(Dm[pa].inverted() if pa else I4) @ Dm[n]; B=s.M[n].inverted() @ loc @ s.M[n]; b=s.ob.pose.bones[n]; b.location=B.to_translation(); r=B.to_quaternion()
            if prec and prec[n].dot(r)<0: r.negate()
            b.rotation_quaternion=r; q[n]=r.copy()
            if frame is not None: b.keyframe_insert("rotation_quaternion",frame=frame); b.keyframe_insert("location",frame=frame)
        return q
def polo_a_riposo(ob,A,B,C_):
    """Direzione del ginocchio com'e' a riposo: cosi' la posa ferma coincide con il modello."""
    H=ob.data.bones; h,k,a=[Vector(H[x].head_local) for x in(A,B,C_)]; v=(a-h).normalized(); p=k-h; return (p-v*p.dot(v)).normalized()
def serie(rig,DD):
    """Matrici per fotogramma -> rotazioni [n,ossa,4] e spostamenti [n,ossa,3] delle ossa, conti fatti tutti insieme."""
    n,O=len(DD),rig.ordine; W=np.array([[np.array(D[o]) for o in O] for D in DD]); M=np.array([np.array(rig.M[o]) for o in O]); Mi=np.linalg.inv(M); pa=[O.index(rig.pa[o]) if rig.pa[o] else -1 for o in O]; Wi=np.linalg.inv(W); Lo=np.empty_like(W)
    for i,p in enumerate(pa): Lo[:,i]=(Wi[:,p]@W[:,i]) if p>=0 else W[:,i]
    B=Mi[None]@Lo@M[None]; q=np.empty((n,len(O),4))
    for f in range(n):
        for i in range(len(O)): q[f,i]=Matrix(B[f,i].tolist()).to_quaternion()
    for f in range(1,n): s=(q[f]*q[f-1]).sum(1)<0; q[f][s]*=-1
    return q,B[:,:,:3,3]
def scrivi_azione(rig,a,q,t):
    ob=rig.ob; sl=a.slots.new(id_type="OBJECT",name=ob.name); st=a.layers.new("base").strips.new(type="KEYFRAME"); cb=st.channelbag(sl,ensure=True); n=len(q); fr=np.arange(n,dtype="f4")
    for i,o in enumerate(rig.ordine):
        for X,ca,k in((q,"rotation_quaternion",4),(t,"location",3)):
            for j in range(k):
                fc=cb.fcurves.new(f'pose.bones["{o}"].{ca}',index=j); fc.keyframe_points.add(n); c=np.empty(n*2,"f4"); c[::2]=fr; c[1::2]=X[:,i,j]; fc.keyframe_points.foreach_set("co",c); fc.keyframe_points.foreach_set("interpolation",np.ones(n,"i4")); fc.update()
    ob.animation_data.action=a; ob.animation_data.action_slot=sl
def anima(rig,NOME,cartella,CLIP,extra={}):
    """CLIP: {nome:(funzione(f)->(L,G) o dizionario di matrici, fotogrammi, ciclo, velocita' o None)}. Scrive le azioni, animazioni.json e <cartella>_anim_v001.blend."""
    D=(__import__("os").path.abspath(__file__).replace("\\","/").split("07_progetti")[0]+"07_progetti/blender/")+cartella+"/"; ob=rig.ob; sc=bpy.context.scene; sc.render.fps=60; J={}
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    if ob.animation_data is None: ob.animation_data_create()
    for nome,(fn,N,ciclo,vel) in CLIP.items():
        a=bpy.data.actions.new(f"A_{NOME}_{nome}"); a.use_fake_user=True; manca=0; DD=[]
        for f in range(N+1):
            r=fn(f%N if ciclo else f); DD.append(rig.calcola(*r) if isinstance(r,tuple) else r); manca=max([manca,*rig.manca.values()])
        scrivi_azione(rig,a,*serie(rig,DD))
        J[nome]={"fotogrammi":N,"secondi":round(N/60,4),"ciclo":ciclo,"zampa_manca":round(manca,4),**extra.get(nome,{})}
        if vel: J[nome]["velocita"]=vel
    json.dump({"clip":J},open(D+"animazioni.json","w"),indent=1); ob.animation_data.action=bpy.data.actions[f"A_{NOME}_{list(CLIP)[0]}"]; sc.frame_start=0; sc.frame_end=CLIP[list(CLIP)[0]][1]; bpy.ops.wm.save_as_mainfile(filepath=D+f"{cartella}_anim_v001.blend"); print("CLIP",json.dumps(J))
