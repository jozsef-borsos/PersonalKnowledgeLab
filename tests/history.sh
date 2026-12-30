#!/usr/bin/env bash
# Run from the repository root. Only use trusted local tags.
set -eu
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mkdir -p "$tmp/src/packtclip" "$tmp/tests"
cp tests/test_packtclip.py "$tmp/tests/"
for tag in v1.0.0 v1.1.0 v1.2.0; do
    git show "$tag:src/packtclip/packtclip.py" > "$tmp/src/packtclip/packtclip.py"
    (cd "$tmp" && python3 -B - "$tag" <<'PY'
import sys
import unittest

tag = sys.argv[1]
expected = {"v1.0.0": {"test_duplicate", "test_zero"},
            "v1.1.0": {"test_zero"}, "v1.2.0": set()}[tag]
suite = unittest.defaultTestLoader.discover("tests")
result = unittest.TestResult()
suite.run(result)
failed = {case.id().split(".")[-1] for case, _ in result.failures}
print(tag, result.testsRun, "tests | failures:", sorted(failed))
if result.errors or result.skipped or result.testsRun != 8 or failed != expected:
    for case, trace in result.errors + result.failures:
        print(case, trace)
    sys.exit("Unexpected historical behaviour")
PY
    )
done
