#!/usr/bin/env python3
"""Shortest Path Blitz — fastest multi-source shortest path solver.

Reads one case from /input/<id>.in, writes answers to /output/<id>.out.
Pure standard library, exact integer arithmetic (no floats anywhere).

Design:
  * bulk parse: one read, one map(int) batch
  * flat CSR adjacency (counting sort), self-loops dropped, parallel
    edges collapsed to the minimum weight at build time
  * queries grouped by source; one Dijkstra per distinct source,
    repeated (s, t) pairs deduplicated, s == t answered 0 directly
  * per-source early stop: the run ends as soon as its last distinct
    target is popped from the heap (settle-on-pop, never on-push)
  * slim inner loop with locals bound; lazy deletion in the heap
"""

import os

from heapq import heappop, heappush

INF = 1 << 62


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

    names = os.listdir(in_dir)
    fname = None
    for n in names:
        if n.endswith(".in"):
            fname = n
            break
    if fname is None:
        raise SystemExit("no .in file in " + in_dir)
    case_id = fname[:-3]

    with open(os.path.join(in_dir, fname), "rb") as f:
        data = f.read().split()
    nums = list(map(int, data))

    n = nums[0]
    m = nums[1]
    q = nums[2]

    # ---- build CSR, collapsing parallel edges to the minimum weight ----
    # key = u * n + v ; self-loops can never improve a non-negative
    # shortest path (and s == t is 0), so they are dropped here.
    best = {}
    idx = 3
    for _ in range(m):
        u = nums[idx]
        v = nums[idx + 1]
        w = nums[idx + 2]
        idx += 3
        if u == v:
            continue
        key = u * n + v
        old = best.get(key)
        if old is None or w < old:
            best[key] = w

    off = [0] * (n + 1)
    for key in best:
        off[key // n + 1] += 1
    for i in range(n):
        off[i + 1] += off[i]
    e = len(best)
    to = [0] * e
    wt = [0] * e
    fill = off[:n]
    for key, w in best.items():
        u = key // n
        p = fill[u]
        fill[u] = p + 1
        to[p] = key - u * n
        wt[p] = w

    # ---- group queries by source, dedupe (s, t), s == t is 0 ----
    ans = [-1] * q
    # source -> {target: [answer indices]}
    by_src = {}
    for qi in range(q):
        s = nums[idx]
        t = nums[idx + 1]
        idx += 2
        if s == t:
            ans[qi] = 0
            continue
        tgt = by_src.get(s)
        if tgt is None:
            by_src[s] = {t: [qi]}
        else:
            lst = tgt.get(t)
            if lst is None:
                tgt[t] = [qi]
            else:
                lst.append(qi)

    # ---- one Dijkstra per distinct source, early stop on last target ----
    for s, tgt in by_src.items():
        if off[s] == off[s + 1]:
            continue  # source has no outgoing edges: all stay -1
        dist = [INF] * n
        dist[s] = 0
        heap = [(0, s)]
        rem = len(tgt)
        while heap:
            d, u = heappop(heap)
            if d != dist[u]:
                continue
            lst = tgt.pop(u, None)
            if lst is not None:
                for qi in lst:
                    ans[qi] = d
                rem -= 1
                if rem == 0:
                    break
            ou = off[u]
            for k in range(ou, off[u + 1]):
                v = to[k]
                nd = d + wt[k]
                if nd < dist[v]:
                    dist[v] = nd
                    heappush(heap, (nd, v))

    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, case_id + ".out"), "w") as f:
        f.write("\n".join(map(str, ans)))
        f.write("\n")


if __name__ == "__main__":
    main()
