import json
from typing import List

from src.scheme import Scheme


def validate_path(s: Scheme, data: dict) -> None:
    if "scheme" in data:
        target = Scheme.from_json(f'data/{data["scheme"]}')
        s.sort_multiplications()
        target.sort_multiplications()
        assert s == target
    else:
        assert s.rank == data["rank"]

    assert s.validate()


def show_flip_path_params(data: dict) -> None:
    n1, n2, n3 = data["dimension"]
    s = Scheme.naive(n1, n2, n3)
    s.walk(data["path"])

    validate_path(s, data=data)

    size = f"({n1}, {n2}, {n3}: {s.rank})"
    steps = len(data["path"])
    flips = sum(1 for operator in data["path"] if operator["op"] == "flip")
    reductions = sum(1 for operator in data["path"] if operator["op"] == "reduce")
    fr = flips / reductions
    title = data["title"]

    print(f"| {size:13} | {steps:5} | {flips:5} | {reductions:10} | {fr:17.5f} | {title:20} |")


def show_flip_paths(paths: List[str], label: str) -> None:
    print(f"\n{label}")
    print("|   dimension   | steps | flips | reductions | flips / reduction | title                |")
    print("+---------------+-------+-------+------------+-------------------+----------------------+")

    for path in paths:
        with open(path, "r") as f:
            data = json.load(f)

        show_flip_path_params(data)


def main():
    with open("data/status.json", "r") as f:
        status = json.load(f)

    nearest = [data["path"] for data in status if data["title"] == "nearest"]
    other_paths = [data["path"] for data in status if data["title"] != "nearest"]

    show_flip_paths(paths=nearest, label="Nearest:")
    show_flip_paths(paths=other_paths, label="Other schemes")


if __name__ == '__main__':
    main()
