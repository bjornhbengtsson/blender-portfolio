# Handoff: final render of Paths of Righteousness

Start only once Bjorn has approved the polished stills in `stills\`. The job is to render it on his PC, check it, and stop there.

- **Folder:** `D:\blender-portfolio\projects\paths-of-righteousness\film`
- **If that folder is missing or incomplete:** `git clone --depth 1 --branch paths-of-righteousness https://github.com/bjornhbengtsson/blender-portfolio D:\render-branch` and use `D:\render-branch\projects\paths-of-righteousness\film`
- **Blender, ffmpeg:** the paths at the top of `RENDER.bat`
- **Output:** 900 frames, 1080x1442, 30 fps, 30 s, Cycles. `renders\final\00000.png` onward, then `renders\final.mp4`

`RENDER.bat` does all of it. It ends with a `pause`, so from a script run its commands instead.

## Steps

1. Check nothing else is using the graphics card (`nvidia-smi`). If another render is running, ask Bjorn first. Ask him to keep the PC awake; do not change power settings yourself.
2. Start the render detached so it outlives the chat, with output to `renders\render.log`. Finished frames are skipped, so the same command resumes after a stop.
3. After the first 3 frames: open one, confirm the log shows the GPU and not the CPU, and tell Bjorn the seconds per frame and the finish time.
4. When all 900 exist, run the rest of `RENDER.bat`. In a terminal write `%05d`; the doubled `%%` is only for .bat files.
5. Check `final.mp4`: 1080x1442, 900 frames, 30 s. Look at a frame from every beat in `events.csv`, and watch for flicker.

## If it fails

- **Out of GPU memory:** lower the heaviest count in the scene, delete `renders\final`, and start again so every frame matches.
- **No GPU found:** stop and tell Bjorn.
- **"holds a different render":** an older run is in `renders\final`. Ask before deleting it.

## Not yet tested

The polished plants, trees and roots have only been seen in stills on a CPU, never in motion or on this graphics card. If it runs out of memory, lower the 34000 in the mountain forest first. The seconds per frame on this PC are unknown.

## Do not

- Change the story, camera, light or timing. They are approved.
- Merge to `main`, commit or push. The film stays on the `paths-of-righteousness` branch until Bjorn approves the final render.
