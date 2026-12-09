"""Shortest-path solver for the Shortest Path Blitz bounty.

Reads one case from /input/<id>.in, writes answers to /output/<id>.out.
Pure standard library, exact Python integers, no floats, no stdin/stdout.

Method: one Dijkstra per distinct source, queries grouped by source,
targets settled on pop with early stop. Distances and heap keys are
packed into single ints (distance in the high bits, node in the low
bits) so a relaxation is one integer addition and one comparison.
The distance array is fresh per source when that is cheap, otherwise
a single shared array is reused and only the nodes touched by the
current search are reset to infinity afterwards.
"""

import gc
import os
from heapq import heappop, heappush

gc.disable()

INF = 1 << 127
FRESH_BUDGET = 2_500_000


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    in_name = None
    for name in sorted(os.listdir(in_dir)):
        if name.endswith(".in"):
            in_name = name
            break
    with open(os.path.join(in_dir, in_name), "rb") as f:
        data = list(map(int, f.read().split()))
    n = data[0]
    m = data[1]
    q = data[2]

    sh = max(1, (n - 1).bit_length())
    mask = (1 << sh) - 1

    # Adjacency: one list per node, each edge packed as (w << sh) | v.
    # Self-loops and heavier parallel edges can stay: with w >= 0 they
    # never pass the strict "<" relaxation test, so keeping them is
    # exactly equivalent to dropping them at build time.
    adj = [[] for _ in range(n)]
    flat = data[3:3 + 3 * m]
    for u, v, w in zip(flat[0::3], flat[1::3], flat[2::3]):
        adj[u].append((w << sh) | v)

    # Queries: pack (s, t) into one int, dedupe, sort. Sorted packed
    # keys group by source, so each source's targets form one slice.
    qb = 3 + 3 * m
    qflat = data[qb:qb + 2 * q]
    qkeys = [(s << sh) | t for s, t in zip(qflat[0::2], qflat[1::2])]
    ukeys = sorted(set(qkeys))
    srcs = sorted({k >> sh for k in ukeys})

    ans = {}
    fresh = len(srcs) * n <= FRESH_BUDGET
    dist = [INF] * n

    i = 0
    total = len(ukeys)
    for s in srcs:
        hi_key = (s + 1) << sh
        j = i
        while j < total and ukeys[j] < hi_key:
            j += 1
        targets = {k & mask for k in ukeys[i:j]}
        i = j
        s_key = s << sh
        if not adj[s]:
            # No edge out of s: only s itself is reachable (distance 0).
            for t in targets:
                ans[s_key | t] = 0 if t == s else -1
            continue
        rem = len(targets)
        if fresh:
            dist = [INF] * n
            touched = None
        else:
            touched = [s]
        dist[s] = s  # packed key for distance 0 at node s
        heap = [s]
        while heap:
            x = heappop(heap)
            u = x & mask
            if x != dist[u]:
                continue  # stale heap entry
            if u in targets:
                ans[s_key | u] = x >> sh
                targets.discard(u)
                rem -= 1
                if rem == 0:
                    break
            b = x - u  # == dist(u) << sh, low sh bits all zero
            for e in adj[u]:
                nk = b + e  # == ((dist(u) + w) << sh) | v, no carry
                v = nk & mask
                if nk < dist[v]:
                    if not fresh and dist[v] == INF:
                        touched.append(v)
                    dist[v] = nk
                    heappush(heap, nk)
        if not fresh:
            for v in touched:
                dist[v] = INF

    out_lines = "\n".join(str(ans.get(k, -1)) for k in qkeys)
    os.makedirs(out_dir, exist_ok=True)
    out_name = in_name[:-3] + ".out"
    with open(os.path.join(out_dir, out_name), "w") as f:
        f.write(out_lines)
        f.write("\n")


if __name__ == "__main__":
    main()
    # Output file is already closed above; skip interpreter teardown.
    os._exit(0)
