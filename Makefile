CRAPI_DIR ?= $(HOME)/secureloop-targets/crAPI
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

.PHONY: check-tools trivy-db
check-tools:
	bash scripts/check-tools.sh

# Use anonymous access for the public DB without changing Desktop credentials.
trivy-db:
	@set -e; config=$$(mktemp -d); trap 'rmdir "$$config"' EXIT; \
	DOCKER_CONFIG="$$config" trivy image --download-db-only --timeout 20m

.PHONY: check-sources
check-sources:
	python3 scripts/check-sources.py

.PHONY: zap-demo
zap-demo:
	bash scripts/zap-demo.sh

.PHONY: report-demo
report-demo:
	python3 scripts/report-demo.py

.PHONY: report
report:
	python3 -m secureloop report --baseline config/reporting/day7-baseline.json --current config/reporting/day7-current.json --register reports/findings.csv --links config/reporting/review-links.csv --output reports/raw/day7/comparison.md
