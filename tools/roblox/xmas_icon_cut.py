# xmas_icon_cut.py in.jpg out.png [size]: the middle square of a Studio capture (its full height), scaled to size (512)
import sys
from PIL import Image
im = Image.open(sys.argv[1]).convert('RGB')
w, h = im.size
x0 = (w - h) // 2
n = int(sys.argv[3]) if len(sys.argv) > 3 else 512
im.crop((x0, 0, x0 + h, h)).resize((n, n), Image.LANCZOS).save(sys.argv[2])
print('ICON', sys.argv[2], n)
