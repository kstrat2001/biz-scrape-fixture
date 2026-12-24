# How this eval is graded

A run passes when all eight graded fields match: business name, phone, email,
address, hours, services, area served and prices. The role
(`roles/web-probe.md`) tells the model which fields are graded. The other
fields it asks for are recorded and not graded.

## What is accepted

`expected.json` holds every accepted answer. A value matches when, trimmed, it
equals one accepted spelling exactly: case, punctuation and spacing all count.

- **Phone and email:** as shown on the page, or as the `tel:` or `mailto:` link.
- **Address and hours:** the lines joined by "; ", as the role asks, or by line
  breaks. Any of the site's own hours listings is accepted, whole, with or
  without the holiday note.
- **Hours table (WordPress Contact page):** the role asks for a row's cells
  joined by ": ". The row as printed, with its bars, or with a space, a bar or
  a tab between the cells is accepted too.
- **Services and area served:** every required item once, in any order. A free
  safety check (with or without "free" or "a free") and same-day service may be
  listed, once each. Any other extra fails.
- **Prices:** one entry per price row, and `item`, `price` and `page` must match
  in the same entry. Wix prints "per wheel" on the line above the amount, so
  both "$25" and "$25 per wheel" are accepted there.

The first JSON object in the reply is graded. A code fence or prose around it
does not fail the answer.

## Files

| File | What it is |
|---|---|
| `workloads/` | the darkmux workloads; `verify.expect` carries the accepted answers |
| `expected.json` | the answer key, written by `tools/make_exact.py` |
| `tools/make_workloads.py` | writes the workloads from the answer key |
| `expect.py` | darkmux's comparison, in stdlib Python |
| `grade.py <case> <answer.json>` | grades one saved answer with the case's workload |
| `run-one.sh` | runs one case outside the lab with `darkmux dispatch`, then grades it |
| `test/` | the inputs, hashes and generated files are the committed ones |

`inputs/easy/<case>.txt` is the text the model reads, made once from the
committed site by `tools/render_input.py` in the repository root. The role is
pinned by `role_sha256` in `evals/easy.json`.

## Checking the eval

```bash
python3 eval/selfcheck.py
```

It grades correct answers in different styles, which must all pass, and wrong
ones, which must all fail, then runs `test/`. To see how another version grades
the same answers, check it out elsewhere and add `--eval-dir <its eval folder>`.

After editing the answer key, run `eval/tools/make_exact.py` and then
`eval/tools/make_workloads.py`.
