# Runtime and configuration

Suhba builds a fixed `llama.cpp` revision and applies the patch set in `probes/join4_runtime/`. The revision, model file, hash, and cache settings are recorded in `configs/final_runtime.json` and `model/manifest.json`.

## Build

```bash
make runtime
```

This checks out the pinned runtime under `runtime/llama.cpp`, applies the patch set, and builds `llama-server`, `llama-cli`, and `llama-bench`. The build can take 10–20 minutes the first time. Set `SUHBA_LLAMA_DIR` to use a different checkout directory.

`make webui` performs this build automatically when the runtime is missing or stale. The patch stamp includes the pinned revision and patch header hash, so a changed patch set triggers a fresh patch application.

## Cache profiles

Set `SUHBA_SPARSE_ARM` to select the sparse runtime profile:

| Profile | Use |
|:---|:---|
| `bounded_3gb` | Default bounded-cache profile |
| `bounded_4gb` | Larger bounded-cache profile |
| `bounded_5gb` | Larger bounded-cache profile |
| `bounded_6gb` | Largest configured bounded-cache profile |
| `resident` | Standard mapped-weight path with bounded caching disabled |

The frozen slot counts, pin policies, and runtime details are in `configs/final_runtime.json`. The profile labels describe cache budgets; total process memory also includes the model's other tensors, context, runtime, and operating system.

## Environment variables

| Variable | Default | Purpose |
|:---|:---|:---|
| `SUHBA_MODEL_PATH` | `model/Qwen3.6-35B-A3B-UD-Q2K-experts.gguf` | Path to a local GGUF; relative paths resolve from the repository root |
| `SUHBA_SPARSE_ARM` | `bounded_3gb` | Sparse runtime cache profile |
| `SUHBA_SPARSE_PORT` | `8421` | Local model-server port; `0` selects an available port in the app |
| `SUHBA_LLAMA_DIR` | `runtime/llama.cpp` | Runtime source and build directory |
| `SUHBA_BACKEND` | `auto` | Web app backend selection: `auto`, `sparse`, or `llamacpp` |
| `SUHBA_N_CTX` | `4096` | Context length |
| `SUHBA_N_THREADS` | `4` | CPU thread count |
| `SUHBA_N_BATCH` | `256` | Prompt batch size for the in-process backend |
| `SUHBA_MAX_TOKENS` | `2560` | Maximum generated tokens |
| `SUHBA_REASONING_BUDGET` | `1024` | Reasoning-token cap; `-1` leaves it unrestricted |
| `SUHBA_REASONING_BUDGET_MESSAGE` | `Provide the final answer now.` | Message inserted when the reasoning cap is reached |
| `SUHBA_TYPE_K` | `q8_0` | KV-cache key type for the in-process backend |
| `SUHBA_TYPE_V` | `q8_0` | KV-cache value type for the in-process backend |
| `SUHBA_TEMPERATURE` | `1.0` | Sampling temperature |
| `SUHBA_TOP_P` | `0.95` | Nucleus sampling threshold |
| `SUHBA_TOP_K` | `20` | Top-k sampling limit |
| `SUHBA_MIN_P` | `0.0` | Minimum probability sampling threshold |
| `SUHBA_PRESENCE_PENALTY` | `1.5` | Presence penalty |
| `SUHBA_REPEAT_PENALTY` | `1.0` | Repeat penalty |

The sparse server also accepts `SUHBA_POLL` for runtime polling behavior. The web layer uses `SUHBA_HISTORY_CHARS` and `SUHBA_HISTORY_TURN_CHARS` to cap the amount of conversation history passed to the model.

## Model integrity

`make model` downloads the revision pinned in `model/manifest.json`. The downloader verifies the expected SHA-256 before accepting the file. The model weights stay in `model/` and are excluded from version control.
