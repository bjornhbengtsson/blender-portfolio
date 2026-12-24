# Mahony Maiden Flight: the film

[![The finished flight computer, rendered from its CAD model](https://raw.githubusercontent.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight/main/media/stills/board_rev2.jpg)](https://youtu.be/AqYHhS2tfgw)

A 71-second film for the [Mahony attitude filter repo](https://github.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight): 44.6 s of Blender, then 26.6 s of real launch footage under a data overlay. [Watch it on YouTube](https://youtu.be/AqYHhS2tfgw).

[Mood board](moodboard.md) · [References](references.md) · [Inspirations](inspirations.md) · [Project repo](https://github.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight)

This page describes what the code, stills and film in that repo show. Anything read between the lines is marked *Inferred*.

## Brief

The repo documents an attitude filter in embedded C that flew on a high-power rocket on 24 October 2026. The film opens its README.

*Inferred, since the repo has no written brief:* show the hardware the filter runs on, say what each sensor does, then show the filter working on a real flight.

## Idea: one take

Everything before launch is [one continuous camera move with no cuts](https://github.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight/blob/45ace86668a3f9550c9a1c4e8144fc3cc7b3136d/blender/05_one_take.py#L1-L13). It starts on the logo printed on the board and ends looking down the side of the rocket, in the same view as the onboard camera.

| Film time | What happens |
|---|---|
| 0 to 3 s | A strip of light crosses the logo on the bare board |
| 3.6 to 9.4 s | Parts drop onto their pads |
| 10.8 to 27 s | Four sensors and the microcontroller light up in turn |
| 27.4 to 31.1 s | The camera un-rolls and the board turns out to be upright |
| 27.4 to 38.3 s | Sled, bay, airframe and nose close along one axis |
| 38.6 to 44.6 s | Over the nose and down the body |
| 44.6 s | Match to the real onboard camera |
| 46.6 s | Liftoff, with data from the flight log |

| ![Raking light on the silkscreen logo](https://raw.githubusercontent.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight/main/media/stills/logo.jpg) | ![Parts settling onto the board](https://raw.githubusercontent.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight/main/media/stills/assembly.jpg) |
|:---:|:---:|
| ![IMU outlined in amber with its copper traces lit](https://raw.githubusercontent.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight/main/media/stills/sensor_imu.jpg) | ![Microcontroller with its copper traces lit](https://raw.githubusercontent.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight/main/media/stills/mcu.jpg) |
| ![The assembled rocket on black](https://raw.githubusercontent.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight/main/media/stills/rocket.jpg) | ![Real onboard footage with the data overlay](https://raw.githubusercontent.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight/main/media/stills/hud_boost.jpg) |

## Pipeline

| Step | How | Code |
|---|---|---|
| Board model | STEP assembly to GLB with `cascadio`, one object per reference designator | [01](https://github.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight/blob/45ace86668a3f9550c9a1c4e8144fc3cc7b3136d/blender/01_step_to_glb.py), [`Board`](https://github.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight/blob/45ace86668a3f9550c9a1c4e8144fc3cc7b3136d/blender/03_shots.py#L107-L141) |
| Board markings | Gerber silkscreen to a 4096 px transparent PNG, cropped to the board outline | [02](https://github.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight/blob/45ace86668a3f9550c9a1c4e8144fc3cc7b3136d/blender/02_silkscreen.py) |
| Shot studies | Six shots, each a function of `u` from 0 to 1 | [03](https://github.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight/blob/45ace86668a3f9550c9a1c4e8144fc3cc7b3136d/blender/03_shots.py#L278-L372) |
| Final move | One scene; `pose(t)` sets every part, light and the camera | [05](https://github.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight/blob/45ace86668a3f9550c9a1c4e8144fc3cc7b3136d/blender/05_one_take.py#L189-L222) |
| Labels | Chip positions exported from Blender, text typed on in 2D | [export](https://github.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight/blob/45ace86668a3f9550c9a1c4e8144fc3cc7b3136d/blender/05_one_take.py#L235-L243), [labels](https://github.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight/blob/45ace86668a3f9550c9a1c4e8144fc3cc7b3136d/labels/labels.py) |
| Overlay | Drawn over the footage from the flight CSV, no Blender | [hud](https://github.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight/blob/45ace86668a3f9550c9a1c4e8144fc3cc7b3136d/hud/hud.py) |
| Sound | Music synthesised in NumPy, mixed with recorded effects and launch audio | [sound](https://github.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight/blob/45ace86668a3f9550c9a1c4e8144fc3cc7b3136d/sound/fable_v14.py) |

## Decisions worth noting

**Motion is a function of time.** There are no hand-set keyframes in Blender. The same function drives a still, a rough preview and the final frame, so [motion cannot change between review and render](https://github.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight/blob/45ace86668a3f9550c9a1c4e8144fc3cc7b3136d/blender/03_shots.py#L4-L6). Camera keys pass through a [curve that does not overshoot](https://github.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight/blob/45ace86668a3f9550c9a1c4e8144fc3cc7b3136d/blender/05_one_take.py#L40-L54).

**Quality tiers match the question being asked.**

| [Tier](https://github.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight/blob/45ace86668a3f9550c9a1c4e8144fc3cc7b3136d/blender/03_shots.py#L13-L17) | Size | Samples | Used for |
|---|---|---:|---|
| grey | 480x270 | 8 | Motion and framing, in clay |
| play | 640x360 | 12 | Lit motion |
| look | 960x540 | 48 | Lighting stills |
| final | 1920x1080 | 192 | Only after sign-off |

**The reveal is a camera roll.** The board stands upright from the first frame. The camera starts [rolled 90 degrees](https://github.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight/blob/45ace86668a3f9550c9a1c4e8144fc3cc7b3136d/blender/05_one_take.py#L11-L13), so the board looks flat on a table. When the camera un-rolls, the board is already in place for the rocket to close around it.

**The glow follows real copper.** The board's copper layer is a mask for an emission shader. A [wavefront spreads out from each sensor](https://github.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight/blob/45ace86668a3f9550c9a1c4e8144fc3cc7b3136d/blender/05_one_take.py#L90-L117) and runs [inward for the microcontroller](https://github.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight/blob/45ace86668a3f9550c9a1c4e8144fc3cc7b3136d/blender/05_one_take.py#L137-L141), which takes data in.

**Colour is held back.** The CAD colours are [drained to 12% of their hue](https://github.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight/blob/45ace86668a3f9550c9a1c4e8144fc3cc7b3136d/blender/03_shots.py#L158-L169), except gold. That leaves amber free to mean "active".

**Text stays out of the render.** Labels are [never baked into Blender](https://github.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight/blob/45ace86668a3f9550c9a1c4e8144fc3cc7b3136d/labels/labels.py#L1), so wording can change without rendering again. The amber numbers are values logged on the pad.

**The overlay reads the log.** Every value [comes from the CSV](https://github.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight/blob/45ace86668a3f9550c9a1c4e8144fc3cc7b3136d/hud/hud.py#L3), with dashes before the log starts. Roll rate measured from the video sits beside the gyro's. The overlay also says that the flight computer [missed apogee](https://github.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight/blob/45ace86668a3f9550c9a1c4e8144fc3cc7b3136d/hud/hud.py#L148).

**The flight drives the music.** In flight there is [one beat for every 50 m climbed](https://github.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight/blob/45ace86668a3f9550c9a1c4e8144fc3cc7b3136d/sound/fable_v14.py#L48-L50), panned by the logged roll.

## What could be better next time

- **Use the real airframe.** The rocket is built from simple shapes, marked [placeholder until the real CAD arrives](https://github.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight/blob/45ace86668a3f9550c9a1c4e8144fc3cc7b3136d/blender/05_one_take.py#L28). The IMU model is a [BMI323 standing in for the BMI270](https://github.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight/blob/45ace86668a3f9550c9a1c4e8144fc3cc7b3136d/blender/03_shots.py#L38) that flew.
- **Fill the quiet stretch.** From about 33 to 35 s the frame holds little more than a dark, closed tube.
- **Solve the match.** The onboard camera height was [fitted by eye](https://github.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight/blob/45ace86668a3f9550c9a1c4e8144fc3cc7b3136d/blender/05_one_take.py#L33). Tracking the footage would give a measured camera.
- **Make it rebuildable.** The repo has no single build command. It lacks the step that joins the two halves, a documented command for the copper texture, the script for the navy-background board still, and the sound recordings.
- **Render the delivery size.** The label pass is [fixed at 1280x720](https://github.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight/blob/45ace86668a3f9550c9a1c4e8144fc3cc7b3136d/labels/labels.py#L5), below the 1080p final tier. Overlay text goes down to 12 px, which is small on a phone.
- **Test the film code.** CI covers the analysis only. Three grey stills from `05_one_take.py` rendered in under 10 s on two CPU cores with Blender 5.3.1 while this page was written, so a smoke test would be cheap.

## Credits

From the [project's own credits](https://github.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight#credits) and [NOTICE](https://github.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight/blob/45ace86668a3f9550c9a1c4e8144fc3cc7b3136d/NOTICE):

- **Bjorn Bengtsson:** the film and analysis, and parts of the flight filter listed in the project repo.
- **Sun Devil Rocketry avionics team:** the board, drivers and state machine. The board model, silkscreen and copper images come from its [published design](https://github.com/SunDevilRocketry/Flight-Computer) and are used there with permission.
- **Nicholas Armistead:** filter sign change, shared vector math, yaw integral change and firmware integration.
- **Joseph Vu:** the rocket. **Joseph Quam:** the avionics bay.

The images on this page load from the project repo. They are not covered by its BSD licence and are not copied here. The Sun Devil Rocketry name and logo belong to Sun Devil Rocketry.
