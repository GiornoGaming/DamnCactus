from PIL import Image
c=Image.open('../../01_concept/props/attrezzi_fila_it01.png').convert('RGB').crop((90,680,430,1190)); h=1100
f=[c.resize((round(c.width*h/c.height),h),Image.LANCZOS),Image.open('attrezzi/controlli/telo_vicino.png').convert('RGB').crop((60,0,940,1100)),Image.open('attrezzi/controlli/vetrina.png').convert('RGB').resize((h,h))]
o=Image.new('RGB',(sum(i.width for i in f)+40,h),(30,30,30)); x=0
for i in f: o.paste(i,(x,0)); x+=i.width+20
o.save('attrezzi/controlli/foglio_attrezzi.jpg',quality=92)
