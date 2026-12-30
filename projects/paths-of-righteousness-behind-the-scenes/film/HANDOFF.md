# Handoff: final render of Paths of Righteousness, Behind the Scenes

Bjorn approved the cut and the sound on 30 December 2026; `stills\` (before the colour grade) and `storyboard\` show how it should look. The job is to render it on his PC, check it, and stop there.

- **Folder:** `D:\blender-portfolio\projects\paths-of-righteousness-behind-the-scenes\film`
- **If that folder is missing or incomplete:** `git clone --depth 1 --branch paths-of-righteousness-behind-the-scenes https://github.com/bjornhbengtsson/blender-portfolio D:\render-branch` and use `D:\render-branch\projects\paths-of-righteousness-behind-the-scenes\film`
- **Blender, ffmpeg:** the paths at the top of `RENDER.bat`
- **Output:** 1512 rendered frames, `renders\final\00144.png` to `01655.png`, 1080x1920, 24 fps, Cycles. The first 144 are the painting alone and come from `assets\opening.mp4`. Then `renders\final.mp4`, 1656 frames, 69 s

`RENDER.bat` does all of it. It ends with a `pause`, so from a script run its commands instead.

## Steps

1. Check nothing else is using the graphics card (`nvidia-smi`). If another render is running, ask Bjorn first. Ask him to keep the PC awake; do not change power settings yourself.
2. Start the render detached so it outlives the chat, with output to `renders\render.log`. Finished frames are skipped, so the same command resumes after a stop.
3. After the first 3 frames: open one, confirm the log shows the GPU and not the CPU, and tell Bjorn the seconds per frame and the finish time.
4. When all 1512 exist, run the rest of `RENDER.bat`. In a terminal write `%05d`; the doubled `%%` is only for .bat files.
5. Check `final.mp4`: 1080x1920, 1656 frames, 69 s. Look at a frame from every beat in `BRIEF.md`, and watch for flicker.

## If it fails

- **Out of GPU memory:** lower the heaviest count in the scene, delete `renders\final`, and start again so every frame matches.
- **No GPU found:** stop and tell Bjorn.
- **"holds a different render":** an older run is in `renders\final`. Ask before deleting it.

## Not yet tested

This scene has only run on Linux on a CPU, never on this graphics card, and the seconds per frame here are unknown. In the cloud one frame took about 17 minutes at half the final samples, so this is heavier than the main film. Three frames have been seen at full size (9.5, 33.7 and 55.5 s); the motion only in a small preview. The finishing line in `RENDER.bat` was run here on stand-in frames and gave the right length, picture and sound. Look for flicker in the leaves around 35 to 40 s. If it runs out of memory, lower the 46000 in the mountain forest in `scene\world.py` first, then the 26000 in the gravel.

## Do not

- Change the story, camera, light or timing. They are approved.
- Merge to `main`, commit or push. The film stays on the `paths-of-righteousness-behind-the-scenes` branch until Bjorn approves the final render.
