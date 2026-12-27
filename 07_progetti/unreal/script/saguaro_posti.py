"""Da 02_modelli/props/cactus/posizioni_saguaro.json a Source/DamnCactus/SaguaroPosti.inl: ciuffi e pezzi delle tre piante, in centimetri e assi di Unreal (y al contrario).
Ogni ciuffo del fusto sa su quale delle 14 coste sta: serve al picchio, che si appoggia su due coste vicine."""
import json, math
from pathlib import Path
R=Path(__file__).resolve().parents[3]; d=json.load(open(R/"02_modelli/props/cactus/posizioni_saguaro.json")); PZ=["Ceppo","Fusto","Medio","Grande","Piccolo"]; o=[]
def coste(L):
    """Le coste girano un poco salendo: si seguono dal basso, ognuna dall'ultimo angolo visto."""
    ang={}; out=[0]*len(L); giri=sorted(range(len(L)),key=lambda i:L[i]["base"][2])
    for i in giri:
        b=L[i]["base"]; a=math.degrees(math.atan2(-b[1],b[0]))%360; z=b[2]
        if z>2.2: out[i]=-1; continue                      # la cupola: li' non si posa nessuno
        q=min(ang,key=lambda k:abs((ang[k]-a+180)%360-180),default=None)
        if q is None or abs((ang[q]-a+180)%360-180)>9: q=len(ang); assert z<.2,(i,z,a)
        ang[q]=a; out[i]=q
    n=sorted(ang,key=lambda k:min((math.degrees(math.atan2(-L[i]["base"][1],L[i]["base"][0]))%360 for i in giri if out[i]==k and L[i]["base"][2]<.6),key=lambda a:a if a<350 else a-360)); assert len(n)==14,len(n); return [n.index(c) if c>=0 else -1 for c in out]
for p in PZ:
    L=d["ciuffi"][p]; C=coste(L) if p=="Fusto" else [-1]*len(L); o.append(f"const FPostoCiuffo Ciuffi{p}[] = {{")
    o+=[f"{{ {c['base'][0]*100:.3f}f, {-c['base'][1]*100:.3f}f, {c['base'][2]*100:.3f}f, {c['dir'][0]:.4f}f, {-c['dir'][1]:.4f}f, {c['dir'][2]:.4f}f, {c['lunga']*100:.2f}f, {c['giro']:.3f}f, {c['tipo']}, {k} }}," for c,k in zip(L,C)]; o.append("};")
for n,P in d["piante"].items():
    for i,x in enumerate(P):
        if x["coperti"]: o.append(f"const int32 Coperti{n}{i}[] = {{ {', '.join(map(str,x['coperti']))} }};")
    o.append(f"const FPezzoSaguaro Pianta{n}[] = {{")
    for i,x in enumerate(P):
        q=x["quaternione"]; v=x["posizione"]; o.append(f"{{ {PZ.index(x['tipo'])}, {v[0]*100:.3f}f, {-v[1]*100:.3f}f, {v[2]*100:.3f}f, {-q[1]:.6f}f, {q[2]:.6f}f, {-q[3]:.6f}f, {q[0]:.6f}f, {x['scala']}f, {f'Coperti{n}{i}' if x['coperti'] else 'TConstArrayView<int32>()'} }},")
    o.append("};")
(R/"07_progetti/unreal/DamnCactus/Source/DamnCactus/SaguaroPosti.inl").write_text("// Scritto da 07_progetti/unreal/script/saguaro_posti.py: non si modifica a mano.\n// base (cm), direzione, lunghezza (cm), giro (rad), modello, costa\n"+"\n".join(o)+"\n",encoding="utf-8",newline="\n"); print(len(o))
