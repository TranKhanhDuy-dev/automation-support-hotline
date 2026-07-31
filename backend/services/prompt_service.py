from pathlib import Path

PROMPT_FOLDER = Path(__file__).parent.parent / "prompts"

def load_prompt(filename: str) -> str:
    path = PROMPT_FOLDER / filename

    with open(path, "r", encoding="utf-8") as f:
        return f.read()