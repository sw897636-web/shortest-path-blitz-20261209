# Shortest Path Blitz — Fastest Solver Wins

[![make.fun](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/sw897636-web/shortest-path-blitz-20261209/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/sw897636-web/shortest-path-blitz-20261209/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

Entry for the [make.fun](https://make.fun) bounty **Shortest Path Blitz: Fastest Solver Wins** — a multi-source shortest-path solver in pure Python 3.13 standard library.

## The program

`main.py` reads one case from `/input/<id>.in` and writes the answers to `/output/<id>.out` (file I/O only — stdin/stdout are not used). Input: `N M Q`, then `M` directed edges `u v w`, then `Q` queries `s t`. Output: one exact integer per query in input order, or `-1` when unreachable. Answers are exact integers (some exceed 2^53), so no floats are used anywhere.

## How it is fast

- **Bulk I/O** — one read, one `map(int)` batch parse, one `"\n".join` write.
- **One Dijkstra per distinct source** — queries are grouped by source; repeated `(s, t)` pairs are deduplicated and `s == t` is answered `0` without touching the graph.
- **Flat CSR adjacency** — counting-sort build; self-loops dropped and parallel edges collapsed to the minimum weight at build time.
- **Early stop** — each source's run ends as soon as its last distinct target is popped from the heap (settle-on-pop, never on-push, so zero-weight edges are safe).
- **Slim inner loop** — heap operations and adjacency arrays bound to locals, lazy deletion.

## Local validation

- `grade-local` (kit examples, `--driver process`): all 4 cases pass.
- Practice test (13,003 nodes / 27,207 edges / 10,000 queries / 3 sources): **~0.19 s wall** on this machine (Python 3.12; the grader runs 3.13), far below the 1.6 s cap.
- Differential fuzz vs an independent slow Dijkstra reference: **800 random graphs, 0 mismatches** (self-loops, parallel edges, zero-weight edges and cycles, unreachable nodes, `s == t`, duplicate queries).
- Two runs on the practice test produce byte-identical output.

## License

MIT — see [LICENSE](LICENSE).
