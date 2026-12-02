import json
from pathlib import Path
from typing import Any


class JsonParser:

    @staticmethod
    def parse(filename: str | Path) -> Any:
        path = Path(filename)

        if not path.exists():
            raise FileNotFoundError(
                f"JSON file does not exist: {path}"
            )

        if not path.is_file():
            raise ValueError(
                f"JSON path is not a file: {path}"
            )

        with path.open("r", encoding="utf-8") as file:
            return json.load(file)
