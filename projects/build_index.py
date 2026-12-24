"""Build the project cards from projects/*/project.json.

  python projects/build_index.py            write the root README gallery and each project's README
  python projects/build_index.py --check    change nothing; exit 1 if anything is out of date

To add a project, copy a project folder and edit its project.json. Only "title" is required;
"summary", "loop", "video", "stills" and "repo" are optional. Images are URLs or files in the project folder.
Newest first: set "order" (higher comes first). Python 3.9+, standard library only.
"""
import json
import sys
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
README = HERE.parent / "README.md"
START, END = "<!-- projects:start -->", "<!-- projects:end -->"
EXTRAS = [("Mood board", "moodboard.md"), ("References", "references.md")]   # linked only if the file exists


def card(folder, d, base):
    def src(path):
        return escape(path if path.startswith("https://") else base + path)

    title, link = escape(d["title"]), d.get("video") or d.get("repo")
    links = [(name, d.get(key)) for name, key in (("Watch the full film", "video"), ("Visit the Repo", "repo"))]
    links += [(name, base + page) for name, page in EXTRAS if (folder / page).is_file()]
    row = " · ".join(f'<a href="{escape(url)}">{name}</a>' for name, url in links if url)
    small = f"<sub>{row}</sub>" if row else ""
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


def main():
    found = [(p.parent, json.loads(p.read_text(encoding="utf-8"))) for p in sorted(HERE.glob("*/project.json"))]
    found.sort(key=lambda x: -x[1].get("order", 0))
    text = README.read_text(encoding="utf-8")
    head, rest = text.split(START)
    tail = rest.split(END)[1]
    cards = "\n\n".join(card(f, d, f"projects/{f.name}/") for f, d in found)
    pages = {README: f"{head}{START}\n\n{cards}\n\n{END}{tail}"}
    pages.update({f / "README.md": card(f, d, "") + "\n" for f, d in found})

    stale = [p for p, new in pages.items() if not p.is_file() or p.read_text(encoding="utf-8") != new]
    if "--check" in sys.argv and stale:
        sys.exit("Out of date. Run: python projects/build_index.py")
    for p in stale:
        p.write_text(pages[p], encoding="utf-8", newline="\n")
    print(f"{len(found)} project(s), {len(stale)} file(s) changed")


if __name__ == "__main__":
    main()
