import hashlib
import json
from fractions import Fraction
from typing import List

from src.json_depth_stringifier import JsonDepthStringifier


class Scheme:
    def __init__(self, n1: int, n2: int, n3: int, rank: int, u: List[list], v: List[list], w: List[list], mod: int) -> None:
        self.dimension = [n1, n2, n3]
        self.elements = [n1 * n2, n2 * n3, n3 * n1]
        self.rank = rank
        self.mod = mod

        assert len(u) == len(v) == len(w) == rank
        self.uvw = [[[matrix[index][j] for j in range(self.elements[i])] for index in range(rank)] for i, matrix in enumerate([u, v, w])]

    @classmethod
    def naive(cls, n1: int, n2: int, n3: int, mod: int) -> "Scheme":
        m = n1 * n2 * n3
        u = [[0 for _ in range(n1 * n2)] for _ in range(m)]
        v = [[0 for _ in range(n2 * n3)] for _ in range(m)]
        w = [[0 for _ in range(n3 * n1)] for _ in range(m)]

        for i in range(n1):
            for j in range(n3):
                for k in range(n2):
                    index = (i * n3 + j) * n2 + k
                    u[index][i * n2 + k] = 1
                    v[index][k * n3 + j] = 1
                    w[index][j * n1 + i] = 1

        return Scheme(n1=n1, n2=n2, n3=n3, rank=m, u=u, v=v, w=w, mod=mod)

    @classmethod
    def from_json(cls, path: str) -> "Scheme":
        with open(path, "r") as f:
            data = json.load(f)

        n1, n2, n3 = data["dimension"]
        m = data["rank"]
        mod = data.get("mod", 0)

        u = [[value for value in row] for row in data["u"]]
        v = [[value for value in row] for row in data["v"]]
        w = [[value for value in row] for row in data["w"]]
        return Scheme(n1=n1, n2=n2, n3=n3, rank=m, u=u, v=v, w=w, mod=mod)

    def save_json(self, path: str) -> None:
        data = {
            "dimension": self.dimension,
            "rank": self.rank,
            "nnz": self.get_nnz(),
            "mod": self.mod,
            "u": self.uvw[0],
            "v": self.uvw[1],
            "w": self.uvw[2]
        }

        stringifier = JsonDepthStringifier()
        with open(path, "w", encoding="utf-8") as f:
            f.write(stringifier.stringify(data, depth=0, max_depth=2, indent=4))

    def flip(self, i: int, j: int, k: int, index1: int, index2: int, scale: int = 1) -> None:
        assert self.uvw[i][index1] == [self.__mod_value(value * scale, mod=self.mod) for value in self.uvw[i][index2]]

        for index in range(self.elements[j]):
            self.uvw[j][index1][index] = self.__mod_value(self.uvw[j][index1][index] + self.uvw[j][index2][index], mod=self.mod)

        for index in range(self.elements[k]):
            self.uvw[k][index2][index] = self.__mod_value(self.uvw[k][index2][index] - scale * self.uvw[k][index1][index], mod=self.mod)

        self.__remove_zeroes()

    def reduce(self, i: int, j: int, k: int, index1: int, index2: int, scale1: int = 1, scale2: int = 1) -> None:
        assert any(
            self.uvw[i][index1] == [self.__mod_value(v * scale1 * s, mod=self.mod) for v in self.uvw[i][index2]] and
            self.uvw[j][index1] == [self.__mod_value(v * scale2 * s, mod=self.mod) for v in self.uvw[j][index2]]
            for s in (1, -1)
        )

        for index in range(self.elements[k]):
            self.uvw[k][index1][index] = self.__mod_value(self.uvw[k][index1][index] + scale1 * scale2 * self.uvw[k][index2][index], mod=self.mod)

        self.__remove_at(index2)

    def plus(self, i: int, j: int, k: int, index1: int, index2: int, scale1: int = 1, scale2: int = 1) -> None:
        u1 = [value for value in self.uvw[i][index1]]
        v2 = [value for value in self.uvw[j][index2]]

        u = [self.__mod_value(self.uvw[i][index2][index] - scale1 * self.uvw[i][index1][index], mod=self.mod) for index in range(self.elements[i])]
        v = [self.__mod_value(self.uvw[j][index1][index] + scale2 * self.uvw[j][index2][index], mod=self.mod) for index in range(self.elements[j])]
        w = [self.__mod_value(scale1 * self.uvw[k][index2][index] - scale2 * self.uvw[k][index1][index], mod=self.mod) for index in range(self.elements[k])]

        self.uvw[j][index1] = v
        self.uvw[i][index2] = u
        self.__add_triplet(i, j, k, u1, v2, w)

    def walk(self, path: List[dict], check_loop: bool = False) -> None:
        states = set()

        for operator in path:
            if check_loop:
                state = self.get_hash()
                assert state not in states
                states.add(state)

            i, j, k = operator["i"], operator["j"], operator["k"]
            index1, index2 = operator["index1"], operator["index2"]

            if operator["op"] == "flip":
                self.flip(i, j, k, index1, index2, scale=operator.get("scale", 1))
            elif operator["op"] == "reduce":
                self.reduce(i, j, k, index1, index2, scale1=operator.get("scale1", 1), scale2=operator.get("scale2", 1))
            else:
                raise ValueError(f'Invalid flip graph operator "{operator["op"]}"')

    def sandwich(self, u: List[List[int]], u1: List[List[int]], v: List[List[int]], v1: List[List[int]], w: List[List[int]], w1: List[List[int]]) -> None:
        for index in range(self.rank):
            self.__sandwich(index, 0, u, v1)
            self.__sandwich(index, 1, v, w1)
            self.__sandwich(index, 2, w, u1)

    def sort_multiplications(self) -> None:
        indices = sorted(range(self.rank), key=lambda index: self.uvw[0][index] + self.uvw[1][index] + self.uvw[2][index])

        for i, matrix in enumerate(self.uvw):
            self.uvw[i] = [matrix[index] for index in indices]

    def validate(self) -> bool:
        for i in range(self.elements[0]):
            for j in range(self.elements[1]):
                for k in range(self.elements[2]):
                    if not self.__validate_equation(i, j, k):
                        return False

        return True

    def get_ring(self) -> str:
        if self.mod != 0:
            return f"Z{self.mod}"

        values = {value for matrix in self.uvw for row in matrix for value in row}

        if any(isinstance(value, Fraction) and value.denominator != 1 for value in values):
            return "Q"

        if min(values) == -1 and max(values) == 1:
            return "ZT"

        return "Z"

    def get_nnz(self) -> int:
        return sum(value != 0 for matrix in self.uvw for row in matrix for value in row)

    def get_hash(self) -> str:
        uvw = ["".join(map(str, self.uvw[0][index] + self.uvw[1][index] + self.uvw[2][index])) for index in range(self.rank)]
        return hashlib.sha1("".join(sorted(uvw)).encode()).hexdigest()

    def to_mod(self, mod: int) -> "Scheme":
        if self.mod != 0 and self.mod != mod:
            raise ValueError(f"Unable convert scheme in mod {self.mod} to mod {mod}")

        n1, n2, n3 = self.dimension
        u, v, w = [[[self.__mod_value(value, mod=mod) for value in row] for row in matrix] for matrix in self.uvw]
        return Scheme(n1=n1, n2=n2, n3=n3, rank=self.rank, u=u, v=v, w=w, mod=mod)

    def __validate_equation(self, i: int, j: int, k: int) -> bool:
        equation = sum(self.uvw[0][index][i] * self.uvw[1][index][j] * self.uvw[2][index][k] for index in range(self.rank))

        i1, i2 = i // self.dimension[1], i % self.dimension[1]
        j1, j2 = j // self.dimension[2], j % self.dimension[2]
        k1, k2 = k // self.dimension[0], k % self.dimension[0]
        target = (i2 == j1) and (i1 == k2) and (j2 == k1)

        return self.__mod_value(equation, mod=self.mod) == target

    def __add_triplet(self, i: int, j: int, k: int, u: list, v: list, w: list) -> None:
        self.uvw[i].append(u)
        self.uvw[j].append(v)
        self.uvw[k].append(w)
        self.rank += 1

    def __remove_zeroes(self) -> None:
        indices = [index for index in range(self.rank) if any(self.uvw[0][index] + self.uvw[1][index] + self.uvw[2][index])]
        for i, matrix in enumerate(self.uvw):
            self.uvw[i] = [matrix[index] for index in indices]

        self.rank = len(indices)

    def __remove_at(self, index: int) -> None:
        assert 0 <= index < self.rank

        for matrix in self.uvw:
            matrix.pop(index)

        self.rank -= 1

    def __mod_value(self, value: int, mod: int) -> int:
        if mod != 0:
            value %= mod

        return value

    def __sandwich(self, index: int, p: int, left: List[List[int]], right: List[List[int]]) -> None:
        rows = self.dimension[p]
        columns = self.dimension[(p + 1) % 3]

        matrix = [[sum(left[i][k] * self.uvw[p][index][k * columns + j] for k in range(rows)) for j in range(columns)] for i in range(rows)]

        for i in range(rows):
            for j in range(columns):
                self.uvw[p][index][i * columns + j] = self.__mod_value(sum(matrix[i][k] * right[k][j] for k in range(columns)), mod=self.mod)

    def __eq__(self, scheme: "Scheme") -> bool:
        if self.dimension != scheme.dimension or self.rank != scheme.rank:
            return False

        return self.uvw == scheme.uvw
