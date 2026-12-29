"""Start, finish and publish portfolio projects. The film process is in BLENDER_FILM_WORKFLOW.md.

  python projects/project.py start "Walk cycle"                      film files go in projects/walk-cycle/film
  python projects/project.py start "Walk cycle" --at ../robot-repo   film files go in that repo instead
  python projects/project.py finish walk-cycle --film film.mp4 --clips 3-6,20-24 --video URL --repo URL
  python projects/project.py build      rewrite the pages after editing a project.json by hand
  python projects/project.py check      change nothing; exit 1 if something is wrong or out of date
  python projects/project.py list
  python projects/project.py doctor     what this computer can run, and how to install what is missing

Python 3.9+, standard library only. "finish --film" also needs ffmpeg on the PATH.

project.json: "title" and "status" ("in-progress" or "finished") are required. "summary", "loop", "video", "stills"
and "repo" are optional, and so is "video_text", which replaces "Watch the full film". "shorts" is an optional list of
{"text", "url"} links, shown on their own line below. Images are URLs or files in the project folder. A higher "order" comes first on the page.
Only finished projects are shown on the main page, unless "show" is true.
"""
import argparse
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
README = HERE.parent / "README.md"
START, END = "<!-- projects:start -->", "<!-- projects:end -->"
EXTRAS = [("Stills", "stills.md"), ("Mood board", "moodboard.md")]   # linked only if the file exists
STATUSES = ("in-progress", "finished")
MAX_LOOP_MB, MAX_FILE_MB = 6, 50
RENDERS = "renders"                                                          # ignored by git
TOOLKIT = HERE.parent / "toolkit"


def load():
    found = [(p.parent, json.loads(p.read_text(encoding="utf-8"))) for p in sorted(HERE.glob("*/project.json"))]
    return sorted(found, key=lambda x: -x[1].get("order", 0))


def save(folder, d):
    text = json.dumps(d, indent=2, ensure_ascii=False) + "\n"
    (folder / "project.json").write_text(text, encoding="utf-8", newline="\n")


def is_url(s):
    return s.startswith("https://")


def card(folder, d, base):
    def src(path):
        return escape(path if is_url(path) else base + path)

    pages_ = [base + page for _, page in EXTRAS if (folder / page).is_file()]
    title, link = escape(d["title"]), d.get("video") or d.get("repo") or next(iter(pages_), None)
    links = [(name, d.get(key)) for name, key in ((d.get("video_text", "Watch the full film"), "video"),
                                                ("Visit the Repo", "repo"))]
    links += [(name, base + page) for name, page in EXTRAS if (folder / page).is_file()]
    row = " · ".join(f'<a href="{escape(url)}">{escape(name)}</a>' for name, url in links if url)
    small = f"<sub>{row}</sub>" if row else ""
    shorts = " · ".join(f'<a href="{escape(s["url"])}">{escape(s["text"])}</a>' for s in d.get("shorts", []))
    if shorts:
        small += ("<br>" if small else "") + f"<sub>{shorts}</sub>"
    out = [f'<h3 align="center">{title}</h3>']
    img = f'<img src="{src(d["loop"])}" width="100%" alt="{title}">' if d.get("loop") else ""
    if img and link:
        img = f'<a href="{escape(link)}">{img}</a>'
    # One paragraph for both: GitHub strips CSS, and separate paragraphs add a fixed gap.
    if img or small:
        out.append('<p align="center">' + "<br>".join(x for x in (img, small) if x) + "</p>")
    if d.get("summary"):
        out.append(d["summary"])
    if d.get("stills"):
        out.append(" ".join(f'<img src="{src(s)}" width="49%" alt="{title}, still">' for s in d["stills"]))
    return "\n\n".join(out)


def problems(found):
    out = []
    for folder, d in found:
        def bad(msg):
            out.append(f"{folder.name}: {msg}")
        if not d.get("title"):
            bad("title is missing")
        if d.get("status") not in STATUSES:
            bad(f"status must be one of {', '.join(STATUSES)}")
        for key in ("video", "repo"):
            if d.get(key) and not is_url(d[key]):
                bad(f"{key} must be an https:// link")
        for s in d.get("shorts", []):
            if not s.get("text") or not is_url(s.get("url", "")):
                bad("each short needs a text and an https:// url")
        for path in [d.get("loop"), *d.get("stills", [])]:
            if path and not is_url(path) and not (folder / path).is_file():
                bad(f"file not found: {path}")
        if d.get("status") == "finished" and not d.get("loop"):
            bad("a finished project needs a loop")
        for p in folder.rglob("*"):
            if p.is_file() and RENDERS not in p.relative_to(folder).parts:
                limit = MAX_LOOP_MB if p.name == d.get("loop") else MAX_FILE_MB
                if p.stat().st_size > limit * 1e6:
                    bad(f"{p.name} is {p.stat().st_size / 1e6:.1f} MB, over the {limit} MB limit")
    return out


