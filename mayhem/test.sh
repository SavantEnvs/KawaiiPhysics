#!/usr/bin/env bash
# Run upstream's own engine-free functional suites through the /mayhem/kawaiiphysics-tests launcher
# built by build.sh (mayhem/run_tests.py): the fuzzed module's
# Plugins/KawaiiPhysics/Content/Python/kawaii_physics_toolset/tests/test_motion_metrics.py (17
# known-answer cases) plus Tools/Verification/tests (73 cases; its 6 winreg-dependent, Windows-only
# modules are skipped by name), and report CTRF counts. Exit 0 iff no test failed.
set -uo pipefail
[ -n "${SOURCE_DATE_EPOCH:-}" ] || unset SOURCE_DATE_EPOCH
: "${MAYHEM_JOBS:=$(nproc)}"
cd "${SRC:-/mayhem}"

emit_ctrf() {
  local tool="$1" passed="$2" failed="$3" skipped="${4:-0}" pending="${5:-0}" other="${6:-0}"
  local tests=$(( passed + failed + skipped + pending + other ))
  cat > "${CTRF_REPORT:-${SRC:-/mayhem}/ctrf-report.json}" <<JSON
{
  "results": {
    "tool": { "name": "$tool" },
    "summary": {
      "tests": $tests,
      "passed": $passed,
      "failed": $failed,
      "pending": $pending,
      "skipped": $skipped,
      "other": $other
    }
  }
}
JSON
  printf 'CTRF {"results":{"tool":{"name":"%s"},"summary":{"tests":%d,"passed":%d,"failed":%d,"pending":%d,"skipped":%d,"other":%d}}}\n' \
    "$tool" "$tests" "$passed" "$failed" "$pending" "$skipped" "$other"
  [ "$failed" -eq 0 ]
}

if [ ! -x /mayhem/kawaiiphysics-tests ]; then
  echo "FATAL: /mayhem/kawaiiphysics-tests missing - run mayhem/build.sh first" >&2
  emit_ctrf unittest 0 1
  exit 1
fi

out="$(PYTHONDONTWRITEBYTECODE=1 /mayhem/kawaiiphysics-tests 2>&1)"; rc=$?
echo "$out"
line="$(printf '%s\n' "$out" | sed -n 's/^RUNTESTS //p' | head -1)"
if [ -z "$line" ]; then
  echo "no RUNTESTS summary from the test runner (rc=$rc): the suite did not run" >&2
  emit_ctrf unittest 0 1
  exit 1
fi
get() { printf '%s\n' "$line" | sed -n "s/.*$1=\([0-9][0-9]*\).*/\1/p"; }
passed=$(get passed); failed=$(get failed); skipped=$(get skipped)
emit_ctrf unittest "${passed:-0}" "${failed:-1}" "${skipped:-0}"
