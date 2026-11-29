# A finisher film at an even 60 fps without Studio in front (29 Nov 2026). Studio renders ~15 fps when it is not the
# foreground window, and video_capture then records ~13 fps. So the scene is slowed instead (workspace FinisherSpeed,
# e.g. 0.22; FinisherProFx slows the set's real-time effects with it) and stamped (workspace FinisherStamp = true:
# Finisher.luau draws the scene time in ms as 16 bits after a white marker, 10 px squares in the bottom-left corner).
# This tool reads each recorded frame's stamp and, for every output frame, takes the recorded frame nearest its scene
# time, with the stamp's corner blacked out. Sound comes from a normal-speed recording of the same scene.
#
# 1) frames: blender -b --factory-startup -P tools/roblox/vid_all.py -- <capture.mp4> <dir> 100   (per capture)
# 2) pick:   py tools/roblox/film_stamp.py pick <out dir> <frames dir> [<frames dir> ...] [--fps=60] [--t0=0] [--t1=end]
#            writes <out dir>/000000.jpg ... and prints the scene-time gaps
# 3) mp4:    blender -b --factory-startup -P tools/roblox/film_stamp.py -- <out dir> <sound src.mp4> <scene start s in
#            the sound src> <out.mp4> [--fps=60] [--w=1536]
#            the sound src's sound from (its scene start + t0) laid under the frames
import os, sys

try:
    import bpy  # (run inside Blender: the encode step)
except ImportError:
    bpy = None


def flags(argv):
    f = {a.split('=')[0]: a.split('=', 1)[1] for a in argv if a.startswith('--') and '=' in a}
    return f, [a for a in argv if not a.startswith('--')]


def patch(px, x, y):
    return sum(px[x + dx, y + dy] for dx in (-1, 0, 1) for dy in (-1, 0, 1)) / 9.0


def stamp_ok(px, geo):
    """every square of the stamp clearly white or clearly black (the hub's own white text is not a stamp)"""
    x0, wm, cy = geo
    for i in range(17):
        v = patch(px, int(x0 + i * wm * 1.2 + wm / 2.0), int(cy))
        if 70 < v < 185: return False
    return patch(px, int(x0 + wm / 2.0), int(cy)) >= 185


def find_marker(im):
    """the white marker square in the top-left corner (or the bottom-left, the first stamps of 29 Nov): (x0, width,
    centre y) or None"""
    w, h = im.size
    px = im.convert('L').load()
    for y in list(range(1, min(60, h))) + list(range(h - 2, max(h - 60, 0), -1)):
        for x in range(0, min(60, w)):
            if px[x, y] > 200:
                # (walk to its right and top edges)
                x1 = x
                while x1 + 1 < w and px[x1 + 1, y] > 200: x1 += 1
                y0, y1 = y, y
                while y0 - 1 >= 0 and px[x, y0 - 1] > 200: y0 -= 1
                while y1 + 1 < h and px[x, y1 + 1] > 200: y1 += 1
                wm = x1 - x + 1
                if 8 <= wm <= 30 and abs((y1 - y0 + 1) - wm) <= 3:
                    geo = (x, wm, (y0 + y1) / 2.0)
                    if stamp_ok(px, geo): return geo
    return None


def read_stamp(im, geo):
    px = im.convert('L').load()
    if not stamp_ok(px, geo): return None
    x0, wm, cy = geo
    v = 0
    for i in range(1, 17):
        if patch(px, int(x0 + i * wm * 1.2 + wm / 2.0), int(cy)) > 128: v |= 1 << (i - 1)
    # (all white is a bright floor in the corner once the scene is over - the hub's cream stone read as 65535 - never a
    # stamp: no scene runs 65 s)
    return None if v == 0xFFFF else v


