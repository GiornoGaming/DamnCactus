import sys; from PIL import Image
S=900; n=sys.argv[1]; W=Image.new('RGB',(S*2,S*2),(150,150,156))
for k,v in enumerate(('fronte','trequarti','lato','argilla')): i=Image.open(f'render/confronto/{n}_{v}.png'); W.paste(i,((k%2)*S,(k//2)*S),i)
W.save(f'render/confronto/_{n}.jpg',quality=91)
