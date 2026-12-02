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
* Three small classes split the work by responsibility:
  ``BeatScript`` owns the beat table and renders the line,
  ``SpecChecker`` (backed by ``EntryDigest``) proves the rendered
  line still matches the frozen spec, and ``EntryWriter`` resolves
  the output directory and writes the file.  The old module-level
  helpers (``render``, ``digest_incremental``, ``check``,
  ``resolve_output_dir``, ``emit``) remain as thin wrappers over
  those classes.
* A frozen ``EntrySpec`` records what the finished line must be:
  115 characters and the SHA-256 digest of the scored text.
* The digest is computed incrementally -- the hasher is fed the
  line in small chunks -- and the spec is checked before any
  file is touched, so a drifted beat fails loudly here.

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


class BeatScript:
    """The ordered script of beats that makes up the entry line.

    Owns the beat table and nothing else: rendering lives here so
    the caller never touches the raw tuple.
    """

    def __init__(self, beats):
        self._beats = tuple(beats)

    def render(self):
        """Render the beats into the single entry line.

        Each beat contributes its text followed by its own glue,
        so the commas sit exactly where the beats say they belong.
        """
        rendered = []
        for beat in self._beats:
            rendered.append(beat.text)
            rendered.append(beat.glue)
        return "".join(rendered)


def render(beats):
    """Render *beats* into the single entry line (kept for callers)."""
    return BeatScript(beats).render()


class EntryDigest:
    """Incremental SHA-256 digest of the entry text.

    Feeds the hasher in fixed-size slices so the digest is built
    from small chunks rather than from one encoded blob.
    """

    def __init__(self, chunk=CHUNK):
        self._chunk = chunk

    def hexdigest(self, text):
        """Return the hex SHA-256 digest of *text*, fed in chunks."""
        hasher = hashlib.sha256()
        for start in range(0, len(text), self._chunk):
            hasher.update(text[start:start + self._chunk].encode("utf-8"))
        return hasher.hexdigest()


class SpecChecker:
    """Proves a rendered line matches the frozen entry spec.

    Length is checked first, then the digest.  Either mismatch
    means the beats drifted from the scored entry, so nothing is
    written.
    """

    def __init__(self, spec, digest=None):
        self._spec = spec
        self._digest = digest or EntryDigest()

    def verify(self, text):
        """Raise unless *text* matches the spec exactly."""
        if len(text) != self._spec.length:
            raise ValueError(
                "entry length %d, expected %d" % (len(text), self._spec.length)
            )
        actual = self._digest.hexdigest(text)
        if actual != self._spec.sha256:
            raise ValueError(
                "entry digest %s, expected %s" % (actual, self._spec.sha256)
            )


def digest_incremental(text):
    """Return the hex SHA-256 digest of *text*, fed in chunks."""
    return EntryDigest().hexdigest(text)


def check(spec, text):
    """Prove *text* matches the frozen spec; raise otherwise."""
    SpecChecker(spec).verify(text)


class EntryWriter:
    """Resolves the output directory and writes ``entry.txt``.

    Direct write only -- no temporary file, no rename -- followed
    by an explicit chmod to 0o644 so the grader can read it.
    """

    def __init__(self, default_dir=DEFAULT_OUTPUT_DIR):
        self._default_dir = default_dir

    def resolve_output_dir(self):
        """Return the output directory from the environment."""
        return os.environ.get("MAKEFUN_OUTPUT_DIR") or self._default_dir

    def write(self, output_dir, text):
        """Write *text* verbatim to ``entry.txt`` inside *output_dir*."""
        os.makedirs(output_dir, exist_ok=True)
        path = os.path.join(output_dir, "entry.txt")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(text)
        os.chmod(path, 0o644)
        return path


def resolve_output_dir():
    """Return the output directory from the environment."""
    return EntryWriter().resolve_output_dir()


def emit(output_dir, text):
    """Write *text* verbatim to ``entry.txt`` inside *output_dir*."""
    return EntryWriter().write(output_dir, text)


def run():
    """Render, verify, and emit the entry.  Returns the file path.

    Three small collaborators, one job each: ``BeatScript`` renders
    the line, ``SpecChecker`` proves it still matches the frozen
    spec, and ``EntryWriter`` puts it on disk.
    """
    script = BeatScript(BEATS)
    entry = script.render()
    SpecChecker(SPEC).verify(entry)
    return EntryWriter().write(EntryWriter().resolve_output_dir(), entry)


if __name__ == "__main__":
    run()
