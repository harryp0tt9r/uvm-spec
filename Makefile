.PHONY: test lint run clean

test:
	PYTHONPATH=src python3 -m pytest

lint:
	python3 -m flake8 src tests

run:
	./run.sh examples/specification.csv build/program.bin --test

clean:
	rm -rf build .pytest_cache
	find src tests -type d -name __pycache__ -prune -exec rm -rf {} +
