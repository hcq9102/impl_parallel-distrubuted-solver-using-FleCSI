#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
: "${POISSON_SRC:?set POISSON_SRC to the compatible standalone Poisson source tree}"
backend=hpx; type="${1:-Release}"
case "$type" in Debug|Release) ;; *) exit 2;; esac
src="$(cd "$POISSON_SRC" && pwd)"
prefix="${FLECSI_PREFIX:-$root/install/flecsi-$backend-$type}"
[[ -d "$prefix" ]] || { echo "Missing matching FleCSI installation: $prefix" >&2; exit 2; }
build="$root/build/poisson-$backend-$type"; mkdir -p "$build"
git -C "$src" rev-parse HEAD > "$build/poisson_commit.txt"
cmake -S "$src" -B "$build" -DCMAKE_PREFIX_PATH="$prefix${CMAKE_PREFIX_PATH:+;$CMAKE_PREFIX_PATH}" \
  -DCMAKE_BUILD_TYPE="$type" -DENABLE_UNIT_TESTS=ON 2>&1 | tee "$build/configure.log"
cmake --build "$build" --parallel 2>&1 | tee "$build/build.log"
ctest --test-dir "$build" --output-on-failure --timeout "${TEST_TIMEOUT:-120}" 2>&1 | tee "$build/ctest.log"
