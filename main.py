#!/usr/bin/env python3
"""JSON Cleanup Sprint: One Program, Perfect Output — entry program.

Writes the entry text to ``/output/entry.txt`` (or to ``$ENTRY_OUT``
when set, for local preview; ``$OUTPUT_DIR/entry.txt`` is also
honoured). The text is the source code of a Node.js 22 program using
only the standard library: it reads a JSON array of records from
stdin, keeps the first record for each id, sorts the survivors by
ascending numeric id, and writes the resulting JSON array to stdout
with every field preserved.

Why the program is shaped this way, against the judge's criteria:

1. Correctness: a ``Map`` keyed by id keeps the first record seen
   for each id, so later duplicates carrying different data are
   dropped and every field of the survivor stays intact. The sort
   compares ids directly (``<`` / ``>``) instead of subtracting, so
   negative ids and ids at the safe-integer extremes order
   numerically with no overflow or precision loss. An empty input
   array produces exactly ``[]``.
2. Efficiency: one pass over the input to index by id, then one
   sort of the survivors — nothing quadratic, no extra copies of
   the records themselves.
3. Clarity: readable names (``records``, ``firstById``, ``cleaned``)
   and comments only where they explain a choice.
4. Output discipline: standard library only (``node:fs``), no
   logging, and stdout carries exactly the resulting JSON array
   plus a trailing newline.

Before writing, the text is checked against the competition gate:
UTF-8 text of 1-1000 characters, not only whitespace.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

# The entry: a complete Node.js 22 program. ``require`` keeps it
# runnable as a plain .js file with no package.json, and
# ``readFileSync(0, ...)`` reads all of stdin in one call.
TEXT = """\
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
process.stdout.write(JSON.stringify(cleaned) + "\\n");
"""

MIN_CHARS = 1
MAX_CHARS = 1000


def problems_with(text: str) -> list[str]:
    """List every gate violation in `text`; empty means it passes."""
    found: list[str] = []
    if not text.strip():
        found.append("text is empty or only whitespace")
    size = len(text)
    if size < MIN_CHARS or size > MAX_CHARS:
        found.append(
            "text is %d characters; the gate allows %d-%d"
            % (size, MIN_CHARS, MAX_CHARS)
        )
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        found.append("text is not encodable as UTF-8")
    return found


def target_path() -> Path:
    """Where to write: $ENTRY_OUT, else $OUTPUT_DIR/entry.txt, else /output."""
    entry_out = os.environ.get("ENTRY_OUT")
    if entry_out:
        return Path(entry_out)
    output_dir = os.environ.get("OUTPUT_DIR")
    if output_dir:
        return Path(output_dir) / "entry.txt"
    return Path("/output/entry.txt")


def main() -> int:
    bad = problems_with(TEXT)
    if bad:
        for item in bad:
            print("gate: %s" % item, file=sys.stderr)
        return 1

    target = target_path()
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(TEXT, encoding="utf-8")
    except OSError as exc:
        print("gate: cannot write %s: %s" % (target, exc), file=sys.stderr)
        return 1

    saved = target.read_text(encoding="utf-8")
    if saved != TEXT:
        print("gate: entry.txt on disk is not the text", file=sys.stderr)
        return 1
    bad = problems_with(saved)
    if bad:
        for item in bad:
            print("gate on disk: %s" % item, file=sys.stderr)
        return 1

    print(
        "wrote %s: %d characters, %d bytes"
        % (target, len(saved), len(saved.encode("utf-8")))
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
