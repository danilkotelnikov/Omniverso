# Omniverso — container Makefile.
#
# This Makefile is a single entry point for the four things a caller
# ever wants to do with the documentation container:
#
#   make validate   # static checks (safe, no privilege)
#   make build      # build via apptainer OR docker (needs root/daemon)
#   make test       # run the container's %test section
#   make verify     # end-to-end: build if needed, then run test
#   make shell      # interactive shell inside the container
#
# The BUILD_BACKEND variable picks apptainer (default) or docker.
# Both backends require host privilege and are therefore refused from
# inside the Claude Science sandbox. `make validate` is the ONLY target
# that runs in-sandbox and is exactly what the harness invokes.

.PHONY: validate build build-apptainer build-docker test verify shell clean help

REPO_ROOT := $(shell git rev-parse --show-toplevel 2>/dev/null || pwd)
CONT_DIR  := $(REPO_ROOT)/tooling/container

IMAGE_TAG      ?= 11.0.0
DOCKER_IMAGE   ?= omniverso/docs:$(IMAGE_TAG)
APPT_SIF       ?= $(CONT_DIR)/omniverso-docs-$(IMAGE_TAG).sif
BUILD_BACKEND  ?= apptainer

PYTHON ?= /usr/bin/python3

help:
	@echo "Targets:"
	@echo "  validate         static spec validation (in-sandbox safe)"
	@echo "  build            build image via \$$BUILD_BACKEND (=$(BUILD_BACKEND))"
	@echo "  test             run the container's built-in test section"
	@echo "  verify           build if missing, then test"
	@echo "  shell            interactive shell in the container"
	@echo "  clean            remove built .sif / dangling docker layers"

validate:
	@$(PYTHON) $(CONT_DIR)/validate_specs.py --def $(CONT_DIR)/omniverso-docs.def \
	    --containerfile $(CONT_DIR)/Containerfile \
	    --requirements $(CONT_DIR)/requirements-docs.txt

build:
	@if [ "$(BUILD_BACKEND)" = "docker" ]; then \
	    $(MAKE) build-docker; \
	else \
	    $(MAKE) build-apptainer; \
	fi

build-apptainer:
	@echo ">>> building $(APPT_SIF)"
	@echo ">>> requires apptainer >= 1.3 and root or --fakeroot"
	sudo apptainer build $(APPT_SIF) $(CONT_DIR)/omniverso-docs.def

build-docker:
	@echo ">>> building $(DOCKER_IMAGE)"
	@echo ">>> requires access to docker.sock"
	cd $(CONT_DIR) && docker build -t $(DOCKER_IMAGE) -f Containerfile .

test:
	@if [ "$(BUILD_BACKEND)" = "docker" ]; then \
	    docker run --rm $(DOCKER_IMAGE) bash -lc '                       \
	        python3 -c "import matplotlib, numpy, scipy, PIL, pypdf, yaml, seaborn"; \
	        which gs; which convert; which inkscape'; \
	else \
	    apptainer test $(APPT_SIF); \
	fi

verify:
	@if [ "$(BUILD_BACKEND)" = "apptainer" ] && [ ! -f $(APPT_SIF) ]; then \
	    $(MAKE) build; \
	fi
	@$(MAKE) test

shell:
	@if [ "$(BUILD_BACKEND)" = "docker" ]; then \
	    docker run --rm -it -v $(REPO_ROOT):/work -w /work $(DOCKER_IMAGE) bash; \
	else \
	    apptainer shell -B $(REPO_ROOT):/work $(APPT_SIF); \
	fi

clean:
	@rm -f $(APPT_SIF)
	@if command -v docker >/dev/null 2>&1; then docker image prune -f >/dev/null; fi
