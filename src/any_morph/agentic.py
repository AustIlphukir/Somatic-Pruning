from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


DEFAULT_CONFIG_PATH = _repo_root() / "configs" / "agentic_config.json"


@dataclass(frozen=True)
class AgenticBehaviorConfig:
    backend_preference: str = "auto"
    thinker_enabled: bool = True
    memory_enabled: bool = True
    decoder_mode: str = "predictive_inverse_dynamics"
    pruning_mode: str = "structured_somatic"
    calibration_trials: int = 12
    decoder_demo_counts: tuple[int, ...] = (24, 48, 96)
    notes: str = ""

    @classmethod
    def from_dict(cls, data: dict) -> "AgenticBehaviorConfig":
        return cls(
            backend_preference=str(data.get("backend_preference", "auto")),
            thinker_enabled=bool(data.get("thinker_enabled", True)),
            memory_enabled=bool(data.get("memory_enabled", True)),
            decoder_mode=str(data.get("decoder_mode", "predictive_inverse_dynamics")),
            pruning_mode=str(data.get("pruning_mode", "structured_somatic")),
            calibration_trials=int(data.get("calibration_trials", 12)),
            decoder_demo_counts=tuple(int(x) for x in data.get("decoder_demo_counts", [24, 48, 96])),
            notes=str(data.get("notes", "")),
        )


def load_agentic_config(path: str | Path = DEFAULT_CONFIG_PATH) -> AgenticBehaviorConfig:
    config_path = Path(path)
    data = json.loads(config_path.read_text(encoding="utf-8"))
    return AgenticBehaviorConfig.from_dict(data)

