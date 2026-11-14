"""Suhba — offline LLM on limited hardware.

Package modules:
- config:      paths + runtime knobs
- retriever:   stdlib BM25 sparse retrieval over the English reference corpus
- compressor:  query-focused extractive context compression
- rag:         retrieve -> compress -> prompt assembly
- engine:      llama-cpp-python CPU serving wrapper (the interactive product)
"""

__version__ = "0.2.0"
