import sys; from PIL import Image
S=520; N=sys.argv[1:]; W=Image.new('RGB',(S*5,S*len(N)),(150,150,156))
for r,n in enumerate(N):
    for k,v in enumerate(('fronte','trequarti','lato','retro','argilla')): i=Image.open(f'render/confronto/{n}_{v}.png').resize((S,S),Image.LANCZOS); W.paste(i,(k*S,r*S),i)
W.save('render/_prove.jpg',quality=90)
