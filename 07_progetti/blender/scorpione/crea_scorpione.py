"""Scorpione: pezzi a uovo come nel disegno approvato, ognuno rigido sul suo osso. Corpo lungo circa 1, coda alta circa 1,1; davanti -Y, sinistra +X.
blender -b --factory-startup -P crea_scorpione.py  -> scorpione_rig_v001.blend e texture/"""
import bpy,sys,math,numpy as np
sys.path.insert(0,(__import__("os").path.abspath(__file__).replace("\\","/").split("07_progetti")[0]+"07_progetti/blender/_comuni")); from pezzi import *
bpy.ops.wm.read_factory_settings(use_empty=True); p=Pezzi("Scorpione","scorpione"); OSSA={"root":(None,(0,0,0),(0,0,.1))}
# tinte: 0 corazza, 1 zampe, 2 punte scure, 3 occhi, 4 ventre
def placca(osso,Y0,Y1,Z0,Z1,w,h,n=28,m=11,davanti=.80,dietro=.86):
    """Anello della corazza: sale subito, pancia piena, labbro tondo dietro che copre l'anello dopo."""
    t=np.linspace(0,1,m); q=np.interp(t,[0,.12,.45,.80,.93,1],[davanti,.93,1,1.0,.965,dietro]); P=np.stack([t*0,Y0+(Y1-Y0)*t,Z0+(Z1-Z0)*t],1); p.tubo(osso,P,np.stack([q*w,q*h],1),n)
# corpo: scudo davanti a punta tonda, poi cinque anelli che si allargano e salgono verso la coda
t=.5-.5*np.cos(np.linspace(0,math.pi,15)); prof=np.interp(t,[0,.05,.14,.30,.55,.85,1],[.20,.44,.66,.86,.98,1,.93]); P=np.stack([t*0,-.50+.36*t,.185+.022*np.sin(t*math.pi/2)],1); p.tubo("corpo_01",P,np.stack([prof*.192,prof*.128],1),28)
A=[("corpo_01",-.175,-.045,.207,.210,.198,.134),("corpo_01",-.085,.055,.210,.215,.203,.139),("corpo_02",.010,.165,.215,.228,.203,.143),("corpo_02",.115,.285,.228,.255,.195,.146),("corpo_02",.235,.410,.252,.300,.176,.144)]
for a in A: placca(*a)
p.segmento("corpo_01",(0,-.40,.125),(0,.26,.150),.13,n=16,m=9,tinta=4,schiaccia=.55)                                   # ventre
for s in(1,-1): p.segmento("corpo_01",(s*.045,-.375,.300),(s*.055,-.345,.313),.019,n=12,m=7,tinta=3,a=.2,b=.2)            # occhietti neri sopra lo scudo
for s in(1,-1): p.segmento("corpo_01",(s*.035,-.47,.165),(s*.028,-.575,.135),.036,n=12,m=8,tinta=1,b=.25,punta=.4)          # cheliceri
OSSA["corpo_01"]=("root",(0,.02,.20),(0,-.30,.20)); OSSA["corpo_02"]=("corpo_01",(0,.02,.21),(0,.38,.29))
# coda: un pezzo grande alla base, quattro a uovo, la vescica e il pungiglione
Q=[(0,.375,.305),(0,.570,.420),(0,.665,.590),(0,.690,.780),(0,.590,.950),(0,.375,1.010),(0,.235,.900)]; RA=[.140,.104,.098,.098,.103,.108]; pa="corpo_02"
for i in range(6):
    a,b=np.array(Q[i]),np.array(Q[i+1]); d=(b-a)/np.linalg.norm(b-a); n=f"coda_0{i+1}"; OSSA[n]=(pa,tuple(a),tuple(b)); pa=n; e=.030 if i<5 else 0; p.segmento(n,a-d*e,b+d*e*(i<5),RA[i],n=22,m=13,a=.36 if i else .75,b=.36 if i<5 else .30,e=2.25,punta=.5 if i<5 else .42,su=(0,-.6,.8))
