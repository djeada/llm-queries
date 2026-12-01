SHELL := /bin/bash

.PHONY: help check

help:
	@echo "blender-mcp-small-models targets:"
	@echo "  make check  Compile the scripts, syntax-check the shell scripts, validate stored results"

check:
	python3 -m py_compile scripts/*.py
	bash -n scripts/*.sh
	python3 scripts/check_results.py
