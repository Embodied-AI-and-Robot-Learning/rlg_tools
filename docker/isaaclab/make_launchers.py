# SPDX-License-Identifier: BSD-3-Clause
"""Copy Isaac Lab's rsl-rl train/play scripts and add one hook: modules listed in $RLG_IMPORT (comma separated) are
imported right after ``import isaaclab_tasks`` -- i.e. after the simulator has started -- so project tasks register.

usage: python make_launchers.py <IsaacLab checkout> <output dir>
"""
import pathlib
import sys

root, out = (pathlib.Path(a) for a in sys.argv[1:3])
src = root / "scripts" / "reinforcement_learning" / "rsl_rl"
out.mkdir(parents=True, exist_ok=True)

MARK = "import isaaclab_tasks  # noqa: F401\n"
HOOK = (
    MARK
    + "import importlib\nimport os\n\n"
    + 'for _m in filter(None, os.environ.get("RLG_IMPORT", "").split(",")):\n'
    + "    importlib.import_module(_m.strip())  # rlg_tools: register project tasks\n"
)
for name in ("train", "play", "cli_args"):
    text = (src / f"{name}.py").read_text()
    if name != "cli_args":
        assert MARK in text, f"{name}.py changed upstream; adjust make_launchers.py"
        text = text.replace(MARK, HOOK, 1)
    (out / f"{name}.py").write_text(text)
print(f"launchers written to {out}")
