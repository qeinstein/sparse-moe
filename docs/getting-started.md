# Getting started

Suhba runs its model and retrieval locally. The first full run downloads the model and builds a pinned `llama.cpp` runtime; later runs reuse both.

## Requirements

- Python 3.11 or newer
- `git`, CMake, and a C/C++ compiler
- About 13 GB of free disk space and at least 8 GB of RAM

The runtime build may take 10–20 minutes on first use. The model is roughly 12.3 GB.

## One-command setup

From the repository root:

```bash
make webui
```

The target creates `venv/` if needed, installs Python dependencies, downloads and hash-checks the model, builds the pinned runtime, and starts the web app. Open <http://localhost:8420>.

## Step-by-step setup

```bash
make setup
make model
make runtime
```

Then start the web app:

```bash
make webui
```

Or start the CLI:

```bash
make run
```

For a one-shot query or sample prompts:

```bash
PYTHONPATH=. ./venv/bin/python -m src.main --query "How does a mixture-of-experts model work?"
make demo
```

The browser app listens on port `8420`; the managed model server uses `8421` by default. Set `SUHBA_SPARSE_PORT` to choose another model-server port.

## Preview without the model

Retrieval can be inspected without downloading weights:

```bash
make demo
```

When the model file is absent, the CLI displays the retrieved reference context instead of generating an answer. The web app also reports that weights are missing and can show matching context.

## Development commands

```bash
make test
make lint
```

The tests are designed to run offline and do not require model weights or a built runtime.
