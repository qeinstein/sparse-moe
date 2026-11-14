# Architecture

Suhba combines a small local chat application, offline retrieval, and a managed CPU inference runtime. The CLI and web interface share the same prompt, retrieval code, and runtime configuration.

## Request flow

1. The CLI or web app receives a user message and recent conversation history.
2. The retrieval pipeline searches `data/medical_guidelines.json` with BM25.
3. It adds a compact reference block only when the top match has enough lexical support; otherwise it forwards the question without retrieved context.
4. The model generates a response through the local runtime. The web app streams visible text and keeps the reasoning channel separate when the runtime provides it.

The retrieval index uses the Python standard library and does not call an embedding or hosted search service. Generation also runs locally; the managed server's HTTP connection is to the local machine.

## Components

| Path | Responsibility |
|:---|:---|
| `src/main.py` | Interactive and one-shot CLI |
| `src/webapp.py` | FastAPI routes and streamed chat responses |
| `src/rag.py` | Retrieval and prompt assembly |
| `src/retriever.py` | Offline BM25 index and lexical support checks |
| `src/compressor.py` | Shortens retrieved passages for the prompt |
| `src/sparse.py` | Starts and manages the local sparse model server |
| `src/engine.py` | In-process `llama-cpp-python` adapter |
| `prompts/system.json` | Versioned system prompt used by both interfaces |
| `data/medical_guidelines.json` | Bundled retrieval corpus |
| `configs/final_runtime.json` | Frozen model, runtime, and cache configuration |
| `probes/join4_runtime/` | Patch set applied to the pinned runtime source |

## Inference path

The shipped model is a Qwen3.6-35B-A3B GGUF with routed experts stored in Q2_K. Suhba builds a pinned `llama.cpp` revision with the repository's patch set, then runs `llama-server` as a local subprocess. The patch set adds the sparse expert execution and cache behavior used by the configured memory profiles.

The CLI and web app select this managed server for the shipped expert-quantized model. `src/engine.py` remains available for the `llama-cpp-python` path when a compatible local model is selected.

## Local data and network use

Chat messages and retrieved passages are sent only to the local model server by the app. Network access is needed to fetch the model and the pinned runtime source during setup. The downloaded model is hash-checked against `model/manifest.json`.
