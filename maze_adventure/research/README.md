# Maze Adventure – Treasure Hunt research

Advanced Custom Project HD Band 2 research on BFS and A* in the existing game.

| Academic information | Value |
|---|---|
| Student | SY THO NGUYEN |
| Student ID | 105705546 |
| Course | COS10009 – Introduction to Programming |
| University | Swinburne University of Technology |
| Assessment | Custom Code D/HD; Custom Project HD Band 2 |
| Language and framework | Python; Pygame (game only) |

## Start here

Read `COS10009_HD_Band2_Research_SY_THO_NGUYEN.docx`, then inspect `PROTOCOL.md`, `summary.json` and `data/metadata.json`. The study uses 450 generated grids and 900 paired queries. It is separate from the game and does not verify the 50-stage campaign.

The main result is conditional: the existing A* implementation explores fewer cells, but for corner queries on perfect DFS mazes its median paired time is 1.272 times BFS. For local queries with loop density .4, its ratio is .572. These are measured implementation results on one machine, not a general claim about all A* implementations.

## Files

- `PROTOCOL.md`: question, hypotheses and method written before measurement; original hash retained.
- `snapshot/`: unchanged game maze generator and search implementations used in the experiment.
- `benchmark.py`: standard-library-only data collection and independent shortest-distance checks.
- `data/grids.json`: all grids with seeds, dimensions, density and grid SHA-256.
- `data/cases.json`: all query endpoints in execution order.
- `data/timings.csv`: 12,600 timed batches, ten calls each; no observations removed.
- `data/metrics.csv`: 1,800 algorithm-case records, median times and untimed search counters.
- `data/metadata.json`: machine, interpreter, timing clock, timestamp and source hashes.
- `analyze.py`: paired analysis, seed-cluster bootstrap and figures.
- `paired_results.csv`: 900 paired results; ratio below 1 favours A*.
- `summary.json`: group and size-specific summaries with confidence intervals.
- `figures/`: original plots from the data.
- `WALKTHROUGH.md`: explanations and a presentation guide; this is not a recorded video.
- `build_report.py`: rebuilds the Word report from the saved analysis.
- `MANIFEST_SHA256.json`: hashes of packaged evidence and authoring files.

## Reproduce

Use Python 3.13.5 to match the measured interpreter as closely as possible. A different machine or Python version can change timings. Run from this research directory:

```sh
python3 benchmark.py --output rerun_data
python3 -m venv .analysis_env
.analysis_env/bin/python -m pip install -r requirements-analysis.txt
.analysis_env/bin/python analyze.py --data rerun_data --output rerun_analysis
```

The benchmark refuses to overwrite an output directory containing metadata. Use a new directory for every run. To redraw the supplied results without collecting data again:

```sh
.analysis_env/bin/python analyze.py --data data --output reproduced_analysis
```

Analysis originally ran under bundled Python 3.12; measurement ran under game Python 3.13.5. This separation is intentional: plotting dependencies do not enter the measured searches. The Word builder additionally needs `python-docx` and expects the original folder layout. No Pygame installation or display is required for this experiment.

## Data definitions

`median_ns`: median of seven batch means, each containing ten full searches. `min_ns` and `max_ns`: minimum/maximum of those batch means. `expanded`: non-goal nodes for which neighbors were enumerated. `frontier_peak`: greatest number of queued entries, not byte usage. `pops`: all deque/heap removals including goal and stale entries. `path_steps`: shortest-path edges, excluding the start cell. `start` and `goal` in CSV are Python tuple strings; JSON endpoints are arrays. `density` is the fraction of eligible internal divider walls selected with a ceiling, not the proportion of all grid cells.

Group summaries combine five sizes and 30 seeds (150 cases). Size-specific strata have 30 seeds. Ratios are calculated within each paired case before taking the median; a ratio of group median times is a different statistic. Bootstrap intervals resample entire seed clusters across sizes; 2,000 resamples, seed 20261122. The repeated timed calls are not independent experimental units. Minimum-time sensitivity summaries are exploratory and were added during analysis.

## Authorship and submission

The research package and experiment were prepared and executed with Codex assistance at the student's request. The data are actual generated-maze measurements, not invented results. This does not claim independent student execution, a recorded walkthrough, tutor approval or a guaranteed grade. The student should understand the algorithms, verify the package, and follow the unit's actual AI-use declaration requirements. No personal reflection or tutor feedback has been invented.

The earlier learning summary's statement that no research had been completed describes the earlier version. This separate completed experiment supersedes that research-status statement; other outstanding gameplay validation remains outstanding.
