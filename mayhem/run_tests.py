#!/usr/bin/env python3
"""Run upstream's engine-free Python unit tests and print one parseable summary line.

Invoked through the /mayhem/kawaiiphysics-tests ELF launcher (built by mayhem/build.sh), so the
verify-repo sabotage check can neuter it. The tests are known-answer: they assert computed metric
values (flare/rise percentiles, jitter, stretch, collapse fraction, follow lag, comparison flags).
test_toolset.py is not run: it imports the Unreal Editor's `unreal` module.

Also runs upstream's Tools/Verification/tests (stdlib-only known-answer tests for the perf/trajectory
verification tools: baseline, check_invariants, compare_perf, judge_matrix, matrix). Six of its modules
are skipped by name because they cannot be imported off Windows: test_measure_noise, test_package_perf,
test_prove_detection, test_run_cells, test_run_perf and test_scan_samples all import the Windows-only
`winreg` module, directly or through run_cells.py / run_perf.py.

Prints: RUNTESTS tests=<n> passed=<p> failed=<f> skipped=<s>
"""
import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
PY_ROOT = os.path.join(REPO_ROOT, 'Plugins', 'KawaiiPhysics', 'Content', 'Python')
VERIFICATION = os.path.join(REPO_ROOT, 'Tools', 'Verification')
VERIFICATION_TESTS = os.path.join(VERIFICATION, 'tests')
sys.path[:0] = [PY_ROOT, VERIFICATION, VERIFICATION_TESTS]

# Tools/Verification/tests modules that import `winreg` (Windows only); see the docstring.
WINDOWS_ONLY = {'test_measure_noise', 'test_package_perf', 'test_prove_detection',
                'test_run_cells', 'test_run_perf', 'test_scan_samples'}


def main():
    loader = unittest.defaultTestLoader
    suite = unittest.TestSuite()
    suite.addTests(loader.loadTestsFromName('kawaii_physics_toolset.tests.test_motion_metrics'))
    for name in sorted(os.listdir(VERIFICATION_TESTS)):
        module = name[:-3]
        if name.startswith('test_') and name.endswith('.py') and module not in WINDOWS_ONLY:
            suite.addTests(loader.loadTestsFromName(module))
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    tests = result.testsRun
    failed = len(result.failures) + len(result.errors) + len(result.unexpectedSuccesses)
    skipped = len(result.skipped)
    if tests == 0:
        failed = 1
    print(f'RUNTESTS tests={tests} passed={tests - failed - skipped} failed={failed} skipped={skipped}')
    return 0 if failed == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
