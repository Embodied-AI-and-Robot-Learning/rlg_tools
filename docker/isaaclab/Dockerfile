# rlg/isaaclab -- Isaac Lab on top of rlg/isaacsim, with the pinned rsl-rl learning stack, generic launchers
# (rlg-train / rlg-play) and, optionally, the Aliengo robot assets.
# Extends the "reflex" Dockerfile; the Isaac Lab + pinned-stack blocks are unchanged from it.
#
# build (repo root):  docker build -f docker/isaacsim/Dockerfile -t rlg/isaacsim:5.1.0 .
#                     docker build -f docker/isaaclab/Dockerfile -t rlg/isaaclab:5.1.0-2.3.1 .
#
# Projects derive from this image:  FROM rlg/isaaclab:5.1.0-2.3.1   (see templates/project/Dockerfile)
# and register their tasks by setting  ENV RLG_IMPORT=<python_module>[,<module>...]  -- rlg-train / rlg-play import
# those modules after the simulator has started, so no per-project train.py is needed.
ARG BASE=rlg/isaacsim:5.1.0
FROM ${BASE}
ARG ISAACLAB_REF=v2.3.1
LABEL org.opencontainers.image.title="rlg/isaaclab" rlg.isaaclab.ref="${ISAACLAB_REF}"

USER root
ENV ISAACLAB_PATH=/opt/IsaacLab ISAACLAB_PY=/isaac-sim/python.sh

# Isaac Lab
RUN git clone --depth 1 --branch ${ISAACLAB_REF} https://github.com/isaac-sim/IsaacLab.git ${ISAACLAB_PATH} \
    && ln -sf ${ISAACSIM_PATH} ${ISAACLAB_PATH}/_isaac_sim \
    && ${ISAACLAB_PY} -m pip install --no-cache-dir --no-build-isolation flatdict==4.0.1 \
    && cd ${ISAACLAB_PATH} && ./isaaclab.sh --install rsl_rl
# flatdict (an Isaac Lab dependency) only builds with a setuptools that still has pkg_resources; building it
# against Isaac Sim's bundled setuptools avoids a silent failure of the isaaclab core install.

# pinned learning stack + small extras
RUN ${ISAACLAB_PY} -m pip install --no-cache-dir rsl-rl-lib==3.0.1 tensordict==0.12.0 numpy==1.26.4 \
    hydra-core==1.3.2 onnx==1.21.0 toml joblib scipy matplotlib "imageio[ffmpeg]" onnxscript psutil wandb \
    tensorboard opencv-python-headless lcm
# NOTE: tensordict is a compiled package that is normally released against one specific torch version. If
# `import tensordict` warns about a torch mismatch, pin the release that matches torch 2.7.0 (0.9.x).

# Optional shared robot assets (Aliengo URDF / meshes / USD) from the student repo (no LICENSE file published there!)
ARG WITH_ALIENGO_ASSETS=1
ARG ALIENGO_ASSETS_REPO=https://github.com/XMebius/isaaclab_sim_to_real.git
ARG ALIENGO_ASSETS_REF=c0c1ab503c952667929080cb12e33d0c983e984c
RUN if [ "${WITH_ALIENGO_ASSETS}" = "1" ]; then \
        git clone ${ALIENGO_ASSETS_REPO} /opt/rlg/third_party/aliengo_assets \
        && git -C /opt/rlg/third_party/aliengo_assets checkout ${ALIENGO_ASSETS_REF}; \
    fi
ENV RLG_ALIENGO_RESOURCES=/opt/rlg/third_party/aliengo_assets/resources RLG_ASSET_SOURCE=urdf RLG_IMPORT=""

# generic launchers: Isaac Lab's own rsl-rl train/play scripts + a hook that imports $RLG_IMPORT after app start
COPY docker/isaaclab/make_launchers.py /opt/rlg/make_launchers.py
RUN ${ISAACLAB_PY} /opt/rlg/make_launchers.py ${ISAACLAB_PATH} /opt/rlg/scripts
COPY docker/isaaclab/rlg-train docker/isaaclab/rlg-play /usr/local/bin/
RUN chmod +x /usr/local/bin/rlg-train /usr/local/bin/rlg-play \
    && ${ISAACLAB_PY} -m pip show isaaclab isaaclab_rl isaaclab_tasks rsl-rl-lib rlg_tools > /dev/null
# (the last line fails the build if any core package is missing -- isaaclab.sh does not propagate install errors)

ENTRYPOINT ["/bin/bash"]
