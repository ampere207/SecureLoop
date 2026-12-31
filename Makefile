CRAPI_DIR ?= $(HOME)/security-home-lab/crapi/crAPI-main
juice = docker compose -p secureloop-juice -f lab/juice-shop/compose.yml
crapi = docker compose -p secureloop-crapi -f "$(CRAPI_DIR)/deploy/docker/docker-compose.yml" -f lab/crapi/compose.override.yml

.PHONY: setup juice-shop crapi shutdown
setup:
	docker version --format '{{.Server.Version}}'
	docker compose version
	$(juice) config -q
	$(crapi) config -q

juice-shop:
	$(juice) up -d

crapi:
	$(crapi) up -d --no-build

shutdown:
	$(juice) down
	$(crapi) down
