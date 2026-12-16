# 32 Road Networks: Fastest Python Shortest Paths

[![make.fun bounty](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/ciqqqs-stack/makefun-dec16-roadnet/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/ciqqqs-stack/makefun-dec16-roadnet/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

Entry for the make.fun bounty
`u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5`:
given up to 32 weighted directed road networks, each with up to 5,000
nodes, 25,000 roads and 10 dispatch hubs, report for every map how many
nodes are reachable from the nearest hub and the sum of their shortest
distances — as fast as possible in pure Python 3.13 (standard library
only, no network).

## Approach

One multi-source Dijkstra per map (all hubs seeded at distance 0),
tuned end to end for CPU time:

- **Parsing** — the input layout is exact (plain decimal integers, one
  space / LF separators), so the bytes are turned into a JSON array
  with a single C `bytes.translate` pass and parsed by `_json`, the C
  scanner behind the standard library's `json` module. That is roughly
  40% faster than `map(int, data.split())` on the practice test and
  avoids compiling the pure-Python `json` module on every run. If the
  input is not in the exact layout (or `_json` is unavailable) it falls
  back to `map(int, data.split())`.
- **Graph** — roads are packed into single ints, `(w << 13) | v`, in
  per-node adjacency lists; self-loops are dropped while building.
  Dense maps (`n*n < m`, many parallel roads between the same nodes)
  are deduplicated through a flat `n*n` matrix that keeps only the
  shortest road per ordered pair before building adjacency.
- **Search** — heap entries are single packed ints,
  `(dist << 13) | node`, pushed/popped with `_heapq`'s C functions
  (importing `heapq` itself would cost its compile time every run).
  Stale entries are skipped against the distance array; the reachable
  count and distance sum are accumulated when a node is settled, and
  the search stops the moment every node is settled instead of
  draining stale heap entries. A map where every node is a hub is
  answered directly without building its roads.

Zero-length roads, parallel roads, self-loops, duplicate hubs and
unreachable nodes are all handled; distances and sums use Python's
exact integers (sums can exceed 10^13).

## Usage

Grader mode (default): reads the single `$MAKEFUN_INPUT_DIR/<id>.in`
file (default `/input`) and writes `$MAKEFUN_OUTPUT_DIR/<id>.out`
(default `/output`), printing nothing.

```sh
python3 -P -s main.py
```

If no `.in` file is present it falls back to stdin → stdout:

```sh
$ printf '1\n5 6 2\n0 3\n0 1 4\n1 2 2\n3 2 1\n2 4 5\n0 4 10\n3 1 10\n' | python3 main.py
5 11
```

## Local results

All three public examples (`ex1-brief`, `ex2-edges`, `p1-practice`)
match the reference outputs exactly, as do 329 randomized/edge-case
maps checked against a Bellman-Ford brute force. On this machine
(Python 3.12; the grader runs 3.13) a full run including interpreter
start takes about 73 ms on the practice test and about 53–114 ms on
synthetic hidden-test-sized inputs (30k–80k roads), well inside the
0.75 s per-test cap.

## License

MIT — see [LICENSE](LICENSE).