def pages(found):
    head, rest = README.read_text(encoding="utf-8").split(START)
    tail = rest.split(END)[1]
    # GitHub strips CSS, so a blank line break is the only way to space the cards out.
    cards = "\n\n<br>\n\n".join(card(f, d, f"projects/{f.name}/") for f, d in found if d["status"] == "finished" or d.get("show"))
    out = {README: f"{head}{START}\n\n{cards}\n\n<br>\n\n<br>\n\n{END}{tail}"}
    out.update({f / "README.md": card(f, d, "") + "\n" for f, d in found})
    return out


def build(check=False):
    found = load()
    errors = problems(found)
    if errors:
        sys.exit("\n".join("error: " + e for e in errors))
    stale = {p: t for p, t in pages(found).items() if not p.is_file() or p.read_text(encoding="utf-8") != t}
    if check and stale:
        sys.exit("Out of date. Run: python projects/project.py build")
    for p, t in stale.items():
        p.write_text(t, encoding="utf-8", newline="\n")
    print(f"OK: {len(found)} project(s), {len(stale)} page(s) changed")


def scaffold(film, title):
    """Copy the film template and a snapshot of the tools, so the film still renders after they change."""
    shutil.copytree(TOOLKIT / "film-template", film)
    (film / "gitignore").rename(film / ".gitignore")
    for p in (film / "BRIEF.md", film / "scene" / "film.py"):
        p.write_text(p.read_text(encoding="utf-8").replace("{{TITLE}}", title), encoding="utf-8", newline="\n")
    shutil.copytree(TOOLKIT / "library" / "flightkit", film / "tools" / "flightkit",
                    ignore=shutil.ignore_patterns("__pycache__"))
    for name in ("converters", "titles", "sound"):
        shutil.copytree(TOOLKIT / name, film / "tools" / name, ignore=shutil.ignore_patterns("__pycache__", "test_*"))


def start(title, at=None):
    title = " ".join(title.replace('"', "'").replace("\\", "/").split())
    ascii_title = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode().lower()
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_title).strip("-")
    if not slug:
        sys.exit("The title needs at least one letter or digit.")
    folder = HERE / slug
    if at and not at.is_dir():
        sys.exit(f"Folder not found: {at}")
    film = (at.resolve() if at else folder) / "film"
    for p in (folder, film):
        if p.exists():
            sys.exit(f"Already exists, nothing changed: {p}")
    folder.mkdir()
    scaffold(film, title)
    save(folder, {"title": title, "status": "in-progress"})
    build()
    print(f"Started {slug}. Fill in {film / 'BRIEF.md'} first.")


def make_loop(film, clips, out):
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg was not found. Windows: winget install Gyan.FFmpeg, then open a new terminal.")
    if not film.is_file():
        sys.exit(f"Film not found: {film}")
    try:
        spans = [tuple(float(x) for x in c.split("-")) for c in clips.split(",")]
        ok = all(len(s) == 2 and 0 <= s[0] < s[1] for s in spans)
    except ValueError:
        ok = False
    if not ok:
        sys.exit("--clips are start-end pairs in seconds, such as 3-6,20-24")
    cuts = ";".join(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS,fps=15,scale=800:-2[c{i}]" for i, (a, b) in enumerate(spans))
    graph = cuts + ";" + "".join(f"[c{i}]" for i in range(len(spans))) + f"concat=n={len(spans)}:v=1[v]"
    tmp = out.with_name("loop.tmp.webp")
    try:
        for quality in (75, 60, 45, 30):                                     # step down until it fits
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(film), "-filter_complex", graph, "-map", "[v]",
                            "-c:v", "libwebp_anim", "-quality", str(quality), "-loop", "0", str(tmp)], check=True)
            mb = tmp.stat().st_size / 1e6
            if 0.001 < mb <= MAX_LOOP_MB:
                tmp.replace(out)
                print(f"Loop: {sum(b - a for a, b in spans):g} s, {mb:.1f} MB")
                return
        sys.exit(f"The loop is {mb:.1f} MB at the lowest quality. Use shorter clips.")
    except subprocess.CalledProcessError:
        sys.exit("ffmpeg failed; its message is above.")
    finally:
        tmp.unlink(missing_ok=True)


