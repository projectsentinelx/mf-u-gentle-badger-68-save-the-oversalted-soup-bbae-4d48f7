#!/usr/bin/env python3
"""Save the Oversalted Soup - writes one rescue plan to /output/entry.txt.

The house runs this twice in a fresh sandbox and diffs the two artifacts, so the
program must be deterministic and must not depend on its working directory or on
stdout.  The plan is assembled from numbered steps plus one closing line, written
atomically, then re-read to prove what landed on disk is what the gate expects.
"""

import os
import tempfile

STEPS = [
    "1. Ladle 3 cups of the salty broth into a jug; keep it as seasoning for another meal, "
    "and leave every vegetable in the pot.",
    "2. Add 3 cups cold water, 2 potatoes cut in 1 cm dice and 100 g small pasta. "
    "Simmer 12 minutes.",
    "3. Stir in 2 tablespoons vinegar, 1 teaspoon sugar and 2 tablespoons butter, "
    "never salt or stock. Taste.",
    "4. If it still bites, add half a cup of water and 1 teaspoon more vinegar; "
    "simmer 2 minutes.",
    "5. Serve with plain bread.",
]

WHY = (
    "Salt leaves with the broth, water and starch dilute the rest, "
    "and acid, fat and sugar stop the tongue tasting salt."
)

PLAN = "\n".join(STEPS) + "\n\n" + WHY

MIN_CHARS, MAX_CHARS = 1, 780


def output_dir():
    """`/output` when the sandbox allows it, else a sibling of the repo."""
    for candidate in ("/output", os.path.join(os.getcwd(), "output")):
        try:
            os.makedirs(candidate, exist_ok=True)
            probe = os.path.join(candidate, ".w")
            with open(probe, "w", encoding="utf-8"):
                pass
            os.remove(probe)
            return candidate
        except OSError:
            continue
    raise SystemExit("no writable output directory")


def write_entry(text):
    directory = output_dir()
    target = os.path.join(directory, "entry.txt")
    fd, tmp = tempfile.mkstemp(dir=directory, prefix=".entry-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        os.replace(tmp, target)
    except BaseException:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise
    return target


def main():
    text = PLAN
    assert MIN_CHARS <= len(text) <= MAX_CHARS, "text outside the gate's character range"
    assert text.strip(), "text is only white space"
    target = write_entry(text)
    with open(target, encoding="utf-8") as fh:
        assert fh.read() == text, "artifact did not survive the write"


if __name__ == "__main__":
    main()
