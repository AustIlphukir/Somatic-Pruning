# Repository Instructions

## Purpose

This repo packages a research notebook about Any-Morph physical foundation models. Keep it reproducible, lightweight, and notebook-first.

## Structure

- `notebooks/any_morph_research.ipynb`: generated notebook artifact
- `scripts/build_any_morph_notebook.py`: notebook generator
- `scripts/validate_notebook.py`: executes code cells sequentially for validation
- `src/any_morph/`: shared runtime and configuration helpers
- `configs/agentic_config.json`: default agentic behavior switches

## Agent Workflow

1. Make code or content changes.
2. Regenerate the notebook:
   - `python scripts/build_any_morph_notebook.py`
3. Validate the notebook:
   - `python scripts/validate_notebook.py`
4. Keep the repo free of heavy binary research artifacts.

## Guardrails

- Do not commit `Literatur/` or other raw paper dumps.
- Keep the notebook runnable with only `requirements.txt`.
- Prefer NumPy and standard library dependencies.
- Treat `morph-hallucination` and `somatic pruning` as project synthesis terms, not established literature names.

## Publishing

- Stage only project files, not local PDFs or caches.
- If notebook-generation logic changes, regenerate the notebook in the same change.

