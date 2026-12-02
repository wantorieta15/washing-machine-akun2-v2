"""Washing-machine one-liner entry generator (v2, Akun 2).

Bounty: "The Funniest Thing Your Washing Machine Would Say".
The entry is a single line spoken by a washing machine that turns
the owner's complaint back on the owner: the machine is drowned in
detergent and overloaded with a week's laundry, yet it gets blamed
when a shirt comes out smelling like a swamp.

This v2 takes a completely different angle from both v1 entries
(no sock eating, no lint-trap coin, no pink whites): the joke is
the blame-shift, built from the machine's own drum -- the overload,
the detergent flood, and the swamp-smelling shirt that comes out
of the rinse.

Unlike a single opaque string literal, this revision builds the
line from its named parts -- the overload, the detergent flood,
then the blame-flip punchline -- joins them with the exact
punctuation the entry needs, and then proves the result is
unchanged: ``validate_entry`` checks the length (115 characters)
and the SHA-256 digest against the frozen reference values before
anything is written to disk. If any fragment were edited by
mistake, validation raises instead of producing a different entry.

Output contract:
    * ``entry.txt`` is written into the directory named by the
      ``MAKEFUN_OUTPUT_DIR`` environment variable, or ``/output``
      when that variable is unset or empty.
    * The file holds exactly the entry text: one line, 115
      characters, no trailing newline, no extra whitespace.
    * The file is written directly with ``open()`` (never a
      temporary file plus rename, which would leave mode 0600)
      and its mode is set to 0o644 so the grader can read it.

Standard library only.
"""

import hashlib
import os

# The overload: a week's laundry crammed into one drum.
PART_OVERLOAD = "You cram in a week's laundry"

# The flood: far more detergent than any drum asked for.
PART_DETERGENT = "drown me in detergent"

# The punchline: the blame-flip -- the swamp smell is the owner's
# doing, not the machine's.
PART_BLAME = "then blame me when your shirt comes out smelling like a swamp."

# Frozen reference values for the finished entry. These describe the
# scored text; they are checks, not inputs -- the entry is built from
# the fragments above, and validation below proves it still matches.
EXPECTED_LENGTH = 115
EXPECTED_SHA256 = (
    "2214b2297756cf1c7e6ebbcb62cab26f28bd27566f51ca3f88062eb348118fe9"
)


def assemble_entry():
    """Join the named fragments into the single entry line.

    The three parts are comma-separated, exactly as in the scored
    text.
    """
    return ", ".join([PART_OVERLOAD, PART_DETERGENT, PART_BLAME])


def digest_of(text):
    """Return the hex SHA-256 digest of *text* encoded as UTF-8."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def validate_entry(text):
    """Check *text* against the frozen length and digest.

    Raises ValueError if the assembled line differs from the scored
    entry in any way, so a bad build fails loudly here instead of
    writing a wrong file.
    """
    if len(text) != EXPECTED_LENGTH:
        raise ValueError(
            "entry length %d, expected %d" % (len(text), EXPECTED_LENGTH)
        )
    actual = digest_of(text)
    if actual != EXPECTED_SHA256:
        raise ValueError(
            "entry digest %s, expected %s" % (actual, EXPECTED_SHA256)
        )
    return text


def write_entry(output_dir, text):
    """Write *text* verbatim to ``entry.txt`` inside *output_dir*.

    Direct write only -- no temporary file, no rename -- followed by
    an explicit chmod to 0o644 so the grader can read the file.
    """
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "entry.txt")
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)
    os.chmod(path, 0o644)
    return path


def main():
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    entry = validate_entry(assemble_entry())
    write_entry(output_dir, entry)


if __name__ == "__main__":
    main()
