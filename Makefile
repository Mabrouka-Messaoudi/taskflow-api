install:
	pip install -r requirements-dev.txt

lint:
	ruff check . && ruff format --check .

format:
	ruff check --fix . && ruff format .

test:
	pytest --cov --cov-report=term-missing

run:
	uvicorn app.main:app --reload
