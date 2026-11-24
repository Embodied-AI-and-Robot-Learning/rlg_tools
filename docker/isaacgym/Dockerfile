# rlg/isaacgym -- generic legacy Isaac Gym Preview 4 environment (Python 3.8, PyTorch 1.13, CUDA 11.8).
# For reproducing Isaac-Gym-based papers / as the *source* side while porting projects to Isaac Lab.
#
#   !! Does NOT run on RTX 50xx (Blackwell, sm_120): Isaac Gym's closed-source libPhysXGpu lacks sm_120 kernels.
#   !! Use it on RTX 20/30/40 or A-series GPUs.
#
# Isaac Gym needs an NVIDIA developer login to download. Put the tarball at
#     third_party/IsaacGym_Preview_4_Package.tar.gz        (git-ignored)
# build (repo root):  docker build -f docker/isaacgym/Dockerfile -t rlg/isaacgym:preview4 .
# Project-specific code (legged_gym, rsl_rl forks, ...) is added by the project's own Dockerfile.
#
# Not built/run by the author (no Docker/GPU available while drafting).
FROM nvidia/cuda:11.8.0-cudnn8-devel-ubuntu20.04
LABEL org.opencontainers.image.title="rlg/isaacgym" \
      org.opencontainers.image.licenses="BSD-3-Clause (rlg_tools); NVIDIA Isaac Gym license terms apply"

ENV DEBIAN_FRONTEND=noninteractive NVIDIA_VISIBLE_DEVICES=all NVIDIA_DRIVER_CAPABILITIES=all PIP_NO_CACHE_DIR=1

RUN apt-get update && apt-get install -y --no-install-recommends \
        python3.8 python3.8-dev python3-pip python-is-python3 \
        git curl ca-certificates build-essential cmake ffmpeg \
        libgl1 libglu1-mesa libegl1 libxext6 libx11-6 libxi6 libxrandr2 \
        libxinerama1 libxcursor1 libxxf86vm1 libvulkan1 mesa-vulkan-drivers vulkan-tools \
    && rm -rf /var/lib/apt/lists/*

# NVIDIA Vulkan/EGL ICDs (the container toolkit injects the driver libs when capabilities include "graphics";
# needed for camera sensors).
RUN mkdir -p /usr/share/vulkan/icd.d /usr/share/glvnd/egl_vendor.d \
    && printf '{"file_format_version":"1.0.0","ICD":{"library_path":"libGLX_nvidia.so.0","api_version":"1.3.0"}}\n' \
         > /usr/share/vulkan/icd.d/nvidia_icd.json \
    && printf '{"file_format_version":"1.0.0","ICD":{"library_path":"libEGL_nvidia.so.0"}}\n' \
         > /usr/share/glvnd/egl_vendor.d/10_nvidia.json

# numpy must stay < 1.24 (isaacgym uses the removed alias np.float)
RUN python -m pip install --upgrade "pip<24.1" "setuptools<66" wheel \
    && python -m pip install torch==1.13.1+cu117 torchvision==0.14.1+cu117 \
         --extra-index-url https://download.pytorch.org/whl/cu117 \
    && python -m pip install "numpy==1.23.5" "matplotlib<3.8" tensorboard opencv-python-headless \
         pyyaml imageio

WORKDIR /workspace
COPY third_party/IsaacGym_Preview_4_Package.tar.gz /tmp/isaacgym.tar.gz
RUN tar -xzf /tmp/isaacgym.tar.gz -C /workspace && rm /tmp/isaacgym.tar.gz \
    && python -m pip install -e /workspace/isaacgym/python
ENV LD_LIBRARY_PATH=/usr/local/lib/python3.8/dist-packages/torch/lib:${LD_LIBRARY_PATH}

COPY setup.py /opt/rlg_tools/setup.py
COPY src /opt/rlg_tools/src
RUN python -m pip install --no-deps -e /opt/rlg_tools

# import check at build time (isaacgym must be imported before torch)
RUN python -c "import isaacgym, torch; print('isaacgym OK, torch', torch.__version__)"
CMD ["/bin/bash"]
