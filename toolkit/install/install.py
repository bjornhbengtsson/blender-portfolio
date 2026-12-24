# SPDX-License-Identifier: GPL-3.0-or-later
"""Install the toolkit into Blender 5. Works offline and never downloads anything.

    blender -b -P install.py                     install everything and enable it
    blender -b -P install.py -- --dry-run        show what would happen
    blender -b -P install.py -- --portable DIR   keep it all beside the Blender in DIR
    python install.py --dry-run                  the same, with the bpy wheel

Reads ../addon-notes/*.json, checks each vendored zip against its sha256, then
installs the zips and flightkit into your local extension repository. Exits 1 if
anything failed.
"""
import argparse
import os
import subprocess
import sys
import tempfile
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy  # noqa: E402
import addon_utils  # noqa: E402  (with the wheel, this exists only once bpy is imported)
import catalog  # noqa: E402

FAILED = "FAILED"


def arguments():
    if "--" in sys.argv:
        argv = sys.argv[sys.argv.index("--") + 1:]
    else:
        argv = sys.argv[1:] if bpy.app.module else []
    p = argparse.ArgumentParser(prog="install.py", description="Install the toolkit into Blender 5.")
    p.add_argument("--dry-run", action="store_true", help="show the plan and change nothing")
    p.add_argument("--only", nargs="+", metavar="SLUG", help="only these addons (flightkit is one)")
    p.add_argument("--category", nargs="+", help="only these categories")
    p.add_argument("--no-enable", action="store_true", help="install without enabling")
    p.add_argument("--force", action="store_true", help="replace addons that are already installed")
    p.add_argument("--portable", metavar="DIR", type=Path, help="set up beside the Blender in DIR")
    p.add_argument("--expect-user", type=Path, help=argparse.SUPPRESS)  # set by --portable on its child
    return p.parse_args(argv)


# ---------------------------------------------------------------- portable mode
def portable_layout(folder):
    """(executable, portable folder) for the Blender in folder.

    Blender keeps user files in a folder named "portable" if one exists beside the
    executable, or in Contents/Resources on macOS.
    """
    for app in (folder, folder / "Blender.app"):
        exe = app / "Contents" / "MacOS" / "Blender"
        if exe.is_file():
            return exe, app / "Contents" / "Resources" / "portable"
    for name in ("blender.exe", "blender"):
        if (folder / name).is_file():
            return folder / name, folder / "portable"
    raise ValueError(f"no Blender executable in {folder}")


def run_portable(args):
    """Create the portable folder, then let that Blender run this script itself."""
    exe, portable = portable_layout(args.portable.expanduser().resolve())
    # these variables would win over the portable folder
    env = {k: v for k, v in os.environ.items() if not k.startswith("BLENDER_USER_")}
    flags = [f"--{f.replace('_', '-')}" for f in ("dry_run", "no_enable", "force") if getattr(args, f)]
    for f in ("only", "category"):
        if getattr(args, f):
            flags += [f"--{f}", *getattr(args, f)]

    with tempfile.TemporaryDirectory() as empty:
        user, made = portable, False
        if not portable.is_dir():
            print(f"{'Would create' if args.dry_run else 'Creating'} {portable}")
            if args.dry_run:
                user = Path(empty)
                env["BLENDER_USER_RESOURCES"] = empty
            else:
                portable.mkdir()
                made = True
        print(f"Running {exe}", flush=True)
        code = subprocess.run([str(exe), "-b", "--python-exit-code", "1", "-P", str(Path(__file__).resolve()),
                               "--", *flags, "--expect-user", str(user)], env=env).returncode
        if made and not any(portable.iterdir()):
            portable.rmdir()
    return code


# ---------------------------------------------------------------- Blender side
def local_repo(create):
    """The user's local extension repository: user_default if usable, else any other."""
    repos = bpy.context.preferences.extensions.repos
    usable = [r for r in repos if r.enabled and not r.use_remote_url and r.source == "USER"]
    usable.sort(key=lambda r: r.module != "user_default")
    if usable:
        return usable[0]
    return repos.new(name="Toolkit", module="toolkit") if create else None


def installed_in(pkg_id):
    """(repository, folder) that already holds this extension, or None."""
    for r in bpy.context.preferences.extensions.repos:
        if r.enabled and Path(r.directory, pkg_id).is_dir():
            return r, Path(r.directory, pkg_id)
    return None


def install_package(pkg, args):
    """Returns (result, note, module name or None)."""
    found = installed_in(pkg.id)
    if found:
        repo, folder = found
        module = f"bl_ext.{repo.module}.{pkg.id}"
        if pkg.matches(folder):
            return "present", "", module
        local = not repo.use_remote_url and repo.source == "USER"
        if not args.force or not local:
            hint = "--force replaces it" if local else "remove it there to use this one"
            return "kept", f"a different copy is in {repo.module}; {hint}", module
    else:
        repo = local_repo(create=not args.dry_run)
        module = f"bl_ext.{repo.module if repo else 'toolkit'}.{pkg.id}"
    if args.dry_run:
        return "would replace" if found else "would install", "", module

    os.makedirs(repo.directory, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp, f"{pkg.id}.zip")
        path.write_bytes(pkg.data)
        # reports errors by raising RuntimeError
        bpy.ops.extensions.package_install_files(filepath=str(path), repo=repo.module, enable_on_install=False)
    if not pkg.matches(Path(repo.directory, pkg.id)):
        raise RuntimeError("Blender did not install it")
    return "replaced" if found else "installed", "", module


