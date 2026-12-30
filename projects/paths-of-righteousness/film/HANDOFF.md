# Handoff: final render of Paths of Righteousness

Bjorn approved the picture on 29 December 2026; `stills\` shows how it should look. The job is to render it on his PC, check it, and stop there.

- **Folder:** `D:\blender-portfolio\projects\paths-of-righteousness\film`
- **If that folder is missing or incomplete:** `git clone --depth 1 --branch paths-of-righteousness https://github.com/bjornhbengtsson/blender-portfolio D:\render-branch` and use `D:\render-branch\projects\paths-of-righteousness\film`
- **Blender, ffmpeg:** the paths at the top of `RENDER.bat`
- **Output:** 960 frames, 1080x1442, 30 fps, 32 s, Cycles. `renders\final\00000.png` onward, then `renders\final.mp4`

`RENDER.bat` does all of it. It ends with a `pause`, so from a script run its commands instead.

## Steps

1. Check nothing else is using the graphics card (`nvidia-smi`). If another render is running, ask Bjorn first. Ask him to keep the PC awake; do not change power settings yourself.
2. Start the render detached so it outlives the chat, with output to `renders\render.log`. Finished frames are skipped, so the same command resumes after a stop.
3. After the first 3 frames: open one, confirm the log shows the GPU and not the CPU, and tell Bjorn the seconds per frame and the finish time.
4. When all 960 exist, run the rest of `RENDER.bat`. In a terminal write `%05d`; the doubled `%%` is only for .bat files.
5. Check `final.mp4`: 1080x1442, 960 frames, 32 s. Look at a frame from every beat in `events.csv`, and watch for flicker.

## If it fails

- **Out of GPU memory:** lower the heaviest count in the scene, delete `renders\final`, and start again so every frame matches.
- **No GPU found:** stop and tell Bjorn.
- **"holds a different render":** an older run is in `renders\final`. Ask before deleting it.

The approved nature sound (`assets\sound.m4a`) goes on by itself when `final.mp4` is made. Check that the film has it.

## Not yet tested

This scene has only run on Linux on a CPU, never on this graphics card, and the seconds per frame here are unknown. Its motion has been seen in a small preview, not at full size: look for flicker in the leaves and needles in the first frames of the walk (from frame 450). It is a heavy scene. If it runs out of memory, lower the 46000 in the mountain forest in `scene\film.py` first, then the 26000 in the gravel.

## Do not

- Change the story, camera, light or timing. They are approved.
- Merge to `main`, commit or push. The film stays on the `paths-of-righteousness` branch until Bjorn approves the final render.
