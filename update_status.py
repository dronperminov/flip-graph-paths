import json
import os.path
from typing import List

from src.json_depth_stringifier import JsonDepthStringifier
from src.scheme import Scheme


def get_paths(paths_dir: str) -> List[str]:
    paths = []

    for path, _, filenames in os.walk(paths_dir):
        for filename in sorted(filenames):
            if filename.endswith(".json"):
                paths.append(os.path.join(path, filename))

    return paths


def analyze_paths() -> List[dict]:
    status = []

    for path in get_paths("data/paths"):
        print(f'- analyze "{path}"')

        with open(path, "r") as f:
            data = json.load(f)

        dimension = data["dimension"]

        if "scheme" in data:
            scheme = Scheme.from_json(f'data/{data["scheme"]}')
            assert scheme.validate()
            assert scheme.dimension == dimension

        status.append({
            "path": path,
            "title": data["title"],
            "dimension": dimension,
            "steps": len(data["path"]),
            "flips": sum(1 for operator in data["path"] if operator["op"] == "flip"),
            "reductions": sum(1 for operator in data["path"] if operator["op"] == "reduce")
        })

    return sorted(status, key=lambda row: (row["dimension"], row["steps"]))


def main():
    status = analyze_paths()

    stringifier = JsonDepthStringifier()
    with open("data/status.json", "w", encoding="utf-8") as f:
        f.write(stringifier.stringify(status, depth=0, max_depth=2, indent=2))


if __name__ == '__main__':
    main()
