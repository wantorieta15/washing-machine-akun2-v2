"""Washing-machine one-liner entry generator -- reviser rewrite (Akun 2).

Bounty: "The Funniest Thing Your Washing Machine Would Say".

The machine answers back: it is the owner who stuffs a whole
week of laundry into one drum, floods it with detergent, and then
blames the machine when a shirt comes out smelling like a swamp.
The joke is the blame-shift -- the fault runs from the owner to
the drum, never the other way around.

How this revision is put together (different from the builder's
version, same finished line, byte for byte):

* The entry is a short script of *beats*.  Each beat carries its
  own text plus the glue that follows it (", " between beats,
  nothing after the last one), so the punctuation lives with the
  words it separates instead of being supplied by a join call.
* A frozen ``EntrySpec`` records what the finished line must be:
  115 characters and the SHA-256 digest of the scored text.
* The digest is computed incrementally -- the hasher is fed the
  line in small chunks -- and the spec is checked before any
  file is touched, so a drifted beat fails loudly here.
* ``emit`` resolves the output directory from
  ``MAKEFUN_OUTPUT_DIR`` (falling back to ``/output``), writes
  ``entry.txt`` directly with ``open()`` (no temporary file, no
  rename), and sets mode 0o644 so the grader can read it.

The entry text itself is unchanged: exactly one line, 115
characters, no trailing newline.

Standard library only.
"""

import hashlib
import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Beat:
    """One stretch of the entry plus the glue that follows it."""

    text: str
    glue: str = ""


@dataclass(frozen=True)
class EntrySpec:
    """What the finished entry line must measure up to."""

    length: int
    sha256: str


# The script of the line, beat by beat.  Read it as the machine
# speaking: first the overload, then the detergent flood, then the
# blame-flip punchline.
BEATS = (
    Beat("You cram in a week's laundry", ", "),
    Beat("drown me in detergent", ", "),
    Beat("then blame me when your shirt comes out smelling like a swamp."),
)

# Frozen reference for the scored entry text.  These are checks,
# not inputs: the line is rendered from BEATS above, and ``check``
# proves it still matches before anything is written.
SPEC = EntrySpec(
    length=115,
    sha256="2214b2297756cf1c7e6ebbcb62cab26f28bd27566f51ca3f88062eb348118fe9",
)

# Feed the hasher in slices of this many characters so the digest
# is built incrementally rather than from one encoded blob.
CHUNK = 16

DEFAULT_OUTPUT_DIR = "/output"


def render(beats):
    """Render the beats into the single entry line.

    Each beat contributes its text followed by its own glue, so
    the commas sit exactly where the beats say they belong.
    """
    rendered = []
    for beat in beats:
        rendered.append(beat.text)
        rendered.append(beat.glue)
    return "".join(rendered)


def digest_incremental(text):
    """Return the hex SHA-256 digest of *text*, fed in chunks."""
    hasher = hashlib.sha256()
    for start in range(0, len(text), CHUNK):
        hasher.update(text[start:start + CHUNK].encode("utf-8"))
    return hasher.hexdigest()


def check(spec, text):
    """Prove *text* matches the frozen spec; raise otherwise.

    Length is checked first, then the digest.  Either mismatch
    means the beats drifted from the scored entry, so nothing is
    written.
    """
    if len(text) != spec.length:
        raise ValueError(
            "entry length %d, expected %d" % (len(text), spec.length)
        )
    actual = digest_incremental(text)
    if actual != spec.sha256:
        raise ValueError(
            "entry digest %s, expected %s" % (actual, spec.sha256)
        )


def resolve_output_dir():
    """Return the output directory from the environment."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR") or DEFAULT_OUTPUT_DIR


def emit(output_dir, text):
    """Write *text* verbatim to ``entry.txt`` inside *output_dir*.

    Direct write only -- no temporary file, no rename -- followed
    by an explicit chmod to 0o644 so the grader can read it.
    """
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "entry.txt")
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)
    os.chmod(path, 0o644)
    return path


def run():
    """Render, verify, and emit the entry.  Returns the file path."""
    entry = render(BEATS)
    check(SPEC, entry)
    return emit(resolve_output_dir(), entry)


if __name__ == "__main__":
    run()