S_=linea([(0,.262,.915),(0,.205,.835),(0,.150,.765),(0,.070,.735)],10); p.tubo("coda_06",S_,np.linspace(1,0.02,10)**.9*.046,14,2,su=(0,-1,0)); OSSA["punta"]=("coda_06",(0,.070,.735),(0,.03,.73))
# braccia con le chele (lato sinistro, poi specchio)
def doppio(f):
    for s in(1,-1): f(s,"_l" if s>0 else "_r",lambda a:(a[0]*s,a[1],a[2]))
BR=[(.100,-.405,.165),(.265,-.500,.215),(.300,-.700,.175)]; MA=(.262,-.900,.150)
def braccio(s,su,k):
    p.segmento("braccio_01"+su,k((.075,-.375,.160)),k(BR[1]),.050,n=16,m=10,tinta=1,a=.6,b=.62); p.segmento("braccio_02"+su,k((.258,-.488,.215)),k((.303,-.715,.173)),.066,n=18,m=11,tinta=0,a=.5,b=.5,curva=k((.305,-.590,.205)))
    p.segmento("mano"+su,k((.305,-.690,.177)),k((.246,-.950,.146)),.118,n=24,m=14,a=.28,b=.42,punta=.52,schiaccia=.86)
    F=linea([k((.292,-.905,.146)),k((.296,-1.010,.140)),k((.262,-1.105,.130)),k((.196,-1.170,.120))],11); p.tubo("mano"+su,F,np.interp(np.linspace(0,1,11),[0,.25,.7,1],[.050,.046,.027,.003]),14,5)
    F=linea([k((.212,-.900,.146)),k((.176,-1.000,.140)),k((.166,-1.085,.130)),k((.186,-1.160,.122))],11); p.tubo("chela"+su,F,np.interp(np.linspace(0,1,11),[0,.25,.7,1],[.040,.037,.022,.003]),14,5)
doppio(braccio); OSSA.update({"braccio_01_l":("corpo_01",BR[0],BR[1]),"braccio_02_l":("braccio_01_l",BR[1],BR[2]),"mano_l":("braccio_02_l",BR[2],MA),"chela_l":("mano_l",(.214,-.900,.146),(.186,-1.160,.122))})
# otto zampe: anca, ginocchio alto, caviglia, punta
for i,(y,g) in enumerate(((-.285,-38),(-.170,-12),(-.050,14),(.075,40))):
    c_,s_=math.cos(math.radians(g)),math.sin(math.radians(g)); L=[1.0,.98,1.02,1.12][i]; f=lambda r,z:(.115+r*L*c_,y+r*L*s_,z); H=[f(0,.150),f(.215,.262),f(.330,.082),f(.420,.006)]
    def zampa(s,su,k,H=H,i=i):
        j=f"{i+1}"; q=[np.array(k(h)) for h in H]; d=lambda a,b:(b-a)/np.linalg.norm(b-a)
        p.segmento("coscia_"+j+su,q[0]-d(q[0],q[1])*.03,q[1]+d(q[0],q[1])*.012,.034,n=12,m=9,tinta=1,a=.7,b=.62); p.segmento("stinco_"+j+su,q[1]-d(q[1],q[2])*.012,q[2]+d(q[1],q[2])*.010,.029,n=12,m=9,tinta=1,a=.65,b=.55,punta=.35); p.segmento("piede_"+j+su,q[2]-d(q[2],q[3])*.010,q[3],.019,n=10,m=8,tinta=1,a=.75,b=.22,punta=.3)
    doppio(zampa); OSSA.update({f"coscia_{i+1}_l":("corpo_01",H[0],H[1]),f"stinco_{i+1}_l":(f"coscia_{i+1}_l",H[1],H[2]),f"piede_{i+1}_l":(f"stinco_{i+1}_l",H[2],H[3])})
