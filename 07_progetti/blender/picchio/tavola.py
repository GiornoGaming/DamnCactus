import sys
from PIL import Image
n=sys.argv[1]; S=700; o=Image.new("RGB",(S*4,S*3),(150,150,156))
for k,t in enumerate(("fronte","trequarti","lato","retro","viso","occhio","ala","petto","taglio","taglio_sopra","taglio_retro","nuca")): i=Image.open(f"render/confronto/{n}_{t}.png").resize((S,S),Image.LANCZOS); o.paste(i,(S*(k%4),S*(k//4)),i)
o.save(f"render/confronto/_{n}.jpg",quality=93)
