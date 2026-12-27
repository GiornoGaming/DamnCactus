"""Cinghiale: ritocchi di colore, occhi veri con palpebre, scheletro e pesi. Da cinghiale_leggero_v001.blend a cinghiale_rig_v001.blend (altezza 1, davanti -Y).
La striscia v>.9 del foglio UV e' libera: li' stanno occhio (centro .05,.95) e palpebra (centro .15,.95)."""
import bpy,bmesh,math,numpy as np
from mathutils import Vector
D=(__import__("os").path.abspath(__file__).replace("\\","/").split("07_progetti")[0]+"07_progetti/blender/cinghiale/"); bpy.ops.wm.open_mainfile(filepath=D+"cinghiale_leggero_v001.blend"); sc=bpy.context.scene; o=bpy.data.objects["SK_Cinghiale"]; me=o.data; ss=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1))
def co(): P=np.empty(len(me.vertices)*3); me.vertices.foreach_get("co",P); return P.reshape(-1,3)
def leggi(n): i=bpy.data.images.load(D+f"texture/T_Cinghiale_{n}.png",check_existing=False); i.colorspace_settings.name="Non-Color"; q=np.empty(i.size[0]*i.size[1]*4,np.float32); i.pixels.foreach_get(q); return q.reshape(i.size[1],i.size[0],4)[...,:3]
def scrivi(a,n): h,w,_=a.shape; i=bpy.data.images.new("w",w,h,alpha=False); i.colorspace_settings.name="Non-Color"; i.pixels.foreach_set(np.dstack([np.clip(a,0,1),np.ones((h,w))]).astype(np.float32).ravel()); i.filepath_raw=D+f"texture/T_Cinghiale_{n}.png"; i.file_format="PNG"; i.save()
import os,shutil
for n in("BaseColor","ORM","Normal_GL"):
    f=D+f"texture/T_Cinghiale_{n}.png"; g=D+f"texture/_cotta_{n}.png"
    if not os.path.exists(g) or os.path.getmtime(f)<=os.path.getmtime(D+"cinghiale_leggero_v001.blend")+1 and os.path.getmtime(g)<os.path.getmtime(f): shutil.copyfile(f,g)
    shutil.copyfile(g,f)
