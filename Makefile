.PHONY: dev build run test

IMAGE_NAME ?= adk-tw-wateroff
PORT ?= 8000

# Local dev (Web UI)
dev:
	python -m venv .venv
	. .venv/bin/activate && pip install -r requirements.txt
	. .venv/bin/activate && adk web . --reload_agents --port $(PORT)

# Docker
build:
	docker build -t $(IMAGE_NAME) .

run:
	docker run --rm -it \
		-p $(PORT):8000 \
		--env-file .env \
		$(IMAGE_NAME)

test:
	python -m venv .venv
	. .venv/bin/activate && pip install -r requirements.txt
	. .venv/bin/activate && python -m tw_wateroff.main --summary --hours 48
