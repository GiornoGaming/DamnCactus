"""Percorsi degli animali: dagli atti di animali.json (il giro voluto e' solo un'idea) trova le curve che riportano l'animale al punto di partenza, con gli stessi conti di Animale.cpp, e le scrive.
uv run --no-project --with numpy,scipy python percorsi.py"""
import json,numpy as np; from pathlib import Path; from scipy.optimize import minimize
Q=Path(__file__).parent; T=json.loads((Q/"animali.json").read_text(encoding="utf-8")); R=Q.parents[2]/"02_modelli/personaggi"; mj=lambda x:(lambda q:q*q*(3-2*q))(np.clip(x,0,1))
def strade(d,J):
    o=[]; A=d["atti"]; v=lambda t:(np.array(J[t[0]].get("passi_cm_s",[J[t[0]].get("velocita_cm_s",0.)]*2))*t[2]); L=lambda t:J[t[0]]["secondi"]
    for i,t in enumerate(A):
        x=np.arange(int(round(L(t)*t[1]*60))+1)/60; w=v(t); V=w[0]+0*x if len(w)==2 else np.interp((x%L(t))*60,np.arange(len(w)),w); V=v(A[i-1])[-1]*(1-mj(x/d.get("sfuma",.15)))+V*mj(x/d.get("sfuma",.15)); o.append(np.r_[0,np.cumsum((V[1:]+V[:-1])/2)/60])
    return o
def fine(S,G):
    a=0.; p=np.zeros(2); r=.2; K=[p]
    for s,g in zip(S,G):
        if s[-1]<.01: continue
        u=s/s[-1]; h=a+np.radians(g)*np.where(u<r,u*u/(2*r),np.where(u<1-r,u-r/2,1-r-(1-u)**2/(2*r)))/(1-r); m=(h[1:]+h[:-1])/2; d=np.diff(s); q=p+np.cumsum(np.stack([np.cos(m)*d,np.sin(m)*d],1),0); K+=list(q[::12]); p=q[-1]; a=h[-1]
    return p,np.degrees(a),np.array(K)
for n,d in T.items():
    J=json.loads((R/n.lower()/f"{n.lower()}.json").read_text())["clip"]; S=strade(d,J); G0=np.array([t[3] if len(t)>3 else 0. for t in d["atti"]]); X=np.array([i for i,s in enumerate(S) if s[-1]>.01 and d["atti"][i][2] and d["atti"][i][0] not in("parte","ferma","srotola","arrotola")])
    if not len(X): continue
    giri=np.round(G0.sum()/360)*360; le=np.array([S[i][-1] for i in X]); L=sum(s[-1] for s in S); f=lambda x:(lambda G:(G.__setitem__(X,x),G)[1])(0*G0)
    r=minimize(lambda x:(((x/le-giri/le.sum())*le.sum()/100)**2*le).sum()/le.sum()*.3+(((x-G0[X])/60)**2).mean(),G0[X],constraints=dict(type="eq",fun=lambda x:np.r_[fine(S,f(x))[0]/L*10,(fine(S,f(x))[1]-giri)/60]),method="SLSQP",options=dict(maxiter=400)); G=f(r.x); p,a,K=fine(S,G)
    for i,t in enumerate(d["atti"]): d["atti"][i]=[*t[:3],round(float(G[i]),3)] if G[i] else t[:3]
    print(n,r.success,"torna a",p.round(2),"cm, gira",round(a,2),"strada",round(L),"cm, durata",round(sum(len(s) for s in S)/60),"s, ingombro",K.min(0).round(),K.max(0).round(),"raggio minimo",round(min(l/np.radians(max(1,abs(g)))*.8 for l,g in zip(le,r.x))),[round(x) for x in r.x])
(Q/"animali.json").write_text("{\n"+",\n".join(f" {json.dumps(k)}: {json.dumps(v,ensure_ascii=False)}" for k,v in T.items())+"\n}\n",encoding="utf-8",newline="\n")
