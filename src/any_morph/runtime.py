from __future__ import annotations

import platform
import sys
from dataclasses import asdict, dataclass

import numpy as np


@dataclass(frozen=True)
class RuntimeInfo:
    python_version: str
    platform: str
    machine: str
    numpy_version: str
    backend: str
    torch_available: bool
    notes: str

    def to_dict(self) -> dict:
        return asdict(self)


def detect_runtime(preference: str = "auto") -> RuntimeInfo:
    backend = "cpu"
    torch_available = False
    notes = "NumPy-only execution is available by default."

    try:
        import torch  # type: ignore

        torch_available = True
        if preference in ("auto", "cuda") and torch.cuda.is_available():
            backend = "cuda"
            notes = "CUDA detected; suitable for NVIDIA-backed acceleration if future torch code is added."
        elif preference in ("auto", "mps") and hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
            backend = "mps"
            notes = "MPS detected; suitable for Apple Silicon acceleration if future torch code is added."
        else:
            backend = "cpu"
            notes = "PyTorch is installed, but no CUDA/MPS accelerator is currently active."
    except Exception:
        if platform.system() == "Darwin" and platform.machine() == "arm64":
            notes = "Apple Silicon is supported through Python + NumPy; MPS will be used if PyTorch is installed later."
        elif platform.system() == "Linux":
            notes = "Linux/NVIDIA systems are supported through Python + NumPy; CUDA will be used if PyTorch is installed later."

    return RuntimeInfo(
        python_version=sys.version.split()[0],
        platform=platform.system(),
        machine=platform.machine(),
        numpy_version=np.__version__,
        backend=backend,
        torch_available=torch_available,
        notes=notes,
    )