def find_bundled(entry):
    """Module name of an addon that ships with Blender, by slug or display name.

    None for a slug starting with "builtin-" that matches no addon: that is a feature
    of Blender itself, with nothing to enable.
    """
    slug = entry["slug"].removeprefix("builtin-").replace("-", "_").lower()
    for m in addon_utils.modules():
        name = m.__name__
        if not name.startswith("bl_ext.") and (
                name.lower() == slug or addon_utils.module_bl_info(m)["name"].lower() == entry["name"].lower()):
            return name
    if entry["slug"].startswith("builtin-"):
        return None
    raise ValueError("not in this Blender")


def enable(module):
    """Enable an addon and remember it in the preferences. True if that changed anything."""
    if addon_utils.check(module) == (True, True):
        return False
    errors = []
    addon_utils.enable(module, default_set=True, handle_error=lambda e: errors.append(e))
    if not addon_utils.check(module)[1]:
        addons = bpy.context.preferences.addons
        if module in addons:
            addons.remove(addons[module])
        raise RuntimeError(f"could not enable: {errors[0] if errors else 'see the output above'}")
    return True


# ---------------------------------------------------------------- run
def select(entries, args):
    """The records to act on, flightkit first."""
    own = {"slug": "flightkit", "name": "Flightkit", "category": "flightkit", "delivery": "source",
           "status": "works", "version": None}
    chosen = [own, *entries]
    if args.only:
        unknown = set(args.only) - {e["slug"] for e in chosen}
        if unknown:
            raise ValueError(f"unknown addon: {', '.join(sorted(unknown))}")
        chosen = [e for e in chosen if e["slug"] in args.only]
    if args.category:
        want = {c.lower() for c in args.category}
        unknown = want - {e["category"].lower() for e in [own, *entries]}
        if unknown:
            raise ValueError(f"unknown category: {', '.join(sorted(unknown))}")
        chosen = [e for e in chosen if e["category"].lower() in want]
    return chosen


def process(entry, args):
    """Install and enable one record. Returns (version, result, note, preferences changed)."""
    version = entry["version"] or ""
    if entry["delivery"] == "link":
        return version, "link only", entry["source_url"], False
    if entry["status"] == "fails" and not args.only:
        return version, "skipped", "known not to work; name it with --only to try", False
    if entry["delivery"] == "bundled-with-blender":
        module, result, note = find_bundled(entry), "bundled", ""
        if module is None:
            return version, "built in", "nothing to enable", False
    else:
        own = entry["delivery"] == "source"
        pkg = catalog.flightkit() if own else catalog.open_vendored(entry)
        version = pkg.version
        result, note, module = install_package(pkg, args)
        if pkg.manifest["type"] != "add-on":
            return version, result, note, False
    if args.no_enable:
        return version, result, note, False
    if args.dry_run:
        on = addon_utils.check(module)[1]
        return version, result + ("" if on else ", would enable"), note, False
    changed = enable(module)
    return version, result + ", enabled", note, changed


def print_table(rows):
    rows = [("addon", "version", "result", "note"), *rows]
    widths = [max(len(r[i]) for r in rows) for i in range(3)]
    print()
    for r in rows:
        print("  ".join([*(c.ljust(w) for c, w in zip(r, widths)), r[3]]).rstrip())
    print()


def main():
    sys.stdout.reconfigure(errors="replace")  # a Windows console may lack some characters
    args = arguments()
    if bpy.app.version < (5, 0, 0):
        raise ValueError(f"needs Blender 5.0 or newer; this is {bpy.app.version_string}")
    if args.portable:
        return run_portable(args)
    user = Path(bpy.utils.resource_path("USER"))
    if args.expect_user and not (user.exists() and user.samefile(args.expect_user)):
        raise RuntimeError(f"Blender uses {user}, not {args.expect_user}: portable mode did not take effect")
    if bpy.app.module:
        # the wheel starts from factory settings; saving those would erase the user's own
        bpy.ops.wm.read_userpref()
    elif bpy.app.factory_startup:
        raise ValueError("run without --factory-startup: saving would erase your preferences")

    entries, problems = catalog.load()
    chosen = select(entries, args)
    print(f"Blender {bpy.app.version_string.strip()}, user files in {user}")
    if not entries:
        print("No addon notes found: installing flightkit only")

    rows, failures = [], len(problems)
    repos_before = len(bpy.context.preferences.extensions.repos)
    save = False
    for e in chosen:
        try:
            version, result, note, changed = process(e, args)
            save |= changed
        except Exception as ex:  # noqa: BLE001 - one bad addon must not stop the rest
            if not isinstance(ex, (ValueError, RuntimeError, OSError)):
                traceback.print_exc()
            lines = str(ex).strip().splitlines() or [type(ex).__name__]
            version, result, note = e["version"] or "", FAILED, lines[0]
            failures += 1
        if not note and e["status"] != "works":
            note = f"{e['status']}: see ADDONS.md"
        rows.append((e["slug"], version, result, note))
    if save or len(bpy.context.preferences.extensions.repos) != repos_before:
        bpy.ops.wm.save_userpref()

    print_table(rows)
    for p in problems:
        print("Problem in notes:", p)
    if args.dry_run:
        print("Dry run: nothing was changed.")
    print(f"{failures} failed." if failures else "Done, no failures.")
    return 1 if failures else 0


if __name__ == "__main__":
    try:
        code = main()
    except (ValueError, RuntimeError, OSError) as e:
        print("Error:", e, file=sys.stderr)
        code = 1
    sys.stdout.flush()
    sys.exit(code)
