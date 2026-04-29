.PHONY: style-check type-check test portal-format-check portal-lint-check

ALL: style-check type-check test portal-format-check portal-lint-check

style-check:

	poetry run ruff format src test alembic infra/k8s/app infra/k8s/util infra/k8s/main.py
	poetry run ruff check --unsafe-fixes --fix src test alembic

latest-portal-dependencies:
	cd src/service/portal && yarn install

build-manifests:
	cd infra/k8s && poetry run python main.py

apply-manifests:
	kubectl apply -f infra/k8s/k8s-manifest/**

type-check:
	poetry run pyright --level error src alembic infra/k8s/app infra/k8s/util infra/k8s/main.py

watch-type-check:
	poetry run pyright  --level error --watch src alembic

test:
	poetry run pytest -m "not online and not slow" .

test-all:
	poetry run pytest .

portal-format-check:
	make latest-portal-dependencies && cd src/service/portal && yarn format --check

portal-lint-check:
	make latest-portal-dependencies && cd src/service/portal && yarn lint && cd ../../..

build-portal:
	rm -rf src/service/portal/node_modules && MODE=prod docker buildx build --platform linux/amd64 -t europe-west1-docker.pkg.dev/beenition/beenition/portal:latest -f src/service/portal/Dockerfile src/service/portal/

push-portal:
	docker push europe-west1-docker.pkg.dev/beenition/beenition/portal:latest

build-api:
	rm -rf src/service/portal/node_modules && docker buildx build --platform linux/amd64 -t europe-west1-docker.pkg.dev/beenition/beenition/main:latest .

push-api:
	docker push europe-west1-docker.pkg.dev/beenition/beenition/main:latest

build-push-deploy:
	((make build-api & make build-portal) && ( make push-api && make push-portal)) && make build-manifests && make apply-manifests

run-tests: test
run-type-and-style: type-check style-check