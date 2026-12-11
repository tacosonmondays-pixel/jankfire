# The animatic's frames into an MP4 (H.264 + AAC, 24 fps) through Blender's sequencer, with recorded sounds laid in.
#   blender -b --factory-startup -P assemble_mp4_audio.py -- <frames dir> <out.mp4> <first> <last> [<sound.wav> <start frame> <volume>]...
import bpy, sys, os
A_ = sys.argv[sys.argv.index('--') + 1:]
D, OUT, A, B = A_[0], A_[1], int(A_[2]), int(A_[3]); SND = A_[4:]
sc = bpy.context.scene; se = sc.sequence_editor_create(); strips = se.strips if hasattr(se, 'strips') else se.sequences
files = ['f_%04d.png' % f for f in range(A, B + 1)]
st = strips.new_image('frames', os.path.join(D, files[0]), channel=1, frame_start=1)
for fn in files[1:]: st.elements.append(fn)
for k in range(0, len(SND), 3):
    path, fs, vol = SND[k], int(SND[k + 1]), float(SND[k + 2])
    ss = strips.new_sound('snd%d' % k, path, channel=2 + k // 3, frame_start=fs - A + 1); ss.volume = vol
    print('SOUND', os.path.basename(path), 'at frame', fs, 'vol', vol)
img = bpy.data.images.load(os.path.join(D, files[0])); W, H = img.size
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100
sc.render.fps = 24; sc.frame_start = 1; sc.frame_end = len(files)
if hasattr(sc.render.image_settings, 'media_type'): sc.render.image_settings.media_type = 'VIDEO'
sc.render.image_settings.file_format = 'FFMPEG'
sc.render.ffmpeg.format = 'MPEG4'; sc.render.ffmpeg.codec = 'H264'; sc.render.ffmpeg.constant_rate_factor = 'HIGH'
sc.render.ffmpeg.audio_codec = 'AAC'; sc.render.ffmpeg.audio_bitrate = 192; sc.render.ffmpeg.audio_mixrate = 44100
try: sc.render.ffmpeg.audio_channels = 'STEREO'
except Exception as e: print('channels', e)
sc.view_settings.view_transform = 'Standard'
sc.render.filepath = OUT
bpy.ops.render.render(animation=True)
print('WROTE', OUT)
