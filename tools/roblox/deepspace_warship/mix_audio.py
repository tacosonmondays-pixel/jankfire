# Lay recorded sounds (CC0 recordings only; nothing synthesised) into one mono soundtrack WAV for an animatic.
# Each layer: a recording played at a tape speed (speed -> speed_to glides it), a gain ramp (gain -> gain_to), fades, cut at 'end'.
#   py -I mix_audio.py <spec.json> <out.wav>
import sys, json, wave, struct, math
spec = json.load(open(sys.argv[1])); SR = spec.get('sr', 44100); N = int(spec['length_s'] * SR); mix = [0.0] * N


def load(p):
    w = wave.open(p); assert w.getsampwidth() == 2, p; ch = w.getnchannels(); n = w.getnframes(); sr = w.getframerate()
    a = struct.unpack('<%dh' % (n * ch), w.readframes(n)); a = [sum(a[i * ch:(i + 1) * ch]) / (ch * 32768.0) for i in range(n)]
    if sr != SR: a = [a[min(n - 1, int(i * sr / SR))] for i in range(int(n * SR / sr))]
    return a


cache = {}
for L in spec['layers']:
    src = cache.setdefault(L['path'], load(L['path'])); ns = len(src)
    at = int(L['at'] * SR); end = int(L.get('end', 1e9) * SR); v0 = L.get('speed', 1.0); v1 = L.get('speed_to', v0)
    g0 = L.get('gain', 1.0); g1 = L.get('gain_to', g0); fi = L.get('fade_in', 0.0) * SR; fo = L.get('fade_out', 0.0) * SR
    pos = L.get('src_start', 0.0) * SR
    est = min(end, N) - at                        # output samples this layer may use (for the glide / gain ramps)
    span = max(1, min(est, int((ns - pos) / max(0.05, (v0 + v1) / 2))))
    i = at; written = 0
    while i < min(N, end) and pos < ns - 1:
        t = written / span; v = v0 + (v1 - v0) * min(1.0, t); g = g0 + (g1 - g0) * min(1.0, t)
        k = int(pos); s = src[k] + (src[k + 1] - src[k]) * (pos - k)
        env = 1.0
        if fi > 0: env = min(env, written / fi)
        if fo > 0 and end < 1e8: env = min(env, (end * 1.0 - i) / fo)
        if i >= 0: mix[i] += s * g * max(0.0, env)
        pos += v; i += 1; written += 1
    print('LAYER', L['path'].split('/')[-1].split('\\')[-1], 'at %.2f-%.2f s' % (L['at'], i / SR), 'speed', v0, '->', v1)
fo_all = int(spec.get('master_fade_out', 0.4) * SR)
for i in range(max(0, N - fo_all), N): mix[i] *= (N - i) / fo_all
pk = max(abs(x) for x in mix) or 1.0
out = [math.tanh(1.3 * x / pk) / math.tanh(1.3) * 0.92 for x in mix]
w = wave.open(sys.argv[2], 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes(struct.pack('<%dh' % N, *[int(max(-1.0, min(1.0, x)) * 32767) for x in out])); w.close()
print('MIX', sys.argv[2], '%.2f s' % (N / SR), 'peak before limit %.2f' % pk)
