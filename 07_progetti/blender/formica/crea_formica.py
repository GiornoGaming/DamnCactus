"""Formica: tre palle, zampe sottili, antenne e occhi bianchi come nel disegno approvato. Lunga circa 1; davanti -Y. blender -b --factory-startup -P crea_formica.py"""
import bpy,sys,math,numpy as np
sys.path.insert(0,(__import__("os").path.abspath(__file__).replace("\\","/").split("07_progetti")[0]+"07_progetti/blender/_comuni")); from pezzi import *
bpy.ops.wm.read_factory_settings(use_empty=True); p=Pezzi("Formica","formica")
# tinte: 0 testa e torace, 1 zampe e antenne, 2 addome a fasce, 3 occhio bianco, 4 pupilla, 5 mandibole
p.segmento("testa",(0,-.235,.335),(0,-.525,.325),.150,n=20,m=13,a=.30,b=.34,e=2.1,punta=.46,schiaccia=.96)
p.segmento("torace",(0,-.270,.300),(0,.030,.285),.088,n=16,m=11,a=.45,b=.40,e=2.1,punta=.42); p.segmento("torace",(0,.015,.275),(0,.085,.280),.042,n=10,m=6)
p.segmento("addome",(0,.060,.285),(0,.560,.250),.178,n=22,m=16,tinta=2,a=.24,b=.03,e=1.8,punta=.40,schiaccia=.95)
for s,su in((1,"_l"),(-1,"_r")):
    k=lambda a:(a[0]*s,a[1],a[2]); c=np.array((.108*s,-.440,.375)); d=np.array((.62*s,-.70,.36)); d/=np.linalg.norm(d)
    p.segmento("testa",c-d*.012,c+d*.034,.042,n=14,m=9,tinta=3,a=.55,b=.12,e=2.,punta=.35); d2=np.array((.40*s,-.86,.30)); d2/=np.linalg.norm(d2); q=c+d*.016+d2*.022; p.segmento("testa",q-d2*.010,q+d2*.0075,.0165,n=10,m=6,tinta=4,a=.8,b=.2,punta=.4)
    p.tubo("mandibola"+su,linea([k((.052,-.500,.285)),k((.066,-.560,.262)),k((.030,-.610,.250))],7),np.array([.028,.027,.024,.021,.016,.010,.003]),9,5)
    p.segmento("antenna_1"+su,k((.058,-.485,.420)),k((.118,-.600,.585)),.0135,n=7,m=6,tinta=1,a=.75,b=.8); p.tubo("antenna_2"+su,linea([k((.118,-.600,.585)),k((.165,-.700,.590)),k((.200,-.800,.530))],8),np.interp(np.linspace(0,1,8),[0,.8,.95,1],[.0125,.0145,.012,.004]),7,1)
OSSA={"root":(None,(0,0,0),(0,0,.1)),"torace":("root",(0,-.05,.29),(0,-.22,.30)),"testa":("torace",(0,-.250,.325),(0,-.52,.33)),"addome":("torace",(0,.065,.280),(0,.55,.25)),"presa":("testa",(0,-.60,.30),(0,-.70,.30)),"mandibola_l":("testa",(.052,-.500,.285),(.030,-.61,.25)),"antenna_1_l":("testa",(.058,-.485,.420),(.118,-.600,.585)),"antenna_2_l":("antenna_1_l",(.118,-.600,.585),(.200,-.800,.530))}
for i,(y,g,R_) in enumerate(((-.215,-48,.92),(-.130,4,.96),(-.050,46,1.14))):
    c_,s_=math.cos(math.radians(g)),math.sin(math.radians(g)); f=lambda r,z:(.050+r*R_*c_,y+r*R_*s_,z); H=[f(0,.262),f(.175,.375),f(.315,.105),f(.430,.008)]
    for s,su in((1,"_l"),(-1,"_r")):
        q=[np.array((h[0]*s,h[1],h[2])) for h in H]; j=str(i+1); p.segmento("coscia_"+j+su,q[0],q[1],.0205,n=8,m=7,tinta=1,a=.55,b=.55); p.segmento("stinco_"+j+su,q[1],q[2],.0165,n=8,m=7,tinta=1,a=.7,b=.5,punta=.35); p.segmento("piede_"+j+su,q[2],q[3],.0110,n=6,m=6,tinta=1,a=.8,b=.4,punta=.3)
    OSSA.update({f"coscia_{i+1}_l":("torace",H[0],H[1]),f"stinco_{i+1}_l":(f"coscia_{i+1}_l",H[1],H[2]),f"piede_{i+1}_l":(f"stinco_{i+1}_l",H[2],H[3])})
