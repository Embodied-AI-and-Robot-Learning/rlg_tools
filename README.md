# rlg_tools

This repo is an attempt to concentrate the tools that facilitate our work.
In particular the setup of the environments to run and develop.

Currently included:

Infrastructure for our Isaac Gym / Isaac Sim / Isaac Lab projects: **generic Docker environments**,
**launchers**,
a **project template**, and small helpers used across projects. Projects live in their own repos (e.g. `vinl_locomotion`, `vinl_navigation`) and depend on this one; see `docs/ARCHITECTURE.md`.

> Status: draft. Nothing here has been built or run (written without Docker or GPU). Static checks only: python
> compiles, the launcher hook was applied to Isaac Lab v2.3.1's real scripts, the spec validator was exercised.

## Images
| image | build | notes |
|---|---|---|
| `rlg/isaacsim:5.1.0` | `make isaacsim` | Isaac Sim + rlg_tools |
| `rlg/isaaclab:5.1.0-2.3.1` | `make isaaclab` | + Isaac Lab v2.3.1, rsl-rl-lib 3.0.1, `rlg-train`, `rlg-play`, Aliengo assets |
| `rlg/isaacgym:preview4` | `make isaacgym` | legacy; needs `third_party/IsaacGym_Preview_4_Package.tar.gz`; **not for RTX 50xx** |

Host: NVIDIA driver 580.x for Isaac Sim 5.1 (the 595.x branch is reported to crash it on Blackwell cards), Docker +
NVIDIA Container Toolkit. RTX 5070 (Blackwell): use the Isaac Sim / Isaac Lab images.

Build options (`--build-arg`): `ISAACSIM_VERSION`, `ISAACLAB_REF`, `WITH_ALIENGO_ASSETS=0|1` (default 1; the source
repo has no license, set 0 if unsure), `ALIENGO_ASSETS_REF`.

## Getting started

### Host (once)
```bash
nvidia-smi                                   # driver should be 580.x for Isaac Sim 5.1 (595.x is reported to crash on Blackwell)
docker --version
docker run --rm --gpus all ubuntu nvidia-smi # confirms the NVIDIA Container Toolkit works
```
If the last command fails, install nvidia-container-toolkit, then run sudo nvidia-ctk runtime configure --runtime=docker && sudo systemctl restart docker

### Getting nvidia isaac-lab
log in to nvidia's registry
```bash
docker login nvcr.io
# Username: $oauthtoken
# Password: <your NGC API key>   (create it at https://ngc.nvidia.com -> Setup -> API Keys)
```

make tools runnable by putting them in the path
```bash
chmod +x bin/* docker/isaaclab/rlg-*          # the zip may drop executable bits
export PATH="$PWD/bin:$PATH"
```
Build the images (slow: large pull plus Isaac Lab install)

```bash
make isaaclab
docker images | grep rlg
```

Open a shell in the container

```bash
rlg-run                                       # GPU, shader caches and the current directory mounted
```
The first Isaac Sim start takes several minutes while it compiles shaders. The shaders are cached in ~/.cache/rlg/isaacsim, so later starts are much faster.

Run a demo scene
Headless first, to confirm the install works. Isaac Lab is at /opt/IsaacLab:
```bash
/isaac-sim/python.sh /opt/IsaacLab/scripts/tutorials/00_sim/create_empty.py --headless
```

Quit it with Ctrl+C.

Seeing something (needs a display). Exit the container, then restart it with X11 forwarding:
ON the HOST
```bash
xhost +local:docker                           # on the host
rlg-run -e DISPLAY=$DISPLAY -m /tmp/.X11-unix:/tmp/.X11-unix
```
Inside the container:
```bash
/isaac-sim/python.sh /opt/IsaacLab/scripts/demos/quadrupeds.py
```
This opens a window with several quadruped robots. On a remote machine without a display, use one of Isaac Sim's streaming options instead. I haven't written those into the images.




## Use in a project
```bash
bin/rlg-new-project my_project ..          # skeleton from templates/project (Dockerfile, setup.py, tasks/, Makefile)
cd ../my_project && make build && make run  # or: rlg-run -i my_project
rlg-train --task Isaac-...-v0 --headless    # inside the container; $RLG_IMPORT registers the project's tasks
```
`bin/rlg-run` mounts the current directory at `/workspace/<name>`, adds Isaac Sim caches, GPU and passes `RLG_*` /
`VINL_*` environment variables; `-m ../sibling:/workspace/sibling` mounts a sibling repo over its in-image install for
live editing.

## Python helpers (`import rlg_tools.<module>` inside the containers)
| module | purpose |
|---|---|
| `rlg_tools.rsl_rl` | `register_policy` (custom rsl-rl 3.0.x policy classes), `PartialLoadMixin` (warm start from a partly matching checkpoint) |
| `rlg_tools.envs` | `PositiveRewardEnv` (legged_gym's `only_positive_rewards`) |
| `rlg_tools.policy_io` | export / validate the policy **contract** (`policy.pt` + `policy_spec.yaml`) between low- and high-level projects |
| `rlg_tools.robots.aliengo` | Aliengo `ArticulationCfg` presets (`ALIENGO_SIM2REAL_CFG`, `ALIENGO_LEGGED_GYM_CFG`); env vars `RLG_ALIENGO_RESOURCES`, `RLG_ASSET_SOURCE=urdf\|usd` |

## Layout
```
docker/{isaacsim,isaaclab,isaacgym}/   Dockerfiles (+ per-Dockerfile .dockerignore); isaaclab also: make_launchers.py, rlg-train, rlg-play
bin/rlg-run, bin/rlg-new-project       host helpers
templates/project/                     skeleton for new projects
src/rlg_tools/                         python helpers
docs/ARCHITECTURE.md, docs/PORTING_ISAACGYM_TO_ISAACLAB.md
third_party/                           IsaacGym tarball goes here (git-ignored)
```

## Adding a tool
Put it here if two projects need it. Keep it dependency-free at import time (torch / Isaac Lab are imported inside the
submodules that need them) and add a line to the table above.

## License
BSD 3-Clause (`LICENSE`; replace `<COPYRIGHT HOLDER>` first). Third-party notices: `NOTICE`, `licenses/`.
Isaac Sim / Isaac Gym stay under NVIDIA's terms; the Aliengo asset repo has no license file.
