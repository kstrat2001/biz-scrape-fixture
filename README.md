# biz-scrape-fixture

darkmux evals that are not coding tests. A model reads a fake small-business
website and answers questions about it as one JSON object.

The business, Copperleaf Cycle Works in Marrow Falls, is invented. Phone
numbers use the 555-01xx range reserved for fiction; the domain is `.example`,
which can never resolve.

## At a glance

| | |
| --- | --- |
| Kind | Structured output: no tools; the model reads the site as text and replies with one JSON object |
| Version | 1.3 (tag `1.3`); see [eval/CHANGELOG.md](eval/CHANGELOG.md) |
| Results | [evals.darkmux.com/evals/biz-scrape-fixture](https://evals.darkmux.com/evals/biz-scrape-fixture) |
| Needs | darkmux 5.9.0 or later |
| License | MIT |

The eval's page on evals.darkmux.com names the approved commit.

## Evals

Each file in `evals/` is one eval: one row on evals.darkmux.com, with its own
role and pass rule. A run is one eval on one model on one machine, and passes
when every case passes.

| Eval | How the model gets the site | Role |
|---|---|---|
| `easy` | handed over as committed text (home page plus linked services, contact and about pages) | `web-probe` (no tools) |

Medium (the model fetches the URL itself) and hard (it also follows links to
find facts on other pages) come later, with a tool-using role.

## Cases

The same shop, with the same facts, built with two site builders:

- `wordpress`: Astra theme, Yoast SEO, Contact Form 7, cookie banner.
- `wix`: Thunderbolt server render, generated ids, Bookings service cards.

Two departures from real sites: links are root-relative (so they work from a
local server), and Wix's very large inline JSON and script blocks are cut to a
few KB so a page fits a small model's context. `tools/` holds the generators
for the inner pages; `tools/build.sh` regenerates them and checks them against
`SHA256SUMS`.

## Running it

```bash
git clone https://github.com/kstrat2001/biz-scrape-fixture
cd biz-scrape-fixture
git checkout <approved commit>     # named on the eval's page
darkmux lab fixture register .
darkmux lab run biz-scrape-easy-wordpress -p <profile>
darkmux lab run biz-scrape-easy-wix -p <profile>
darkmux run inspect <run id>       # the verdict, time and turns
```

A model may reply until its context window is full. The room for the reply is
the profile's context window less the prompt; both are recorded with the run,
because context is part of the machine's configuration, not the eval's.

Leave the checkout unchanged: a run from any other commit, or from a checkout
with changes in it, cannot be shared. To share runs on evals.darkmux.com, run
`darkmux lab submit <run id> [<run id>...] --dry-run` to see exactly what would
be sent, then the same command without `--dry-run`. The
[share-runs guide](https://darkmux.com/guide/share-runs.html) covers upload
access and what a bundle carries.

## The eval is defined here

This repository defines the whole eval; darkmux processes it. The role, the
workloads and everything about grading are in `eval/`, described in
[eval/README.md](eval/README.md). darkmux keeps `eval/` out of the model's
sandbox.

## License

MIT. See `LICENSE`.
