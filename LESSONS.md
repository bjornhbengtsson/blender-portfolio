# Lessons

What this repo has learned about making films with Blender and Claude. Read it at the start of every film. Lessons about one film's story or shots go at the end of [BLENDER_FILM_WORKFLOW.md](BLENDER_FILM_WORKFLOW.md); reusable technical ones go here.

Rules for this file: one line each, only things that happened, say where. If a lesson can become code or a check, build that instead and delete the line. Replace a lesson that turns out wrong.

## Source data

- Altium boards: use `toolkit/converters/altium/board_prep.py`, then `flightkit.board`. It needs only the PcbDoc. On SquidSat's DANT board its placement matched the official STEP for 140 of 141 bodies within 0.15 mm.
- A footprint without a 3D body leaves bare pads. SquidSat's RP2350 was missing this way. `board_prep.py` lists them; add a simple package and say so.
- KiCad boards and other STEP files: Blender cannot read STEP. Convert to GLB with `cascadio` (Mahony film), or import with STEPper Reborn, which ran on 5.3.1. pcb2blender refuses 5.3.1.
- URDF export from LinkForge 1.6.1 wrote a 0.1 m collision cylinder as 1 m while collisions were hidden. Show collisions first.

## Scene and motion

- Setting a geometry nodes input with `modifier["Socket_2"] = x` raises TypeError from Blender 5.2. The replacement is in [what's new in 5.x](guides/whats-new-5x.md).
- Physics needs its frames stepped in order, so it does not fit `pose(t)`. Bake it to keyframes first, or rendering a single frame shows the wrong pose.
- Flightkit poses frames without keyframes, so it cannot render motion blur. The Mahony short got it by keying the moving objects at f-1, f and f+1, rendering f, then clearing the keys (`render` in `projects/mahony-short/film/scene/short.py`).
- A curve that draws itself behind a moving object lags if `bevel_factor_end` follows time. Set the mapping to `SPLINE` and drive it by arc length (Mahony short).
- Script-made mountains and cliffs looked cheap at film quality. For those use real elevation data, scans or an HDRI (nature tool, December 2026).
- A flat painting can become a 3D scene that still matches it exactly: project each cut-out layer back out from the painter's viewpoint to its own depth (The LORD is my Shepherd, `scene/2_layers.py`). Fill what was hidden by copying real strokes, and leave the figure's painted glow out of the fill.
- Cloth wind looks dead on a fine mesh: at 9,000 vertices strengths of 40 and 160 gave the same result, 7,000 gave a gentle breeze. Aim it into the cloth, not along it (same film).
- To match a painting in 3D, solve the camera first: turn places on the canvas into rays and stand the trees, rocks and figure where the rays land, then pick each plant from the painted colour at its spot (`where` and `paint_of` in the deer film's `scene/film.py`).
- A legged walk holds up when each hoof is planted in the world and the legs bend to reach it, driven by metres walked and not by time (`scene/gait.py`, same film). Blur the skin weights over near neighbours or the haunch tears.
- Pick the part a pose offset moves by its distance to that part, not by a height or a plane: the deer's tail flick also caught the hock behind it (`scene/deer.py`, same film).
- Marching-cubes shells can come out facing inward. Shading looks normal, but hair grown on them vanishes inside. Check the sign of the volume (same film).
- When light runs on several boards and cables, give it one speed and one spacing in mm. Tuned one by one they looked hurried and mismatched (SquidSat bus short).
- Titles can use the board's own lettering. Altium's default silkscreen font is pen strokes on a grid with capitals 6 units high, and the Gerbers hold every stroke, so letters can be read back exactly and drawn over the finished frames with no rerender (SquidSat bus short).
- Fog without a volume: mix each surface toward the sky's colour by its distance from the camera, for camera rays only. It has no noise, and cloud can be cut to a line drawn on the canvas (`Air` in the Paths of Righteousness film's `scene/film.py`, on its branch).
- A walking camera feels real when bob, sway and roll follow metres walked, at about 0.9 m/s and 1.7 steps a second, and the eyes drop to the ground before they lift (`walker` in the same file). The first try covered the ground in half the time and felt like a jog.
- Seat plants and stones on the ground as it is drawn, with its wear and bumps, not on the smooth hill below it. Up close, grass hovered (same film).
- Plants that grow close to the lens: scaling a finished plant looks fake. Run the plant's own recipe again and remember where each leaf is attached, so stems rise, leaves unfold and petals open (`Record` in `projects/hinds-feet-on-high-places-behind-the-scenes/film/scene/grow.py`).
- To go close on a painting and stay sharp, lay close-up photos into the photo of the whole: `scene/blend.py` in the Hinds' Feet print video finds each one's place by its brushwork, takes its broad colour from the main photo and feathers its edges. Turn phone photos upright first (`ImageOps.exif_transpose`); sideways ones cannot match.
- A shaky 30 fps phone clip looks calm at half speed with ffmpeg `minterpolate` to 60: only every second frame is invented, and hands and brush stayed clean (same video, command at the top of `scene/cut.py`).

- Crowds: space animals by their real outlines (four discs from nose to rump worked), not as points, and print the smallest gap for every frame. Points let a sheep walk through the Shepherd (`film/morning/figure/flow4.py`).
- Objects shared between shots keep still ones too: birds and insects left unposed read as frozen. List everything that hangs in the air at the motion test (The LORD is my Shepherd).
## Rendering

- Stars for a moving camera: render with `film_transparent`, save the camera matrix per frame, and draw them in 2D behind the picture at real depths. They stay sharp, survive the denoiser and can change without a rerender (SquidSat bus short).
- A long cloud render survived a session restart because frames are numbered and finished ones are skipped. Work out title anchors in a separate pass without rendering: they are otherwise saved only at the very end (same film).
- Blender's own Python has no scipy. Work out anything that needs it once, save it as `.npz`, and test with scipy blocked before handing a film to the PC (deer film).
- Without a GPU (Claude's cloud workspace), EEVEE is software only: a 320x180 cube took 20 s. There, run `motion --engine cycles`, or run the motion test on the laptop.
- The built-in smoke and liquid solver aborts in the `bpy` module on 5.3.1. Use the desktop app, or the small solver in [example 11](guides/examples/11_smoke_test_stand.py).
- Grease Pencil lines did not show in a final render through `bpy` 5.3.1. Use Freestyle, or the Line Art modifier exported to SVG.
- Glowing see-through shells: turn off their shadow, diffuse and glossy visibility. An x-ray frame of the Mahony short went from 33-44 s to about 18 s on two CPU cores.
- An emission shader anywhere in a material makes Cycles treat every triangle that uses it as a lamp. Setting `material.cycles.emission_sampling = "NONE"` on glow that only the camera sees took rough frames from 25 s to 10 s (Paths of Righteousness).
- A finished 720p film can come out of a cloud chat overnight: 4 samples with one bounce and the denoiser looked nearly the same as 16 with three, at a quarter of the time. Draw every frame where the camera walks or something flies, every second or third where little moves, and fill those with optical flow. 553 frames made 32 s at 24 fps in under 5 hours (Paths of Righteousness).
- Render a long film in short runs that skip finished frames (`projects/hinds-feet-on-high-places-behind-the-scenes/film/final.sh`), then open every frame with `python toolkit/library/flightkit/frames.py FOLDER FIRST-LAST`. A USB drive dropped out for a second in the middle of a 10 hour render and Windows lost some writes; the check showed nothing was damaged (Hinds' Feet, Behind the Scenes).
- On an 8 GB card two rough renders at once fit and three ran out of memory. At full quality run one (same film).
- A script that makes a folder and then imports from it must call `importlib.invalidate_caches()` first, or Python still believes the folder is missing. The first start of There Is a River stopped there (`setup` in its `scene/film.py`).
- Start a long render on Windows through `Win32_Process Create`, not as a child of the chat, and check free space on C: as well as the render drive: the page file grew by 4.4 GB and left C: with 40 MB (There Is a River).

## Sound

- Sound made without listening has to be measured: loudness scene by scene, each stem alone, and each event's level above 200 Hz, which is what a phone plays. On SquidSat the biggest impacts only differed below 60 Hz until that check (`sound/analyze.py`).
- Free instrument recordings are not all in tune or named for the right octave. `toolkit/sound/players.py` measures each one and corrects it, and starts soft bowed notes once they have bloomed, since those take 1 to 2 s to speak. It needs only numpy and scipy, and `project.py start` copies it into the film.
- To change one scene of a score and nothing else, fix the output gain and keep the random numbers in step, then compare the old and new mix sample by sample. Otherwise loudness matching lifts every other scene (deer film, `sound/score.py`).
- A ringing tone bed of narrow resonators between 1 and 3.5 kHz sat 20 dB over the music and buried the theme at the film's high point (SquidSat). Keep such beds 10 dB under the score.
- For a cut to silence, close the reverb's input before the cut and render the next scene's reverb separately. Muting only the output let the old tail come back when the mute opened (SquidSat, 1:11).
- A sound effect with a clear pitch must use the score's notes at that moment. A D3 tone over a C# bass beat audibly on SquidSat's antenna flips.
- When a mechanical sound keeps failing, stop reshaping it and get recordings of the real thing (Freesound, CC0). On SquidSat Mission synthesised and re-pitched kit clicks were called watery and like a toy five times; real latches and bolts passed first time.
- Review sound in short clips of the one moment that changed, and offer two or three plainly different versions when a note repeats. Whoever makes the sound by script cannot hear it; the listener decides.
- Filtered noise that swells reads as wind: cymbal swells, whooshes, a noise "charge whine". Use a tone for anything electrical that rises.
- Music has to keep a beat through every transition, and a cut to black should not cut the music: let it ring and carry one note and the pulse across.
- Do not end the first half on the home chord with everything playing. It sounds like the film is over. Land the melody over a different chord, stop the theme one note short, and bring the home chord in the next scene.
- A sound that worked in an earlier film must be played the way that film played it. The same recordings with an added filter and an air sound before them were not "the same sound".
- To hold a shot longer after the sound is finished, slow it by a whole bar of the music and move the soundtrack by the same bar, then write new music for the gap. Measure the new picture against the old at three places: a slowed clip came out six frames short the first time.
- Measure a vibrato note's tuning by its average pitch, weighted by loudness (Hilbert transform), not by the tallest spectrum peak. The peak called a flute note 17 cents flat when it was 3, and the "fix" made it sharp (Hinds' Feet print video).

- On the cloud workspace, bake posed animals once into a `.blend` library per animal and load only the poses a frame needs. Twelve sheep held live used over 15 GB (`film/morning/figure/ewe_poses.py`).
- Turn off `use_global_undo` in scripts that render many frames, and restart the process every few frames: memory still grows after each render with `bpy` 5.3.1.
- `os.fork()` per frame saves memory but leaves Cycles on one core, and hung at 1280x720. Restart the process instead.
- Rendering every second frame and filling the rest with optical flow held up for slow walking, but tore where a near object leaves the frame. Render every frame there (`film/morning/figure/assemble.py`).
- Small things against sky can be fixed without a new render: save the camera per frame, paint the old ones out, draw the new ones in (`film/morning/figure/birds2.py`).
## Publishing

- A vertical film is far too tall at full page width. The Mahony short's loop is three moments side by side.
- GitHub removes CSS from READMEs. To close the gap between an image and its links, put both in one paragraph (`projects/project.py` does).
