.PHONY: test check demo

PYTHON ?= python3

test:
	PYTHONPATH=src $(PYTHON) -m unittest discover -s tests -v

check: test
	$(PYTHON) -m compileall -q src tests examples

demo:
	PYTHONPATH=src $(PYTHON) -m mycelial_network demo
