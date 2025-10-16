# Poisson Benchmark Integration

The standalone FleCSI Poisson application is built independently against the two installed backends using package discovery (CMAKE_PREFIX_PATH). Use the actual source revision supporting the historical backend and inspect its solver implementation and command-line options before benchmarking. The current official tutorial is not assumed to be compatible with the historical HPX backend.

## Numerical reference

The independent reference solves -Laplacian(u)=f on a rectangular unit square with homogeneous Dirichlet boundary conditions. It uses a five-point finite-difference stencil over nx by ny interior points and a manufactured sampled sine solution. The discrete RHS is formed with the discrete eigenvalue so the sampled solution is exact for that discrete operator. Jacobi uses two buffers and computes a global L2 relative residual on completed iterates. The independent reference uses exactly one process.

This is a reference test problem, not an assertion that the upstream Poisson implementation uses Jacobi, the same boundary conditions, mesh or convergence rule. To compare with it, configure the application for the identical discrete problem or provide an appropriate independent reference for the actual configured problem.

## Metric contract

Report exactly one machine-readable line on designated output locality per completed solve:

```text
BENCHMARK_RESULT {"solver_seconds":1.25,"iterations":100,"relative_residual":1e-9,"max_abs_error":1e-8}
```

The values above illustrate the schema only. Use actual computed values when integrating with the application. An existing format can instead be parsed by adding result_regex to a configuration; it must produce exactly one match with named groups solver_seconds, iterations, relative_residual and max_abs_error. Do not infer numerical values from exit status or fill absent metrics with fabricated values.

- solver_seconds: monotonic elapsed time of the completed solve; aggregate max over participating localities if applicable.
- iterations: actual iterations completed.
- relative_residual: agreed global residual norm divided by RHS norm (define handling when the RHS vanishes).
- max_abs_error: global maximum absolute error relative to the chosen reference.

If timing is taken around asynchronous submissions, add the correct completion mechanism for that historical runtime. Do not measure only the submissions. Before recording data, validate the units and compare an independent wall-clock measurement. Record timing scope and metric definitions with each case.

## Backend configuration

Select the site-supported launcher and verify that it creates the requested HPX localities; the historical FleCSI interface forwards HPX thread arguments through the backend-args option. The fixed nominal 40-worker matrix is 4x10, 8x5, 20x2, and 40x1. Use this as a configuration sweep, not a scaling experiment. The benchmark template includes this sweep but does not specify a guessed Poisson CLI; fill in the actual flags first.

For conventional strong scaling, hold global grid and solver settings fixed, increase resources, and use a named baseline. For weak scaling, grow the mesh with allocated workers, and check that iteration counts and work per worker remain comparable. Locality count and HPX thread count do not by themselves establish equivalent physical allocations.