def finish(a):
    folder = HERE / a.slug
    if not (folder / "project.json").is_file():
        sys.exit(f"No such project: {a.slug}")
    found = load()
    d = dict(next(d for f, d in found if f == folder))
    if a.film:
        make_loop(a.film, a.clips, folder / "loop.webp")
        d["loop"] = "loop.webp"
    d.update({k: v for k, v in (("video", a.video), ("repo", a.repo)) if v})
    if d["status"] != "finished":                                            # newest goes to the top
        d["order"] = 1 + max((x.get("order", 0) for _, x in found), default=0)
    d["status"] = "finished"
    errors = problems([(folder, d)])
    if errors:
        sys.exit("\n".join("error: " + e for e in errors))
    save(folder, d)
    build()


def find_blender():
    found = shutil.which("blender")
    if not found and os.name == "nt":
        root = Path(os.environ.get("ProgramFiles", "C:/Program Files")) / "Blender Foundation"
        found = max((str(p) for p in root.glob("Blender*/blender.exe")), default=None)
    mac = Path("/Applications/Blender.app/Contents/MacOS/Blender")
    return found or (str(mac) if mac.is_file() else None)


def doctor():
    def have(*names):
        return all(importlib.util.find_spec(n) for n in names)

    blender, wheel = find_blender(), have("bpy")
    print(f"Python {sys.version.split()[0]} on {sys.platform}")
    gpu = "NVIDIA GPU found" if shutil.which("nvidia-smi") else "no NVIDIA GPU found: use --engine cycles for motion"
    print(gpu)
    if blender:
        print(f'Blender: {blender}\n  run a film with: "{blender}" -b -P film/scene/film.py -- storyboard')
    if wheel:
        print("Blender: bpy module\n  run a film with: python film/scene/film.py storyboard")
    rows = [
        ("Blender", blender or wheel, "install Blender 5.3, or with Python 3.13: pip install bpy==5.3.1"),
        ("titles", have("PIL"), "pip install pillow"),
        ("scores", have("numpy", "scipy"), "pip install numpy scipy"),
        ("video and loops", shutil.which("ffmpeg"), "Windows: winget install Gyan.FFmpeg   Mac: brew install ffmpeg"),
        ("Altium boards", have("olefile", "numpy", "cv2", "OCP") and (have("cairo") or have("cairocffi")),
         "pip install olefile numpy opencv-python-headless cadquery-ocp " +
         ("pycairo" if os.name == "nt" else "cairocffi")),
    ]
    for name, ok, fix in rows:
        print(f"{'ok     ' if ok else 'MISSING'} {name}" + ("" if ok else f"   {fix}"))


def main():
    p = argparse.ArgumentParser(description="Start, finish and publish portfolio projects. See CLAUDE.md.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("start", help="create a project folder; it stays off the main page")
    s.add_argument("title")
    s.add_argument("--at", type=Path, help="the project's own repo; film/ is created there")
    f = sub.add_parser("finish", help="make the loop, add the links and show it on the main page")
    f.add_argument("slug", help="the project's folder name")
    f.add_argument("--film", type=Path, help="rendered film to cut the loop from")
    f.add_argument("--clips", default="0-10", help="seconds to use, such as 3-6,20-24 (default 0-10)")
    f.add_argument("--video", help="link to the full film")
    f.add_argument("--repo", help="link to the project's own repo")
    for name, text in (("build", "rewrite the pages"), ("check", "check only"), ("list", "list projects"),
                       ("doctor", "show what this computer can run")):
        sub.add_parser(name, help=text)
    a = p.parse_args()
    if a.cmd == "start":
        start(a.title, a.at)
    elif a.cmd == "finish":
        finish(a)
    elif a.cmd == "doctor":
        doctor()
    elif a.cmd == "list":
        for folder, d in load():
            print(f"{d.get('status', '?'):12} {folder.name}")
    else:
        build(check=a.cmd == "check")


if __name__ == "__main__":
    main()
