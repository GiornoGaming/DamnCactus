from PIL import Image,ImageDraw,ImageFont
S=400; N=("chiuso","volo_su","volo_giu","volo_chiuso","appeso","carica","colpo"); f=ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",22); o=Image.new("RGB",(S*len(N),S*3),(150,150,156)); d=ImageDraw.Draw(o)
for i,n in enumerate(N):
    for j,v in enumerate("abc"): m=Image.open(f"render/pose/posa_{n}_{v}.png").resize((S,S),3); o.paste(m,(i*S,j*S),m)
    d.text((i*S+8,4),n,font=f,fill="white")
o.save("render/pose/_pose.jpg",quality=90)
