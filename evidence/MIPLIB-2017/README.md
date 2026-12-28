# MIPLIB 2017 railway experiments

[All 17 runs (CSV)](results.csv) · [MIPLIB models and reference solutions](https://miplib.zib.de/download.html) · [Frozen comparison](../../data/baselines/2026-11-11.json)

Gurobi reached its default optimality tolerance on 13 of 15 models. On the two timeouts, separate GPT-6.3 Astra + Gurobi runs reached the published objectives to numerical precision. Neither improved a library record. The catalogue keeps Gurobi as the primary experiment. The two additional observations are keyed by instance in `miplib_no_start` in the JSON download. All objectives are minimized.

| Instance | Gurobi incumbent | Gurobi gap | LLM + Gurobi objective | End-to-end seconds | Lower bound evidence |
|---|---:|---:|---:|---:|---|
| [icir97_potential](icir97_potential/llm/) | 6327.999984 | 0.2145% | 6325 | 616.455 | Numerical, E3 |
| [rail03](rail03/llm/) | −856.443982 | 3.5306% | −867.093965444444423991437 | 1136.586 | Exact, E1 |

## Conditions and files

Both series used the same original compressed MPS per instance, Gurobi 14.0.0, at most eight solver threads, seed 0 and a 9,000 s limit. Both hosts reported Xeon Silver 4210R CPUs with 20 physical cores and 40 logical processors. They were different machines. Times describe single runs, with different timing boundaries.

* **Gurobi** ran serially with no initial solution, a 32 GiB address-space limit and default relative and absolute gap tolerances (1e-4 and 1e-10). Wall time includes model reading. Solver time and the native gap are separate CSV fields. See each directory's model, solver solution, log, progress, settings and summary.
* **LLM + Gurobi** used high reasoning effort, no skill, one solve at a time, a 32 GiB service memory limit and a 32 GB solver soft limit. The prompt supplied no prior solution, target or baseline. Later solves could reuse candidates from that run. Wall time covers the entire service, including model calls. The archived launcher status “manual pending” predates the checks below. Tokens sum input and output, counting cached input once. Each llm directory includes the prompt, usage, launcher timing, progress without internal artifact paths, solver logs, parameter files and proof inputs. Internal sessions are excluded.

## Verification

From this directory, run `(cd rail03 && sha256sum -c SHA256SUMS)` or substitute any other instance. Catalogue hashes refer to the compressed model and archived solver solution. The independent baseline checks in verify.json refer to the decompressed solution and compressed model. CSV dates use China Standard Time.

The baseline checker recomputed variable bounds, integrality and original rows with absolute tolerance 1e-6 (E4). Objective agreement used the larger of 1e-6 absolute and 1e-9 relative. Numerical solver bounds are E3. The displayed gap uses the checked objective and the same run's lower bound. For mzzv11 the raw value −21718.000004004956 reflects small integrality violations. Rounding the integer variables yields an exactly feasible solution worth −21718. The CSV retains both values.

Run these checks with Python 3.10+ and assertions enabled. The first three independently evaluate the original MPS using integer solution values and decimal coefficients. In the sparse rail03 file missing columns mean zero.

```sh
python3 exact.py mzzv11
python3 exact.py icir97_potential
python3 exact.py rail03
(cd rail03/llm && python3 -I audit.py)
(cd icir97_potential && python3 llm/verify_icir.py)
```

**rail03.** The [proof](rail03/llm/proof.md) and [replay](rail03/llm/replay.log) cover 17,461 train paths. The checker reconstructs conflicts and conditional transitions from the MPS, verifies every reduction and replays 49 branch certificate nodes using integer weights. The resulting exact lower bound equals the feasible objective.

**icir97_potential.** The last command needs a licensed Gurobi installation. It reconstructs the lower bound independently of the archived LP. Each original pair of rows bounds a duration t = v − u + 60p. Summing the 406 cost-bearing durations reproduces every objective coefficient. Their lower limits sum to 6227. Dropping constraints and nonnegative excess durations outside three selected components gives a relaxation.

For any original feasible schedule, compare its phases with the checked solution. Translate all differences to fix the first root at zero. Shift each other root by whole periods into [−30,30]. Along each forest edge, choose the child's representative so that the difference reproduces the original duration change. This is possible because the change differs from the phase difference by a multiple of 60. Free integer windings on all non-tree edges absorb the remaining multiples. Thus every original solution projects to the relaxation, including schedules with fractional phases.

The fresh [four-thread replay](icir97_potential/llm/replay.log) used feasibility and integrality tolerances of 1e-9 and zero MIP gaps. It reproduced the original [raw check](icir97_potential/llm/solver/rawcheck.log) and [compressed solve](icir97_potential/llm/solver/triple.log) bound of 98. Adding 6227 gives 6325, matching the exact feasible objective. This lower bound relies on numerical branch and bound (E3). The independent replay time is excluded from experiment timings.
