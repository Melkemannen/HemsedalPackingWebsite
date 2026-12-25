"""Entry point — regenerates the whole scene from factory settings.

Usage:
  npm run build:scene          (from websitehemsedal/ — also optimizes the .glb)
  Blender --background --python-exit-code 1 --python scripts/build_all.py

Runs every existing stage module (terrain, landmarks, props) in ONE session,
then saves the .blend and exports the raw .glb. Each stage builds its geometry
from code — nothing is ever loaded from a previous .blend (self-contained).
"""

import importlib
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPT_DIR)

from lib import export_utils, scene_utils  # noqa: E402

STAGES = ["terrain", "landmarks", "props"]


def main() -> int:
    scene_utils.reset_scene()
    built = []
    for name in STAGES:
        if not os.path.exists(os.path.join(SCRIPT_DIR, name + ".py")):
            print(f"Stage '{name}' not found — skipping")
            continue
        module = importlib.import_module(name)
        print(f"--- Building stage: {name} ---")
        module.build()
        built.append(name)
    if not built:
        print("ERROR: no stage scripts found. Add terrain.py etc. to scripts/")
        return 1
    scene_utils.print_scene_stats()
    export_utils.save_blend()
    export_utils.export_raw_glb()
    print(f"Build complete: {', '.join(built)}")
    return 0


if __name__ == "__main__":
    code = main()
    if code != 0:
        # Raising (not sys.exit) guarantees a non-zero process exit code
        # when Blender runs with --python-exit-code 1.
        raise RuntimeError(f"build_all failed with code {code}")
