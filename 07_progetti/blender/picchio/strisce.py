from PIL import Image
S=360; L=[("a",0),("a",3),("a",5),("a",9),("a",33),("b",5),("b",33),("a",84),("a",90),("a",93),("a",96),("a",100),("b",93),("b",120),("a",181),("a",184),("a",197),("b",184),("a",212),("a",287),("a",290),("a",293),("a",296),("b",293)]
o=Image.new("RGB",(S*8,S*3)); [o.paste(Image.open(f"render/film/{v}_{k:04d}.jpg").resize((S,S),3),((i%8)*S,(i//8)*S)) for i,(v,k) in enumerate(L)]; o.save("render/film/_strisce.jpg",quality=90)
