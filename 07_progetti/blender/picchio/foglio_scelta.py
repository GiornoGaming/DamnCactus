from PIL import Image,ImageDraw,ImageFont
P="../../../01_concept/personaggi/"; S=560; T=56; C=(150,150,156); f=ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf",32)
o=Image.new("RGB",(S*5+24,(S+T)*3),(30,30,33)); d=ImageDraw.Draw(o)
def metti(im,x,y): im=im.convert("RGB"); im.thumbnail((S,S),Image.LANCZOS); o.paste(im,(x+(S-im.width)//2,y+(S-im.height)//2))
d.text((14,8),"Disegno approvato",font=f,fill=(255,150,50)); metti(Image.open(P+"picchio_ritaglio.png"),0,T)
d.text((14,S+T+8),"Vista di fronte",font=f,fill=(255,150,50)); metti(Image.open(P+"picchio_tavola_fronte_it02.png"),0,S+2*T)
for r,(n,t) in enumerate((("blender","A   Blender, costruito a pezzi"),("turbo42","B   Turbo, dall'immagine di fronte"),("pixal42","C   Pixal3D, dall'immagine di fronte"))):
    y=r*(S+T); d.text((S+38,y+8),t,font=f,fill=(255,150,50))
    for k,v in enumerate(("fronte","trequarti","lato","retro")):
        c=Image.new("RGB",(S,S),C); i=Image.open(f"render/confronto/{n}_{v}.png").resize((S,S),Image.LANCZOS); c.paste(i,(0,0),i); o.paste(c,(S+24+k*S,y+T))
o.save("render/foglio_picchio_scelta.jpg",quality=92)
