<div align="center">

# Suhba

### Local inference for sparse language models

**Run a 35B-parameter mixture-of-experts model on CPU hardware, with offline retrieval and no hosted inference service.**

[About](#about) · [Getting started](#getting-started) · [Features](#features) · [Configuration](#configuration) · [Documentation](#documentation)

</div>

---

## About

Suhba is a personal project: a local assistant and CPU inference stack. It serves Qwen3.6-35B-A3B with routed experts quantized to Q2_K, using a pinned, patched `llama.cpp` runtime and a bounded expert cache. A command-line client and a small web chat use the same local backend.

The app can retrieve relevant passages from its bundled medical reference corpus with BM25 and include them in the prompt. Retrieval and generation run locally. Model weights and the compiled runtime are fetched or built on the first full setup; they are not committed to this repository.

## Getting started

Requirements:

- Python 3.11 or newer
- `git`, CMake, and a C/C++ compiler for the runtime build
- About 13 GB of free disk space for the model and at least 8 GB of RAM

Start the web chat with one command:

```bash
make webui
```

This creates a virtual environment, installs dependencies, downloads and verifies the model, builds the pinned runtime on first use, and starts the app. Open <http://localhost:8420>.

For individual setup steps:

```bash
make setup       # create venv and install dependencies
make model       # download and verify model weights
make runtime     # build the pinned llama.cpp runtime
make webui       # start the web chat
```

Use the CLI instead:

```bash
make run        # interactive chat
make demo       # sample prompts
PYTHONPATH=. ./venv/bin/python -m src.main --query "How does a mixture-of-experts model work?"
```

Without model weights, the CLI can still show retrieved context in preview mode. See the [setup guide](docs/getting-started.md) for details.

## Features

- **CPU inference:** A 35B sparse mixture-of-experts model runs without GPU offload or a hosted inference service.
- **Bounded expert cache:** The runtime loads routed experts through a configurable memory profile.
- **Offline retrieval:** A lightweight BM25 index searches the bundled reference corpus without an embedding service.
- **Two interfaces:** Use the interactive CLI or the streaming web chat.
- **Inspectable runtime:** The model revision, runtime pin, cache profiles, and model hash are recorded in versioned metadata.

## Configuration

Set environment variables before starting Suhba. These commonly used settings can also be changed in the [runtime guide](docs/runtime.md).

| Variable | Default | Purpose |
|:---|:---|:---|
| `SUHBA_MODEL_PATH` | `model/Qwen3.6-35B-A3B-UD-Q2K-experts.gguf` | Use a different local GGUF file |
| `SUHBA_SPARSE_ARM` | `bounded_3gb` | Select `bounded_3gb` through `bounded_6gb`, or `resident` |
| `SUHBA_N_CTX` | `4096` | Inference context length |
| `SUHBA_N_THREADS` | `4` | CPU thread count |
| `SUHBA_MAX_TOKENS` | `2560` | Maximum completion length |
| `SUHBA_REASONING_BUDGET` | `1024` | Maximum tokens reserved for model reasoning; `-1` disables the cap |
| `SUHBA_SPARSE_PORT` | `8421` | Port used by the managed sparse server |

The versioned system prompt is in `prompts/system.json`; its readable companion is `prompts/system.md`.

## Documentation

| Guide | Contents |
|:---|:---|
| [Getting started](docs/getting-started.md) | Setup, first run, CLI, and web chat |
| [Architecture](docs/architecture.md) | Request flow, retrieval, and inference components |
| [Runtime](docs/runtime.md) | Pinned build, cache profiles, and environment settings |

## Repository

```text
configs/                Frozen model and runtime configuration
data/                   Offline reference corpus
docs/                   Setup, architecture, and runtime guides
model/                  Downloaded weights and tracked manifest
probes/join4_runtime/   Runtime patch set and cache profiles
prompts/                Versioned system prompt
scripts/                Model download and runtime build helpers
src/                    CLI, web app, retrieval, and inference adapters
tests/                  Offline test suite
```

## License

This repository is MIT licensed; see [LICENSE](LICENSE). `llama.cpp` and the Qwen base model are distributed under their own licenses.
