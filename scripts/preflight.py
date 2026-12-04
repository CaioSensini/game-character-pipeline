"""Says what this machine has of what the pipeline needs. It installs nothing and changes nothing.

    python preflight.py                  a short report
    python preflight.py --json           the same as JSON
    python preflight.py --test-blender   also runs the three Blender scripts on a tiny model made on the spot

It looks for Blender (every copy it can find, and which is newest), Python, Pillow, and the engines it can
recognise (Unity editors from Unity Hub, Godot, Node for a web game). Exit code 1 when something required
is missing, when Blender is older than the oldest supported version, or when --test-blender fails.

Any Blender from 4.3 on is accepted as it is. The scripts are not tied to one release: they were written against
4.3 and are expected to keep working on later ones. --test-blender is how to find out for a given copy, and the
thing to run when a Blender script fails in the middle of the work.
"""
import argparse
import glob
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile

# Oldest Blender the scripts support. Anything newer is used without asking.
BLENDER_OLDEST = (4, 3)
# Versions the scripts are known to have run on. Only quoted to the person when their own copy fails the test.
BLENDER_KNOWN_GOOD = [(4, 3), (5, 3)]
HERE = os.path.dirname(os.path.abspath(__file__))

# Builds the smallest model that exercises the scripts: one mesh, one bone, one clip.
TINY_MODEL = """
import bpy, sys
out = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.5))
cube = bpy.context.object
bpy.ops.object.armature_add(location=(0, 0, 0))
arm = bpy.context.object
group = cube.vertex_groups.new(name=arm.data.bones[0].name)
group.add(range(len(cube.data.vertices)), 1.0, "REPLACE")
cube.parent = arm
cube.modifiers.new("Armature", "ARMATURE").object = arm
bone = arm.pose.bones[0]
bone.rotation_mode = "XYZ"
for frame, angle in ((1, 0.0), (12, 0.6), (24, 0.0)):
    bone.rotation_euler = (angle, 0.0, 0.0)
    bone.keyframe_insert("rotation_euler", frame=frame)
arm.animation_data.action.name = "nod"
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB")
"""
PYTHON_OLDEST = (3, 9)


def version_tuple(text):
    found = re.search(r"(\d+)\.(\d+)(?:\.(\d+))?", text or "")
    return tuple(int(part) for part in found.groups(default="0")) if found else None


def run(command):
    try:
        done = subprocess.run(command, capture_output=True, text=True, timeout=60)
        return (done.stdout or "") + (done.stderr or "")
    except (OSError, subprocess.SubprocessError):
        return ""


def blender_candidates():
    paths = []
    if os.environ.get("BLENDER"):
        paths.append(os.environ["BLENDER"])
    on_path = shutil.which("blender")
    if on_path:
        paths.append(on_path)
    system = platform.system()
    if system == "Windows":
        for root in (os.environ.get("ProgramFiles"), os.environ.get("ProgramFiles(x86)"), os.environ.get("LOCALAPPDATA")):
            if root:
                paths += glob.glob(os.path.join(root, "Blender Foundation", "Blender*", "blender.exe"))
                paths += glob.glob(os.path.join(root, "Programs", "Blender Foundation", "Blender*", "blender.exe"))
        paths += glob.glob(os.path.join(os.environ.get("ProgramFiles(x86)", ""), "Steam", "steamapps", "common", "Blender", "blender.exe"))
    elif system == "Darwin":
        paths += glob.glob("/Applications/Blender*.app/Contents/MacOS/Blender")
        paths += glob.glob(os.path.expanduser("~/Applications/Blender*.app/Contents/MacOS/Blender"))
    else:
        paths += ["/usr/bin/blender", "/usr/local/bin/blender", "/snap/bin/blender"]
        paths += glob.glob(os.path.expanduser("~/blender*/blender")) + glob.glob("/opt/blender*/blender")
    seen, unique = set(), []
    for path in paths:
        real = os.path.normcase(os.path.realpath(path))
        if os.path.isfile(path) and real not in seen:
            seen.add(real)
            unique.append(path)
    return unique


def find_blenders():
    found = []
    for path in blender_candidates():
        # The version is the first line Blender prints; the folder name is the fallback if it will not start.
        version = version_tuple(run([path, "--version"]).split("\n")[0]) or version_tuple(os.path.dirname(path))
        if version:
            found.append({"path": path, "version": ".".join(str(n) for n in version), "_v": version})
    return sorted(found, key=lambda entry: entry["_v"], reverse=True)


def last_error(output):
    lines = [line.strip() for line in output.splitlines() if line.strip()]
    errors = [line for line in lines if re.search(r"Error|Traceback|Exception", line)]
    return (errors[-1] if errors else (lines[-1] if lines else "no output"))[:300]


