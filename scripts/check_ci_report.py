"""Run the Day 8 synthetic reporting smoke check; fail on incomplete coverage."""

import argparse
import sys
from collections import Counter
from pathlib import Path

from secureloop.reporting import compare, read_manifest, render


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--baseline", type=Path, default=Path("tests/fixtures/ci/baseline.json"))
    parser.add_argument("--current", type=Path, default=Path("tests/fixtures/ci/current.json"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)

    baseline = read_manifest(args.baseline)
    current = read_manifest(args.current)
    changes, gaps = compare(baseline, current)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(render(baseline, current, changes, gaps, {}))

    counts = Counter(kind for kind, _ in changes)
    expected = Counter({"New": 1, "Still reported": 1, "No longer reported": 1})
    if gaps or counts != expected:
        print(f"CI report fixture failed: changes={dict(counts)}, coverage_gaps={len(gaps)}", file=sys.stderr)
        return 1
    print("CI report fixture passed: one new, one still reported, one no longer reported; no coverage gaps")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
