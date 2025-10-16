#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
: "${POISSON_HPX_EXE:?set matching executable}"
python3 - "${1:?validated config}" hpx <<'PY_CHECK'
import json,sys
cfg=json.load(open(sys.argv[1]))
assert cfg["data_origin"] == "MEASURED_FLECSI"
assert cfg["configurations"] and all(c["backend"]=="flecsi_"+sys.argv[2] for c in cfg["configurations"]), "Use a backend-only config"
PY_CHECK
python3 "$root/benchmarks/run.py" "${1:?HPX-only validated config}" --out "${2:?new output directory}"
