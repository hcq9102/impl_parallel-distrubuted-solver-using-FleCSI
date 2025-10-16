# Historical toolchain setup

Select a checked-out FleCSI revision that actually supports HPX and an HPX revision that it can build against. Do not use an unpinned moving branch for a controlled benchmark.

The previous HPC setup uses GCC 12.2.0, Spack, SLURM and a custom FleCSI package repository. Example commands after activating the matching Spack version and loading compiler/tool modules:

```bash
spack env create poisson-hpx
spack env activate poisson-hpx
spack repo add /path/to/flecsi/spack-repo
spack add flecsi%gcc@12.2.0 backend=hpx +flog ^hpx ^boost@1.80.0
spack concretize
spack install
```

Resolve the exact compatible HPX version/commit in the spec before installation, save spack.yaml and spack.lock, and store dependency metadata. The flags and Spack package repository layout are version-dependent. Source builds may use a Spack environment containing only the necessary dependencies instead of installing a second copy of FleCSI. Use the same compiler and FleCSI source revision when comparing HPX configurations or isolating HPX updates.
