"""Animali fatti di pezzi rigidi (scorpione, formica): ogni pezzo e' un tubo a sezione ellittica lungo una linea e segue un osso solo. Poi UV in un foglio unico e cottura dei materiali.
Attributo Par per il materiale: (tinta, posizione lungo il pezzo 0..1, numero a caso del pezzo)."""
import bpy, math, numpy as np
from mathutils import Matrix, Vector
D0=(__import__("os").path.abspath(__file__).replace("\\","/").split("07_progetti")[0]+"07_progetti/blender/")
def linea(P,n):
    """n punti a passo uguale su una curva morbida che passa dai punti dati."""
    P=np.array(P,float)
    if len(P)==2: return P[0]+(P[1]-P[0])*np.linspace(0,1,n)[:,None]
    Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]
    for i in range(len(P)-1):
        a,b,c,d=Q[i:i+4]
        for t in np.linspace(0,1,24,endpoint=i==len(P)-2): o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    o=np.array(o); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(o,axis=0),axis=1))]; u=np.linspace(0,s[-1],n); return np.stack([np.interp(u,s,o[:,i]) for i in range(3)],1)
def uovo(n,a=0.,b=0.,e=2.2,punta=.5):
    """Profilo a uovo da 0 a 1: a e b sono i raggi alle due estremita', punta dove e' piu' largo."""
    t=.5-.5*np.cos(np.linspace(0,math.pi,n)); x=np.where(t<punta,(punta-t)/punta,(t-punta)/(1-punta)); m=np.where(t<punta,a,b); return t,m+(1-m)*np.maximum(1-x**e,0)**(1/2.0)
class Pezzi:
    def __init__(s,nome,cartella): s.nome,s.c=nome,cartella; s.v=[];s.f=[];s.uv=[];s.par=[];s.osso=[];s.n=0; s.k=0
    def tubo(s,osso,P,R,n=14,tinta=0,su=(0,0,1),t=None,liscia=True):
        """P punti (m,3), R raggi (m) oppure (m,2) = (di lato, in su)."""
        P=np.array(P,float); R=np.array(R,float); R=np.stack([R,R],1) if R.ndim==1 else R; m=len(P); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; U=np.array(su,float); b0=len(s.v); s.k+=1; rnd=(s.k*.6180339)%1; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; tt=L/L[-1]; giro=2*math.pi*R.max()
        for i in range(m):
            U=U-T[i]*(U@T[i]); U/=np.linalg.norm(U); X=np.cross(T[i],U)
            for k in range(n): a=2*math.pi*k/n; s.v.append(P[i]+X*math.sin(a)*R[i,0]-U*math.cos(a)*R[i,1]); s.par.append((tinta,tt[i],rnd)); s.osso.append(osso)
        ca,cb=len(s.v),len(s.v)+1; s.v+=[P[0]-T[0]*R[0].mean()*.35,P[-1]+T[-1]*R[-1].mean()*.35]; s.par+=[(tinta,0,rnd),(tinta,1,rnd)]; s.osso+=[osso,osso]
        U_=lambda i,k:((k/n)*giro+s.k*9.,L[i])
        for i in range(m-1):
            for k in range(n): q=(k+1)%n; s.f.append((b0+i*n+k,b0+(i+1)*n+k,b0+(i+1)*n+q,b0+i*n+q)); s.uv+=[U_(i,k),U_(i+1,k),U_(i+1,k+1),U_(i,k+1)]
        for k in range(n):
            q=(k+1)%n; s.f.append((ca,b0+k,b0+q)); s.uv+=[((k+.5)/n*giro+s.k*9.,-R[0].mean()*.6),U_(0,k),U_(0,k+1)]; e=b0+(m-1)*n; s.f.append((cb,e+q,e+k)); s.uv+=[((k+.5)/n*giro+s.k*9.,L[-1]+R[-1].mean()*.6),U_(m-1,k+1),U_(m-1,k)]
    def segmento(s,osso,A,B,r,n=14,m=9,tinta=0,a=.45,b=.45,e=2.4,punta=.5,su=(0,0,1),curva=None,schiaccia=1.):
        """Pezzo a uovo da A a B (curva = punto in mezzo)."""
        t,q=uovo(m,a,b,e,punta); L=linea([A,B] if curva is None else [A,curva,B],200); s.tubo(osso,L[(t*199).round().astype(int)],np.stack([q*r,q*r*schiaccia],1),n,tinta,su)
    def crea(s):
        me=bpy.data.meshes.new("SK_"+s.nome); me.from_pydata([tuple(map(float,x)) for x in s.v],[],s.f); o=bpy.data.objects.new("SK_"+s.nome,me); bpy.context.scene.collection.objects.link(o); me.uv_layers.new(name="UVMap"); me.uv_layers[0].data.foreach_set("uv",np.array(s.uv,np.float32).ravel()); me.shade_smooth()
        me.attributes.new("Par","FLOAT_VECTOR","POINT").data.foreach_set("vector",np.array(s.par,np.float32).ravel())
        for n in dict.fromkeys(s.osso): o.vertex_groups.new(name=n).add([i for i,x in enumerate(s.osso) if x==n],1.0,"REPLACE")
        bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True,margin_method="FRACTION",margin=.003); bpy.ops.object.mode_set(mode="OBJECT"); return o
