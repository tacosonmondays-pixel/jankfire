# OST tools (11 Dec 2026)

Original music rendered ONLY from real recorded CC0 samples (VSCO-2-CE + VCSL by Versilian Studios, kept in the vault at
`Documents/JANKFIRE Vault/Assets/ost-samples-11dec`, never in git). No synths, no AI, no voices.

1. `python -P index_samples.py "<vault>/Assets/ost-samples-11dec" <work>/sample_index.json` measures each sample's real
   pitch (the libraries' octave names are one octave low; flutes sit ~30 cents flat).
2. `python -P takes.py <work>/sample_index.json <outDir> [A B C D]` renders the takes (44.1 kHz stereo WAV).
3. MP3 for listening: Blender's `aud` (no ffmpeg here), CONTAINER_MP3 / CODEC_MP3, 192 kbps.

`ostlib.py` = sample player (measured roots, dynamic layers, round robins, re-pitch with bends/vibrato), tracks, hall
reverb (impulse response of a Freeverb-style network, FFT-convolved), glue compression and limiter.
Comparison sheet: side-session-notes/<main>/ost/OST-TAKES.md.
