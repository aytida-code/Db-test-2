.PHONY: install run seed test docker-up docker-down

install:
	python3 -m venv .venv
	. .venv/bin/activate && pip install -r requirements.txt

run:
	chmod +x ./start.sh && PORT=51861 bash ./start.sh

seed:
	. .venv/bin/activate && python seed.py

test:
	. .venv/bin/activate && pytest tests/ -v

docker-up:
	docker compose up --build

docker-down:
	docker compose down
