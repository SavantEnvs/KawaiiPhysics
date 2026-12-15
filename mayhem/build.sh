#!/usr/bin/env bash
# Build the KawaiiPhysics commit-image artifacts.
#
# The fuzzed code is pure Python (motion_metrics.py, stdlib only), run in-process by Atheris, which
# instruments it at import time. What gets compiled here are two tiny ELF launchers:
#   /mayhem/motion-metrics        -> mayhem/motion-metrics.py  (the Atheris/libFuzzer fuzz target)
#   /mayhem/kawaiiphysics-tests   -> mayhem/run_tests.py       (upstream's unittest suite, for test.sh)
# Mayhem needs an ELF as the target cmd, and the launcher (not under a system path) is what lets
# verify-repo's sabotage check neuter the test runner. Nothing is fetched: atheris is baked into the
# image by the Dockerfile, so this script is idempotent and runs air-gapped.
set -euo pipefail

[ -n "${SOURCE_DATE_EPOCH:-}" ] || unset SOURCE_DATE_EPOCH
: "${SANITIZER_FLAGS=-fsanitize=address,undefined -fno-sanitize-recover=all -fno-omit-frame-pointer -g}"
: "${CC:=clang}"
: "${MAYHEM_JOBS:=$(nproc)}"
# DWARF <= 3 (clang-19's plain -g is DWARF-5, which Mayhem's triage cannot read).
: "${DEBUG_FLAGS:=-g -gdwarf-3}"
export CC MAYHEM_JOBS

cd "${SRC:-/mayhem}"

# Fail loudly if the image lacks the fuzz engine (the Dockerfile installs it).
(cd /tmp && python3 -c 'import atheris') || { echo "atheris missing from python3 (see mayhem/Dockerfile)" >&2; exit 1; }

# SANITIZER_FLAGS is deliberately NOT applied to the launchers: they only execvp() python3, and the
# fuzzed code is Python, instrumented by Atheris (coverage) rather than by the C compiler.
echo "SANITIZER_FLAGS=${SANITIZER_FLAGS:-<unset>} (pure-Python target; not applied to the exec launchers)"

build_launcher() {
  local out="$1" script="$2"
  # Dynamically linked, so the sabotage oracle's LD_PRELOAD reaches it.
  "$CC" $DEBUG_FLAGS -O1 -DPY_SCRIPT="\"$script\"" -o "$out.tmp" mayhem/launcher.c
  mv -f "$out.tmp" "$out"
  chmod 755 "$out"
}

build_launcher /mayhem/motion-metrics /mayhem/mayhem/motion-metrics.py
build_launcher /mayhem/kawaiiphysics-tests /mayhem/mayhem/run_tests.py

ls -la /mayhem/motion-metrics /mayhem/kawaiiphysics-tests
