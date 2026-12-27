from PIL import Image,ImageDraw
S=320; n0=dict(att=0,rac=130,cam=178,tro=273,sca=361); L=[("a",24),("a",40),("a",56),("a",88),("a",104),("b",56), ("b",134),("b",140),("b",145),("b",148),("b",150),("b",154),("a",145),("a",150),("a",157),("b",161),("b",166),("a",168), ("b",178),("b",182),("b",186),("b",190),("b",194),("a",188), ("b",273),("b",275),("b",277),("b",279),("b",282),("a",278), ("a",366),("a",374),("a",377),("a",380),("a",383),("a",390),("b",367),("b",375),("b",379),("b",385),("a",400),("a",412)]
o=Image.new("RGB",(S*6,S*7)); d=ImageDraw.Draw(o)
for i,(v,k) in enumerate(L): x,y=(i%6)*S,(i//6)*S; o.paste(Image.open(f"render/film/{v}_{k:04d}.jpg").resize((S,S),3),(x,y)); d.text((x+6,y+4),f"{v} {k}",fill="white")
o.save("render/film/_strisce.jpg",quality=90)
