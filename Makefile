ISAACSIM_VERSION ?= 5.1.0
ISAACLAB_REF     ?= v2.3.1
.PHONY: isaacsim isaaclab isaacgym all
isaacsim:
	docker build -f docker/isaacsim/Dockerfile --build-arg ISAACSIM_VERSION=$(ISAACSIM_VERSION) \
	  -t rlg/isaacsim:$(ISAACSIM_VERSION) .
isaaclab: isaacsim
	docker build -f docker/isaaclab/Dockerfile --build-arg BASE=rlg/isaacsim:$(ISAACSIM_VERSION) \
	  --build-arg ISAACLAB_REF=$(ISAACLAB_REF) -t rlg/isaaclab:$(ISAACSIM_VERSION)-$(ISAACLAB_REF:v%=%) .
isaacgym:     # needs third_party/IsaacGym_Preview_4_Package.tar.gz
	docker build -f docker/isaacgym/Dockerfile -t rlg/isaacgym:preview4 .
all: isaaclab
