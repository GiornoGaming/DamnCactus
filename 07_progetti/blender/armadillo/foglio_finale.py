from PIL import Image,ImageDraw,ImageFont
P="../../../01_concept/personaggi/"; S=640; T=56; C=(150,150,156); f=ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf",32); A=(255,150,50); n="leggero"
o=Image.new("RGB",(S*5+24,(S+T)*2),(30,30,33)); d=ImageDraw.Draw(o)
def metti(im,y): im=im.convert("RGB"); im.thumbnail((S,S),Image.LANCZOS); o.paste(im,((S-im.width)//2,y+(S-im.height)//2))
for r,(t,q) in enumerate((("Disegno approvato","armadillo_ritaglio.png"),("Vista di fronte approvata","armadillo_tavola_fronte_it01.png"))): d.text((14,r*(S+T)+8),t,font=f,fill=A); metti(Image.open(P+q),r*(S+T)+T)
for r,(t,V) in enumerate((("Modello leggero con le texture dipinte",("fronte","trequarti","lato","retro")),("Da vicino",("v_viso","v_sopra","v_fianco","v_dietro")))):
    y=r*(S+T); d.text((S+38,y+8),t,font=f,fill=A)
    for k,v in enumerate(V):
        c=Image.new("RGB",(S,S),C); i=Image.open(f"render/confronto/{n}_{v}.png")
        if r==0: i=i.crop(i.getbbox()); z=min((S-24)/i.width,(S-24)/i.height); i=i.resize((round(i.width*z),round(i.height*z)),Image.LANCZOS)
        else: i=i.resize((S,S),Image.LANCZOS)
        c.paste(i,((S-i.width)//2,(S-i.height)//2),i); o.paste(c,(S+24+k*S,y+T))
o.save("render/foglio_armadillo_texture.jpg",quality=93)
