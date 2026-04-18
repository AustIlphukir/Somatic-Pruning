import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK_PATH = ROOT / "notebooks" / "any_morph_research.ipynb"


def main() -> None:
    notebook = json.loads(NOTEBOOK_PATH.read_text(encoding="utf-8"))
    globals_dict = {"__name__": "__main__"}
    for idx, cell in enumerate(notebook["cells"]):
        if cell["cell_type"] != "code":
            continue
        source = "".join(cell["source"])
        exec(compile(source, f"<cell {idx}>", "exec"), globals_dict)
    print("VALIDATION_OK")


if __name__ == "__main__":
    main()
