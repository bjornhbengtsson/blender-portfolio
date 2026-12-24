# Blender portfolio

Blender work by Bjorn Bengtsson: rendered films and visuals for flight hardware and robotics, and the tools behind them.

## Projects

<!-- projects:start -->

### Mahony Maiden Flight

<a href="https://youtu.be/AqYHhS2tfgw"><img src="https://raw.githubusercontent.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight/main/media/hero.webp" width="100%" alt="Mahony Maiden Flight"></a>

A flight computer assembles itself into a rocket in one continuous shot, then cuts to the real launch with its logged flight data on screen.

[Watch the film](https://youtu.be/AqYHhS2tfgw) · [Repo](https://github.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight)

<img src="https://raw.githubusercontent.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight/main/media/stills/board_rev2.jpg" width="49%" alt="Mahony Maiden Flight, still">
<img src="https://raw.githubusercontent.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight/main/media/stills/sensor_imu.jpg" width="49%" alt="Mahony Maiden Flight, still">

<!-- projects:end -->

## Toolkit

[`toolkit/`](toolkit) is a portable folder: copy it to any machine with Blender 5.x and run one command. It works offline.

- **15 free addons**, packed as zips with their licences, for CAD cleanup, sketching, robots, 3D printing, modelling, texture painting and animation
- **[Flightkit](toolkit/library/flightkit)**, an extension built from the film scripts: camera moves, exploded assemblies, quality tiers and attitude playback from a CSV
- **[96 addons reviewed](toolkit/ADDONS.md)** in all, with licence, source commit and what happened when tested on Blender 5.3.1. 69 are links only, because they are paid, too large, untested or did not work

Install, on Windows (macOS and Linux use `install.sh`):

```powershell
cd toolkit\install
powershell -ExecutionPolicy Bypass -File install.ps1 --dry-run
powershell -ExecutionPolicy Bypass -File install.ps1
```

Portable mode, options and how to add an addon are in the [toolkit README](toolkit/README.md).

## Guides

| | |
|---|---|
| [Capabilities](guides/capabilities.md) | What Blender can do, area by area, with where to start |
| [What's new in 5.x](guides/whats-new-5x.md) | Changes that break or improve scripts |
| [Learning path](guides/learning-path.md) | Ordered exercises, each with something to show |
| [Examples](guides/examples) | Small scripts that each render one image |

| [![Quaternion attitude](guides/img/08_quaternion_attitude.jpg)](guides/examples/08_quaternion_attitude.py)<br>Quaternion attitude | [![Exploded assembly](guides/img/02_exploded_view.jpg)](guides/examples/02_exploded_view.py)<br>Exploded assembly | [![Blueprint lines](guides/img/06_blueprint_drone.jpg)](guides/examples/06_blueprint_drone.py)<br>Blueprint lines |
|:---:|:---:|:---:|
| [![Smoke volume](guides/img/11_smoke_test_stand.jpg)](guides/examples/11_smoke_test_stand.py)<br>Smoke volume | [![Painterly filter](guides/img/05_painterly_still_life.jpg)](guides/examples/05_painterly_still_life.py)<br>Painterly filter | [![Geometry nodes array](guides/img/01_gn_phased_array.jpg)](guides/examples/01_gn_phased_array.py)<br>Geometry nodes array |

<sub>Example renders use original geometry and synthetic data.</sub>

## Licence

Code here is GPL-3.0-or-later, unless a file says otherwise. Vendored addons keep their own licences. Film stills and board artwork belong to the projects they are linked from. See [NOTICE](NOTICE).
