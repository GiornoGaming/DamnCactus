"""Video dei modelli dal giro della vetrina, sotto i 10 MB per Discord senza Nitro.
Prima: 07_progetti/unreal/script/prova_vetrina.sh tutte, prova_animale.sh Cinghiale e Scorpione. Poi: uv run --no-project --with pillow python monta_modelli.py <uscita.mp4> [font grassetto] [font medio]"""
import sys,os,subprocess
from PIL import Image,ImageDraw,ImageFont
G=os.path.abspath(__file__).replace("\\","/").split("07_progetti")[0]+"08_test/screenshot/"; USCITA=sys.argv[1]; F=[ImageFont.truetype(sys.argv[k] if len(sys.argv)>k else "arialbd.ttf",d) for k,d in((2,34),(3,22),(2,92),(3,34))]
MB=9.3; V="vetrina"
# cartella, primo, ultimo, velocita', titolo, riga sotto, taglio (quanto si stringe, tenendo il basso)
P=[(V,70,180,1.2,"","",1),(V,186,1105,3.4,"Gli attrezzi","Tredici, dalla cannuccia all'aspiraspine",1),(V,1140,1380,1.5,"La macchinetta","Paghi in spine",1),
 (V,2085,2145,1.1,"Il fico d'India","",1),(V,2325,2385,1.1,"La cholla","",1),(V,2672,2736,1.1,"Il saguaro","",1),
 (V,2738,3030,1.25,"Il picchio","Strappa le spine un ciuffo alla volta",1),(V,3470,3560,1,"L'armadillo","Raccoglie le spine e se le porta via",1),(V,3630,3790,1.15,"L'armadillo","Raccoglie le spine e se le porta via",1),
 ("cinghiale",492,650,1.1,"Il cinghiale","Mangia le pale di fico d'India",1.22),(V,4010,4180,1.25,"Il cinghiale","Mangia le pale di fico d'India",1),
 (V,4860,5000,1.2,"Il serpente a sonagli","",1),(V,5170,5300,1.1,"Il serpente a sonagli","",1),("scorpione",466,517,.8,"Lo scorpione","",1),(V,5790,5900,1.1,"Lo scorpione","",1),(V,6070,6200,1.1,"Le formiche","Rubano le spine",1),
 (V,6470,6720,1.1,"Il venditore","Non parla, e vuole la tua acqua",1),(V,7080,7205,1.1,"","",1)]
def quadro(c,f,z):
    im=Image.open(f"{G}{c}/film/f{f:04d}.png").convert("RGB"); w,h=im.size
    if z>1: a,b=int(w/z),int(h/z); im=im.crop(((w-a)//2,h-b,(w-a)//2+a,h)).resize((w,h),Image.LANCZOS)
    return im
def scritta(im,t,s,a):
    o=Image.new("RGBA",im.size,(0,0,0,0)); d=ImageDraw.Draw(o); w=d.textlength(t,font=F[0]); y=im.height-(118 if s else 84); x=44-int(30*(1-a)); d.rectangle((x,y,x+w+36,y+52),fill=(255,69,0,int(255*a))); d.text((x+18,y+26),t,font=F[0],fill=(255,255,255,int(255*a)),anchor="lm")
    if s: u=d.textlength(s,font=F[1]); d.rectangle((x,y+52,x+u+36,y+88),fill=(10,10,10,int(225*a))); d.text((x+18,y+70),s,font=F[1],fill=(255,255,255,int(255*a)),anchor="lm")
    return Image.alpha_composite(im.convert("RGBA"),o).convert("RGB")
def cartello(im,g,p,a):
    o=Image.new("RGBA",im.size,(10,10,10,int(120*a))); d=ImageDraw.Draw(o); c=im.width//2; d.text((c,im.height*.42),g,font=F[2],fill=(255,255,255,int(255*a)),anchor="mm"); w=d.textlength(p,font=F[3]); y=im.height*.56; d.rectangle((c-w/2-22,y-30,c+w/2+22,y+30),fill=(255,69,0,int(255*a))); d.text((c,y),p,font=F[3],fill=(255,255,255,int(255*a)),anchor="mm")
    return Image.alpha_composite(im.convert("RGBA"),o).convert("RGB")
L=[]
for n,(c,a,b,v,t,s,z) in enumerate(P):
    N=int((b-a)/v)
    for i in range(N): L.append((n,c,min(b,a+round(i*v)),i,N,t,s,z))
durata=len(L)/30; kb=int(MB*8e3/durata); print("secondi",round(durata,1),"kbit/s",kb,flush=True); T=USCITA+".tmp.mp4"
E=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s","1280x720","-r","30","-i","-","-c:v","libx264","-preset","veryfast","-crf","12","-pix_fmt","yuv420p",T],stdin=subprocess.PIPE)
for n,c,f,i,N,t,s,z in L:
    im=quadro(c,f,z); gia=n and P[n-1][4]==t and t
    if t: im=scritta(im,t,s,1 if gia else min(1,(i+1)/8))
    elif n==0: im=cartello(im,"Damn Cactus","I modelli sono pronti, e si muovono",min(1,(i+1)/10,(N-i)/8))
    else: im=cartello(im,"Damn Cactus","game.giornogaming.it",min(1,i/15))
    E.stdin.write(im.tobytes())
E.stdin.close(); E.wait()
K=["-c:v","libx264","-preset","slow","-b:v",f"{kb}k","-pix_fmt","yuv420p","-passlogfile",USCITA+".log"]
subprocess.run(["ffmpeg","-y","-loglevel","error","-i",T,*K,"-pass","1","-f","null","-"],check=True); subprocess.run(["ffmpeg","-y","-loglevel","error","-i",T,*K,"-pass","2","-movflags","+faststart",USCITA],check=True)
[os.remove(USCITA+x) for x in(".tmp.mp4",".log-0.log",".log-0.log.mbtree") if os.path.exists(USCITA+x)]; print(os.path.getsize(USCITA)/1e6,"MB")
