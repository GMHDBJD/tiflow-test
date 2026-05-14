.PHONY: smoke test doctor clean

PYTHON ?= python3
SCENARIO ?= scenarios/ng_console_cluster_dm_first.yaml

smoke:
	PYTHONPATH=src $(PYTHON) -m tiflow_dm_case_runner run $(SCENARIO) --mode mock --max-steps 1 --report reports/first-case.json

test:
	PYTHONPATH=src $(PYTHON) -m unittest discover -s tests -v

doctor:
	PYTHONPATH=src $(PYTHON) -m tiflow_dm_case_runner doctor --tiflow-root $${TIFLOW_ROOT:-$$HOME/code/tiflow}

clean:
	rm -rf reports .pytest_cache .mypy_cache .ruff_cache build dist *.egg-info
