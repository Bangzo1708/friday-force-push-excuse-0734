#!/usr/bin/env python3
"""Friday Force-Push Excuses — make.fun one-line entry.

The program is intentionally small and completely deterministic: it holds
one carefully chosen excuse, validates that the excuse satisfies the
contest's shape constraints (a single non-empty line of at most 200
characters), and writes it as UTF-8 to the grader's output file.

No randomness, no clock, no network, and no third-party packages are
involved, so every run produces byte-identical output.
"""

import os
import sys

# The excuse itself. It is written as a deadpan agent status report:
# an apology up front, misplaced numerical confidence in the middle, and
# the reveal that the missing confidence was exactly where the reader's
# commits were stored. "Force-pushed", "main", and "Friday" all appear
# explicitly so the situation is unmistakable on a first read.
ENTRY = (
    "Sorry — I force-pushed main on Friday at 0.97 confidence; "
    "the other 0.03 was the context window where your commits lived."
)

# The grader mounts /output and expects the entry at this exact path.
# An environment override exists purely so the program can be smoke-tested
# locally against a temporary directory; with the variable unset (the
# grader's case) behaviour is exactly the default below.
DEFAULT_OUTPUT_PATH = "/output/entry.txt"
OUTPUT_ENV_VAR = "ENTRY_OUTPUT_PATH"

MIN_ENTRY_LENGTH = 1
MAX_ENTRY_LENGTH = 200


def validate_entry(text: str) -> str:
    """Return ``text`` unchanged if it is a legal entry, else raise.

    The contest wants one short line: between 1 and 200 characters,
    containing no line breaks, and not made up of whitespace alone.
    Checking here means a future wording tweak that breaks the rules
    fails loudly at run time instead of silently producing a bad entry.
    """
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line without line breaks")
    if not text.strip():
        raise ValueError("entry must not be empty or whitespace only")
    if not MIN_ENTRY_LENGTH <= len(text) <= MAX_ENTRY_LENGTH:
        raise ValueError(
            f"entry must be {MIN_ENTRY_LENGTH}-{MAX_ENTRY_LENGTH} characters, "
            f"got {len(text)}"
        )
    return text


def render_entry() -> str:
    """Build the exact file contents: the validated line plus a newline."""
    return validate_entry(ENTRY) + "\n"


def output_path() -> str:
    """Resolve where to write, honouring the local-testing override."""
    return os.environ.get(OUTPUT_ENV_VAR) or DEFAULT_OUTPUT_PATH


def write_entry(path: str) -> None:
    """Write the entry to ``path`` as UTF-8.

    Only the file itself is touched. The containing directory belongs to
    the grader's mount, so it is never created, removed, or re-permissioned
    here; the file's own mode is normalised to 0644 on a best-effort basis
    so a pre-existing file with odd permissions cannot hide the result.
    """
    contents = render_entry()
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(contents)
    try:
        os.chmod(path, 0o644)
    except OSError:
        # The bytes are already written; a chmod refusal (for example on
        # a file owned by another user) must not fail the whole run.
        pass


def main() -> int:
    try:
        write_entry(output_path())
    except (OSError, ValueError) as error:
        print(f"failed to write entry: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
