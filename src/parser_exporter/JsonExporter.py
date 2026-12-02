
# parser_exporter/JsonExporter.py

import json
from pathlib import Path
from typing import Any


class JsonExporter:

    @staticmethod
    def export(data: Any, filename: str | Path) -> None:

        path = Path(filename)
        path.parent.mkdir(parents=True, exist_ok=True)

        temp_path = path.with_suffix(path.suffix + ".tmp")

        try:
            with temp_path.open(
                "w",
                encoding="utf-8"
            ) as file:

                json.dump(
                    data,
                    file,
                    indent=4,
                    ensure_ascii=False
                )

                file.flush()

            temp_path.replace(path)

        except Exception:
            if temp_path.exists():
                temp_path.unlink()
            raise

