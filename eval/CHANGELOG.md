# Changelog

## 1.4

Only the role text changed. The site, the answer key and the grading are the
same as in 1.3.

### Wrongly failed in 1.3

- **Hours.** 1.3 told the model to "copy any one of them whole" when the site
  writes its hours in more than one way. That can be read as "copy one line", and
  Claude Haiku 5.5 did so: it gave only the Tuesday to Friday line in 5 of 6 runs,
  after listing the whole week in 6 of 6 runs on 1.2. The role now asks for the
  full week, closed days included, from one of the places that print it. No run
  was published on 1.3.

### Results from earlier versions

- 1.3 results need new runs. For older ones, see 1.3 below.

## 1.3

The site and the text the model reads are unchanged. The role, the answer key
and the grading changed.

### Wrongly failed in 1.1 and 1.2

- **WordPress hours.** The Contact page prints the hours as a table, and the
  answer key accepted only the footer's wording. An answer that copied the table
  failed `hours` in every form. The role now says how to write a table row and
  that any one of the site's hours listings may be copied, and the key accepts
  both listings. At least one published run is affected: `oJLRcbHhjqrA`, graded
  on 1.1, 7 of 8 fields, missed only `hours`.
- **Wix "per wheel" prices.** The page prints "per wheel" on the line above "$25"
  and "$35". Adding it to the amount failed `prices`. Both forms now pass, and
  the role says that a rate unit may be added. No run we have seen failed on this.
- **Email as its `mailto:` link** failed, though the phone as its `tel:` link
  passed. Both now pass. No run we have seen failed on this.

- **The free safety check** could be listed as a service only as "free safety
  check". "safety check" and "a free safety check", also copied from the site,
  failed `services` and now pass. No run we have seen failed on this.

### Wrongly passed in 1.1 and 1.2

- **Prices on the wrong items.** Only the amounts were compared, so prices
  attached to the wrong services, or with `item` or `page` missing, passed. Each
  entry's item, price and page must now match together. No passing run we have
  seen relied on this.

### Also changed

- The role now names the graded fields, and says that a free check or a speed
  option mentioned in passing may be listed or left out.
- `eval/grade.py` now applies the workload's own rules with the same comparison
  darkmux uses. Before, it rejected an answer that had a brace in the prose
  before it, which darkmux accepted.
- The answer-key generators, tests and grading notes moved into `eval/`, which
  darkmux keeps out of the model's sandbox. `run-one.sh` moved there too.
- `python3 eval/selfcheck.py` is new: correct answers in different styles that
  must pass and wrong ones that must fail.

### Results from earlier versions

- **Regrading:** a stored reply from 1.1 or 1.2 can be graded with the 1.3 answer
  key without a new run, because the site text is the same and the key accepts
  every form the earlier role allowed.
- **Comparing:** 1.3 results come from a different role text, so they need new
  runs, and are not the same measurement as 1.2 results.
- **Not gradable:** runs made with darkmux 5.6.0 that used an older installed
  copy of the role. That text lacked the rules for joining lines, naming
  services and leaving out free items, so those runs do not measure this eval.

## 1.2

The role moved into `eval/roles/`.

## 1.1

The eval owns its workloads and answer key.

## 1.0

First version.
