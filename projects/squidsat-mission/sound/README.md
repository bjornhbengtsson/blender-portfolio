# Sound for SquidSat Mission

The whole soundtrack is made by these scripts: an original score and every effect. The effects build on the Squid Debugger film's sounds: its SFX Kit latches, switches and locks (CC0, in `studio/sound-kit/`) and its hum-and-fizz current. The latches, bolts and clunks of the final build are recordings of real ones from Freesound (CC0, in `studio/sound-kit/freesound/`). No music is taken from anywhere. The picture is in [squidsat-showcase](https://github.com/bjornhbengtsson/squidsat-showcase).

## Build it

```
pip install numpy scipy soundfile pyloudnorm numba matplotlib pillow imageio-ffmpeg
python sampler.py                      # fetches the instrument recordings it needs, about 600 MB, into studio/sounds/versilian
python build.py OUT PICTURE.mp4        # squidsat_mix.wav, squidsat_music.wav, squidsat_effects.wav, squidsat_film.mp4
python analyze.py OUT                  # loudness by scene, stem check, spectrograms
python short.py PICTURE.mp4 OUT/squidsat_mix.wav short.mp4
python cards.py PICTURE.mp4 OUT        # title cards for the film and the Short
```

Set `SQUIDSAT_SAMPLES` to keep the recordings somewhere else. `fx.py` looks there for `sfxkit/` (the files of `studio/sound-kit/`) and `freesound/` (`studio/sound-kit/freesound/`).

## What is in it

| File | Does |
|---|---|
| `music.py` | The score. Piano, French horns, strings, celli off the string, timpani, harp, marimba and hand percussion are real recordings; pad, bass, voices and lead are synthesised |
| `fx.py` | Every effect: recorded latches and switches for parts and connectors, played exactly as in the Squid Debugger film; Freesound latches, bolts and clunks for the stack, rails, payload and panels; hum and fizz for current; synthesised station, deployment, radio and payloads |
| `build_section.py`, `deploy_hits.wav` | The antenna ticks, made by running the build short's code from squidsat-showcase (`film/shorts/music.py`) at film speed. The WAV is its output, kept here so the build does not need that repo |
| `panels.py`, `panels_chosen.wav` | The solar panels opening in orbit: an airy swell with quiet mechanics under it |
| `endcard.py` | Puts the SDSL logo, SquidSat and the lab's name on the last two seconds of the picture |
| `parts.json` | When each of the film's 1,025 parts lands, its size and side, from the scene script. Each one gets its own click |
| `motion.npy` | How much each frame differs from the last, so moves sound when the picture moves |
| `sampler.py`, `inst.py`, `dsp.py` | Sample player with per-recording tuning, synth voices, filters and reverb |
| `build.py`, `analyze.py` | Mix, master and measure |
| `short.py`, `cards.py` | The vertical Short and the two title cards |

## Delivery, as measured

- Mix, music and effects: 48 kHz, 24-bit stereo, 8,400,000 samples each (175.0 s), starting at 0.
- The picture rests 2.2 s longer on the lab's logo than the render from squidsat-showcase: `endcard.py` slows the lit logo, and `build.py` moves the whole soundtrack back by `music.HOLD` and puts the music's prelude in front. Every time in `music.py` and `fx.py` is still a time in the original 172.8 s picture; `analyze.py` and `short.py` also still use those times, so the Short was cut before the hold was added.
- Music plus effects equals the mix to within one 24-bit step.
- Mix: -14.6 LUFS, true peak -1.2 dBTP.
- At the cut to black at 1:13 the effects stop and the music carries through: the last chord rings out, one A is held and the pulse keeps beating into orbit.

## Credits

Recordings: [Versilian Community Sample Library](https://github.com/sgossner/VCSL) and [VSCO 2 Community Edition](https://github.com/sgossner/VSCO-2-CE), both CC0. Effects: SFX Kit by Wyzowl, CC0, and ten Freesound recordings, CC0, each listed with its author and page in `studio/sound-kit/freesound/sources.json`. The antenna ticks come from the code of the SquidSat build short in squidsat-showcase. The film's reference tracks were used for mood only: no melody, recording or sample comes from them.
