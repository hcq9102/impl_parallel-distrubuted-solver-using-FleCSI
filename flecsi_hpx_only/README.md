# Performance Analysis of the HPX Backend of FleCSI

**Project period:** February 2024 – May 2025

Build, validate, benchmark and maintain the FleCSI HPX execution backend using a distributed Poisson solver. The project covers dependency management, task performance, runtime stability, correctness checks, benchmark automation and technical handoff.

## Project structure

```text
build_flecsi_scripts/   HPX backend and Poisson build scripts
benchmarks/             Execution, collection, comparison, plots
configs/                Test and HPX benchmark configurations
reference/              Independent serial numerical reference
tests/                  Tooling unit tests
results/reference/      Measured serial reference test logs
results/fixtures/       Synthetic reporting fixtures
docs/                   Solver integration and runtime maintenance
WORK_LOG.md             Milestone plan and current verification
```

## Build the HPX backend and application

Activate a compatible Spack dependency environment, then set FLECSI_SRC, HPX_SRC and POISSON_SRC to the corresponding checked-out sources. Select revisions supporting the historical FleCSI HPX backend. See build_flecsi_scripts/historical_spack.md.

Use the build type as the only argument:

```bash
./build_flecsi_scripts/build_backend.sh Release
./build_flecsi_scripts/build_backend.sh Debug
./build_flecsi_scripts/build_poisson.sh Release
```

The scripts capture source revisions, dirty-tree status, CMake logs and CTest outcomes in separate build trees.

## Run HPX benchmarks

Configure POISSON_HPX_EXE and HPX_LAUNCHER for the installed application and cluster. The configuration template covers 4x10, 8x5, 20x2 and 40x1 locality/worker configurations. Confirm the supported launch syntax, actual executable flags, numerical problem and tolerance. Copy configs/flecsi.template.json to configs/flecsi.json, enter actual full commit IDs and define case arguments. Do not use a template unchanged for a real run.

```bash
./benchmarks/run_hpx.sh configs/flecsi.json results/flecsi_run_001
python3 benchmarks/analyze.py results/flecsi_run_001/runs.csv --out results/flecsi_run_001/summary.csv
python3 benchmarks/plot.py results/flecsi_run_001/summary.csv --out results/flecsi_run_001/figures
```

See docs/solver_integration.md for the structured metric output and correctness thresholds. Performance configuration comparisons require equivalent workloads, documented timing scope and controlled CPU allocations.

## Numerical reference and tests

The independent serial C++17 reference validates a manufactured-solution Poisson problem. It does not exercise the HPX backend and is not a backend performance comparator.

```bash
make -C reference
python3 -m unittest discover -s tests -v
python3 benchmarks/run.py configs/serial_reference.json --out results/reference_run
python3 benchmarks/analyze.py results/reference_run/runs.csv --out results/reference_run/summary.csv
python3 -m pip install -r requirements.txt
python3 benchmarks/plot.py results/reference_run/summary.csv --out results/reference_run/figures
```

## Runtime regression check

Compare matched known-good and candidate configurations using the same numerical workload:

```bash
python3 benchmarks/compare.py BASELINE/summary.csv CANDIDATE/summary.csv --max-slowdown-pct 10
```

The threshold is a configurable review gate. See docs/runtime_maintenance.md for debugging and version tracking.

## Verification

The serial reference and Python tests have been run locally. The production runtime build and HPX benchmark require compatible FleCSI/HPX installations and have not been run in this environment. Results in results/reference are actual local reference runs; results/fixtures contain synthetic examples, not measured backend performance. The project period identifies the requested scope; the milestone schedule is a planning outline, not verified dates of historical completed work.

References: [FleCSI Poisson application](https://flecsi.github.io/flecsi/tutorial/poisson.html); [historical HPX build and testing reference](https://github.com/hcq9102/impl_parallel-distrubuted-solver-using-FleCSI).
