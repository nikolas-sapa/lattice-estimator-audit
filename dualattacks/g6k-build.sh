#!/bin/bash
# g6k-build.sh — reproducible arm64 (Apple Silicon) build of g6k.
#
# Usage:  ./g6k-build.sh [TARGET_DIR]
#
# Builds g6k from github.com/fplll/g6k with the arm64 patches in
# g6k-patches/apply.py.  The python module is used in-place from
# g6k-src/ (add to sys.path or symlink into site-packages).
#
# Requirements: brew autoconf automake libtool; python3 with numpy.
set -e

TARGET_DIR="${1:-$(pwd)/g6k-src}"
REPO="$(cd "$(dirname "$0")" && pwd)"

# Plain PATH: an interactive-shell `rm` wrapper shim on some setups
# intercepts config.status's temp-file handling and breaks ./configure.
export PATH="/usr/bin:/bin:/opt/homebrew/bin"

echo "== g6k build =="
cd "$REPO/.."

if [ ! -d "$TARGET_DIR/.git" ]; then
  git clone --depth 1 https://github.com/fplll/g6k.git "$TARGET_DIR"
fi
cd "$TARGET_DIR"

# apply arm64 patches (idempotent)
PY="${G6K_PYTHON:-python3}"
"$PY" "$REPO/g6k-patches/apply.py"

# build (setup.py invokes ./configure itself with the right flags)
if [ ! -f configure ]; then
  autoreconf -i
fi

VENV_PY="$(python3 -c 'import sys; print(sys.executable)')"
echo "python: $VENV_PY"
"$VENV_PY" setup.py build_ext --inplace

echo "== smoke test =="
"$VENV_PY" - <<'PYEOF'
from g6k import Siever, SieverParams
from fpylll import IntegerMatrix as IM
import random
random.seed(0)
B = IM(6, 6)
for i in range(6):
    B[i, i] = 1
    for j in range(i + 1, 6):
        B[i, j] = random.randint(-3, 3)
S = Siever(B)
S.bgj1_sieve()
print("g6k smoke test OK, db size", S.db_size())
PYEOF
