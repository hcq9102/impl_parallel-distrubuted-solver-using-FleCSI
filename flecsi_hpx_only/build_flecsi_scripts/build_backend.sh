#!/usr/bin/env bash
set -euo pipefail
# Run inside a compatible Spack environment with the historical source checked out.
# Usage: FLECSI_SRC=/path/to/flecsi ./build_backend.sh Release
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
backend=hpx; type="${1:-Release}"
case "$type" in Debug|Release) ;; *) echo "unsupported build type" >&2; exit 2;; esac
: "${FLECSI_SRC:?set FLECSI_SRC to a compatible historical checkout}"
command -v cmake >/dev/null
src="$(cd "$FLECSI_SRC" && pwd)"
build="$root/build/flecsi-$backend-$type"; prefix="$root/install/flecsi-$backend-$type"
mkdir -p "$build"
git -C "$src" rev-parse HEAD > "$build/flecsi_commit.txt"
git -C "$src" status --short > "$build/flecsi_tree_status.txt"
if [[ -n "${HPX_SRC:-}" ]]; then
  git -C "$HPX_SRC" rev-parse HEAD > "$build/hpx_commit.txt"
  git -C "$HPX_SRC" status --short > "$build/hpx_tree_status.txt"
fi
cmake -S "$src" -B "$build" -DFLECSI_BACKEND="$backend" \
  -DENABLE_FLOG=ON -DENABLE_UNIT_TESTS=ON -DCMAKE_BUILD_TYPE="$type" \
  -DCMAKE_INSTALL_PREFIX="$prefix" 2>&1 | tee "$build/configure.log"
cmake --build "$build" --parallel 2>&1 | tee "$build/build.log"
ctest --test-dir "$build" --output-on-failure --timeout "${TEST_TIMEOUT:-120}" 2>&1 | tee "$build/ctest.log"
cmake --install "$build" 2>&1 | tee "$build/install.log"
