# Suhba — common workflows. Override the interpreter: make PYTHON=./venv/bin/python test
ifeq ($(OS),Windows_NT)
VENV_PYTHON ?= venv/Scripts/python.exe
PYTHON ?= $(if $(wildcard $(VENV_PYTHON)),$(VENV_PYTHON),$(shell command -v python 2>/dev/null || command -v py 2>/dev/null))
MODEL_COMMAND = $(PYTHON) scripts/download_model.py
else
VENV_PYTHON ?= ./venv/bin/python
PYTHON ?= $(if $(wildcard $(VENV_PYTHON)),$(VENV_PYTHON),$(shell command -v python3 2>/dev/null || command -v python 2>/dev/null))
MODEL_COMMAND = bash download_model.sh
endif
export PYTHONPATH := .

.PHONY: help setup test lint model runtime run demo webui clean

help:
	@echo "Targets:"
	@echo "  setup   create venv + install runtime and test deps"
	@echo "  test    run the offline test suite (no weights needed)"
	@echo "  lint    ruff check"
	@echo "  model   download the GGUF weights"
	@echo "  runtime build the pinned llama.cpp runtime"
	@echo "  run     interactive CLI"
	@echo "  demo    CLI with built-in sample prompts"
	@echo "  webui   install deps, download model, build runtime, launch the web UI"

setup:
	$(PYTHON) -m venv venv
	$(VENV_PYTHON) -m pip install --upgrade pip
	$(VENV_PYTHON) -m pip install -r requirements.txt
	$(VENV_PYTHON) -m pip install -r requirements-test.txt

test:
	$(PYTHON) -m pytest tests/ -q

lint:
	$(PYTHON) -m ruff check src tests scripts

model:
	$(MODEL_COMMAND)

runtime:
	$(PYTHON) scripts/build_runtime.py

run:
	$(PYTHON) -m src.main

demo:
	$(PYTHON) -m src.main --demo

webui:
	@# Always run out of a local venv: system Python on macOS/Debian is
	@# "externally managed" (PEP 668) and refuses pip installs.
	@test -f "$(VENV_PYTHON)" || ( echo "Creating venv..." && $(PYTHON) -m venv venv )
	@echo "Installing dependencies (first run only)..."
	@$(VENV_PYTHON) -m pip install -q --upgrade pip
	@$(VENV_PYTHON) -m pip install -q -r requirements.txt
	@$(MODEL_COMMAND)
	@echo "Ensuring the pinned sparse runtime is built (first run only, ~10-20 min)..."
	@$(VENV_PYTHON) -c "from src.sparse import ensure_built; ensure_built()"
	@echo ""
	@echo "Suhba is starting. Once ready, open http://localhost:8420"
	@echo "Press Ctrl+C to stop the server."
	@echo ""
	@( sleep 3 && $(VENV_PYTHON) -c "import webbrowser; webbrowser.open('http://localhost:8420')" ) &
	$(VENV_PYTHON) -m uvicorn src.webapp:app --host 0.0.0.0 --port 8420

clean:
	rm -rf __pycache__ src/__pycache__ tests/__pycache__ .pytest_cache .ruff_cache
