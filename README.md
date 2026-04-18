# Any-Morph Research Notebook

This repository packages the Any-Morph research notebook as a small, reproducible project instead of a single loose `.ipynb`.

The core deliverable is a NumPy-only notebook that:

- distills the relevant world-model, VLA, memory, and embodiment papers into one taxonomy
- tests morphology adaptation, morph-hallucination, hybrid memory, inverse dynamics decoding, and somatic pruning
- stays lightweight enough to run on Apple Silicon and NVIDIA-equipped machines without platform-specific code changes

## Project Layout

```text
configs/
  agentic_config.json
notebooks/
  any_morph_research.ipynb
scripts/
  build_any_morph_notebook.py
  validate_notebook.py
src/
  any_morph/
    __init__.py
    agentic.py
    runtime.py
AGENTS.md
requirements.txt
```

## Quick Start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
python scripts/build_any_morph_notebook.py
python scripts/validate_notebook.py
jupyter lab notebooks/any_morph_research.ipynb
```

## Agentic Behavior

`configs/agentic_config.json` contains the default research behavior toggles for the synthetic Any-Morph pipeline:

- thinker-guided grounding
- hybrid memory enabled
- predictive inverse dynamics decoder
- structured somatic pruning
- automatic backend preference

`AGENTS.md` documents how coding agents should work in this repository.

## NVIDIA And Apple Support

Yes. In its current form the notebook is NumPy-only, so it is portable by default:

- Apple Silicon: runs out of the box with Python + NumPy; optional MPS detection is included in `src/any_morph/runtime.py`
- NVIDIA systems: runs out of the box with Python + NumPy; optional CUDA detection is included in `src/any_morph/runtime.py`

There is no hard dependency on PyTorch. If PyTorch is installed, the runtime helper will prefer:

1. CUDA on NVIDIA
2. MPS on Apple Silicon
3. CPU fallback otherwise

## Notes

- The local `Literatur/` PDF directory is intentionally ignored from git.
- The notebook in `notebooks/` is generated from `scripts/build_any_morph_notebook.py`.
- If you edit the build script, regenerate the notebook before committing.
