# Toolkit

A folder of Blender addons and scripts that installs with one command. Copy it to any machine with Blender 5.x. It
works offline: everything it installs is in this folder.

- `extensions/`: vendored addon zips, with their licences inside
- `addon-notes/`: one record per addon: source, commit, licence, sha256, how it was tested
- `library/flightkit/`: our own extension, described below
- `converters/`: CAD and board files to Blender
- `titles/`: draws titles over finished renders; fonts included
- `sound/`: plays free orchestra recordings in tune, with panning, reverb and noise tools for a score
- `film-template/`: what a new film starts from
- `install/`: the installer and its tests
- [ADDONS.md](ADDONS.md): every addon, by category, including ones to get elsewhere

## Install

Close Blender first. If it is open, it can write its old preferences over the new ones when it quits.

Windows (PowerShell):

```powershell
cd toolkit\install
powershell -ExecutionPolicy Bypass -File install.ps1 --dry-run
powershell -ExecutionPolicy Bypass -File install.ps1
```

macOS and Linux:

```sh
cd toolkit/install
./install.sh --dry-run
./install.sh
```

If Blender is not found, pass its path: `install.ps1 -Blender "D:\blender\blender.exe"` or
`./install.sh --blender /opt/blender/blender`. You can also skip the wrappers: `blender -b -P install.py`, with
options after a `--`.

| Option | Effect |
| --- | --- |
| `--dry-run` | Show the plan, change nothing |
| `--only SLUG ...` | Only these addons; `flightkit` is one |
| `--category NAME ...` | Only these categories |
| `--no-enable` | Install without enabling |
| `--force` | Replace a copy that differs; without it, existing addons are kept |
| `--portable DIR` | Set up beside the Blender in `DIR` |

The installer checks each zip against its sha256, installs into your local extension repository, enables the addons,
saves your preferences and prints a table. It exits with 1 if anything failed. It never downloads. Addons marked `link`
are listed, not installed. Addons marked `fails` are skipped unless named with `--only`.

## Portable mode

Blender keeps its user files in a folder named `portable` if there is one next to its executable, or in
`Blender.app/Contents/Resources` on macOS ([release notes](https://developer.blender.org/docs/release_notes/4.2/core/);
the macOS path is from Blender's source, `appdir.cc`). Preferences, addons and startup file then travel with that
Blender, and the one installed on the machine is not touched.

1. Unpack a Blender zip or tar archive onto the drive.
2. Copy this folder next to it.
3. Run `install.ps1 --portable E:\blender-5.3` or `./install.sh --portable /media/usb/blender-5.3`.

Blender on the drive must run on the machine you plug it into, so keep one per system. The wrapper still looks for a
Blender to start with; if there is none on the machine, also pass the one on the drive with `-Blender` or `--blender`.

## Flightkit

Generalised from the film scripts in
[Mahony-Attitude-Filter-Maiden-Flight](https://github.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight).

| Module | Holds | Needs bpy |
| --- | --- | --- |
| `curves` | easing, ramps, keyframe curves that do not overshoot | no |
| `attitude` | quaternion maths, attitude CSV, NED/ENU and FRD/FLU conversion | no |
| `tiers` | render size, samples, engine and rate for each film stage | no |
| `scene` | materials, area lights, camera aim with roll, render setup | yes |
| `explode` | pull an assembly apart and settle it in a wave | yes |
| `playback` | attitude log to keyframes | yes |
| `film` | shots as functions of u, with a command line | yes |
| `take` | a whole film from one timing table: storyboard, look test, stills, motion, final, events | yes |
| `board` | real Altium boards, with copper that lights up along its nets | yes |
| `nature` | desert, dunes and Mars to put hardware in, or real elevation data | yes |
| `ui` | Flightkit tab in the viewport sidebar | yes |

Run the demo (or use `python demo.py ...` with the `bpy` wheel):

```sh
cd toolkit/library/demo
blender -b -P demo.py -- --shot assemble --still 0 0.5 1 --tier storyboard --out out
blender -b -P demo.py -- --shot attitude --frames --tier grey --out out/attitude
```

In your own script, put `toolkit/library` on `sys.path` and `import flightkit`, or use
`from bl_ext.user_default import flightkit` once it is installed. For a whole film, use the template from `projects/project.py start`. A log needs a header row with
`t, qw, qx, qy, qz`; other names, time units and frames are options.

What changed from the film scripts:

- A shot builds its scene once and then only poses it. `03_shots.py` rebuilt it for every frame.
- Starting a scene no longer resets Blender to factory settings, which switched off the user's addons.
- Curve tangents account for uneven key spacing and are computed once. Repeated or unsorted key times are an error.
- Camera aim has a defined result when looking straight along the up axis.
- Exploded parts follow their assembly when it moves, along any axis.
- Grey uses a view layer override, so it does not touch the materials.
- Frames are written under a temporary name, so an interrupted one is not mistaken for finished. A folder that holds a
  different shot or tier is refused.
- `--check` tests that a shot depends only on u.

Limit: `film` poses each frame without keyframes, so it cannot render motion blur.

## Converters

[`converters/altium/`](converters/altium) reads a `.PcbDoc` directly. No Altium and no Gerbers needed. Run with ordinary
Python: `pip install olefile numpy opencv-python-headless cadquery-ocp cairocffi` (on Windows `pycairo` instead of
`cairocffi`).

| Script | Makes |
| --- | --- |
| `pcb.py BOARD.PcbDoc` | a summary: size, layers, part and net counts |
| `board_prep.py BOARD.PcbDoc OUT_FOLDER` | textures, 3D parts and a net map for `flightkit.board`; lists parts with no 3D body |
| `step_export.py BOARD.PcbDoc OUT.step "Title"` | a coloured STEP for fit checks and rendering, not fabrication |

## Add an addon

1. Read its licence. It must allow redistribution. If it does not, or you cannot tell, use `"delivery": "link"`.
2. Look through the code for network calls, subprocesses and self-updaters, and note them in `network_or_exec`.
3. Put the extension zip in `extensions/`. It needs `blender_manifest.toml` and its licence file inside.
4. Add a record to a file in `addon-notes/`, copying the shape of an existing one. Get the hash with
   `sha256sum FILE`, or `Get-FileHash FILE` on Windows.
5. Run `python install/build_docs.py`, then the installer, and use the addon once. Write what you ran in `test`.

An addon that ships with Blender uses `"delivery": "bundled-with-blender"` and its module name or display name. For a
Blender feature that is not an addon, start the slug with `builtin-`; it is listed but not enabled.

## Checks

```sh
python -m pip install bpy==5.3.1 pytest    # Python 3.13
python -m pytest toolkit
python toolkit/install/build_docs.py --check
```

The tests use the `bpy` wheel, not the Blender application, and do not open its window.

## Licences

The installer and flightkit are GPL-3.0-or-later. The parts of flightkit taken from the film scripts stay under
BSD-3-Clause; each file says which, and both texts are in `library/flightkit/LICENSES/`. Each vendored addon keeps its
own licence, listed in [ADDONS.md](ADDONS.md) and included in its zip.
