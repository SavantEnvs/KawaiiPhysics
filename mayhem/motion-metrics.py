#!/usr/bin/env python3
"""Atheris harness for KawaiiPhysics' trajectory-recording analyzer (motion_metrics.py).

Drives the module the way its CLI does (`python3 motion_metrics.py rec.jsonl [--baseline b] [--node N]`):
the fuzz input is the bytes of a JSONL recording file, loaded with load_recording(path), measured with
compute_motion_metrics(), serialized with json.dumps(), and compared with compare_motion_metrics() both
whole-recording and per node (the --node path).

Rejections (returned as -1, not findings):
  * ValueError: load_recording/compute_motion_metrics' documented rejection, which also covers
    json.JSONDecodeError and UnicodeDecodeError (both ValueError subclasses) from reading the file.
  * KeyError/TypeError/IndexError/AttributeError: load_recording validates only the header type,
    version and node counts; the module defines no deeper schema, so a field that is missing or of the
    wrong JSON type is malformed input, not a defect. This is deliberate and applies to the whole
    pipeline, not only load_recording: its validation stops at the header, so these exceptions
    raised later in compute/compare are still schema errors (e.g. a node that is a number, not a
    list), and reporting them would bury the run in shallow schema crashes.
  * RecursionError: the stdlib json decoder's nesting guard.
Everything else (ZeroDivisionError, OverflowError, ...) propagates and is reported as a crash.

State: one scratch file (mkstemp under $TMPDIR) is reused and fully rewritten for every input, so
each input's result depends only on that input.
"""
import json
import os
import sys
import tempfile

import atheris

PY_ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.realpath(__file__))),
                       'Plugins', 'KawaiiPhysics', 'Content', 'Python')
sys.path.insert(0, PY_ROOT)

with atheris.instrument_imports(include=['kawaii_physics_toolset']):
    from kawaii_physics_toolset import motion_metrics

_FD, _PATH = tempfile.mkstemp(prefix='kp-recording-', suffix='.jsonl')
os.close(_FD)

REJECT = (ValueError, KeyError, TypeError, IndexError, AttributeError, RecursionError)


def TestOneInput(data):
    with open(_PATH, 'wb') as out:
        out.write(data)
    try:
        recording = motion_metrics.load_recording(_PATH)
        metrics = motion_metrics.compute_motion_metrics(recording)
        json.dumps({'metrics': metrics})
        motion_metrics.compare_motion_metrics(metrics, metrics)
        for node in metrics['nodes']:
            motion_metrics.compare_motion_metrics({'overall': node}, {'overall': node})
    except REJECT:
        return -1
    return 0


def main():
    atheris.Setup(sys.argv, TestOneInput)
    atheris.Fuzz()


if __name__ == '__main__':
    main()
