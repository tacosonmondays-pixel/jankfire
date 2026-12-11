# py -I montage.py <out.png> <cols> img1 img2 ...  (each cell labelled by its file name)
import sys
from PIL import Image, ImageDraw
out, cols, ims = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
I = [Image.open(p).convert('RGB') for p in ims]; w, h = I[0].size; rows = (len(I) + cols - 1) // cols
M = Image.new('RGB', (cols * w, rows * h), (20, 20, 20)); d = ImageDraw.Draw(M)
for k, (im, p) in enumerate(zip(I, ims)):
    x, y = (k % cols) * w, (k // cols) * h; M.paste(im.resize((w, h)), (x, y)); d.text((x + 8, y + 6), p.replace('\\', '/').split('/')[-1], fill=(255, 255, 0))
M.save(out); print('MONTAGE', out, M.size)
