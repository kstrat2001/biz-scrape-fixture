#!/usr/bin/env python3
"""The committed easy-tier inputs are what tools/render_input.py makes from the
committed site, and they carry every graded answer word for word. Stdlib only."""
import hashlib
import json
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parents[2]
failed = 0


def check(name, ok):
    global failed
    print(("ok   " if ok else "FAIL ") + name)
    failed += not ok


expected = json.loads((HERE / "eval" / "expected.json").read_text())
for case in ("wordpress", "wix"):
    committed = (HERE / "inputs" / "easy" / f"{case}.txt").read_text()
    rendered = subprocess.run([sys.executable, str(HERE / "tools" / "render_input.py"), case],
                              capture_output=True, text=True, check=True).stdout
    check(f"{case}: committed input matches a fresh render", committed == rendered)
    check(f"{case}: four pages", committed.count("<web-page ") == 4)
    exp = dict(expected[case])
    optional = exp.pop("optional")
    exp.update({f"prices {part}": [p[part] for p in exp["prices"]] for part in ("item", "price")})
    del exp["prices"]
    for field, accepted in exp.items():
        groups = accepted if isinstance(accepted[0], list) else [accepted]
        for g in groups + optional.get(field, []):
            check(f"{case}: {field} {g[0]!r} is in the input as written", any(s in committed for s in g))
    check(f"{case}: no price run together with its screen-reader text", "$7979" not in committed)
    check(f"{case}: no leftover character references", "&amp;" not in committed and "&ndash;" not in committed)
    check(f"{case}: ends with the probe message", committed.rstrip().endswith("as one JSON object."))

sums = [line.split("  ", 1) for line in (HERE / "SHA256SUMS").read_text().splitlines()]
check("every file in SHA256SUMS has its listed hash",
      all(hashlib.sha256((HERE / name).read_bytes()).hexdigest() == want for want, name in sums))
manifest = json.loads((HERE / "evals" / "easy.json").read_text())
check("the role files match the eval's pinned hashes",
      all(hashlib.sha256((HERE / name).read_bytes()).hexdigest() == want for name, want in manifest["role_sha256"].items()))
sys.exit(1 if failed else 0)
