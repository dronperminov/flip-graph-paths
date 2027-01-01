# flip-graph-paths

A collection of flip-graph paths connecting the naive matrix-multiplication scheme to known fast schemes (Strassen, Laderman, Smirnov, Hopcroft-Kerr, ...), plus
the shortest paths found so far to a scheme of minimal known rank for each tensor size.

## Motivation

Fast matrix multiplication schemes can be searched for with the flip graph: start from the naive scheme and repeatedly apply `flip` and `reduce` operations
(see [Kauers & Moosbauer, 2022](https://arxiv.org/abs/2212.01175)) until a scheme of lower rank is found. In practice this search is usually run as a random
walk, and random walks find reductions very slowly — most of the walk is spent flipping without making progress.

This repository is an attempt to look at the problem from the other side: instead of running more random walks, it records and studies concrete paths through
the flip graph — in particular the shortest paths found so far from the naive scheme to known fast schemes, including the closest schemes found for each tensor
size. The goal is to compare these paths, look for structure/patterns in them, and eventually use that structure to make the search more directed instead of
purely random.

Two kinds of paths are collected:

- `nearest` — the shortest path found so far to a scheme of some known rank for a given tensor size: a rank that isn't always the best possible over a
  general field, but is the best known for the ring that particular scheme lives in. "nearest" describes the path (the best found during this search), not
  a claim about the rank itself. Most of these are schemes over `Z` (coefficients required to work for any ring), but a few are only valid over `Z/mod` for
  some modulus (currently `mod = 2` and `mod = 3`).
- Paths to specific schemes (Strassen, Laderman, Smirnov, Hopcroft-Kerr, ...), for comparison against the "nearest" paths above.

## Results

* `steps` is the total number of flip-graph operations in the path, split into `flips` and `reductions` (a reduction is the step that actually lowers the rank).
* `flips / reductions` is included as a rough measure of "how much flipping it takes to earn one reduction" — the lower, the more directed the path.
* `longest flips` is the maximum length of a flips sequence before a reduction occurs.

### Nearest schemes found

|    dimension    | ring | steps | flips | reductions | flips / reductions | longest flips |
|:---------------:|:----:|:-----:|:-----:|:----------:|:------------------:|:-------------:|
| `(2, 2, 2: 7)`  | `ZT` |   8   |   7   |     1      |      7.00000       |       7       |
| `(2, 2, 3: 11)` | `ZT` |   8   |   7   |     1      |      7.00000       |       7       |
| `(2, 3, 3: 15)` | `ZT` |  22   |  19   |     3      |      6.33333       |       7       |
| `(2, 3, 4: 20)` | `ZT` |  29   |  25   |     4      |      6.25000       |       8       |
| `(2, 3, 5: 25)` | `ZT` |  38   |  33   |     5      |      6.60000       |       7       |
| `(2, 3, 6: 30)` | `ZT` |  44   |  38   |     6      |      6.33333       |       7       |
| `(2, 4, 4: 26)` | `ZT` |  43   |  37   |     6      |      6.16667       |       7       |
| `(2, 4, 5: 33)` | `ZT` |  50   |  43   |     7      |      6.14286       |       7       |
| `(2, 4, 6: 39)` | `ZT` |  64   |  55   |     9      |      6.11111       |       7       |
| `(2, 5, 5: 40)` | `ZT` |  71   |  61   |     10     |      6.10000       |       7       |
| `(3, 3, 3: 23)` | `ZT` |  30   |  26   |     4      |      6.50000       |       7       |
| `(3, 3, 4: 29)` | `ZT` |  50   |  43   |     7      |      6.14286       |       7       |
| `(3, 3, 5: 36)` | `ZT` |  67   |  58   |     9      |      6.44444       |       8       |
| `(3, 3, 6: 42)` | `ZT` |  92   |  80   |     12     |      6.66667       |      10       |
| `(3, 4, 4: 38)` | `ZT` |  76   |  66   |     10     |      6.60000       |       8       |
| `(3, 4, 5: 47)` | `ZT` |  99   |  86   |     13     |      6.61538       |      10       |
| `(3, 4, 6: 54)` | `ZT` |  139  |  121  |     18     |      6.72222       |      12       |
| `(3, 4, 7: 64)` | `ZT` |  162  |  142  |     20     |      7.10000       |      12       |
| `(3, 5, 5: 58)` | `ZT` |  128  |  111  |     17     |      6.52941       |       7       |
| `(3, 5, 6: 68)` | `ZT` |  165  |  143  |     22     |      6.50000       |       7       |
| `(4, 4, 4: 49)` | `ZT` |  120  |  105  |     15     |      7.00000       |       7       |
| `(4, 4, 5: 61)` | `ZT` |  174  |  155  |     19     |      8.15789       |      13       |
| `(4, 4, 6: 73)` | `ZT` |  190  |  167  |     23     |      7.26087       |       9       |
| `(4, 5, 5: 76)` | `ZT` |  172  |  148  |     24     |      6.16667       |       7       |
| `(4, 5, 6: 90)` | `ZT` |  260  |  230  |     30     |      7.66667       |      13       |
| `(5, 5, 5: 93)` | `ZT` |  256  |  224  |     32     |      7.00000       |       9       |

### Nearest schemes valid only over `Z/mod`

|    dimension    | ring | steps | flips | reductions | flips / reductions | longest flips |
|:---------------:|:----:|:-----:|:-----:|:----------:|:------------------:|:-------------:|
| `(2, 3, 3: 15)` | `Z2` |  22   |  19   |     3      |      6.33333       |       7       |
| `(2, 3, 4: 20)` | `Z2` |  29   |  25   |     4      |      6.25000       |       8       |
| `(2, 3, 5: 25)` | `Z2` |  38   |  33   |     5      |      6.60000       |       7       |
| `(2, 3, 6: 30)` | `Z2` |  44   |  38   |     6      |      6.33333       |       7       |
| `(2, 4, 4: 26)` | `Z2` |  43   |  37   |     6      |      6.16667       |       7       |
| `(2, 4, 5: 32)` | `Z3` |  77   |  69   |     8      |      8.62500       |      18       |
| `(2, 4, 5: 33)` | `Z2` |  50   |  43   |     7      |      6.14286       |       7       |
| `(2, 4, 6: 39)` | `Z2` |  64   |  55   |     9      |      6.11111       |       7       |
| `(2, 5, 5: 40)` | `Z2` |  71   |  61   |     10     |      6.10000       |       7       |
| `(3, 3, 3: 23)` | `Z2` |  30   |  26   |     4      |      6.50000       |       7       |
| `(3, 3, 4: 29)` | `Z2` |  50   |  43   |     7      |      6.14286       |       7       |
| `(3, 3, 5: 36)` | `Z2` |  67   |  58   |     9      |      6.44444       |       8       |
| `(3, 3, 6: 42)` | `Z2` |  92   |  80   |     12     |      6.66667       |      10       |
| `(3, 4, 4: 38)` | `Z2` |  76   |  66   |     10     |      6.60000       |       8       |
| `(3, 4, 5: 47)` | `Z2` |  99   |  86   |     13     |      6.61538       |      10       |
| `(3, 4, 6: 54)` | `Z2` |  139  |  121  |     18     |      6.72222       |      12       |
| `(3, 4, 7: 63)` | `Z3` |  221  |  200  |     21     |      9.52381       |      45       |
| `(3, 4, 7: 64)` | `Z2` |  162  |  142  |     20     |      7.10000       |      12       |
| `(3, 5, 5: 58)` | `Z2` |  128  |  111  |     17     |      6.52941       |      12       |
| `(3, 5, 6: 68)` | `Z2` |  165  |  143  |     22     |      6.50000       |       9       |
| `(4, 4, 4: 47)` | `Z2` |  143  |  126  |     17     |      7.41176       |      14       |
| `(4, 4, 4: 49)` | `Z2` |  120  |  105  |     15     |      7.00000       |       7       |
| `(4, 4, 5: 61)` | `Z2` |  172  |  153  |     19     |      8.05263       |      20       |
| `(4, 4, 6: 73)` | `Z2` |  190  |  167  |     23     |      7.26087       |       9       |
| `(4, 5, 5: 76)` | `Z2` |  172  |  148  |     24     |      6.16667       |       7       |
| `(4, 5, 6: 90)` | `Z2` |  259  |  229  |     30     |      7.63333       |      12       |
| `(5, 5, 5: 93)` | `Z2` |  256  |  224  |     32     |      7.00000       |       9       |

### Paths to other classical schemes

|    dimension    | ring | steps | flips | reductions | flips / reductions | longest flips | title                |
|:---------------:|:----:|:-----:|:-----:|:----------:|:------------------:|:-------------:|:---------------------|
| `(2, 2, 2: 7)`  | `ZT` |   9   |   8   |     1      |      8.00000       |       8       | Strassen-Winograd    |
| `(2, 2, 2: 7)`  | `ZT` |  11   |  10   |     1      |      10.00000      |      10       | Strassen             |
| `(2, 3, 3: 15)` | `ZT` |  25   |  22   |     3      |      7.33333       |      12       | Hopcroft-Kerr        |
| `(2, 3, 4: 20)` | `ZT` |  47   |  43   |     4      |      10.75000      |      14       | Hopcroft-Kerr        |
| `(2, 3, 5: 25)` | `ZT` |  91   |  86   |     5      |      17.20000      |      29       | Hopcroft-Kerr        |
| `(2, 4, 4: 26)` | `ZT` |  55   |  49   |     6      |      8.16667       |      13       | Hopcroft-Kerr        |
| `(3, 3, 3: 23)` | `ZT` |  36   |  32   |     4      |      8.00000       |       8       | Laderman             |
| `(3, 3, 3: 23)` | `Z2` |  41   |  37   |     4      |      9.25000       |      16       | Smirnov              |
| `(3, 3, 3: 23)` | `ZT` |  56   |  52   |     4      |      13.00000      |      21       | Smirnov              |
| `(3, 3, 4: 29)` | `ZT` |  52   |  45   |     7      |      6.42857       |       9       | Smirnov              |
| `(3, 3, 5: 36)` | `ZT` |  88   |  79   |     9      |      8.77778       |      13       | Smirnov              |
| `(3, 4, 4: 38)` | `ZT` |  89   |  79   |     10     |      7.90000       |      13       | Smirnov              |
| `(4, 4, 4: 47)` | `Z2` |  147  |  130  |     17     |      7.64706       |      17       | Alpha Tensor         |
| `(4, 4, 4: 49)` | `ZT` |  135  |  120  |     15     |      8.00000       |       8       | Strassen-Winograd ⊗2 |
| `(4, 4, 4: 49)` | `ZT` |  165  |  150  |     15     |      10.00000      |      10       | Strassen ⊗2          |

All tables above are generated by [`update_status.py`](update_status.py), which replays and validates every path under `data/paths`, rebuilds
[`data/status.json`](data/status.json), and prints these tables from it — run it to reproduce them, or after adding new data (see below).

## Repository layout

```
data/
  schemes/<n1>x<n2>x<n3>/     # endpoint schemes (u, v, w matrices), by rank
  paths/<n1>x<n2>x<n3>/       # flip-graph paths from the naive scheme
  status.json                 # cached summary (steps/flips/reductions) of every path
src/
  scheme.py                   # Scheme: construction, flip/reduce, validation
  json_depth_stringifier.py   # compact JSON writer used for status.json
update_status.py              # validates data/paths/**, rebuilds data/status.json, and prints the tables above
```

### Scheme format (`data/schemes/**/*.json`)

A scheme of rank `r` for an `(n1, n2, n3)` tensor is stored as three `r x (n_a * n_b)` matrices `u`, `v`, `w`:

```json
{
  "dimension": [2, 2, 2],
  "rank": 7,
  "ring": "ZT",
  "nnz": 36,
  "mod": 0,
  "u": [[1, 0, 0, 1], ...],
  "v": [[1, 0, 0, 1], ...],
  "w": [[1, 0, 0, 1], ...]
}
```

`ring` is `"ZT"` for schemes using only coefficients in `{-1, 0, 1}`, `"Z"` for integer coefficients, `"Q"` for schemes requiring rational coefficients, or
`"Z<mod>"` (e.g. `"Z2"`) for a scheme that is only required to be correct modulo `mod`. `mod` is an optional top-level key: it defaults to `0` (ordinary
`ZT`/`Z`/`Q` arithmetic) and can be set to `2`, `3`, etc. to mean all arithmetic, including validation, is done modulo that value instead.

### Path format (`data/paths/**/*.json`)

A path is a list of flip-graph operations applied to `Scheme.naive(n1, n2, n3)`:

```json
{
  "title": "nearest",
  "dimension": [2, 2, 2],
  "rank": 7,
  "mod": 0,
  "path": [
    {"op": "flip", "i": 1, "j": 0, "k": 2, "index1": 4, "index2": 0},
    {"op": "reduce", "i": 1, "j": 2, "k": 0, "index1": 5, "index2": 1}
  ]
}
```

`mod` is an optional top-level key, same meaning as on a scheme: it defaults to `0`, meaning `Scheme.naive(n1, n2, n3)` (plain `Z`/`Q`) is the starting point,
and can be set to `2`, `3`, etc. to start instead from `Scheme.naive(n1, n2, n3, mod=mod)`.

For two triplets `index1 = (a₁, b₁, c₁)`, `index2 = (a₂, b₂, c₂)` (where `a, b, c` are their `i`-, `j`-, `k`-components respectively):

- `"flip"`, given `a₁ = scale · a₂`:
  ```
  b₁ ← b₁ + b₂
  c₂ ← c₂ − scale · c₁
  ```

- `"reduce"`, given `a₁ = s · scale1 · a₂` and `b₁ = s · scale2 · b₂` (same `s ∈ {1, -1}` for both):
  ```
  c₁ ← c₁ + scale1 · scale2 · c₂
  index2 is dropped (rank −1)
  ```

If the path ends at a scheme already present in `data/schemes`, the file also carries a `"scheme"` field (a path relative to `data/`) so that the result can be
checked against that file; otherwise only the final `"rank"` is checked.

## Usage

```bash
# replay every path in data/paths, validate it against the naive scheme
# (and against data/schemes when a "scheme" field is present),
# rebuild data/status.json, and print the tables above
python3 update_status.py
```

Run from the repository root. Only uses the standard library.

## License

[MIT](LICENSE)
