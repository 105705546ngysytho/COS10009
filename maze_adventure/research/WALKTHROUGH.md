# Research walkthrough and explanation notes

These notes support explanation in an interview or a self-recorded walkthrough. They are not evidence of a video recording. The selected Advanced route requires a research question, method and evidence; the supplied Intermediate route explicitly also asks for a recorded video.

## Suggested eight-minute walkthrough

1. **0:00–1:00 — Question and actual result.** Show the report overview. Explain that shortest-path correctness, node expansions and elapsed time are different outcomes. Point out the counterexample: corner queries on density-zero mazes.
2. **1:00–2:30 — Data structures.** Open `snapshot/pathfinding.py`. Explain BFS's deque, parents-as-visited mapping and reconstruction. Trace A*'s g score, Manhattan h, heap tuple and stale-entry guard. Both functions return endpoint-inclusive paths or an empty list.
3. **2:30–3:30 — Why Manhattan works here.** From (1,1) to (4,3), h=5. Every legal move changes one coordinate by one. Obstacles may add steps, but cannot make fewer than five steps possible. Adjacent cells satisfy h(u) <= 1+h(v). Diagonal moves or cheaper special edges would require reconsidering the heuristic.
4. **3:30–4:30 — Experimental controls.** Show `PROTOCOL.md` and one entry in `data/cases.json`. Explain equal grids/endpoints, 30 seeds, five sizes, three densities, two regimes, and randomized execution order. Distinguish 900 query cases from 126,000 timed calls.
5. **4:30–5:30 — Evidence quality.** Show `oracle_distances`, `validate` and untimed `profile` in `benchmark.py`. Counters do not slow down timed functions. Explain the independent oracle still uses BFS logic, so mathematical reasoning and boundary fixtures supplement it.
6. **5:30–6:30 — Results.** Open timing and expansion figures. Ratios below 1 favor A*. Explain why fewer expansions may be offset by heap, heuristic and bookkeeping costs; this mechanism is an interpretation, not an isolated causal measurement.
7. **6:30–7:30 — Uncertainty and contradiction.** Show the .4 corner interval crossing 1 and the local-query result contradicting H3. Explain seed-cluster resampling and single-machine limits. Do not claim a confidence interval guarantees the true effect lies inside it.
8. **7:30–8:00 — Design implications.** Explain the common function interface, why no runtime change follows automatically from a microbenchmark, and the next experiment: actual ghost target traces, tie-break variants and full-frame profiling.

## Questions to answer in your own words

- Why can the first BFS discovery be used as the shortest path only for equal-cost edges?
- What are g, h and f? Why stop when the goal is removed from the priority queue?
- Why does `(f, g, cell)` prefer smaller g on an equal f? How could this affect corner queries?
- Why is `frontier_peak` not a memory-in-bytes measurement?
- Why does the density-zero result not contradict A* shortest-path optimality?
- Why are 126,000 calls not 126,000 independent maze samples?
- What is controlled by seeds, and what remains variable on a rerun?
- Why can local distance drop from six to two after opening walls?
- Which result contradicted the original prediction, and how was it reported?
- Which findings support retaining A* for chase behavior, and which claims require actual gameplay measurements?

Use real rerun output if demonstrating execution. Do not describe this guide as an already recorded video or claim checks of the complete game.
