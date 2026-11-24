# rlg/isaacsim -- NVIDIA Isaac Sim + a self-contained pip + rlg_tools.
# Use directly for plain Isaac Sim (Omniverse / USD / ROS-bridge) projects, or as the base of docker/isaaclab.
#
# build (repo root):  docker build -f docker/isaacsim/Dockerfile -t rlg/isaacsim:5.1.0 .
#   other version:    --build-arg ISAACSIM_VERSION=5.0.0 -t rlg/isaacsim:5.0.0
# Host driver: NVIDIA 580.x for Isaac Sim 5.1 (595.x branch reported to crash on Blackwell cards).
#
# Not built/run by the author (no Docker/GPU available while drafting).
ARG ISAACSIM_VERSION=5.1.0
FROM nvcr.io/nvidia/isaac-sim:${ISAACSIM_VERSION}
ARG ISAACSIM_VERSION
LABEL org.opencontainers.image.title="rlg/isaacsim" \
      org.opencontainers.image.licenses="BSD-3-Clause (rlg_tools); NVIDIA Isaac Sim license terms apply to the base image" \
      rlg.isaacsim.version="${ISAACSIM_VERSION}"

USER root
ENV ACCEPT_EULA=Y PRIVACY_CONSENT=Y DEBIAN_FRONTEND=noninteractive TERM=xterm \
    ISAACSIM_PATH=/isaac-sim RLG_PY=/isaac-sim/python.sh
RUN apt-get update && apt-get install -y --no-install-recommends git curl cmake build-essential \
    && rm -rf /var/lib/apt/lists/*

# Isaac Sim symlinks pip's vendored 'packaging' into its prebundle; replace pip with a
# self-contained copy so later upgrades of 'packaging' can't break it.
RUN rm -rf ${ISAACSIM_PATH}/kit/python/lib/python3.11/site-packages/pip* \
    && curl -sSL https://bootstrap.pypa.io/get-pip.py -o /tmp/get-pip.py \
    && ${ISAACSIM_PATH}/kit/python/bin/python3 /tmp/get-pip.py "pip==24.3.1" \
    && rm /tmp/get-pip.py

# rlg_tools (editable; bind-mount a checkout over /opt/rlg_tools to develop it)
COPY setup.py /opt/rlg_tools/setup.py
COPY src /opt/rlg_tools/src
RUN ${RLG_PY} -m pip install --no-cache-dir --no-deps -e /opt/rlg_tools

ENTRYPOINT ["/bin/bash"]