o=p.crea()
# ---------- materiale: chitina bruno viola lucida, giunture piu' scure, punte quasi nere
m=bpy.data.materials.new("M"); m.use_nodes=True; t=m.node_tree; N=t.nodes.new; L=t.links.new; b=next(n for n in t.nodes if n.type=="BSDF_PRINCIPLED"); at=N("ShaderNodeAttribute"); at.attribute_name="Par"; se=N("ShaderNodeSeparateXYZ"); L(at.outputs["Vector"],se.inputs[0]); tin,pos,rnd=se.outputs; co_=N("ShaderNodeTexCoord").outputs["Object"]
def mat(op,a,c=None): x=N("ShaderNodeMath"); x.operation=op; [L(v,x.inputs[i]) if hasattr(v,"node") else setattr(x.inputs[i],"default_value",v) for i,v in enumerate((a,c)) if v is not None]; return x.outputs[0]
def rum(sc,de=4,ro=.5): x=N("ShaderNodeTexNoise"); x.inputs["Scale"].default_value=sc; x.inputs["Detail"].default_value=de; x.inputs["Roughness"].default_value=ro; L(co_,x.inputs["Vector"]); return x.outputs[0]
def mix(f,a,c): x=N("ShaderNodeMix"); x.data_type="RGBA"; L(f,x.inputs[0]) if hasattr(f,"node") else setattr(x.inputs[0],"default_value",f); [L(v,x.inputs[i]) if hasattr(v,"node") else setattr(x.inputs[i],"default_value",(*[(q/255)**2.2 for q in v],1)) for i,v in((6,a),(7,c))]; return x.outputs[2]
tq=lambda v:mat("COMPARE",tin,v); [setattr(x,"use_clamp",False) for x in t.nodes if x.type=="MATH"]
base=rampa(N,L,rum(5.5),[(.30,(86,57,55)),(.55,(110,74,68)),(.75,(132,92,82))]); macchie=rampa(N,L,rum(26,3),[(.42,0.),(.62,1.)]); base=mix(mat("MULTIPLY",macchie,.35),base,(70,46,50)); bordo=rampa(N,L,pos,[(0,1.),(.13,0.),(.86,0.),(1,1.)]); base=mix(mat("MULTIPLY",bordo,.8),base,(36,22,28)); nz=N("ShaderNodeSeparateXYZ"); L(N("ShaderNodeNewGeometry").outputs["Normal"],nz.inputs[0]); sotto=rampa(N,L,nz.outputs[2],[(0,1.),(.02,.0)]); sotto=mat("LESS_THAN",nz.outputs[2],-.35)
base=mix(mat("MULTIPLY",sotto,.35),base,(58,40,44)); base=mix(mat("MULTIPLY",tq(1),.35),base,(62,40,43)); base=mix(mat("MULTIPLY",tq(4),.6),base,(84,60,58)); pun=rampa(N,L,pos,[(.10,0.),(.75,1.)]); base=mix(mat("MULTIPLY",mat("MAXIMUM",tq(2),tq(5)),pun),base,(30,16,18)); base=mix(tq(3),base,(8,6,8)); L(base,b.inputs["Base Color"])
ru=mat("ADD",mat("MULTIPLY",rum(14),.22),.17); ru=mat("ADD",ru,mat("MULTIPLY",bordo,.18)); ru=mat("MULTIPLY",ru,mat("SUBTRACT",1.,mat("MULTIPLY",tq(3),.8))); co2=N("ShaderNodeCombineColor"); [L(ru,co2.inputs[i]) for i in range(3)]; L(co2.outputs[0],b.inputs["Roughness"])
bu=N("ShaderNodeBump"); bu.inputs["Strength"].default_value=.35; bu.inputs["Distance"].default_value=.006; L(mat("ADD",mat("MULTIPLY",rum(30,3),.7),mat("MULTIPLY",rum(120,2),.3)),bu.inputs["Height"]); L(bu.outputs[0],b.inputs["Normal"]); o.data.materials.append(m)
if "prova" not in sys.argv: cuoci(o,"Scorpione","scorpione",2048)
R=scheletro("Scorpione",OSSA,o); print("SCO tri",sum(len(f.vertices)-2 for f in o.data.polygons),"vertici",len(o.data.vertices),"ossa",len(R.data.bones)); bpy.ops.wm.save_as_mainfile(filepath=D0+"scorpione/scorpione_rig_v001.blend")
