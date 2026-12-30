# Handoff: final render of There Is a River

Bjorn approved the film and asked for the full render overnight. He is asleep. Do steps 1 to 6 without waiting for him, then stop.

- **Output:** 432 frames, 1080x1738, 24 fps, 18 s, Cycles at 96 samples. `renders\final\00000.png` onward, then `renders\final.mp4`
- **Needs:** Blender 5.3 on Windows, a graphics card, 20 GB free. ffmpeg is used if found; without it Blender writes the video.
- `RENDER.bat` does everything and can be started again at any time. Finished frames are kept. Its steps: `check`, `setup` (scipy and OpenCV from PyPI, checked by sha256, into `pylibs\`), `water` (about 25 minutes, 6 GB), `final`, `finish`.

## Tonight

1. **Blender.** Look for `blender.exe` 5.3 in `D:\Blender`, Program Files, the Steam folder and the Start menu. If there is none, download `https://download.blender.org/release/Blender5.3/blender-5.3.1-windows-x64.zip` (the official portable copy, nothing to install), unzip it next to this clone, and use that. Set `BLENDER` to its full path.
2. **Graphics card.** Run `nvidia-smi` and check nothing heavy is using it. Do not close Bjorn's programs. Do not change power settings: he was told to set sleep to Never.
3. **Start it detached** so it outlives the chat, from this folder. In PowerShell: `New-Item -ItemType Directory -Force renders; Start-Process cmd -ArgumentList '/c','RENDER.bat nopause > renders\render.log 2>&1' -WindowStyle Hidden`
4. **After the first 3 frames** (the log prints `frame N ... | left, about X h`): confirm the log line `GPU OPTIX` or similar, open a frame, and write the seconds per frame and finish time in `MORNING.md`. If the estimate is over 10 hours, stop only the render you started, delete `renders\final` and `renders\settings.txt`, set `RIVER_SPP=48` and start again, so every frame matches. Do not go lower.
5. **Look in now and then.** If it stopped, read the end of the log and start it again.
6. **When `final.mp4` exists:** it must be 1080x1738, 432 frames, 18 s. Open `renders\check.jpg` and the frames 24, 90, 150, 236 and 425. Watch for flicker, holes in the water and white specks in the shade. Write what you saw, good and bad, in `MORNING.md`.

## If it fails

- **Out of graphics memory:** close nothing of Bjorn's. Set `RIVER_SPP=48` and start again as in step 4. If it still fails, write it down and stop.
- **NO GPU FOUND:** stop. On the processor this would take days.
- **A frame is damaged:** delete that one PNG and start `RENDER.bat` again.

## With Bjorn, after he has seen it

1. **His notes** on the picture come first.
2. **Sound.** Read `studio/SOUNDS.md`. Start from the river, leaves and bird in `projects/isaiah-9-2-a-great-light/film/scene/sound.py` and the wind and strings in `projects/deer-at-first-light/film/sound/`. The idea: close, full water at the log for 0 to 2 s; it moves back and opens out as the camera does; leaves stir and one bird sings as the light passes, 3 to 8 s; at the pool the water drops to a quiet trickle, with one soft low string note under the Hebrew at 9.7 s. No climax. Save it as `renders\final_sound.mp4` and keep the silent one. Ask him to listen.
3. **Publish only once he approves the final film,** with "Finishing and publishing" in `CLAUDE.md`. That is when this branch joins `main`.
4. **Afterwards** add this render to the times table in `guides/where-to-render.md` and what was learned to `LESSONS.md`.

## Not yet tested

The scene on a graphics card, and `RENDER.bat` on Windows. In the cloud, stills were rendered at full size on the processor (about 9 minutes a frame), and every step except the graphics card render was run on Linux.

## Do not

- Change the story, camera, light or timing.
- Commit, push or merge to `main`. The film stays on the `there-is-a-river` branch until Bjorn approves the final render.
