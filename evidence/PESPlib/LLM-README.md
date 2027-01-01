# PESPlib experiments with GPT‑6.3 Astra and Gurobi

[Results and evidence for all 18 instances (CSV)](llm-results.csv) · [Solver-only experiment and model files](README.md)

The experiments used GPT‑6.3 Astra with high reasoning effort and Gurobi 14.0.0 with seed 0. Each instance had a 150-minute wall-clock budget, including analysis, optimization and validation, and an 8-thread budget for solver calls. Each run started from the instance and its cycle-basis LP, with no historical solution or external warm start. Solver calls could reuse candidates from the same run.

The feasible objective is the weighted slack recomputed by the official PESPlib verifier with a 60-minute period. The LP files linked from the evidence directories match the models used in the solver-only runs. The global lower bound comes from a nonnegative integer combination of valid periodic cycle inequalities, with a correction from the original activity bounds and rounding up to an integer. The gap is (verified objective − certified lower bound) / |verified objective|. Any Gurobi-reported numerical global bound is listed separately in the CSV.

The 18 verified objectives improve on the corresponding solver-only experiments. Compared with the catalogue’s published reference values at the time of this submission, 13 are lower, three match and two are higher. These are experimental results awaiting review. The comparisons do not update the PESPlib reference values.

Each instance’s `llm/` directory contains the final timetable (`solution.txt`), its native solver solution, the final lines of the official verifier output, the final bound certificate and the archived integer check. All 18 bound certificates were replayed against their original instances. `result.json` records the artifact paths and input hashes. Solver logs included in each bundle are selected logs; local paths and license metadata may be elided. To recheck the timetable, use the official verifier and original instance described in the [solver-only documentation](README.md).


To check a certificate for R1L1, place the original `R1L1.txt` in `R1L1/inputs/` and work from `R1L1/llm/`:

```sh
sha256sum -c SHA256SUMS
gzip -dc certificate/splitE5.txt.gz > /tmp/R1L1-splitE5.txt
python3 scripts/check_strong.py /tmp/R1L1-splitE5.txt
```

For other instances, use the certificate and script named in `result.json`, with the corresponding original input in the sibling `inputs/` directory. The R1L4 checker takes the input path as its first argument and the decompressed certificate path as its second argument.
