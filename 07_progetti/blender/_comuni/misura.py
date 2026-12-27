"""Misure per mettere le ossa: centri delle zampe a varie altezze, bianco degli occhi, e viste di fianco/fronte con griglia ogni 0,1.
blender -b <c>_leggero_v001.blend -P misura.py -- <cartella> <Nome>"""
import bpy,sys,numpy as np; c,N=sys.argv[sys.argv.index("--")+1:][:2]; D=(__import__("os").path.abspath(__file__).replace("\\","/").split("07_progetti")[0]+f"07_progetti/blender/{c}/"); o=bpy.data.objects["SK_"+N]; me=o.data; P=np.empty(len(me.vertices)*3); me.vertices.foreach_get("co",P); P=P.reshape(-1,3)
print("MIS da",P.min(0).round(3),"a",P.max(0).round(3))
for z in(.02,.05,.08,.12,.16,.20,.24,.28,.32):
    q=P[np.abs(P[:,2]-z)<.014]; r=[]
    for n,m in(("al",(q[:,0]>0)&(q[:,1]<.1)),("ar",(q[:,0]<0)&(q[:,1]<.1)),("bl",(q[:,0]>0)&(q[:,1]>=.1)),("br",(q[:,0]<0)&(q[:,1]>=.1))):
        w=q[m]; r.append(f"{n} "+(f"x{(w[:,0].min()+w[:,0].max())/2:+.3f} y{(w[:,1].min()+w[:,1].max())/2:+.3f} L{np.ptp(w[:,0]):.2f}x{np.ptp(w[:,1]):.2f}" if len(w) else "-"))
    print("MIS z",z,*r)
uv=np.empty(len(me.loops)*2,np.float32); me.uv_layers[0].data.foreach_get("uv",uv); uv=uv.reshape(-1,2); lv=np.empty(len(me.loops),int); me.loops.foreach_get("vertex_index",lv); i=bpy.data.images.load(D+f"texture/T_{N}_BaseColor.png",check_existing=False); B=np.empty(i.size[0]*i.size[1]*4,np.float32); i.pixels.foreach_get(B); B=B.reshape(i.size[1],i.size[0],4); R=len(B); k=np.zeros((len(P),3)); k[lv]=B[(uv[:,1]*R).astype(int)%R,(uv[:,0]*R).astype(int)%R,:3]
def g(n,m): q=P[m]; print("MIS",n,len(q),*( (np.median(q*[1,1,1],0).round(3),"da",q.min(0).round(3),"a",q.max(0).round(3)) if len(q) else ()))
bi=(k.min(1)>.62)&(P[:,1]<-.3)&(P[:,2]>.6); g("bianco sx",bi&(P[:,0]>0)); g("bianco dx",bi&(P[:,0]<0)); g("rosso",(k[:,0]>1.5*k[:,1])&(k[:,0]>.5)&(P[:,1]<-.5)); g("coda",(np.abs(P[:,0])<.06)&(P[:,1]>.53)); [g("coda z%.2f"%z,(np.abs(P[:,0])<.06)&(P[:,1]>.48)&(np.abs(P[:,2]-z)<.02)) for z in(.6,.5,.4,.3,.25)]; g("orecchio",(P[:,0]>.15)&(P[:,2]>.75))
np.savez(D+"render/_mis.npz",P=P,k=k)
