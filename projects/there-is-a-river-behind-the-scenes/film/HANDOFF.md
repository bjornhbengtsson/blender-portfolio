# Handoff: final render of There Is a River, Behind the Scenes

Bjorn approved the story, timing, words and sound on 31 December 2026. The job is to render it on his PC, check it, and stop there.

- **Output:** 2,340 frames, 1080x1920, 24 fps, Cycles at 40 samples, then `renders\final.mp4`: 105 s, 2,520 frames, with sound. The painting alone (8 to 15.5 s) is laid on afterwards and has no frames of its own.
- **Needs:** Blender 5.3.1, the graphics card, 25 GB free on the render drive, ffmpeg.
- `RENDER.bat` does everything and can be started again at any time. Finished frames are kept. It renders 200 frames, starts Blender afresh, and goes on.
- **Every second frame comes first.** Half way through it writes `renders\preview.mp4`, the whole film at half the smoothness.

## Steps

1. **Save an hour if the first film's water is still here.** Look for a `there-is-a-river\film\scene` folder with `water.done`, `drops` (432 files) and `foam` (432 files), for example under `D:\river-render`. If it is there, set `RIVER_SCENE` to that folder's full path. If not, the water is made again: about 25 minutes, 6 GB.
2. **Check the card** with `nvidia-smi`. If another render is running, ask Bjorn first. Do not close his programs or change power settings.
3. **Check free space** on C: as well as the render drive. The page file grew by 4.4 GB last time.
4. **Start it detached,** through `Win32_Process Create`, not as a child of the chat: `RENDER.bat nopause`, output to `renders\render.log`.
5. **After the first 3 frames:** the log must say `GPU OPTIX` or similar. Open a frame. Tell Bjorn the seconds per frame and the finish time. The estimate in the log is rough: the shots differ.
6. **When `final.mp4` exists:** 1080x1920, 2,520 frames, 105 s, with sound. Open `renders\check.jpg`, then every frame with `python toolkit\library\flightkit\frames.py`. Watch the growing plants (52 to 66 s) for flicker, and the change from the cut-out world to the full one (17.5 and 89 s).

## If it fails

- **Out of graphics memory:** set `RIVER_PERSIST=0` and start again. Finished frames stay good.
- **Too slow for him:** he can stop at the preview. To change samples, set `RIVER_SPP=24`, and delete `renders\final` and `renders\settings.txt` first so every frame matches. Ask him.
- **NO GPU FOUND:** stop and tell him.

## Not yet tested

The scene on a graphics card, and this `RENDER.bat` on Windows. The first film's version of both worked on this PC.

## Do not

- Change the story, words, camera, light, timing or sound.
- Commit, push or merge to `main`. The film stays on its branch until Bjorn approves the final render.
