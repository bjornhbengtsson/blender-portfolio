# Isaiah 9:2, A Great Light: source

One continuous shot, 17 s, 1920x1080, 30 fps. Cycles with OptiX, Blender 5.3. There is no .blend: `scene/film.py` builds the whole scene and poses every frame from its time.

```bash
blender -b -P scene/film.py -- stills --at 4.4 17.0     # preview stills
blender -b -P scene/film.py -- final --test             # three final-quality stills
blender -b -P scene/film.py -- final                    # 510 frames; stops and resumes
python tools/verse.py . final                           # lays the verse over the last two seconds, writes renders/final.mp4
python scene/sound.py renders/sound.wav                 # wind, water, thunder, birds and music, all synthesised
ffmpeg -i renders/final.mp4 -i renders/sound.wav -c:v copy -c:a aac -b:a 256k renders/final-sound.mp4
```

`verse.py` needs Pillow and ffmpeg. On Windows, `RENDER.bat` runs the stages and `LOOK-AROUND.bat` opens the scene in Blender with a time slider.

| File | |
|---|---|
| `scene/film.py` | Timing, gorge, storm sky, light, camera, compositor |
| `scene/plants.py` | Trees, shrubs and grass from a seed, and the wind in them |
| `scene/people.py`, `family.npz` | The family |
| `scene/animals.py`, `birds.py` | Sheep, ibex, doves and bulbuls |
| `tools/verse.py`, `assets/verse.png` | The verse, drawn over finished frames |
| `scene/sound.py` | The soundtrack, timed to the beats. Needs numpy and scipy |
| `tools/flightkit/` | Snapshot of the toolkit this film was made with |

The gorge is invented, not a real place. Every sound is synthesised by `scene/sound.py`; no recordings are used.

Rendered on an RTX 2070 SUPER: about 45 s a frame, six hours for the film.
