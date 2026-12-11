# The animatic's mid frames (one per shot) on one sheet, labelled.   py -I mids_sheet.py <dir> <out.png>
import sys, os, json
from PIL import Image, ImageDraw
D, OUT = sys.argv[1], sys.argv[2]
names = json.load(open(os.path.join(D, 'shots.json')))['names']
ims = [(n, Image.open(os.path.join(D, 'mid_%s.png' % n)).convert('RGB')) for n in names if os.path.exists(os.path.join(D, 'mid_%s.png' % n))]
W, H = 640, 360; cols = 3; rows = (len(ims) + cols - 1) // cols
sheet = Image.new('RGB', (cols * (W + 6), rows * (H + 6)), (10, 10, 14)); dr = ImageDraw.Draw(sheet)
for i, (n, im) in enumerate(ims):
    x, y = (i % cols) * (W + 6), (i // cols) * (H + 6); sheet.paste(im.resize((W, H)), (x, y)); dr.text((x + 6, y + 6), n, fill=(255, 220, 120))
sheet.save(OUT); print(sheet.size)
