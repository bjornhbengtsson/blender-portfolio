"""Run install.py and build_docs.py on a copy of the toolkit with made-up addons."""
import hashlib
import json
import os
import shutil
import stat
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

bpy = pytest.importorskip("bpy")
TOOLKIT = Path(__file__).resolve().parents[2]

INIT = "import bpy\ndef register(): bpy.types.Scene.{id} = bpy.props.IntProperty()\ndef unregister(): del bpy.types.Scene.{id}\n"
PROBE = """
import bpy, addon_utils
bpy.ops.wm.read_userpref()
print("ON", sorted(k for k in bpy.context.preferences.addons.keys() if addon_utils.check(k)[1]))
print("UNDO", bpy.context.preferences.edit.undo_steps)
"""


class Kit:
    def __init__(self, tmp):
        self.root, self.user, self.notes = tmp / "toolkit", tmp / "user", []
        for d in ("install", "library/flightkit"):
            shutil.copytree(TOOLKIT / d, self.root / d, ignore=shutil.ignore_patterns("__pycache__", "tests"))
        for d in ("extensions", "addon-notes"):
            (self.root / d).mkdir()
        self.env = {**os.environ, "BLENDER_USER_RESOURCES": str(self.user), "PYTHONDONTWRITEBYTECODE": "1"}

    def add(self, slug, **over):
        self.notes.append({
            "name": slug.title(), "slug": slug, "category": "Test", "what_it_does": "a | b", "use_for": "-",
            "source_url": "https://example.com", "commit": None, "version": "1.0.0", "license": "GPL-3.0-or-later",
            "delivery": "link", "file": None, "sha256": None, "python_deps": [], "status": "works", "test": "none",
            "network_or_exec": "none", **over})
        (self.root / "addon-notes" / "test.json").write_text(json.dumps(self.notes), encoding="utf-8")

    def vendor(self, slug, body=INIT, licence=True, **over):
        path = self.root / "extensions" / f"{slug}-1.0.0.zip"
        with zipfile.ZipFile(path, "w") as z:
            z.writestr("blender_manifest.toml", "\n".join([
                'schema_version = "1.0.0"', f'id = "{slug}"', 'version = "1.0.0"', f'name = "{slug}"',
                'tagline = "Test"', 'maintainer = "Test"', 'type = "add-on"', 'blender_version_min = "5.0.0"',
                'license = ["SPDX:GPL-3.0-or-later"]']))
            z.writestr("__init__.py", body.format(id=slug))
            if licence:
                z.writestr("LICENSE", "text")
        self.add(slug, **{"delivery": "vendored", "file": path.name,
                          "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), **over})
        return path

    def run(self, *args, script="install.py", env=None):
        r = subprocess.run([sys.executable, str(self.root / "install" / script), *args], env=env or self.env,
                           capture_output=True, encoding="utf-8", errors="replace", timeout=300)
        return r.returncode, r.stdout + r.stderr

    def probe(self, code=PROBE):
        return subprocess.run([sys.executable, "-c", code], env=self.env, capture_output=True, encoding="utf-8",
                              errors="replace", timeout=120).stdout

    def installed(self, pkg_id):
        return self.user / "extensions" / "user_default" / pkg_id


@pytest.fixture
def kit(tmp_path):
    return Kit(tmp_path)


def row(out, slug):
    return next(line for line in out.splitlines() if line.startswith(slug))


def test_no_notes_installs_flightkit(kit):
    shutil.rmtree(kit.root / "addon-notes")
    code, out = kit.run()
    assert code == 0, out
    assert "bl_ext.user_default.flightkit" in kit.probe()


def test_full_run_keeps_preferences(kit):
    kit.vendor("alpha")
    kit.add("node-wrangler", delivery="bundled-with-blender")
    kit.add("builtin-line-art", delivery="bundled-with-blender")
    kit.add("shop")
    kit.vendor("broken", status="fails")
    kit.probe("import bpy; bpy.context.preferences.edit.undo_steps = 77; bpy.ops.wm.save_userpref()")
    code, out = kit.run()
    assert code == 0, out
    assert "installed, enabled" in row(out, "alpha") and "bundled, enabled" in row(out, "node-wrangler")
    assert "built in" in row(out, "builtin-line-art")
    assert "link only" in row(out, "shop") and "skipped" in row(out, "broken")
    seen = kit.probe()
    assert "UNDO 77" in seen
    assert "bl_ext.user_default.alpha" in seen and "node_wrangler" in seen and "io_scene_gltf2" in seen
    code, out = kit.run()
    assert code == 0 and "present, enabled" in row(out, "alpha")


def test_dry_run_and_no_enable(kit):
    kit.vendor("alpha")
    code, out = kit.run("--dry-run")
    assert code == 0 and "would install" in row(out, "alpha")
    assert not kit.installed("alpha").exists() and not (kit.user / "config" / "userpref.blend").exists()
    code, out = kit.run("--no-enable")
    assert code == 0 and kit.installed("alpha").is_dir() and "alpha" not in kit.probe()


def test_failures_do_not_stop_the_rest(kit):
    kit.vendor("tampered").write_bytes(b"other")
    kit.vendor("gone").unlink()
    kit.vendor("crashes", body="def register(): raise RuntimeError('no')\ndef unregister(): pass\n")
    kit.add("escape", delivery="vendored", file="../x.zip", sha256="0" * 64)
    kit.add("not-shipped", delivery="bundled-with-blender")
    kit.vendor("alpha")
    code, out = kit.run()
    assert code == 1 and "5 failed" in out, out
    assert "sha256" in row(out, "tampered") and "missing" in row(out, "gone") and "bad file name" in row(out, "escape")
    assert "could not enable" in row(out, "crashes") and "not in this Blender" in row(out, "not-shipped")
    assert not kit.installed("tampered").exists()
    seen = kit.probe()
    assert "alpha" in seen and "crashes" not in seen


def test_existing_addon_is_kept_without_force(kit):
    kit.vendor("alpha")
    kit.run("--only", "alpha")
    init = kit.installed("alpha") / "__init__.py"
    mine = init.read_text() + "# my edit\n"
    init.write_text(mine)
    code, out = kit.run("--only", "alpha")
    assert code == 0 and "kept" in row(out, "alpha") and init.read_text() == mine
    code, out = kit.run("--only", "alpha", "--force")
    assert code == 0 and "replaced" in row(out, "alpha") and init.read_text() != mine


def test_filters_and_bad_notes(kit):
    kit.vendor("alpha", category="One")
    kit.vendor("beta", category="Two")
    code, out = kit.run("--category", "two", "--dry-run")
    assert code == 0 and row(out, "beta") and "\nalpha" not in out and "\nflightkit" not in out
    assert kit.run("--only", "nope")[0] == 1
    (kit.root / "addon-notes" / "half.json").write_text("[{", encoding="utf-8")
    code, out = kit.run("--dry-run")
    assert code == 1 and "half.json: not valid JSON" in out


@pytest.mark.skipif(os.name == "nt", reason="the stand-in for Blender is a shell script")
def test_portable(kit, tmp_path):
    """The bpy wheel looks for "portable" beside itself, as Blender does beside its executable."""
    kit.vendor("alpha")
    wheel = Path(bpy.utils.resource_path("LOCAL")).parent
    home = tmp_path / "site" / "bpy"
    home.mkdir(parents=True)
    for p in wheel.iterdir():
        if p.name.startswith("__init__"):
            shutil.copy(p, home)
        elif p.name != "__pycache__":
            (home / p.name).symlink_to(p)
    exe = home / "blender"
    exe.write_text(f'#!/bin/sh\nwhile [ "$1" != -P ]; do shift; done\nscript=$2; shift 2\n'
                   f'PYTHONPATH="{home.parent}" exec "{sys.executable}" "$script" "$@"\n')
    exe.chmod(exe.stat().st_mode | stat.S_IXUSR)

    code, out = kit.run("--portable", str(home), "--dry-run")
    assert code == 0 and "Would create" in out and not (home / "portable").exists(), out
    code, out = kit.run("--portable", str(home))
    assert code == 0, out
    assert (home / "portable" / "extensions" / "user_default" / "alpha").is_dir()
    assert (home / "portable" / "config" / "userpref.blend").is_file()
    assert not kit.installed("alpha").exists()
    assert kit.run("--portable", str(tmp_path))[0] == 1


def test_build_docs(kit):
    kit.vendor("alpha")
    code, out = kit.run("--check", script="build_docs.py")
    assert code == 1 and "out of date" in out
    code, out = kit.run(script="build_docs.py")
    assert code == 0 and "a \\| b" in (kit.root / "ADDONS.md").read_text()
    assert kit.run("--check", script="build_docs.py")[0] == 0
    kit.vendor("bare", licence=False)
    kit.vendor("closed", license="LicenseRef-Proprietary")
    (kit.root / "extensions" / "stray.zip").write_bytes(b"")
    code, out = kit.run("--check", script="build_docs.py")
    assert code == 1
    for text in ("no licence file", "closed: licence", "closed: manifest says", "stray.zip is in no"):
        assert text in out
