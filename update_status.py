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
                paths.append(os.path.join(path, filename).replace("\\", "/"))

    return paths


def get_longest_flips(path: List[dict]) -> int:
    prev = 0
    max_length = 0

    for i, row in enumerate(path):
        if row["op"] == "reduce":
            max_length = max(max_length, i - prev)
            prev = i + 1

    return max_length


def analyze_paths() -> List[dict]:
    status = []

    for path in get_paths("data/paths"):
        print(f'- analyze "{path}"')

        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)

        dimension = data["dimension"]
        mod = data.get("mod", 0)

        if "scheme" in data:
            scheme = Scheme.from_json(f'data/{data["scheme"]}')
            assert scheme.validate()
            assert scheme.dimension == dimension
            rank = scheme.rank
        else:
            rank = data["rank"]

        status.append({
            "path": path,
            "title": data["title"],
            "dimension": dimension,
            "rank": rank,
            "mod": mod,
            "steps": len(data["path"]),
            "flips": sum(1 for operator in data["path"] if operator["op"] == "flip"),
            "reductions": sum(1 for operator in data["path"] if operator["op"] == "reduce"),
            "longest_flips": get_longest_flips(data["path"])
        })

    return sorted(status, key=lambda row: (row["dimension"], row["rank"], row["steps"], row["longest_flips"], row["mod"]))


def validate_path(data: dict) -> None:
    mod = data.get("mod", 0)

    if mod == 0:
        return

    for step in data["path"]:
        if step["op"] == "flip":
            assert 1 <= step.get("scale", 1) < mod
        elif step["op"] == "reduce":
            assert 1 <= step.get("scale1", 1) < mod
            assert 1 <= step.get("scale2", 1) < mod
        else:
            assert False, f'invalid operation "{step["op"]}"'


def validate_result(s: Scheme, data: dict) -> None:
    if "scheme" in data:
        target = Scheme.from_json(f'data/{data["scheme"]}')
        if data.get("mod", 0) != 0:
            target = target.to_mod(mod=data["mod"])

        s.sort_multiplications()
        target.sort_multiplications()
        assert s == target
    else:
        assert s.rank == data["rank"]

    assert s.validate()


def show_flip_path_row(data: dict, with_title: bool) -> None:
    n1, n2, n3 = data["dimension"]
    mod = data.get("mod", 0)
    s = Scheme.naive(n1, n2, n3, mod=mod)
    s.walk(data["path"], check_loop=True)

    validate_path(data=data)
    validate_result(s, data=data)

    size = f"`({n1}, {n2}, {n3}: {s.rank})`"
    ring = f"`{s.get_ring()}`"
    steps = len(data["path"])
    flips = sum(1 for operator in data["path"] if operator["op"] == "flip")
    reductions = sum(1 for operator in data["path"] if operator["op"] == "reduce")
    fr = flips / reductions
    longest_flips = get_longest_flips(data["path"])

    line = f"| {size:^15} | {ring} | {steps:^5} | {flips:^5} | {reductions:^10} | {fr:^18.5f} | {longest_flips:^13} |"
    if with_title:
        line += f" {data["title"]:20} |"

    print(line)


def show_flip_paths_table(paths: List[str], label: str, with_title: bool) -> None:
    header = "|    dimension    | ring | steps | flips | reductions | flips / reductions | longest flips |"
    divider = "|:---------------:|:----:|:-----:|:-----:|:----------:|:------------------:|:-------------:|"

    if with_title:
        header += " title                |"
        divider += ":---------------------|"

    print(f"\n{label}")
    print(header)
    print(divider)

    for path in paths:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)

        show_flip_path_row(data, with_title=with_title)


def main():
    status = analyze_paths()

    stringifier = JsonDepthStringifier()
    with open("data/status.json", "w", encoding="utf-8") as f:
        f.write(stringifier.stringify(status, depth=0, max_depth=2, indent=2))

    nearest, nearest_mod, other_paths = [], [], []
    for data in status:
        if data["title"] != "nearest":
            other_paths.append(data["path"])
        elif data["mod"]:
            nearest_mod.append(data["path"])
        else:
            nearest.append(data["path"])

    show_flip_paths_table(paths=nearest, label="### Nearest schemes found\n", with_title=False)
    show_flip_paths_table(paths=nearest_mod, label="### Nearest schemes valid only over `Z/mod`\n", with_title=False)
    show_flip_paths_table(paths=other_paths, label="### Paths to other classical schemes\n", with_title=True)
    show_flip_paths_table(paths=[row["path"] for row in status], label="### All schemes\n", with_title=True)


if __name__ == '__main__':
    main()
