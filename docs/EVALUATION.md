# Evaluation

## Automated checks

`tests/test_engine.py` validates deterministic behavior independently of the MCP SDK. `tests/test_server.py` uses the official in-memory client to verify discovery and structured tool responses.

```bash
uv run pytest
uv run ruff check .
```

## Retrieval cases

The frozen synthetic vault covers:

- exact English phrase retrieval;
- paraphrased Chinese retrieval through overlapping 2-grams;
- folder and tag filtering;
- stable path ordering and pagination;
- section-only reads;
- path, alias, and heading-anchor backlinks;
- hidden-folder exclusion;
- path traversal denial;
- actionable missing-heading errors.

## Agent evaluation set

`eval/evaluation.xml` contains ten stable questions with direct-string answers. They use only read-only operations and the checked-in sample vault. These cases test multi-step source discovery rather than dynamic production data.

## Proposed comparison

A future benchmark should compare this lexical baseline against local embeddings on a larger, user-authorized frozen vault. Report recall@k, source precision, median latency, peak memory, and failure slices for Chinese paraphrases and duplicate note titles. No such comparison is claimed yet.

