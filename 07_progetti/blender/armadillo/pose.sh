"/d/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b armadillo_rig_v001.blend -P foto_pose.py 2>&1 | grep "^POSA\|Error\|line"
uv run --no-project --with pillow python -c "
from PIL import Image,ImageDraw
N=('FERMO','GIU','SU','GIRA','PASSO','SCROLLA','CHIUSI','MEZZI'); S=420; o=Image.new('RGB',(S*8,S*3)); d=ImageDraw.Draw(o)
for i,n in enumerate(N):
    for j,v in enumerate('abc'): o.paste(Image.open(f'render/pose/{n}_{v}.png').convert('RGB').resize((S,S),3),(i*S,j*S))
    d.text((i*S+8,4),n,fill='black')
o.save('render/pose/_pose.jpg',quality=90)"
