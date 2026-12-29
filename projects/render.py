"""Where should this render run, and how does it get to Bjorn's PC? The method is in guides/where-to-render.md.

  python projects/render.py decide --frames 600 --seconds 455 --stage final --locked --pc on
  python projects/render.py handoff deer-at-first-light --frames 600 --size 1080x1468 --fps 30

"decide" scores the choice between the cloud chat (what Bjorn has on his phone) and his PC, and shows its working.
--seconds is how long one frame took in the cloud: time one real frame first, never guess.
"handoff" tests that the film runs in Blender's own Python, writes HANDOFF.md and RENDER.bat, and prints the git
commands and the message to paste on the PC. It does not commit or push. Python 3.9+, standard library only.
"""
import argparse
import importlib.util
import json
import math
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE.parent / "toolkit" / "film-template"
REPO = "https://github.com/bjornhbengtsson/blender-portfolio"
PC = "D:\\blender-portfolio"                             # Bjorn's clone on his PC
PC_SPARE = "D:\\render-branch"                             # where a branch is cloned if the PC has no copy

# Points toward the PC when the answer is fully "yes". They add up to 100; 50 or more means the PC.
WEIGHTS = {
    "time": (40, "The cloud would take long: none at 15 minutes, all at 2 hours"),
    "stage": (20, "It is the final film (stills count a third, a rough pass nothing)"),
    "locked": (15, "The picture is approved, so nothing will change after this render"),
    "pc": (15, "The PC is on and someone can start it (half if it is on and Bjorn is away)"),
    "patience": (10, "Bjorn does not need to see it in this chat right now"),
}
STAGE = {"rough": 0.0, "stills": 0.33, "final": 1.0}
PC_STATE = {"on": 1.0, "away": 0.5, "off": 0.0}
CLOUD_LIMIT_H, CLOSE = 3.0, 5                            # past this the cloud is not an option; within this it is a near tie


def decide(frames, seconds, stage, locked=False, pc="off", now=False, needs_gpu=False):
    """Returns (where, points, rows, reason). where is "pc" or "cloud"."""
    if frames <= 0 or seconds <= 0:
        raise ValueError("frames and seconds must be above 0")
    hours = frames * seconds / 3600
    share = {
        "time": min(max(math.log(max(hours, 1e-9) / 0.25) / math.log(2 / 0.25), 0.0), 1.0),
        "stage": STAGE[stage], "locked": float(locked), "pc": PC_STATE[pc], "patience": float(not now),
    }
    rows = [(k, round(w * share[k], 1), w, why) for k, (w, why) in WEIGHTS.items()]
    points = round(sum(r[1] for r in rows))
    if needs_gpu:
        return "pc", points, rows, "it needs a graphics card or the desktop app, which the cloud does not have"
    if hours > CLOUD_LIMIT_H:
        return "pc", points, rows, f"the cloud would need {hours:.0f} hours and stops soon after a chat goes quiet"
    if abs(points - 50) <= CLOSE:
        where = "pc" if pc == "on" else "cloud"
        return where, points, rows, f"a near tie, settled by the PC being {pc}: tell Bjorn it was close"
    where = "pc" if points >= 50 else "cloud"
    return where, points, rows, f"{points} of 100 points toward the PC"


def bare_check(film):
    """Run film.py check with only what Blender's own Python has. Returns an error, or None."""
    code = ("import sys, runpy\n"
            "for m in ('scipy', 'skimage', 'PIL', 'cv2'): sys.modules[m] = None\n"
            f"sys.argv = ['film.py', 'check']; sys.path.insert(0, {str(film / 'scene')!r})\n"
            f"runpy.run_path({str(film / 'scene' / 'film.py')!r}, run_name='__main__')")
    run = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
    return None if run.returncode == 0 else (run.stderr or run.stdout)[-1500:]


HANDOFF = """# Handoff: final render of {title}

Bjorn approved the picture. The job is to render it on his PC, check it, and stop there.

- **Folder:** `{pc}\\projects\\{slug}\\film`
- **If that folder is missing or incomplete:** `git clone --depth 1 --branch {slug} {repo} {spare}` and use `{spare}\\projects\\{slug}\\film`
- **Blender, ffmpeg:** the paths at the top of `RENDER.bat`
- **Output:** {frames} frames, {size}, {fps} fps, {length:g} s, Cycles. `renders\\final\\00000.png` onward, then `renders\\final.mp4`

`RENDER.bat` does all of it. It ends with a `pause`, so from a script run its commands instead.

## Steps

1. Check nothing else is using the graphics card (`nvidia-smi`). If another render is running, ask Bjorn first. Ask him to keep the PC awake; do not change power settings yourself.
2. Start the render detached so it outlives the chat, with output to `renders\\render.log`. Finished frames are skipped, so the same command resumes after a stop.
3. After the first 3 frames: open one, confirm the log shows the GPU and not the CPU, and tell Bjorn the seconds per frame and the finish time.
4. When all {frames} exist, run the rest of `RENDER.bat`. In a terminal write `%05d`; the doubled `%%` is only for .bat files.
5. Check `final.mp4`: {size}, {frames} frames, {length:g} s. Look at a frame from every beat in `events.csv`, and watch for flicker.

## If it fails

- **Out of GPU memory:** lower the heaviest count in the scene, delete `renders\\final`, and start again so every frame matches.
- **No GPU found:** stop and tell Bjorn.
- **"holds a different render":** an older run is in `renders\\final`. Ask before deleting it.

## Not yet tested

{untested}

## Do not

- Change the story, camera, light or timing. They are approved.
- Merge to `main`, commit or push. The film stays on the `{slug}` branch until Bjorn approves the final render.
"""

