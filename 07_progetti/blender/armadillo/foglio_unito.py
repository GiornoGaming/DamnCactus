from PIL import Image,ImageDraw,ImageFont
P="../../../01_concept/personaggi/"; S=600; T=56; C=(150,150,156); f=ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf",32); A=(255,150,50); H1,H2=520,833
VI=(("fronte",520),("trequarti",700),("lato",760),("retro",520)); L=2500; o=Image.new("RGB",(S+24+L,H1+H2+2*T),(30,30,33)); d=ImageDraw.Draw(o)
def metti(im,y,h): im=im.convert("RGB"); im.thumbnail((S,h),Image.LANCZOS); o.paste(im,((S-im.width)//2,y))
d.text((14,8),"Disegno approvato",font=f,fill=A); metti(Image.open(P+"armadillo_ritaglio.png"),T,H1); y2=H1+T; d.text((14,y2+8),"Prova C, da cui vengono testa e colori",font=f,fill=A)
c=Image.new("RGB",(S,H2),C); i=Image.open("render/confronto/pixalpari7_trequarti.png"); i=i.crop(i.getbbox()); i.thumbnail((S-30,H2),Image.LANCZOS); c.paste(i,(15,60),i); i=Image.open("render/confronto/pixalpari7_fronte.png"); i=i.crop(i.getbbox()); i.thumbnail((S-200,H2//2-40),Image.LANCZOS); c.paste(i,((S-i.width)//2,H2-i.height-25),i); o.paste(c,(0,y2+T))
d.text((S+38,8),"Armadillo unito: corpo e corazza A, muso, orecchie e colori C",font=f,fill=A); x=S+24
for v,w in VI:
    i=Image.open(f"render/confronto/unito_{v}.png"); i=i.crop(i.getbbox()); k=min((w-36)/i.width,(H1-30)/i.height); i=i.resize((round(i.width*k),round(i.height*k)),Image.LANCZOS); c=Image.new("RGB",(w,H1),C); c.paste(i,((w-i.width)//2,(H1-i.height)//2),i); o.paste(c,(x,T)); x+=w
d.text((S+38,y2+8),"Da vicino",font=f,fill=A); x=S+24
for v in("viso","profilo","fianco"): i=Image.open(f"render/confronto/unito_v_{v}.png").resize((H2,H2),Image.LANCZOS); c=Image.new("RGB",(H2,H2),C); c.paste(i,(0,0),i); o.paste(c,(x,y2+T)); x+=H2
o.save("render/foglio_armadillo_unito.jpg",quality=92); print(o.size)
