# PESPlib: OpenLinTim cycle-basis models solved with Gurobi

[Results for all 18 instances (CSV)](results.csv) · [PESPlib data and verifier](https://timpasslib.aalto.fi/pesplib.html) · [Frozen baseline](../../data/baselines/2026-11-11.json)

The catalogue reports the objective recomputed by the **official PESPlib verifier** from each saved timetable. All 18 solutions are feasible. All runs reached the time limit. No run improved the frozen best feasible value or the published lower bound.

See [GPT‑6.3 Astra and Gurobi experiments](LLM-README.md) for the assisted runs and their validation evidence.

## What the numbers mean

The period is 60 minutes. For activity \(a\), the integer duration lies between its lower and upper bounds. On each fundamental cycle the signed durations sum to an integer multiple of 60. The model minimizes weighted slack, with the weighted lower bounds subtracted before optimization.

Each row in [results.csv](results.csv) gives the official verified objective and the solver objective separately. The two agree on every instance. Feasible objectives have E2 evidence. The solver bounds have E3 evidence and are numerical estimates without independently replayable proofs. The solver gap uses the incumbent and solver bound for that run. The catalogue’s reference bounds and gaps retain their published values.

## Recheck a solution

Download the official [verification.cpp](https://timpasslib.aalto.fi/data/verification.cpp) and the matching instance from [Set-01](https://timpasslib.aalto.fi/data/pesplib/set-01.tar.gz) or [Set-03](https://timpasslib.aalto.fi/data/pesplib/set-03.tar.gz) for R1L1v and R4L4v. The CSV includes input SHA-256 hashes. For R1L1, run these commands from this directory with the downloaded files available locally:

```sh
c++ -O2 -std=c++98 verification.cpp -o verification
./verification R1L1.txt R1L1/solution.txt
(cd R1L1 && sha256sum -c SHA256SUMS)
```

Check for both `Timetable is feasible.` and the integer following `Objective is`. The source used for verification has SHA-256 `7f126918a188ec58f89af092b4b3ac3b74d3b82d3e60b8cba92ab585c1230c8b`. Each `verify.log` retains the final feasibility and objective lines. A second check reconstructed event times modulo 60 from the durations and recomputed the weighted slack.

## Reproduce a solve

The LP files were exported from [OpenLinTim cb_ip](https://gitlab.com/lintim/openlintim/-/tree/f3f2be3f2ac4ffa1935400d3f0b76fa0bac8fc05/src/timetabling/periodic/cycle-base) with all activities retained. Gurobi 14.0.0 ran two instances concurrently on a dual Intel Xeon Silver 4210R system, with 8 threads per model, 9,000 seconds per instance, relative gap target 0.0001, default seed 0, and no warm start. The solver ran without an LLM. Parallel runs with wall-clock limits may find different incumbents.

Each directory contains the LP (`model.lp.gz`), the PESPlib activity durations (`solution.txt`), the native Gurobi solution (`solver.sol.gz`), the solver log, the verification output and file checksums. The catalogue hashes the compressed LP as stored. The CSV also gives the hash of the original uncompressed LP. To run a separate solve, use a new output directory with a licensed Gurobi installation:

```sh
mkdir -p rerun/R1L1
gzip -dc R1L1/model.lp.gz > rerun/R1L1/model.lp
gurobi_cl TimeLimit=9000 Threads=8 MIPGap=0.0001 Seed=0 \
    LogFile=rerun/R1L1/gurobi.log ResultFile=rerun/R1L1/solver.sol rerun/R1L1/model.lp
```

In a native solution, each `tension_<id>` variable gives an activity duration. Write its ID and rounded integer duration separated by a semicolon, then run the official checker on the resulting file.
