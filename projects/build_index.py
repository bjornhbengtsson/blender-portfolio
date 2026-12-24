"""Rebuild the project gallery in the root README from every projects/*/project.json.

  python projects/build_index.py            write the gallery
  python projects/build_index.py --check    change nothing; exit 1 if it is out of date

Only the text between the two markers in README.md is replaced:
  <!-- projects:start -->
  <!-- projects:end -->

Python 3.9+, standard library only. Folders starting with "_" are skipped.
"""
import argparse
import json
import sys
from html import escape
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
START, END = "<!-- projects:start -->", "<!-- projects:end -->"
FIELDS = {"title": str, "slug": str, "status": str, "year": int, "tools": list,
          "own_repo": (str, type(None)), "hero": (str, type(None)), "summary": str}
STATUSES = ["finished", "in-progress", "idea"]        # also the order in the gallery
PAGES = [("mood board", "moodboard.md"), ("references", "references.md"), ("inspirations", "inspirations.md")]


def is_url(s):
    return s.startswith(("https://", "http://"))


def load():
    projects, errors, warnings = [], [], []
    for folder in sorted(HERE.iterdir()):
        if not folder.is_dir() or folder.name.startswith(("_", ".")):
            continue
        meta = folder / "project.json"
        if not meta.exists():
            continue
        try:
            d = json.loads(meta.read_text(encoding="utf-8"))
        except ValueError as e:
            errors.append(f"{folder.name}: project.json is not valid JSON: {e}")
            continue
        if not isinstance(d, dict):
            errors.append(f"{folder.name}: project.json must hold one object")
            continue
        bad = [k for k, t in FIELDS.items() if k not in d or not isinstance(d[k], t) or isinstance(d[k], bool)]
        if bad:
            errors.append(f"{folder.name}: missing or wrong type: {', '.join(bad)}")
            continue
        if d["slug"] != folder.name:
            errors.append(f"{folder.name}: slug is {d['slug']!r}, but it must match the folder name")
        if d["status"] not in STATUSES:
            errors.append(f"{folder.name}: status must be one of {', '.join(STATUSES)}")
        if d["own_repo"] and not is_url(d["own_repo"]):
            errors.append(f"{folder.name}: own_repo must be a full URL or null")
        if d["hero"] and not is_url(d["hero"]) and not (folder / d["hero"]).is_file():
            errors.append(f"{folder.name}: hero image not found: {d['hero']}")
        if not (folder / "README.md").is_file():
            errors.append(f"{folder.name}: README.md is missing")
        if not d["summary"].strip():
            warnings.append(f"{folder.name}: summary is empty")
        projects.append(d)
    if not errors:
        projects.sort(key=lambda d: (STATUSES.index(d["status"]), -d["year"], d["title"].lower()))
    return projects, errors, warnings


def card(d):
    base = f"projects/{quote(d['slug'])}/"
    title = escape(d["title"])
    out = [f'### <a href="{base}README.md">{title}</a>', ""]
    if d["hero"]:
        src = d["hero"] if is_url(d["hero"]) else base + quote(d["hero"].replace("\\", "/"))
        out += [f'<a href="{base}README.md"><img src="{escape(src)}" width="640" alt="{title}"></a>', ""]
    if d["summary"].strip():
        out += [escape(" ".join(d["summary"].split()), quote=False), ""]
    facts = [d["status"].replace("-", " "), str(d["year"])] + [escape(str(t), quote=False) for t in d["tools"]]
    out += ["<sub>" + " · ".join(facts) + "</sub>", ""]
    links = [f"[case study]({base}README.md)"]
    links += [f"[{name}]({base}{page})" for name, page in PAGES if (HERE / d["slug"] / page).is_file()]
    if d["own_repo"]:
        links.append(f"[project repo]({d['own_repo']})")
    return "\n".join(out + [" · ".join(links)])


def main():
    p = argparse.ArgumentParser(description="Rebuild the project gallery in the root README.")
    p.add_argument("--check", action="store_true", help="exit 1 if the gallery is out of date; write nothing")
    p.add_argument("--readme", type=Path, default=HERE.parent / "README.md", help="file to update (default: root README.md)")
    a = p.parse_args()

    projects, errors, warnings = load()
    for w in warnings:
        print("warning:", w, file=sys.stderr)
    if errors:
        sys.exit("\n".join("error: " + e for e in errors))
    if not a.readme.is_file():
        sys.exit(f"error: not found: {a.readme}")
    raw = a.readme.read_bytes().decode("utf-8")
    eol = "\r\n" if "\r\n" in raw else "\n"           # keep the file's own line endings
    text = raw.replace("\r\n", "\n")
    if text.count(START) != 1 or text.count(END) != 1 or text.index(START) > text.index(END):
        sys.exit(f"error: {a.readme} needs one {START} followed by one {END}")

    body = "\n\n".join(card(d) for d in projects) or "No projects yet."
    head, tail = text[:text.index(START) + len(START)], text[text.index(END):]
    new = f"{head}\n\n{body}\n\n{tail}"
    if new == text:
        print(f"Up to date: {len(projects)} project(s).")
    elif a.check:
        sys.exit("Out of date. Run: python projects/build_index.py")
    else:
        a.readme.write_bytes(new.replace("\n", eol).encode("utf-8"))
        print(f"Wrote {len(projects)} project(s) to {a.readme}")


if __name__ == "__main__":
    main()
