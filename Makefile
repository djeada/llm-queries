SHELL := /bin/bash

.PHONY: help check check-content check-evals check-projects check-links check-changed-links generate freshness

# Base ref for check-changed-links (the branch a pull request targets).
BASE ?= origin/main

help:
	@echo "llm-queries maintenance targets:"
	@echo "  make check           Run repository, eval-runner, and project checks"
	@echo "  make generate        Refresh blog index, catalog and health report"
	@echo "  make freshness       Enforce review deadlines for current content"
	@echo "  make check-evals     Validate and regression-test executable eval specs"
	@echo "  make check-projects  Run checks for runnable projects"
	@echo "  make check-links     Check every external Markdown link (networked)"
	@echo "  make check-changed-links  Check links only in Markdown changed since BASE (default origin/main)"

check: check-content check-evals check-projects

check-content:
	find scripts tests local_setup_guides -name '*.py' -print0 | xargs -0 -r python3 -m py_compile
	find local_setup_guides -name '*.sh' -print0 | xargs -0 -r -n1 bash -n
	find local_setup_guides -name '*.json' -print0 | xargs -0 -r -n1 python3 -m json.tool > /dev/null
	python3 scripts/repo_check.py

check-evals:
	python3 -m unittest discover -s tests -v
	python3 scripts/run_evals.py evaluations/specs/core.jsonl
	@set -eu; tmp_dir=$$(mktemp -d); trap 'rm -rf "$$tmp_dir"' EXIT; \
	python3 scripts/run_evals.py evaluations/specs/core.jsonl \
		--responses evaluations/fixtures/core-passing-responses.jsonl \
		--label baseline \
		--meta runtime=fixture \
		--output "$$tmp_dir/baseline.json" \
		--min-pass-rate 1; \
	python3 scripts/run_evals.py evaluations/specs/core.jsonl \
		--responses evaluations/fixtures/core-passing-responses.jsonl \
		--label candidate \
		--meta runtime=fixture \
		--output "$$tmp_dir/candidate.json" \
		--min-pass-rate 1; \
	python3 scripts/compare_eval_reports.py \
		"$$tmp_dir/baseline.json" "$$tmp_dir/candidate.json" \
		--require-same-spec

check-projects:
	$(MAKE) -C projects/snake-llm check
	$(MAKE) -C projects/coding-agent-benchmark check
	$(MAKE) -C projects/blender-mcp-small-models check

check-links:
	python3 scripts/check_external_links.py

check-changed-links:
	python3 scripts/check_external_links.py --changed-from $(BASE)

generate:
	python3 scripts/repo_check.py --write-generated

freshness:
	python3 scripts/repo_check.py --strict-freshness
