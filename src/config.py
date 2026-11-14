"""Central configuration for Suhba.

Single source of truth for paths and CPU-runtime knobs. Nothing here imports
heavy/optional dependencies (``llama_cpp``, ``numpy``), so it is safe to import
in tests and when model weights are absent.

Runtime knobs can be overridden with environment variables (useful on the
constrained target machine) — e.g. ``SUHBA_N_THREADS=4 SUHBA_N_CTX=1024``.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

# --- Repository layout -------------------------------------------------------
ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
MODEL_DIR = ROOT / "model"

GUIDELINES_PATH = DATA_DIR / "medical_guidelines.json"


def _env_int(name: str, default: int) -> int:
    raw = os.environ.get(name)
    if raw is None or raw.strip() == "":
        return default
    try:
        return int(raw)
    except ValueError:
        return default


def _env_str(name: str, default: str) -> str:
    raw = os.environ.get(name)
    return raw if raw else default


def _env_float(name: str, default: float) -> float:
    raw = os.environ.get(name)
    if raw is None or raw.strip() == "":
        return default
    try:
        return float(raw)
    except ValueError:
        return default


DEFAULT_MODEL_PATH = MODEL_DIR / "Qwen3.6-35B-A3B-UD-Q2K-experts.gguf"


def resolve_model_path() -> Path:
    """Return the GGUF path; ``SUHBA_MODEL_PATH`` overrides it for local A/B tests."""
    override = os.environ.get("SUHBA_MODEL_PATH", "").strip()
    if override:
        p = Path(override)
        return p if p.is_absolute() else (ROOT / p)
    return DEFAULT_MODEL_PATH


@dataclass(frozen=True)
class RuntimeConfig:
    """CPU inference knobs for the interactive product (llama-cpp-python)."""

    # The serving context is independent of the model's response style. KV cost
    # is small (GQA Q8_0: ~40KB/token, ~164MB at 4096) and GDN state is
    # context-constant, so this stays inside the bounded-RSS arms.
    n_ctx: int = field(default_factory=lambda: _env_int("SUHBA_N_CTX", 4096))
    # Target eval machine is 4 vCPU; default to a safe value and clamp at runtime.
    n_threads: int = field(default_factory=lambda: _env_int("SUHBA_N_THREADS", 4))
    n_batch: int = field(default_factory=lambda: _env_int("SUHBA_N_BATCH", 256))
    # CPU-only, always. No GPU offload on the target hardware.
    n_gpu_layers: int = 0
    # mmap keeps peak RSS down (pages are demand-loaded / reclaimable); mlock off
    # so the kernel can evict under memory pressure and we never risk OOM.
    use_mmap: bool = True
    use_mlock: bool = False
    # Quantized KV cache shrinks the cache footprint substantially.
    type_k: str = field(default_factory=lambda: _env_str("SUHBA_TYPE_K", "q8_0"))
    type_v: str = field(default_factory=lambda: _env_str("SUHBA_TYPE_V", "q8_0"))
    flash_attn: bool = True
    # Cap the model's internal <think> block inside the total completion budget.
    # The pinned runtime closes that block when the sub-budget is reached, leaving
    # the rest of max_tokens for a visible answer. -1 makes thinking unrestricted.
    reasoning_budget: int = field(
        default_factory=lambda: max(-1, _env_int("SUHBA_REASONING_BUDGET", 1024))
    )
    # Pinned llama-server injects this message immediately before the
    # auto-detected end-of-thinking tag. Do not include ``</think>`` here or
    # the generated sequence contains two closing tags.
    reasoning_budget_message: str = field(
        default_factory=lambda: _env_str(
            "SUHBA_REASONING_BUDGET_MESSAGE",
            "Provide the final answer now.",
        )
    )
    # Optional speculative decoding draft model (path); empty disables it.
    draft_model_path: str = field(default_factory=lambda: _env_str("SUHBA_DRAFT_MODEL", ""))


@dataclass(frozen=True)
class GenerationConfig:
    """Generation settings for Qwen3.6, including a hard completion cap."""

    max_tokens: int = field(default_factory=lambda: _env_int("SUHBA_MAX_TOKENS", 2560))
    temperature: float = field(default_factory=lambda: _env_float("SUHBA_TEMPERATURE", 1.0))
    top_p: float = field(default_factory=lambda: _env_float("SUHBA_TOP_P", 0.95))
    top_k: int = field(default_factory=lambda: _env_int("SUHBA_TOP_K", 20))
    min_p: float = field(default_factory=lambda: _env_float("SUHBA_MIN_P", 0.0))
    presence_penalty: float = field(
        default_factory=lambda: _env_float("SUHBA_PRESENCE_PENALTY", 1.5)
    )
    repeat_penalty: float = field(default_factory=lambda: _env_float("SUHBA_REPEAT_PENALTY", 1.0))
    stop: tuple[str, ...] = ()


# Versioned production prompt (single source: prompts/system.json). The RAG
# layer may add retrieved context to the user message. Falls back to a compact
# string only if the prompts tree is missing.
def _load_system_prompt() -> str:
    try:
        import json as _json
        from pathlib import Path as _Path

        doc = _json.loads(
            (_Path(__file__).resolve().parent.parent / "prompts" / "system.json")
            .read_text(encoding="utf-8"))
        text = doc.get("text", "")
        if text.strip():
            return text
    except (OSError, ValueError):
        pass
    return "You are Suhba, be kind and helpful."


SYSTEM_PROMPT = _load_system_prompt()
SYSTEM_PROMPT_VERSION = "prompts/system.json v1.0.0"


def get_runtime_config() -> RuntimeConfig:
    return RuntimeConfig()


def get_generation_config() -> GenerationConfig:
    return GenerationConfig()
