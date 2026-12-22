python.envdir = $(CURDIR)/env
python.version ?= 3.14
python = python$(python.version)
python.pip = $(python.envdir)/bin/pip
ifneq ($(wildcard $(python.envdir)/bin/python),)
python = $(python.envdir)/bin/python
endif
DOCKER_REPO ?= cochise/python-oauthx
VERSION = 1.0.0a1


env:
	@$(python) -m venv $(python.envdir)
	@$(python.pip) install -e 'src/models[develop]'


dist/html:
	@$(python.envdir)/bin/sphinx-build -M dirhtml docs dist/html


docker-push:
	@docker build --platform linux/amd64,linux/arm64 -t  $(DOCKER_REPO):$(VERSION) . && docker push $(DOCKER_REPO):$(VERSION)
	@docker build --platform linux/amd64,linux/arm64 -t $(DOCKER_REPO):mainline . && docker push $(DOCKER_REPO):mainline


docker-push-stable:
	@docker build --platform linux/amd64,linux/arm64 -t $(DOCKER_REPO):stable . && docker push $(DOCKER_REPO):stable