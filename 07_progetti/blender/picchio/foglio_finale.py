from PIL import Image,ImageDraw,ImageFont
P="../../../01_concept/personaggi/"; S=600; T=56; C=(150,150,156); f=ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf",32); n="leggero"
o=Image.new("RGB",(S*5+24,(S+T)*2),(30,30,33)); d=ImageDraw.Draw(o)
def metti(im,x,y): im=im.convert("RGB"); im.thumbnail((S,S),Image.LANCZOS); o.paste(im,(x+(S-im.width)//2,y+(S-im.height)//2))
for r,(t,q) in enumerate((("Disegno approvato","picchio_ritaglio.png"),("Vista di fronte approvata","picchio_tavola_fronte_it02.png"))): d.text((14,r*(S+T)+8),t,font=f,fill=(255,150,50)); metti(Image.open(P+q),0,r*(S+T)+T)
for r,(t,V) in enumerate((("Modello leggero con le texture dipinte",("fronte","trequarti","lato","retro")),("Da vicino",("occhio","nuca","petto","ala")))):
    y=r*(S+T); d.text((S+38,y+8),t,font=f,fill=(255,150,50))
    for k,v in enumerate(V): c=Image.new("RGB",(S,S),C); i=Image.open(f"render/confronto/{n}_{v}.png").resize((S,S),Image.LANCZOS); c.paste(i,(0,0),i); o.paste(c,(S+24+k*S,y+T))
o.save("render/foglio_picchio_texture.jpg",quality=93)