def pick(argv):
    from PIL import Image, ImageDraw
    fl, pos = flags(argv)
    out, dirs = pos[0], pos[1:]
    fps = float(fl.get('--fps', 60))
    os.makedirs(out, exist_ok=True)
    got = {}  # ms -> path (the first frame showing it)
    geo = None
    for d in dirs:
        for n in sorted(os.listdir(d)):
            if not n.lower().endswith(('.jpg', '.png')): continue
            p = os.path.join(d, n)
            im = Image.open(p)
            if geo is None:
                geo = find_marker(im)
                if geo is None: continue
                print('stamp at x %d, %d px squares, y %.1f' % geo)
            v = read_stamp(im, geo)
            if v is None or v > float(fl.get('--tmax', 60)) * 1000: continue
            got.setdefault(v, p)
    if not got: sys.exit('no stamps found')
    ks = sorted(got)
    t0 = float(fl.get('--t0', 0.0))
    t1 = float(fl.get('--t1', ks[-1] / 1000.0))
    gaps = [b - a for a, b in zip(ks, ks[1:]) if a >= t0 * 1000 and b <= t1 * 1000]
    print('%d stamped frames, scene %.3f-%.3f s; gaps ms: median %d, worst %d' % (
        len(ks), ks[0] / 1000.0, ks[-1] / 1000.0, sorted(gaps)[len(gaps) // 2] if gaps else -1, max(gaps) if gaps else -1))
    x0, wm, cy = geo
    box = (0, max(0, int(cy - wm / 2.0 - 3)), int(x0 + 17 * wm * 1.2 + 4), int(cy + wm / 2.0 + 3))
    # (the scene's black lead is 3 frames, a frame count: slowed it lasts a quarter as long in scene time, so the
    # frames a 60 fps player sees black are made black here)
    lead = float(fl.get('--lead', 0.05))
    import bisect
    n = 0
    while t0 + n / fps <= t1 + 1e-6:
        t = (t0 + n / fps) * 1000.0
        j = bisect.bisect_left(ks, t)
        c = [k for k in (ks[j - 1] if j > 0 else None, ks[j] if j < len(ks) else None) if k is not None]
        k = min(c, key=lambda q: abs(q - t))
        im = Image.open(got[k]).convert('RGB')
        if t < lead * 1000.0 - 1e-6:
            im = Image.new('RGB', im.size, (0, 0, 0))
        ImageDraw.Draw(im).rectangle(box, fill=(0, 0, 0))
        im.save(os.path.join(out, '%06d.jpg' % n), quality=92)
        n += 1
    print('wrote %d frames at %g fps (%.2f s) to %s' % (n, fps, n / fps, out))


def encode(argv):
    fl, pos = flags(argv)
    src, snd, snd0, out = pos[0], pos[1], float(pos[2]), pos[3]
    fps = int(fl.get('--fps', 60))
    t0 = float(fl.get('--t0', 0.0))
    names = sorted(n for n in os.listdir(src) if n.endswith('.jpg'))
    sc = bpy.context.scene
    sc.render.fps = fps
    se = sc.sequence_editor_create()
    st = se.strips if hasattr(se, 'strips') else se.sequences
    img = st.new_image('frames', os.path.join(src, names[0]), 1, 1)
    for n in names[1:]:
        img.elements.append(n)
    W0, H0 = bpy.data.images.load(os.path.join(src, names[0])).size
    W = int(fl.get('--w', W0))
    H = int(W * H0 / W0) // 2 * 2
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.render.resolution_percentage = 100
    img.transform.scale_x = W / W0
    img.transform.scale_y = H / H0
    sc.frame_start, sc.frame_end = 1, len(names)
    # (the sound: the normal-speed recording's own track, from its scene start + t0, under frame 1)
    s = st.new_sound('snd', snd, 2, 1)
    off = int(round((snd0 + t0) * fps))
    s.frame_start = 1 - off  # (the strip starts before frame 1: frame 1 plays its sound from off)
    sc.view_settings.view_transform = 'Standard'
    ims = sc.render.image_settings
    try:
        ims.media_type = 'VIDEO'
    except Exception:
        pass
    ims.file_format = 'FFMPEG'
    ff = sc.render.ffmpeg
    ff.format = 'MPEG4'
    ff.codec = 'H264'
    ff.constant_rate_factor = 'HIGH'
    ff.ffmpeg_preset = 'GOOD'
    ff.audio_codec = 'AAC'
    ff.audio_bitrate = 192
    ff.audio_channels = 'STEREO'
    sc.render.use_sequencer = True
    sc.render.filepath = out
    bpy.ops.render.render(animation=True)
    print('WROTE', out, len(names), 'frames at', fps, flush=True)


if __name__ == '__main__':
    if bpy is not None:
        encode(sys.argv[sys.argv.index('--') + 1:])
    elif len(sys.argv) > 1 and sys.argv[1] == 'pick':
        pick(sys.argv[2:])
    else:
        sys.exit(__doc__ or 'see the header')