def test_blender(blender):
    """Runs the real scripts on a model built on the spot. Returns a list of {step, ok, detail}."""
    results = []
    with tempfile.TemporaryDirectory() as folder:
        builder, model = os.path.join(folder, "build.py"), os.path.join(folder, "tiny.glb")
        with open(builder, "w", encoding="utf-8") as handle:
            handle.write(TINY_MODEL)
        steps = [
            ("build a test model", [blender, "-b", "-P", builder, "--", model], [model]),
            ("blender_measure.py", [blender, "-b", "-P", os.path.join(HERE, "blender_measure.py"), "--", model,
                                    "--out", os.path.join(folder, "measure.json")], [os.path.join(folder, "measure.json")]),
            ("blender_turnaround.py", [blender, "-b", "-P", os.path.join(HERE, "blender_turnaround.py"), "--", model,
                                       os.path.join(folder, "turn"), "--size", "200"], [os.path.join(folder, "turn", "*.png")]),
            ("blender_clip_frames.py", [blender, "-b", "-P", os.path.join(HERE, "blender_clip_frames.py"), "--", model,
                                        os.path.join(folder, "clip"), "--clip", "nod", "--step", "0.25", "--size", "200"],
             [os.path.join(folder, "clip", "*.png")]),
        ]
        for name, command, expected in steps:
            try:
                done = subprocess.run(command, capture_output=True, text=True, timeout=300)
                output, code = (done.stdout or "") + (done.stderr or ""), done.returncode
            except (OSError, subprocess.SubprocessError) as error:
                output, code = str(error), 1
            produced = all(glob.glob(pattern) for pattern in expected)
            ok = code == 0 and produced
            results.append({"step": name, "ok": ok, "detail": "" if ok else last_error(output)})
            if not ok and name == "build a test model":
                break
    return results


def find_unity():
    system = platform.system()
    if system == "Windows":
        pattern = os.path.join(os.environ.get("ProgramFiles", ""), "Unity", "Hub", "Editor", "*")
    elif system == "Darwin":
        pattern = "/Applications/Unity/Hub/Editor/*"
    else:
        pattern = os.path.expanduser("~/Unity/Hub/Editor/*")
    return sorted(os.path.basename(path) for path in glob.glob(pattern) if os.path.isdir(path))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--test-blender", action="store_true",
                        help="run the three Blender scripts on a tiny model; takes under a minute")
    args = parser.parse_args()

    blenders = find_blenders()
    best = blenders[0] if blenders else None
    try:
        import PIL
        pillow = PIL.__version__
    except ImportError:
        pillow = None
    godot = shutil.which("godot") or shutil.which("godot4")
    node = shutil.which("node")

    problems = []
    if not best:
        problems.append("Blender was not found. It is required and free: https://www.blender.org/download/")
    elif best["_v"][:2] < BLENDER_OLDEST:
        problems.append(f"Blender {best['version']} is older than {BLENDER_OLDEST[0]}.{BLENDER_OLDEST[1]}, the oldest version these scripts support. "
                        "Update to the current release, whatever it is today, not to a particular old one: https://www.blender.org/download/")
    if sys.version_info[:2] < PYTHON_OLDEST:
        problems.append(f"Python {platform.python_version()} is older than {PYTHON_OLDEST[0]}.{PYTHON_OLDEST[1]}.")
    if not pillow:
        problems.append("Pillow is missing. The review sheets need it: pip install pillow")

    notes = []
    tests = []
    if args.test_blender and best and best["_v"][:2] >= BLENDER_OLDEST:
        tests = test_blender(best["path"])
        if not all(step["ok"] for step in tests):
            good = " and ".join(f"{a}.{b}" for a, b in BLENDER_KNOWN_GOOD)
            problems.append(f"The scripts do not run on Blender {best['version']} as they are. They are known to run on {good}. "
                            "Either use one of those, or fix the script for this version (the failing step and its error are above).")

    report = {
        "system": f"{platform.system()} {platform.release()}",
        "python": platform.python_version(),
        "pillow": pillow,
        "blender": {"use": best and best["path"], "version": best and best["version"],
                    "all": [{"path": b["path"], "version": b["version"]} for b in blenders],
                    "oldest_supported": f"{BLENDER_OLDEST[0]}.{BLENDER_OLDEST[1]}",
                    "known_good": [f"{a}.{b}" for a, b in BLENDER_KNOWN_GOOD],
                    "script_test": tests or None},
        "engines": {"unity_editors": find_unity(), "godot": godot,
                    "node": node and (version_tuple(run([node, "--version"])) and run([node, "--version"]).strip())},
        "problems": problems,
        "notes": notes,
    }

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"System   {report['system']}")
        print(f"Python   {report['python']}")
        print(f"Pillow   {pillow or 'MISSING'}")
        if best:
            print(f"Blender  {best['version']}  {best['path']}")
            for other in blenders[1:]:
                print(f"         {other['version']}  {other['path']}  (also installed)")
        else:
            print("Blender  MISSING")
        unity = report["engines"]["unity_editors"]
        print(f"Unity    {', '.join(unity) if unity else 'no editor found in Unity Hub'}")
        print(f"Godot    {godot or 'not on the PATH'}")
        print(f"Node     {report['engines']['node'] or 'not on the PATH'}")
        print("\nNot checked: the 3D generator, the image generator and their connections to the chat. Ask the person.")
        if tests:
            print(f"\nBlender script test on {best['version']}:")
            for step in tests:
                print(f"  {'ok  ' if step['ok'] else 'FAIL'}  {step['step']}" + (f"  ->  {step['detail']}" if step["detail"] else ""))
        for line in notes:
            print(f"\nNote: {line}")
        if problems:
            print("\nTo fix before starting:")
            for line in problems:
                print(f"  - {line}")
        else:
            print("\nNothing required is missing.")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
