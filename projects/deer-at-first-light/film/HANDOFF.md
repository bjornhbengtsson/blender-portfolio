# Handoff: final render of Hinds' Feet on High Places

The folder and branch keep the film's working name, `deer-at-first-light`.

Bjorn approved the film on 28 December 2026 and asked for the full render. The job is to render it on this PC, check it, and stop there.

- **Folder:** `D:\blender-portfolio\projects\deer-at-first-light\film`
- **If that folder is missing or incomplete:** `git clone --depth 1 --branch deer-at-first-light https://github.com/bjornhbengtsson/blender-portfolio D:\deer-render` and use `D:\deer-render\projects\deer-at-first-light\film`. The branch holds the same files
- **Blender:** `D:\Blender\blender-5.3.1-windows-x64\blender.exe`, with `BLENDER_USER_RESOURCES=D:\Blender\user`
- **ffmpeg:** `D:\ffmpeg\ffmpeg-9.1-essentials_build\bin\ffmpeg.exe`
- **Output:** 600 frames, 1080x1468, 30 fps, 20 s, Cycles at up to 128 samples. `renders\final\00000.png` to `00599.png`, then `renders\final.mp4`

`RENDER.bat` does all of it: render, verse, MP4. It ends with a `pause`, so from a script run its commands instead.

## Steps

1. Check nothing else is using the graphics card (`nvidia-smi`). If another render is running, ask Bjorn before starting. Ask him to keep the PC from sleeping; do not change power settings yourself.
2. From the film folder, start the render detached so it outlives the chat, with output to `renders\render.log`:
   `blender.exe -b --python-exit-code 1 -P scene\film.py -- final --engine cycles`
   Finished frames are skipped, so the same command resumes after a stop.
3. After the first 3 frames: open one, confirm the log shows the GPU and not the CPU, and tell Bjorn the seconds per frame and the finish time.
4. When all 600 exist, run the `ffmpeg` line from `RENDER.bat` to lay the verse on. In a terminal use `%05d.png`; the doubled `%%` is only for .bat files.
5. Check `final.mp4`: 1080x1468, 600 frames, 20.0 s. Look at the frames at 0.3, 1.5, 2.4, 5.5, 6.8, 9.8, 12.9, 14.5 and 19.9 s, and watch for flicker in the leaves and fur.

## What right looks like

Dark, a hoof lands on granite at 1.0 s and holds; he climbs and light reaches his feet; he stands by 9 s; looks back by 12 s; the camera draws back to the painting by 16.4 s; the verse fades in from 16.0 s.

## If it fails

- **Out of GPU memory:** in `scene\film.py`, lower the coat from 210000 hairs to 140000, delete `renders\final`, and start again, so the coat matches all the way through.
- **No GPU found:** stop and tell Bjorn. On a CPU one frame takes many minutes.
- **"holds a different render":** an older run with other settings is in `renders\final`. Ask before deleting it.

## Not yet tested

This scene has only been run on Linux on a CPU, never on this PC. The fixed version has been checked in stills, not in motion.

## Do not

- Change the story, camera, light or timing. They are approved.
- Merge to `main` or push the finished film. The film lives on the `deer-at-first-light` branch until Bjorn approves the final render.
- Start on sound. That comes after he approves the picture.
