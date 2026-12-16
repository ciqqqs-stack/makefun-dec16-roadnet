"""32 Road Networks: Fastest Python Shortest Paths.

Multi-source Dijkstra per map, tuned for CPU time:
- Bulk integer parsing through the standard library's C JSON scanner
  (_json, the accelerator behind json) after turning the whitespace
  separators into commas; falls back to map(int, data.split()) if the
  input is not in the brief's exact layout or _json is unavailable.
  This avoids compiling the pure-Python json/heapq modules on every run.
- Roads packed into single ints (w << 13) | v in per-node adjacency
  lists; self-loops dropped while building.
- Dense maps (n*n < m, many parallel roads) are deduplicated through
  a flat n*n matrix keeping only the shortest road per ordered pair.
- Heap entries packed into single ints (dist << 13) | node, pushed and
  popped with _heapq's C functions; stale entries skipped by comparing
  against the distance array. Counting/summing happens when a node is
  settled, and the search stops as soon as every node is settled.

Reads $MAKEFUN_INPUT_DIR/<id>.in (default /input) and writes
$MAKEFUN_OUTPUT_DIR/<id>.out (default /output). If no .in file is
present, reads stdin and writes stdout instead.
"""

import os
from _heapq import heappop, heappush
from itertools import islice

try:
    import _json

    class _ScannerContext:
        strict = True
        object_hook = None
        object_pairs_hook = None
        parse_int = int
        parse_float = float
        parse_constant = float
        memo = {}

    _scan = _json.make_scanner(_ScannerContext())
except Exception:  # pragma: no cover - _json is part of CPython
    _scan = None

INF = 1 << 62
_SEPARATORS = bytes.maketrans(b"\n ", b",,")


def parse_ints(data):
    """All integers in data as a list, fastest path first."""
    if _scan is not None:
        try:
            # One C translate pass turns every separator into a comma,
            # giving a JSON array the C scanner parses in one go.
            text = b"[" + data.strip().translate(_SEPARATORS) + b"]"
            return _scan(text.decode(), 0)[0]
        except Exception:
            pass
    return list(map(int, data.split()))


def solve(data):
    nums = parse_ints(data)
    if not nums:
        return ""
    it = iter(nums)
    out = []
    push = heappush
    pop = heappop
    for _ in range(next(it)):
        n = next(it)
        m = next(it)
        s = next(it)
        hubs = [next(it) for _ in range(s)]
        if s >= n and len(set(hubs)) == n:
            # Every node is a hub: all reachable at distance 0, so the
            # roads never need building; just skip their tokens.
            list(islice(it, 3 * m))
            out.append(f"{n} 0")
            continue
        if n * n < m:
            # Dense map: keep only the shortest parallel road per pair.
            mat = [INF] * (n * n)
            eit = islice(it, 3 * m)
            for u, v, w in zip(eit, eit, eit):
                idx = u * n + v
                if w < mat[idx]:
                    mat[idx] = w
            adj = [
                [(w << 13) | v for v, w in enumerate(mat[u * n:(u + 1) * n])
                 if w < INF and v != u]
                for u in range(n)
            ]
        else:
            adj = [[] for _ in range(n)]
            appends = [lst.append for lst in adj]
            eit = islice(it, 3 * m)
            for u, v, w in zip(eit, eit, eit):
                if u != v:
                    appends[u]((w << 13) | v)
        dist = [INF] * n
        heap = []
        for h in hubs:
            if dist[h]:
                dist[h] = 0
                heap.append(h)
        cnt = 0
        total = 0
        while heap:
            key = pop(heap)
            u = key & 8191
            d = key >> 13
            if d != dist[u]:
                continue
            cnt += 1
            total += d
            if cnt == n:
                break
            for e in adj[u]:
                v = e & 8191
                nd = d + (e >> 13)
                if nd < dist[v]:
                    dist[v] = nd
                    push(heap, (nd << 13) | v)
        out.append(f"{cnt} {total}")
    return "\n".join(out) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        names = [name for name in os.listdir(in_dir) if name.endswith(".in")]
    except OSError:
        names = []
    if not names:
        import sys

        data = sys.stdin.buffer.read()
        if data.strip():
            sys.stdout.write(solve(data))
        return
    for name in names:
        with open(os.path.join(in_dir, name), "rb") as f:
            data = f.read()
        result = solve(data)
        with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as f:
            f.write(result)


if __name__ == "__main__":
    main()
