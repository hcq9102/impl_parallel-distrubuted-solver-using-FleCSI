# Runtime Maintenance and Regression Procedure

## Version control

Maintain an isolated installation per backend and build type. Record FleCSI, HPX and Poisson source commit hashes, dirty working-tree status, compiler, Spack lockfile, CMake cache, launch parameters, CPU allocation, affinity and test logs. The supplied build scripts capture the available source revisions; add the complete environment manifest from the cluster before collecting production measurements.

## Regression triage

1. Reproduce on a known-good and known-bad pair with identical test inputs.
2. Classify as compile/link failure, crash, hang, numerical regression or performance regression.
3. For a hang, use a bounded timeout and collect thread backtraces, task/future dependency traces and runtime logs; do not treat timeout as a performance measurement.
4. Isolate one dependency change at a time.
5. Use Git bisect on the suspected repository. Rebuild all downstream targets required for each revision.
6. Mark candidate revisions using only the established reproducer; use skip for unrelated untestable build failures.
7. Validate the fix on the reproducer, backend unit tests, Poisson correctness and repeat the controlled benchmark.

```bash
git bisect start
git bisect bad BAD_COMMIT
git bisect good GOOD_COMMIT
# Rebuild and rerun the reproducer after each checkout.
git bisect reset
```

## Performance investigation

Instrument task scheduling, waiting, communication and numerical computation separately where supported. Compare Release builds under matched hardware allocations. Investigate task granularity and utilization before changing scheduling or synchronization. Only remove dependencies or synchronization proven unnecessary. Evaluate changes with repeated measurements and numerical checks. Store real profiler reports with the corresponding version pair.

## Known issue: measurement integrity

Check units on all timing print statements (e.g. microseconds versus milliseconds). Require completed work before stopping the timer. A separate independent reference helps distinguish a solver correctness issue from runtime integration. Never mix reference timings with actual FleCSI timings.

## Compatibility records

Use the CSV template in this directory. Populate from actual build and runtime test logs. Keep a log reference for each failure and patch. Record independently checked commits rather than mutable branch names. Do not infer pass/fail from a successful configuration alone.
