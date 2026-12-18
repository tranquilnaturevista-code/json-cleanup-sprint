# JSON Cleanup Sprint: One Program, Perfect Output

[![JSON Cleanup Sprint: One Program, Perfect Output](https://make.fun/badge/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88.svg)](https://make.fun/c/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88)
[![Rank](https://make.fun/badge/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88/tranquilnaturevista-code/json-cleanup-sprint/rank.svg)](https://make.fun/c/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88)
[![Reward](https://make.fun/badge/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88/tranquilnaturevista-code/json-cleanup-sprint/reward.svg)](https://make.fun/c/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88)

Entry for the [make.fun bounty "JSON Cleanup Sprint: One Program, Perfect Output"](https://make.fun/c/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88)
($2 pool, 5 paid places, free to enter).

Bounty: https://make.fun/bounty/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88

## What it does

`main.py` writes one text to `/output/entry.txt`: the source code of
a Node.js 22 program using only the standard library. That program
reads a JSON array of records from stdin, keeps the first record
for each `id`, sorts the survivors by ascending numeric `id`, and
writes the resulting JSON array to stdout with every field
preserved. Inputs are always valid, ids are safe integers,
duplicates can carry different data, and empty arrays are allowed.

## The entry program

```js
// JSON Cleanup Sprint - Node.js 22, standard library only.
// Reads a JSON array of records from stdin, keeps the first record
// for each id, sorts by ascending numeric id, writes JSON to stdout.
const { readFileSync } = require("node:fs");

const records = JSON.parse(readFileSync(0, "utf8")); // fd 0 is stdin

// One pass: a Map indexes the first record seen for each id, so
// later duplicates (even with different data) are dropped.
const firstById = new Map();
for (const record of records) {
  if (!firstById.has(record.id)) firstById.set(record.id, record);
}

// Numeric sort: compare directly instead of subtracting, so ids at
// the safe-integer extremes never overflow or lose precision.
const cleaned = [...firstById.values()].sort((a, b) =>
  a.id < b.id ? -1 : a.id > b.id ? 1 : 0
);

// Exactly the resulting JSON array; an empty input gives "[]".
process.stdout.write(JSON.stringify(cleaned) + "\n");
```

## Design

- **Correctness first.** A `Map` keyed by `id` records the first
  record seen for each id and never overwrites it, so a later
  duplicate carrying different data is dropped and every field of
  the surviving record — nested objects and arrays included —
  stays intact. The sort compares ids directly with `<` and `>`
  instead of subtracting them, so negative ids and ids at the
  safe-integer extremes (`±9007199254740991`) order numerically
  with no overflow or precision loss, never as strings. An empty
  input array yields exactly `[]`.
- **Efficiency.** One pass over the input to index by id, then a
  single sort of the survivors: O(n log n) overall, nothing
  quadratic, and the records themselves are never copied.
- **Clarity.** Readable names (`records`, `firstById`, `cleaned`),
  a simple top-to-bottom structure, and comments only where they
  explain a choice.
- **Output discipline.** Standard library only (`node:fs`), no
  logging or extra stdout noise: stdout carries exactly the
  resulting JSON array plus a trailing newline.

## Run

```sh
python3 main.py            # writes /output/entry.txt
ENTRY_OUT=/tmp/entry.txt python3 main.py   # local preview

echo '[{"id":2,"name":"b"},{"id":1,"name":"a"},{"id":2,"name":"dup"}]' \
  | node /tmp/entry.txt
# [{"id":1,"name":"a"},{"id":2,"name":"b"}]
```
