# Cut the frozen capture out of a short Studio video (video_capture of a frozen tutfx.luau stage) and lay out a labelled
# sheet for the critic: one frame from the middle of each clip, one clip per row, the ages written above the columns.
#   py -3.14 -E -P tools/roblox/vfx/tutorials/strip.py <out.png> "<ages, comma separated>" <clip.mp4> [clip2.mp4 ...]
import sys

import cv2
from PIL import Image, ImageDraw


def middle_frame(path):
    v = cv2.VideoCapture(path)
    n = int(v.get(cv2.CAP_PROP_FRAME_COUNT)) or 1
    v.set(cv2.CAP_PROP_POS_FRAMES, max(0, n // 2))
    ok, f = v.read()
    if not ok:
        v.set(cv2.CAP_PROP_POS_FRAMES, 0)
        ok, f = v.read()
    v.release()
    if not ok:
        raise SystemExit('no frame in ' + path)
    return Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))


def main():
    out, ages, clips = sys.argv[1], sys.argv[2], sys.argv[3:]
    frames = [middle_frame(c) for c in clips]
    w = max(f.width for f in frames)
    head = 26
    sheet = Image.new('RGB', (w, head + sum(f.height for f in frames)), (12, 12, 14))
    d = ImageDraw.Draw(sheet)
    d.text((8, 6), 'ages (s), left to right, top row first: ' + ages, fill=(235, 235, 235))
    y = head
    for f in frames:
        sheet.paste(f, (0, y))
        y += f.height
    sheet.save(out)
    print('wrote', out, sheet.size)


main()