def scheletro(nome,ossa,ob=None):
    """ossa: {nome:(padre,testa,coda)}; i nomi che finiscono in _l si specchiano da soli in _r."""
    arm=bpy.data.armatures.new("SK_"+nome); R=bpy.data.objects.new(f"SK_{nome}_Rig",arm); bpy.context.scene.collection.objects.link(R); bpy.context.view_layer.objects.active=R; bpy.ops.object.mode_set(mode="EDIT"); sp=lambda p:(-p[0],p[1],p[2]); L=dict(ossa)
    for n,(p,a,b) in ossa.items():
        if n.endswith("_l"): L[n[:-2]+"_r"]=(p[:-2]+"_r" if p.endswith("_l") else p,sp(a),sp(b))
    for n,(p,a,b) in L.items(): e=arm.edit_bones.new(n); e.head=[float(x) for x in a]; e.tail=[float(x) for x in b]; e.parent=arm.edit_bones[p] if p else None
    bpy.ops.object.mode_set(mode="OBJECT"); arm.display_type="STICK"; R.show_in_front=True
    if ob is not None: ob.modifiers.new("Armature","ARMATURE").object=R; ob.parent=R; m=[v.index for v in ob.data.vertices if not v.groups]; assert not m,("senza peso",len(m)); mancano=[g.name for g in ob.vertex_groups if g.name not in arm.bones]; assert not mancano,mancano
    return R
def rampa(N,L,x,pp):
    r=N("ShaderNodeValToRGB"); L(x,r.inputs[0]); e=r.color_ramp.elements
    while len(e)<len(pp): e.new(.5)
    for q,(p,c) in zip(e,pp): q.position=p; q.color=(*[(v/255)**2.2 for v in c],1) if hasattr(c,"__len__") else (c,c,c,1)
    return r.outputs[0]
def cuoci(o,nome,cartella,ris=2048,camp=64):
    """Cuoce il materiale di o (Principled con colore, ruvidita' e rilievo) in tre texture e lo sostituisce."""
    T=D0+cartella+"/texture/"; import os; os.makedirs(T,exist_ok=True); sc=bpy.context.scene; sc.render.engine="CYCLES"; p=bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type="OPTIX"; p.get_devices(); [setattr(d,"use",True) for d in p.devices]; sc.cycles.device="GPU"; sc.render.bake.margin=16
    m=o.data.materials[0]; t=m.node_tree; N=t.nodes.new; L=t.links.new; b=next(n for n in t.nodes if n.type=="BSDF_PRINCIPLED"); out=next(n for n in t.nodes if n.type=="OUTPUT_MATERIAL"); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active=o; I={}
    def fai(n,tipo,s=None,dati=True):
        i=bpy.data.images.new(n,ris,ris,alpha=False); i.colorspace_settings.name="Non-Color" if dati else "sRGB"; x=N("ShaderNodeTexImage"); x.image=i; t.nodes.active=x; sc.cycles.samples=camp if tipo=="AO" else 8
        if s: e=N("ShaderNodeEmission"); L(s,e.inputs[0]); L(e.outputs[0],out.inputs[0])
        bpy.ops.object.bake(type=tipo)
        if s: L(b.outputs[0],out.inputs[0]); t.nodes.remove(e)
        t.nodes.remove(x); q=np.empty(ris*ris*4,np.float32); i.pixels.foreach_get(q); return i,q.reshape(ris,ris,4)
    def salva(i,n): i.filepath_raw=T+f"T_{nome}_{n}.png"; i.file_format="PNG"; i.save()
    bc,_=fai("bc","EMIT",b.inputs["Base Color"].links[0].from_socket,False); salva(bc,"BaseColor"); no,_=fai("nor","NORMAL"); salva(no,"Normal_GL"); _,ro=fai("ro","EMIT",b.inputs["Roughness"].links[0].from_socket); _,ao=fai("ao","AO")
    q=np.ones((ris,ris,4),np.float32); q[...,0]=.25+.75*ao[...,0]; q[...,1]=ro[...,0]; q[...,2]=0; oi=bpy.data.images.new("orm",ris,ris,alpha=False); oi.colorspace_settings.name="Non-Color"; oi.pixels.foreach_set(q.ravel()); salva(oi,"ORM"); vesti(o,nome,cartella)
def vesti(o,nome,cartella):
    T=D0+cartella+"/texture/"; m=bpy.data.materials.new("M_"+nome); m.use_nodes=True; t=m.node_tree; N=t.nodes.new; L=t.links.new; b=next(n for n in t.nodes if n.type=="BSDF_PRINCIPLED")
    def im(n,dati): x=N("ShaderNodeTexImage"); x.image=bpy.data.images.load(T+f"T_{nome}_{n}.png",check_existing=False); x.image.colorspace_settings.name="Non-Color" if dati else "sRGB"; return x.outputs[0]
    s=N("ShaderNodeSeparateColor"); L(im("BaseColor",False),b.inputs["Base Color"]); L(im("ORM",True),s.inputs[0]); L(s.outputs[1],b.inputs["Roughness"]); k=N("ShaderNodeNormalMap"); L(im("Normal_GL",True),k.inputs["Color"]); L(k.outputs[0],b.inputs["Normal"]); o.data.materials.clear(); o.data.materials.append(m)
