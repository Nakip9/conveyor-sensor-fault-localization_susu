# Cross-platform alternative without make: see README, section "Reproduce".
PY ?= python

test:            ## fast tests (seconds)
	$(PY) -m pytest -m "not slow"

test-all:        ## all tests (a few minutes)
	$(PY) -m pytest

reproduce:       ## baseline numbers -> results/results.json, then 57 checks against the paper
	$(PY) src/export_results.py
	$(PY) src/reproduce_paper.py

allphase:        ## S2: all-phase sweep (about 1 minute) -> results/allphase_*.csv/json
	$(PY) src/allphase.py

oracle:          ## S3: oracle diagnoser, ideal model (about 5 minutes)
	$(PY) src/oracle.py

noise:           ## S4: noise study (see docs/decisions_log.md section 12; several minutes)
	$(PY) src/noise_run.py

.PHONY: test test-all reproduce allphase oracle noise
