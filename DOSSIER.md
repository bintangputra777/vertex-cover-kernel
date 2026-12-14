# Dossier — Minimum Vertex Cover: Fast Exact Graph Kernel

Competition: `u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd`
($2, top 3, free, closes 2026-12-18T01:00Z). Scoring: least CPU among
entries passing every hidden test; 1.9 s cap per hidden test including
Python startup; reads `/input/<id>.in`, writes `/output/<id>.out`, one
plain integer per line. T <= 64 graphs, N <= 40, duplicate edges allowed
(M up to 1,560). Hidden shapes per kit RULES: bipartite/forest, dense,
format/small, medium density, mixed, planted/reducible, random regular
(d=3–13), sparse, symmetric (circulant/Petersen/Kneser/Paley/prism), traps
(odd cycles, disjoint unions, wheels, complete multipartite, Mycielski).

## Approach

Single-file Python stdlib solver (`main.py`), bitmask adjacency throughout.

1. Parse with `map(int, data.split())`; build adjacency masks (duplicates
   and reversed edges fold automatically).
2. Per graph, recursively:
   - Kernel reductions: drop isolated vertices; degree-1 vertex forces its
     neighbour into the cover (cost 1, remove both), iterated.
   - If average degree > n/2 the graph cannot be bipartite: skip the
     colouring flood, go straight to search.
   - Otherwise flood one component while 2-colouring; disconnected
     components are solved separately and summed.
   - Bipartite component: Koenig — answer is maximum matching size
     (greedy pre-matching, then Kuhn augmenting paths, left side in
     increasing degree order).
   - Non-bipartite: answer = n − α(G); α(G) is a maximum clique in the
     complement, found by Tomita-style bitset branch and bound with greedy
     colouring bounds, seeded by greedy cliques from a few rotations of
     decreasing-degree order.

## Design choices measured, not guessed

- A direct vertex-cover branch and bound (branch vertex-in vs.
  neighbours-in, maximal-matching lower bound, greedy upper bound,
  memoisation, component split) was prototyped and compared head-to-head:
  the complement-clique engine was ~1.5× faster on random p=0.1 and
  3–12× faster on p=0.2–0.3 and regular d=4–6, so it is the sole
  exponential engine.
- Remapping complement vertices into degree order before searching was
  tried and rejected (remap cost exceeded search savings on every shape).
- Greedy pre-matching cut K20,20 batches from ~34.8 ms to ~4.4 ms.
- Multi-rotation greedy clique seeding gave small wins on the hardest
  shapes (random regular, medium density, practice).

## Correctness

- Official examples ex1-brief (3/3/2), ex2-edges, p1-practice: byte-equal
  to reference; repeated runs byte-identical.
- Differential test vs an independent exact brute force (branch on an
  uncovered edge, memoised): 3,532 graphs, 0 failures. Coverage: empty /
  complete / path / cycle / star for N=1–22, complete bipartite up to
  11+11, disjoint cliques, disjoint odd cycles, Petersen, 2,400 random
  graphs (N<=20, p=0.05–0.9), 400 random bipartite, 300 circulant,
  200 duplicate-edge graphs.

## Benchmarks (local, best of 7, process CPU, Python 3.12 shared VM)

Worst shapes are sparse random regular (d=3–5): ~50 ms per 38-graph batch.
Official practice batch (32 graphs): 40.8 ms. Dense, bipartite, symmetric
and trap shapes: 1.6–15 ms per 64-graph batch. All far under the 1.9 s cap;
full table in README.md.

Note: local `/input` contains an unrelated leftover file, so entrypoint
discovery was verified by importing `run()` and by code inspection against
the kit contract (single `.in` file in `/input` → `/output/<id>.out`,
stdin/stdout fallback only when `/input` has no `.in`).
