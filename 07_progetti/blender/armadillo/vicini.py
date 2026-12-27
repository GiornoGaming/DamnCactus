import sys; from PIL import Image
n=sys.argv[1]; S=800; W=Image.new('RGB',(S*3,S*2),(150,150,156))
for k,v in enumerate(('viso','profilo','nuca','fianco','sopra','dietro')): i=Image.open(f'render/confronto/{n}_v_{v}.png').resize((S,S),Image.LANCZOS); W.paste(i,((k%3)*S,(k//3)*S),i)
W.save(f'render/confronto/_{n}_vicini.jpg',quality=91)
