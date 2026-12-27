from PIL import Image,ImageDraw,ImageFont
P="../../../01_concept/personaggi/"; S=600; T=56; C=(150,150,156); f=ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf",32); A=(255,150,50)
VI=(("fronte",520),("trequarti",700),("lato",760),("retro",520)); L=sum(w for _,w in VI); H=470
o=Image.new("RGB",(S+24+L,(H+T)*3),(30,30,33)); d=ImageDraw.Draw(o)
def metti(im,y,h): im=im.convert("RGB"); im.thumbnail((S,h),Image.LANCZOS); o.paste(im,((S-im.width)//2,y+(h-im.height)//2))
M=(H+T)*3//2; d.text((14,8),"Disegno approvato",font=f,fill=A); metti(Image.open(P+"armadillo_ritaglio.png"),T,M-T-10); d.text((14,M+8),"Vista di fronte approvata",font=f,fill=A); metti(Image.open(P+"armadillo_tavola_fronte_it01.png"),M+T,M-T-10)
for r,(n,t) in enumerate((("blender","A   Blender, costruito a pezzi"),("turbo42","B   Turbo, da un'immagine sola"),("pixalpari7","C   Pixal3D, da fronte e due lati"))):
    y=r*(H+T); d.text((S+38,y+8),t,font=f,fill=A); x=S+24
    for v,w in VI:
        i=Image.open(f"render/confronto/{n}_{v}.png"); i=i.crop(i.getbbox()); k=min((w-36)/i.width,(H-30)/i.height); i=i.resize((round(i.width*k),round(i.height*k)),Image.LANCZOS); c=Image.new("RGB",(w,H),C); c.paste(i,((w-i.width)//2,H-15-i.height-(H-30-i.height)//2),i); o.paste(c,(x,y+T)); x+=w
o.save("render/foglio_armadillo_scelta.jpg",quality=92); print(o.size)
