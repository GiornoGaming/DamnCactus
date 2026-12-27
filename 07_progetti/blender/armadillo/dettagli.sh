"/d/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b armadillo_rig_v001.blend -P foto_dettagli.py 2>&1 | grep "Error\|line"
uv run --no-project --with pillow python -c "
from PIL import Image
o=Image.new('RGB',(2400,1800))
for i in range(12): o.paste(Image.open(f'render/pose/d{i:02d}.png').convert('RGB'),(i%4*600,i//4*600))
o.save('render/pose/_dettagli.jpg',quality=90)"
