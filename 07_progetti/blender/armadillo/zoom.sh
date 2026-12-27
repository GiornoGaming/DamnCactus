"/d/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P zoom.py 2>&1 | grep "Error\|line"
uv run --no-project --with pillow python -c "
from PIL import Image
W=Image.new('RGB',(2560,1280))
for m in range(2):
    for i in range(4): W.paste(Image.open(f'render/confronto/_z{m}{i}.png').convert('RGB'),(i*640,m*640))
W.save('render/confronto/_zoom.jpg',quality=90)"; rm render/confronto/_z??.png
