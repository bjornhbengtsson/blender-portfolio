# Examples

Self-contained scripts. All geometry is original and all data is synthetic. Images are 960x540, Cycles, 32 samples at most, rendered by the script beside them on two shared CPU cores with no GPU.

```
pip install bpy==5.3.1 numpy          # Python 3.13
python 01_gn_phased_array.py --out test.jpg --samples 16
blender -b -P 01_gn_phased_array.py -- --out test.jpg    # same script inside the app (not tested here)
```

Each script lists its own options with `--help`. Without `--out` it writes to `../img`, which git ignores. Three scripts were run twice and gave identical pixels.

## [01_gn_phased_array.py](01_gn_phased_array.py)

Geometry nodes built from Python. Each antenna element is raised and coloured by its steering phase, stored as an instance attribute. About 32 s.

## [02_exploded_view.py](02_exploded_view.py)

Exploded assembly read from custom properties on the object hierarchy. `--t` scrubs it, `--frames` writes a sequence. About 17 s.

## [03_rigid_body_standoffs.py](03_rigid_body_standoffs.py)

Rigid-body simulation stepped in a script. 84 standoffs dropped, 65 stayed in the tray. About 38 s.

## [04_flight_trajectory.py](04_flight_trajectory.py)

Synthetic flight data swept into a tube coloured by speed, with the vehicle aligned to its velocity. About 5 s.

## [05_painterly_still_life.py](05_painterly_still_life.py)

Noise-broken shading plus an anisotropic Kuwahara filter. Needs 5.3. About 34 s.

## [06_blueprint_drone.py](06_blueprint_drone.py)

Freestyle lines over flat colour, three orthographic views of one model. About 2 s.

## [07_pcb_material.py](07_pcb_material.py)

Circuit-board material from shader maths only: Truchet traces, vias, solder mask. Not a real layout. About 24 s.

## [08_quaternion_attitude.py](08_quaternion_attitude.py)

Quaternion slerp (orange) against per-axis Euler interpolation (blue). In this case 121 degrees of turning against 164. About 5 s.

## [09_compositor_plume.py](09_compositor_plume.py)

Bloom, vignette and fringing as three entries on the 5.3 effect stack. The plume is an illustration, not a flow solution. Needs 5.3. About 27 s.

## [10_print_check.py](10_print_check.py)

Mesh checks with bmesh. Red marks the faults added on purpose to the right-hand part. About 22 s.

## [11_smoke_test_stand.py](11_smoke_test_stand.py)

Smoke from a small NumPy solver, saved as OpenVDB and rendered as a volume. For looks, not CFD. About 91 s.

Example 11 prints "leaked function" lines from the bundled OpenVDB module when it exits. They are harmless: the image is already saved.
