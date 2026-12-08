PY ?= python3

.PHONY: test run
test:
	$(PY) -m unittest discover -s tests -v

run:
	$(PY) src/main.py
