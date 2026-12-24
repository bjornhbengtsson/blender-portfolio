# SPDX-License-Identifier: GPL-3.0-or-later
"""Read and check addon-notes/*.json and the vendored zips. Standard library only.

Shared by install.py and build_docs.py.
"""
import hashlib
import io
import json
import re
import tomllib
import zipfile
from pathlib import Path

TOOLKIT = Path(__file__).resolve().parent.parent
MANIFEST = "blender_manifest.toml"
FIELDS = ("name", "slug", "category", "what_it_does", "use_for", "source_url", "commit", "version", "license",
          "delivery", "file", "sha256", "python_deps", "status", "test", "network_or_exec")
DELIVERY = ("vendored", "link", "bundled-with-blender")
STATUS = ("works", "partial", "fails", "untested")
LICENSE_NAME = re.compile(r"licen[cs]e|copying", re.I)
# Licences that allow redistribution. Add to this only after reading the licence.
MAY_VENDOR = {
    "GPL-2.0-only", "GPL-2.0-or-later", "GPL-3.0-only", "GPL-3.0-or-later", "LGPL-2.1-only", "LGPL-2.1-or-later",
    "LGPL-3.0-only", "LGPL-3.0-or-later", "AGPL-3.0-only", "AGPL-3.0-or-later", "MIT", "MIT-0", "BSD-2-Clause",
    "BSD-3-Clause", "0BSD", "Apache-2.0", "MPL-2.0", "ISC", "Zlib", "BSL-1.0", "PSF-2.0", "Unlicense", "CC0-1.0",
    "CC-BY-3.0", "CC-BY-4.0", "CC-BY-SA-4.0", "OFL-1.1",
}


def load(toolkit=TOOLKIT):
    """All addon records, and a list of problems with the JSON itself."""
    entries, problems, seen = [], [], {}
    for path in sorted((toolkit / "addon-notes").glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except ValueError as e:
            problems.append(f"{path.name}: not valid JSON: {e}")
            continue
        if not isinstance(data, list):
            problems.append(f"{path.name}: expected a list")
            continue
        for i, e in enumerate(data):
            where = f"{path.name} #{i + 1}"
            if not isinstance(e, dict) or not isinstance(e.get("slug"), str):
                problems.append(f"{where}: expected an object with a slug")
                continue
            where = f"{path.name} {e['slug']}"
            bad = [f"missing {f}" for f in FIELDS if f not in e]
            if e.get("delivery") not in DELIVERY:
                bad.append(f"delivery is {e.get('delivery')!r}")
            if e.get("status") not in STATUS:
                bad.append(f"status is {e.get('status')!r}")
            if e["slug"] in seen:
                bad.append(f"slug is also in {seen[e['slug']]}")
            if bad:
                problems.append(f"{where}: {'; '.join(bad)}")
                continue
            seen[e["slug"]] = path.name
            entries.append(e)
    return entries, problems


def spdx_ids(text):
    return {w.removeprefix("SPDX:") for w in re.split(r"[\s()]+", text or "") if w} - {"AND", "OR", "WITH"}


class Package:
    """An extension zip held in memory, so what is checked is what is installed."""

    def __init__(self, data):
        self.data = data
        self.sha256 = hashlib.sha256(data).hexdigest()
        try:
            self.zip = zipfile.ZipFile(io.BytesIO(data))
            broken = self.zip.testzip()
        except zipfile.BadZipFile as e:
            raise ValueError(f"not a zip: {e}") from None
        if broken:
            raise ValueError(f"damaged file in zip: {broken}")
        names = [n for n in self.zip.namelist() if not n.endswith("/")]
        for n in names:
            if n.startswith("/") or "\\" in n or ":" in n or ".." in n.split("/"):
                raise ValueError(f"unsafe path in zip: {n}")
        found = [n for n in names if n.count("/") < 2 and n.split("/")[-1] == MANIFEST]
        if len(found) != 1:
            raise ValueError(f"no {MANIFEST}: not an extension" if not found else f"more than one {MANIFEST}")
        prefix = found[0].removesuffix(MANIFEST)
        self.files = {n.removeprefix(prefix): n for n in names if n.startswith(prefix)}
        self.manifest = tomllib.loads(self.zip.read(found[0]).decode("utf-8"))
        self.id, self.version = self.manifest["id"], self.manifest["version"]
        if not re.fullmatch(r"\w+", self.id):
            raise ValueError(f"bad extension id {self.id!r}")

    def matches(self, folder):
        """True if every file in the zip is in folder, unchanged."""
        for rel, name in self.files.items():
            p = Path(folder, rel)
            if not p.is_file() or p.read_bytes() != self.zip.read(name):
                return False
        return True


def open_vendored(entry, toolkit=TOOLKIT):
    """The package for a vendored record. Raises ValueError unless its hash matches."""
    name = entry["file"]
    if not name or Path(name).name != name or "\\" in name:
        raise ValueError(f"bad file name {name!r}")
    path = toolkit / "extensions" / name
    if not path.is_file():
        raise ValueError(f"extensions/{name} is missing")
    data = path.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if digest != (entry["sha256"] or "").lower():
        raise ValueError(f"sha256 of {name} does not match its record")
    return Package(data)


def pack_folder(folder):
    """Zip an extension's source folder, the same way every time."""
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(folder.rglob("*")):
            if p.is_file() and "__pycache__" not in p.parts:
                z.writestr(zipfile.ZipInfo(p.relative_to(folder).as_posix()), p.read_bytes(), zipfile.ZIP_DEFLATED)
    return Package(out.getvalue())


def flightkit(toolkit=TOOLKIT):
    return pack_folder(toolkit / "library" / "flightkit")
