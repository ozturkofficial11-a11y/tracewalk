#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ -n "${PYTHON:-}" ]]; then
  py="$PYTHON"
elif [[ -x .venv/bin/python ]]; then
  py=.venv/bin/python
elif command -v python3 >/dev/null; then
  py=python3
else
  echo 'Install the dev extra in .venv or set PYTHON. See README.md.' >&2
  exit 1
fi
export PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
scratch="$(mktemp -d)"
trap 'rm -rf -- "$scratch"' EXIT
export MPLCONFIGDIR="${MPLCONFIGDIR:-$scratch/mpl}"
"$py" -m flake8 -j 1 tracewalk tests scripts lab
"$py" -m pytest -q -p no:cacheprovider
"$py" -m tracewalk benchmark --seeds 4 --out "$scratch/gate"
"$py" -m tracewalk verify --out "$scratch/gate"
"$py" -m tracewalk benchmark --suite random --seeds 8 --out "$scratch/random"
"$py" -m tracewalk verify --out "$scratch/random"
"$py" scripts/paired.py "$scratch/random/runs.csv" spectral_trace goal_dist_trace
"$py" -m tracewalk run --strategy spectral_trace --scenario random > "$scratch/alias.json"
echo "Gate OK"