B,O,Nn=leggi("BaseColor"),leggi("ORM"),leggi("Normal_GL"); R=B.shape[0]; pos=np.load(D+"texture/pos.npy").astype(np.float32); X,Y,Z=np.abs(pos[...,0]),pos[...,1],pos[...,2]; pieno=(np.abs(pos).sum(-1)>1e-4)
# ---------- dove sono gli occhi dipinti
P=co(); P[:,2]-=.034*ss(.10,.20,P[:,1])*ss(.34,.10,P[:,2]); Zt=Z; Z=Z-.034*ss(.10,.20,Y)*ss(.34,.10,Z)   # le zampe dietro nascevano 3 cm piu' in alto
uv=np.empty(len(me.loops)*2,np.float32); me.uv_layers[0].data.foreach_get("uv",uv); uv=uv.reshape(-1,2); lv=np.empty(len(me.loops),int); me.loops.foreach_get("vertex_index",lv); nv=np.empty(len(me.vertices)*3); me.vertices.foreach_get("normal",nv); nv=nv.reshape(-1,3)
bi=(B.min(-1)>.68)&(Y<-.36)&(X<.125)&(np.abs(Z-.670)<.05)&pieno; q=np.stack([X[bi],Y[bi],Z[bi]],-1); lo,hi=np.percentile(q,2,0),np.percentile(q,98,0); cm=np.array([(max(lo[0],hi[0]-.072)+hi[0])/2,0,(lo[2]+hi[2])/2]); dq=np.hypot(np.abs(P[:,0])-cm[0],P[:,2]-cm[2]); m=(dq<.034)&(P[:,1]<-.36); cm[1]=np.median(P[m,1]); n=(nv[m]*np.c_[np.sign(P[m,0]),np.ones((m.sum(),2))]).mean(0); n/=np.linalg.norm(n); print("RIG occhio",cm.round(3),"verso",n.round(2),"bianco da",lo.round(3),"a",hi.round(3)); r=.041; cc=cm-n*(r-.013)
# ---------- colore: naso e orecchie rosa, zanne avorio, tempie del colore della pelle
lum=B @ np.array([.3,.59,.11],np.float32); rosso=ss(1.55,2.1,B[...,0]/(B[...,1]+1e-3))*ss(.30,.45,B[...,0]); zona=np.maximum(ss(-.50,-.56,Y),ss(.76,.82,Z)*.9); k=(rosso*zona)[...,None]; ros=np.stack([lum*1.62,lum*.93,lum*.91],-1)+[.06,.03,.03]; B=B*(1-k)+np.clip(ros,0,1)*k
gial=ss(1.35,1.7,B[...,0]/(B[...,2]+1e-3))*ss(.50,.62,B[...,1])*(Y<-.40)*(Z<.62)*(X>.06); av=np.stack([lum*1.10,lum*1.03,lum*.86],-1); B=B*(1-gial[...,None])+np.clip(av,0,1)*gial[...,None]
def tinta(m): return np.median(B[m&pieno],0)
pelle=tinta((np.hypot(X-.12,Z-.62)<.02)&(Y<-.33)); lum=B @ np.array([.3,.59,.11],np.float32)
dn=np.sqrt(((np.stack([X,Y,Z],-1)-cm)**2).sum(-1)); orb=tinta((dn>.055)&(dn<.065)); k=ss(.052,.043,dn)[...,None]; B=B*(1-k)+orb*.62*k; O[...,1]=np.where(dn<.05,.8,O[...,1])
zan=(X>.06)&(X<.145)&(Y<-.395)&(Y>-.50)&(Z>.485)&(Z<.605)&(((B[...,0]>1.30*B[...,2])&(lum>.42))|(lum>.58)); mus=ss(-.50,-.55,Y); k=(ss(.45,.55,lum)*(dn>.056)*(~zan)*(1-mus))[...,None]; tg=.40+(lum-.45)*.12; B=B*(1-k)+(B*.35+lum[...,None]*np.array([.70,.62,.55]))*(tg/np.maximum(lum,1e-3))[...,None]*k   # bordi chiari dei ciuffi: pelo, non carta
zoc=ss(.055,.03,Z)*(X>.05); B*=(1-.35*zoc)[...,None]; naso=(ss(-.60,-.625,Y)*ss(.40,.5,B[...,0]/(lum+1e-3)-.8)); O[...,1]=O[...,1]*(1-.35*naso)
B=np.where(pieno[...,None],np.clip((B-.5)*1.04+.5,0,1)*[1.03,.985,.95],B)      # pelo appena piu' caldo, come nel disegno
# macchia sul naso, sopracciglia scure
rho=np.hypot((X-cm[0])*.95,Z-cm[2]); ang=np.degrees(np.arctan2(Z-cm[2],X-cm[0])); sop=ss(.013,.005,np.abs(rho-.078))*ss(38,60,ang)*ss(140,118,ang)*(X>.045)*(Y<-.30); B*=(1-.50*sop)[...,None]
# ---------- occhio e palpebra nella striscia libera
yy,xx=np.mgrid[0:R,0:R]; ru=np.random.default_rng(3)
def disco(cx,cy): dx,dy=(xx+.5)/R-cx,(yy+.5)/R-cy; return np.hypot(dx,dy)/.045,np.arctan2(dy,dx)
t,a=disco(.05,.95); an=t*100; m=t<1.1; fib=.5+.5*np.sin(a*37+3*np.sin(a*11)); ir=np.stack([.36+.16*fib,.20+.10*fib,.10+.05*fib],-1); col=np.where((an<14)[...,None],np.array([.02,.015,.015]),np.where((an<25)[...,None],ir*(1-.45*ss(21,25,an))[...,None],np.array([.93,.90,.87])*(1-.16*ss(45,85,an))[...,None])); B=np.where(m[...,None],col,B); O=np.where(m[...,None],[1,.12,0],O); Nn=np.where(m[...,None],[.5,.5,1],Nn)
t2,_=disco(.15,.95); m=t2<1.1; g=ru.random((R//8+1,R//8+1)).repeat(8,0).repeat(8,1)[:R,:R]; B=np.where(m[...,None],pelle*(.86+.10*g+.10*ru.random((R,R)))[...,None],B); O=np.where(m[...,None],[1,.75,0],O); Nn=np.where(m[...,None],[.5,.5,1],Nn)
scrivi(B,"BaseColor"); scrivi(O,"ORM"); scrivi(Nn,"Normal_GL")
# ---------- conca: la pelle dietro l'occhio arretra, poi le sfere e le palpebre (a riposo aperte, girate dentro la testa)
for s in(1,-1):
    C_=cm*[s,1,1]; N_=n*[s,1,1]; dd=np.linalg.norm(P-C_,axis=1); P-=N_*(ss(.047,.030,dd)*.022)[:,None]
me.vertices.foreach_set("co",P.ravel()); me.update(); EX={}; APERTA=150; pezzi=[]
def sfera(nome,V,F,UV):
    m_=bpy.data.meshes.new(nome); m_.from_pydata([list(map(float,x)) for x in V],[],F); q=bpy.data.objects.new(nome,m_); sc.collection.objects.link(q); u=m_.uv_layers.new(name="UVMap"); [setattr(u.data[l.index],"uv",UV[l.vertex_index]) for l in m_.loops]; m_.shade_smooth(); m_.materials.append(me.materials[0]); return q
for su,s in(("_l",1),("_r",-1)):
    c0=cc*[s,1,1]; g=n*[s,1,1]; ex=np.cross([0,0,1.],g); ex/=np.linalg.norm(ex); ey=np.cross(g,ex); EX[su]=(c0,g,ex)
    gz=g+np.array([-.10*s,-.12,-.02]); gz/=np.linalg.norm(gz); gx=np.cross([0,0,1.],gz); gx/=np.linalg.norm(gx); gy=np.cross(gz,gx)          # lo sguardo a riposo: un po' piu' in avanti dell'orbita
    def calotta(R_,tmax,nr,na,A,Bx,By,cu,fine):
        V=[c0+A*R_]; U=[cu]
        for i in range(1,nr+1):
            t=math.radians(tmax)*i/nr
            for k in range(na): a=2*math.pi*k/na; V.append(c0+R_*(A*math.cos(t)+(Bx*math.cos(a)+By*math.sin(a))*math.sin(t))); ra=.045*min(1,math.degrees(t)/100); U.append((cu[0]+ra*math.cos(a),cu[1]+ra*math.sin(a)))
        F=[(0,1+k,1+(k+1)%na) for k in range(na)]+[(1+(i-1)*na+k,1+i*na+k,1+i*na+(k+1)%na,1+(i-1)*na+(k+1)%na) for i in range(1,nr) for k in range(na)]; return V,F,U
    pezzi.append((sfera("eye"+su,*calotta(r,115,10,24,gz,gx,gy,(.05,.95),0)),"eye"+su)); V,F,U=calotta(r*1.045,78,8,24,g,ex,ey,(.15,.95),0); an=math.radians(-APERTA); V=[c0+(p-c0)*math.cos(an)+np.cross(ex,p-c0)*math.sin(an)+ex*((p-c0)@ex)*(1-math.cos(an)) for p in V]; pezzi.append((sfera("lid"+su,V,F,U),"lid"+su))
# ---------- ossa
import sys; sys.path.insert(0,D+"../_comuni"); from pezzi import scheletro
c0,g,ex=EX["_l"]
OSSA={"root":(None,(0,0,0),(0,0,.12)),"pelvis":("root",(0,.36,.45),(0,.16,.47)),"spine_01":("pelvis",(0,.16,.47),(0,-.02,.48)),"spine_02":("spine_01",(0,-.02,.48),(0,-.18,.51)),"spine_03":("spine_02",(0,-.18,.51),(0,-.27,.55)),"neck_01":("spine_03",(0,-.24,.55),(0,-.34,.60)),"head":("neck_01",(0,-.34,.60),(0,-.64,.55)),"jaw":("head",(0,-.32,.515),(0,-.59,.455)),"bocca":("head",(0,-.60,.44),(0,-.70,.44)),
 "tail_01":("pelvis",(0,.485,.54),(0,.520,.43)),"tail_02":("tail_01",(0,.520,.43),(0,.555,.34)),"tail_03":("tail_02",(0,.555,.34),(0,.605,.245)),
 "upperarm_l":("spine_03",(.150,-.125,.37),(.135,-.055,.205)),"lowerarm_l":("upperarm_l",(.135,-.055,.205),(.121,-.092,.075)),"hand_l":("lowerarm_l",(.121,-.092,.075),(.125,-.155,.010)),
 "thigh_l":("pelvis",(.150,.36,.40),(.148,.300,.225)),"calf_l":("thigh_l",(.148,.300,.225),(.136,.422,.095)),"foot_l":("calf_l",(.136,.422,.095),(.135,.362,.010)),
 "ear_01_l":("head",(.135,-.175,.79),(.190,-.155,.855)),"ear_02_l":("ear_01_l",(.190,-.155,.855),(.262,-.125,.94)),"eye_l":("head",tuple(c0),tuple(c0+g*.10)),"lid_l":("head",tuple(c0),tuple(c0+ex*.08))}
Rg=scheletro("Cinghiale",OSSA); arm=Rg.data
for su in("_l","_r"): b=EX[su]; bpy.context.view_layer.objects.active=Rg; bpy.ops.object.mode_set(mode="EDIT"); e=arm.edit_bones["lid"+su]; e.head=b[0]; e.tail=b[0]+b[2]*.08; bpy.ops.object.mode_set(mode="OBJECT")
NOMI=[b.name for b in arm.bones]; IX={x:i for i,x in enumerate(NOMI)}; Q=np.zeros((len(P),len(NOMI))); x,y,z=np.abs(P[:,0]),P[:,1],P[:,2]
he=ss(-.27,-.38,y+.12*(z-.6)); ne=ss(-.17,-.28,y+.12*(z-.6)); zc=.42+(y+.32); m=ss(zc-.04,zc+.08,z); he*=m; ne=np.maximum(ne*m,he); w=1-ne; Q[:,IX["head"]]=he; Q[:,IX["neck_01"]]=ne-he; k=[ss(b+.075,b-.075,y) for b in(.16,-.02,-.17)]
Q[:,IX["pelvis"]]=w*(1-k[0]); Q[:,IX["spine_01"]]=w*(k[0]-k[1]); Q[:,IX["spine_02"]]=w*(k[1]-k[2]); Q[:,IX["spine_03"]]=w*k[2]
for(a,b,c_),(cx,cy),yy,(ze,zp),zz in((("upperarm","lowerarm","hand"),(.124,-.090),(-.30,.045),(.205,.075),(.195,.155)),(("thigh","calf","foot"),(.137,.410),(.27,.56),(.215,.095),(.200,.150))):
    d_=np.hypot(x-cx,(y-cy)*.85); basso=ss(zz[0],zz[1],z)*(x>.035); g_=np.maximum(basso,ss(.40,.17,z)*ss(.20,.10,d_))*((y>yy[0])&(y<yy[1])); lo=ss(ze+.045,ze-.045,z); pi=ss(zp+.028,zp-.028,z); Q*=(1-g_)[:,None]
    for su,s in(("_l",1),("_r",-1)): mm=g_*(P[:,0]*s>0); Q[:,IX[a+su]]+=mm*(1-lo); Q[:,IX[b+su]]+=mm*lo*(1-pi); Q[:,IX[c_+su]]+=mm*lo*pi
E_=np.empty(len(me.edges)*2,int); me.edges.foreach_get("vertices",E_); E_=E_.reshape(-1,2); gr=np.maximum(np.bincount(E_.ravel(),minlength=len(P)),1)[:,None]
for _ in range(6): S_=np.zeros_like(Q); np.add.at(S_,E_[:,0],Q[E_[:,1]]); np.add.at(S_,E_[:,1],Q[E_[:,0]]); Q=.5*Q+.5*S_/gr
# coda, orecchie e mandibola dopo la lisciatura
J=np.array([(0,.485,.54),(0,.520,.43),(0,.555,.34),(0,.605,.245)]); co_=(x<.062)&(z<.56)&(z>.21)&(y>np.interp(z,[.24,.30,.40,.50,.55],[.505,.505,.503,.500,.497])); s_=np.interp(z,J[::-1,2],[3,2,1,0]); e0=ss(.0,.35,s_)*co_; k1,k2=ss(.75,1.25,s_),ss(1.75,2.25,s_); Q*=(1-e0)[:,None]; Q[:,IX["tail_01"]]+=e0*(1-k1); Q[:,IX["tail_02"]]+=e0*(k1-k2); Q[:,IX["tail_03"]]+=e0*k2
A_,B_=np.array((.135,-.175,.79)),np.array((.262,-.125,.94)); u=(B_-A_)/np.linalg.norm(B_-A_); PP=np.c_[x,y,z]; t=(PP-A_)@u/np.linalg.norm(B_-A_); di=np.linalg.norm(PP-A_-np.clip(t,0,1)[:,None]*(B_-A_),axis=1); la=(x>.118)&(z>.775)&(di<.095)&(y>-.27)&(y<-.05); w1=ss(.0,.28,t)*la; w2=ss(.40,.70,t)*w1
for su,s in(("_l",1),("_r",-1)): mm=(P[:,0]*s>0); Q*=(1-w1*mm)[:,None]; Q[:,IX["ear_01"+su]]+=(w1-w2)*mm; Q[:,IX["ear_02"+su]]+=w2*mm
li=.538+(y+.38)*.32; mj=ss(li+.004,li-.016,z)*ss(-.32,-.43,y)*ss(zc-.02,zc+.10,z)*(he>.5)*~((x>.082)&(y<-.40)&(y>-.49)&(z>.492)); Q*=(1-mj)[:,None]; Q[:,IX["jaw"]]+=mj
v=np.sort(Q,1)[:,-4][:,None]; Q=np.where(Q>=v,Q,0); Q[Q<.004]=0; Q/=Q.sum(1)[:,None]
for i,nn in enumerate(NOMI):
    ii=np.nonzero(Q[:,i])[0]
    if len(ii):
        gg=o.vertex_groups.new(name=nn)
        for j in ii: gg.add([int(j)],float(Q[j,i]),"REPLACE")
for q,nn in pezzi: q.vertex_groups.new(name=nn).add(list(range(len(q.data.vertices))),1.0,"REPLACE")
bpy.ops.object.select_all(action="DESELECT"); [q.select_set(True) for q,_ in pezzi]; o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.join(); o.modifiers.new("Armature","ARMATURE").object=Rg; o.parent=Rg
for i in list(bpy.data.images):
    if i.name in("w",) or i.name.startswith(("w.","T_Cing")): bpy.data.images.remove(i)
import pezzi as pz; pz.vesti(o,"Cinghiale","cinghiale"); n4=[len(v.groups) for v in me.vertices]; print("RIG ossa",len(NOMI),"tri",sum(len(p.vertices)-2 for p in me.polygons),"max ossa",max(n4),"senza peso",n4.count(0),"orecchie",int((w1>.5).sum()),"mandibola",int((mj>.5).sum()),"coda",int((e0>.5).sum()))
bpy.ops.wm.save_as_mainfile(filepath=D+"cinghiale_rig_v001.blend")