o=p.crea()
m=bpy.data.materials.new("M"); m.use_nodes=True; t=m.node_tree; N=t.nodes.new; L=t.links.new; b=next(n for n in t.nodes if n.type=="BSDF_PRINCIPLED"); at=N("ShaderNodeAttribute"); at.attribute_name="Par"; se=N("ShaderNodeSeparateXYZ"); L(at.outputs["Vector"],se.inputs[0]); tin,pos,rnd=se.outputs; co_=N("ShaderNodeTexCoord").outputs["Object"]
def mat(op,a,c=None): x=N("ShaderNodeMath"); x.operation=op; [L(v,x.inputs[i]) if hasattr(v,"node") else setattr(x.inputs[i],"default_value",v) for i,v in enumerate((a,c)) if v is not None]; return x.outputs[0]
def rum(sc,de=3): x=N("ShaderNodeTexNoise"); x.inputs["Scale"].default_value=sc; x.inputs["Detail"].default_value=de; L(co_,x.inputs["Vector"]); return x.outputs[0]
def mix(f,a,c): x=N("ShaderNodeMix"); x.data_type="RGBA"; L(f,x.inputs[0]); [L(v,x.inputs[i]) if hasattr(v,"node") else setattr(x.inputs[i],"default_value",(*[(q/255)**2.2 for q in v],1)) for i,v in((6,a),(7,c))]; return x.outputs[2]
tq=lambda v:mat("COMPARE",tin,v)
base=rampa(N,L,rum(6),[(.3,(112,46,32)),(.55,(134,58,42)),(.75,(154,74,54))]); add=rampa(N,L,rum(5),[(.3,(84,36,30)),(.7,(118,56,44))]); fasce=rampa(N,L,pos,[(.0,0.),(.27,0.),(.31,1.),(.34,0.),(.50,0.),(.54,1.),(.57,0.),(.72,0.),(.755,1.),(.79,.0)]); add=mix(mat("MULTIPLY",fasce,.8),add,(52,20,20)); base=mix(tq(2),base,add); base=mix(tq(1),base,rampa(N,L,rum(20),[(.3,(66,26,20)),(.7,(92,38,28))])); gi=rampa(N,L,pos,[(0,1.),(.1,0.),(.9,0.),(1,1.)]); base=mix(mat("MULTIPLY",gi,.6),base,(48,18,16)); base=mix(tq(5),base,(58,24,18)); base=mix(tq(3),base,(236,230,220)); base=mix(tq(4),base,(10,8,8)); L(base,b.inputs["Base Color"])
ru=mat("ADD",mat("MULTIPLY",rum(14),.2),.26); occ=mat("ADD",tq(3),tq(4)); ru=mat("MULTIPLY",ru,mat("SUBTRACT",1.,mat("MULTIPLY",occ,.6))); cc=N("ShaderNodeCombineColor"); [L(ru,cc.inputs[i]) for i in range(3)]; L(cc.outputs[0],b.inputs["Roughness"]); bu=N("ShaderNodeBump"); bu.inputs["Strength"].default_value=.3; bu.inputs["Distance"].default_value=.006; L(rum(45),bu.inputs["Height"]); L(bu.outputs[0],b.inputs["Normal"]); o.data.materials.append(m)
cuoci(o,"Formica","formica",1024); R=scheletro("Formica",OSSA,o); print("FOR tri",sum(len(f.vertices)-2 for f in o.data.polygons),"vertici",len(o.data.vertices),"ossa",len(R.data.bones)); bpy.ops.wm.save_as_mainfile(filepath=D0+"formica/formica_rig_v001.blend")
