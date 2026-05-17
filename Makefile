.PHONY: install lint test eval cli api ui docker-build

install:
	python -m pip install --upgrade pip
	pip install -e ".[dev,ui]"

lint:
	ruff check .

test:
	pytest

eval:
	python -m app.cli eval

cli:
	python -m app.cli ask "What documents are required for a UK master's application?" --no-llm

api:
	uvicorn app.api:app --reload

ui:
	streamlit run app/streamlit_app.py

docker-build:
	docker build -t study-abroad-rag-assistant .
