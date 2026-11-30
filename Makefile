.PHONY: test help
help:
	python scripts/run_pipeline.py --help
test:
	python -m unittest discover -s tests -v

