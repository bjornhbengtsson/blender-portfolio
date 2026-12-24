"""Start a new project page from projects/_template.

  python projects/new_project.py "Quadruped walk cycle"
  python projects/new_project.py "Quadruped walk cycle" --slug walk --year 2027

Python 3.9+, standard library only. Never overwrites an existing project.
"""
import argparse
import datetime
import json
import re
import shutil
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE / "_template"


def slugify(text):
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def main():
    p = argparse.ArgumentParser(description="Create a project page from the template.")
    p.add_argument("title")
    p.add_argument("--slug", help="folder name (default: made from the title)")
    p.add_argument("--year", type=int, default=datetime.date.today().year)
    a = p.parse_args()

    title = " ".join(a.title.split())
    slug = slugify(a.slug or title)
    if not title or not slug:
        sys.exit("The title needs at least one letter or digit (or pass --slug).")
    if not TEMPLATE.is_dir():
        sys.exit(f"Template folder is missing: {TEMPLATE}")
    target = HERE / slug
    if target.exists():
        sys.exit(f"Already exists, nothing changed: {target}")

    shutil.copytree(TEMPLATE, target)
    for page in target.glob("*.md"):
        text = page.read_text(encoding="utf-8")
        page.write_text(text.replace("{{TITLE}}", title), encoding="utf-8")
    meta = target / "project.json"
    data = json.loads(meta.read_text(encoding="utf-8"))
    data.update(title=title, slug=slug, year=a.year)
    meta.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"Created {target}")
    print("Next: fill in summary, tools and hero in project.json, then run")
    print("  python projects/build_index.py")


if __name__ == "__main__":
    main()
