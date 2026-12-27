import sys
from PIL import Image
N=sys.argv[2:]; V=("fronte","trequarti","lato","retro","argilla"); S=520; o=Image.new("RGB",(S*5,S*len(N)),(150,150,156))
for r,n in enumerate(N):
    for k,t in enumerate(V): i=Image.open(f"render/confronto/{n}_{t}.png").resize((S,S)); o.paste(i,(S*k,S*r),i)
o.save(sys.argv[1],quality=92)
