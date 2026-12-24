#!/usr/bin/env python3
"""Grades one answer. Usage: grade.py <case> <answer-file>

Applies the case's own workload (`verify.expect` in eval/workloads/) with the
comparison darkmux uses, eval/expect.py. Prints a JSON report; exits 0 on
pass, 1 on fail.
"""
import json
import pathlib
import sys

from expect import grade

HERE = pathlib.Path(__file__).resolve().parent


def main():
    case, path = sys.argv[1], pathlib.Path(sys.argv[2])
    workload = json.loads((HERE / "workloads" / f"biz-scrape-easy-{case}.json").read_text(encoding="utf-8"))
    fields = workload["workload"]["verify"]["expect"]
    failed, unreadable = grade(fields, path.read_text(encoding="utf-8"))
    report = {"case": case, "passed": not failed, "fields": {k: k not in failed for k in fields}, "failed": failed}
    if unreadable:
        report["error"] = unreadable
    print(json.dumps(report))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
