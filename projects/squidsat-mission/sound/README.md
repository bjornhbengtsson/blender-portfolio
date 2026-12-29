# Sound for SquidSat Mission

The whole soundtrack is made by these scripts: an original score and every effect. The effects build on the Squid Debugger film's sounds: its SFX Kit latches, switches and locks (CC0, in `studio/sound-kit/`) and its hum-and-fizz current. No music is taken from anywhere. The picture is in [squidsat-showcase](https://github.com/bjornhbengtsson/squidsat-showcase).

## Build it

```
pip install numpy scipy soundfile pyloudnorm numba matplotlib pillow imageio-ffmpeg
python sampler.py                      # fetches the instrument recordings it needs, about 600 MB, into studio/sounds/versilian
python build.py OUT PICTURE.mp4        # squidsat_mix.wav, squidsat_music.wav, squidsat_effects.wav, squidsat_film.mp4
python analyze.py OUT                  # loudness by scene, stem check, spectrograms
python short.py PICTURE.mp4 OUT/squidsat_mix.wav short.mp4
python cards.py PICTURE.mp4 OUT        # title cards for the film and the Short
```

Set `SQUIDSAT_SAMPLES` to keep the recordings somewhere else.

## What is in it

| File | Does |
|---|---|
| `music.py` | The score. Piano, French horns, strings, celli off the string, timpani, harp, marimba and hand percussion are real recordings; pad, bass, voices and lead are synthesised |
| `fx.py` | Every effect: recorded latches and switches for parts, connectors, rails and panels; hum and fizz for current; synthesised station, deployment, radio and payloads |
| `parts.json` | When each of the film's 1,025 parts lands, its size and side, from the scene script. Each one gets its own click |
| `motion.npy` | How much each frame differs from the last, so moves sound when the picture moves |
| `sampler.py`, `inst.py`, `dsp.py` | Sample player with per-recording tuning, synth voices, filters and reverb |
| `build.py`, `analyze.py` | Mix, master and measure |
| `short.py`, `cards.py` | The vertical Short and the two title cards |

## Delivery, as measured

- Mix, music and effects: 48 kHz, 24-bit stereo, 8,294,400 samples each (172.8 s, 5,184 frames at 30 fps), starting at 0.
- Music plus effects equals the mix to within one 24-bit step.
- Mix: -14.6 LUFS, true peak -1.2 dBTP.
- The cut to black at 1:11 is digital silence in all three files.

## Credits

Recordings: [Versilian Community Sample Library](https://github.com/sgossner/VCSL) and [VSCO 2 Community Edition](https://github.com/sgossner/VSCO-2-CE), both CC0. Effects: SFX Kit by Wyzowl, CC0. The film's reference tracks were used for mood only: no melody, recording or sample comes from them.
