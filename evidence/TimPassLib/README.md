# TimPassLib Gurobi baseline

The December 2026 run covers all 21 TimPassLib railway and urban rail instances tracked in the catalogue. Gurobi 14.0.0 ran with 8 threads, a 9,000-second time limit, and zero relative and absolute MIP gap targets. The runs used no LLM.

All 21 instances reached the time limit. The official TimPassLib checker accepted 12 exported timetables. Hamburg scored 140,833,625, an improvement of 17,295 over the catalogue's frozen 2026-11-11 reference.

[Download the 21-case results](results.csv). The `verified_objective` column gives the timetable objective recomputed by the checker using shortest-path passenger routing. The website shows `verified_gap_percent`, calculated as (verified objective − Gurobi lower bound) ÷ |verified objective| × 100. The solver incumbent, lower bound, and log-reported gap are recorded in the `gurobi_*` columns. A blank verified objective means the solver found no feasible solution within the time limit.

Each instance directory contains its LP model (`model.lp.gz`), solver log, and `SHA256SUMS`. The 12 cases with verified solutions also include the timetable, checker log, and compressed solver solution. The published solver logs use relative experiment paths and omit trailing spaces. The catalogue hashes the distributed model archive and the timetable. The CSV also gives the SHA-256 of the original uncompressed LP.

To replay verification, use the model's source instance ZIP linked in the CSV and the TimPassLib checker, distributed by the benchmark maintainers. Extract the instance data and use the directory containing `Events.csv`, `Activities.csv`, `OD.csv`, and `Config.csv`.

```sh
python verify.py path/to/instance path/to/Timetable.csv
```

The models are LP exports generated from the TimPassLib inputs. Source archives, source hashes, and the OpenLinTim revision are listed in the CSV. TimPassLib attributes the Hamburg input data to Deutsche Bahn AG under CC BY 4.0 and lists the applicable source terms for the other instances. [TimPassLib instance sources](https://timpasslib.aalto.fi/solutions.html) · [Official checker](https://timpasslib.aalto.fi/submit.html)