PASTE = """Render my film "{title}" on this PC.

Read {pc}\\projects\\{slug}\\film\\HANDOFF.md first and follow it. If that
folder is missing, clone the branch {slug} from
{repo}
into {spare} and use it from there.

The film is approved, so don't change the story, camera, light or timing.
Check the graphics card is free, start the final render detached so it keeps
going if this chat closes, then check the first 3 frames and tell me the
seconds per frame and the finish time. When every frame is done, make
final.mp4, check it and tell me what you see. Don't commit or push anything."""


def handoff(slug, frames, size, fps, untested, film=None, checked=None):
    folder = HERE / slug
    film = film or folder / "film"
    if not (film / "scene" / "film.py").is_file():
        sys.exit(f"No film at {film}")
    if not re.fullmatch(r"\d+x\d+", size) or frames <= 0 or fps <= 0:
        sys.exit("--size is like 1080x1468; --frames and --fps are above 0")
    if checked is None:
        if not importlib.util.find_spec("bpy"):
            sys.exit("bpy is not installed here, so the film cannot be tested. pip install bpy==5.3.1")
        checked = bare_check(film)
    if checked:
        sys.exit("The film does not run with only Blender's own Python. Save what needs scipy or Pillow as .npz or .png:\n" + checked)
    title = json.loads((folder / "project.json").read_text(encoding="utf-8"))["title"]
    fill = dict(title=title, slug=slug, frames=frames, size=size, fps=fps, length=frames / fps, repo=REPO, pc=PC, spare=PC_SPARE,
                untested=untested or "Say here what has only been seen in the cloud, such as motion, or this scene on this graphics card.")
    out = []
    for name, text in (("HANDOFF.md", HANDOFF.format(**fill)), ("RENDER.bat", None)):
        path = film / name
        if path.exists():                                # a film's own version may do more, such as lay a verse on
            out.append(f"kept     {path}")
            continue
        path.write_bytes(text.encode() if text else (TEMPLATE / name).read_bytes())
        out.append(f"written  {path}")
    return out, PASTE.format(**fill)


def main():
    p = argparse.ArgumentParser(description="Choose where a render runs, and hand it to Bjorn's PC.")
    sub = p.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("decide", help="score the cloud against the PC")
    d.add_argument("--frames", type=int, required=True)
    d.add_argument("--seconds", type=float, required=True, help="time of one real frame in the cloud, at the settings to be used")
    d.add_argument("--stage", choices=STAGE, required=True)
    d.add_argument("--locked", action="store_true", help="Bjorn has approved the picture")
    d.add_argument("--pc", choices=PC_STATE, default="off", help="on: someone is there; away: on, nobody there; off: off or unknown")
    d.add_argument("--now", action="store_true", help="Bjorn wants to see it in this chat")
    d.add_argument("--needs-gpu", action="store_true", help="EEVEE, smoke or liquid, or a scene too big for the cloud's memory")
    h = sub.add_parser("handoff", help="write HANDOFF.md and RENDER.bat, and print what to do next")
    h.add_argument("slug")
    h.add_argument("--frames", type=int, required=True)
    h.add_argument("--size", required=True)
    h.add_argument("--fps", type=int, default=30)
    h.add_argument("--untested", default="", help="what has not been seen working yet, in a sentence")
    a = p.parse_args()
    if a.cmd == "decide":
        try:
            where, points, rows, reason = decide(a.frames, a.seconds, a.stage, a.locked, a.pc, a.now, a.needs_gpu)
        except ValueError as e:
            p.error(str(e))
        for name, got, weight, why in rows:
            print(f"{got:5.1f} / {weight:<3} {name:9} {why}")
        print(f"\n{'PC' if where == 'pc' else 'CLOUD'}: {reason}. Cloud time: {a.frames * a.seconds / 3600:.1f} h.")
        if where == "pc" and a.pc == "off":
            print("The PC is off or unknown: prepare the handoff now, and tell Bjorn it waits for him.")
    else:
        done, paste = handoff(a.slug, a.frames, a.size, a.fps, a.untested)
        print("\n".join(done))
        print(f"\nThen, on a branch named after the film:\n  git switch -c {a.slug}\n  git add projects/{a.slug}\n"
              f"  git commit -m \"{a.slug}: ready for the final render\"\n  git push -u origin {a.slug}\n"
              f"Clone that branch into an empty folder and run film.py check there. Then give Bjorn this to paste:\n\n{paste}")


if __name__ == "__main__":
    main()
