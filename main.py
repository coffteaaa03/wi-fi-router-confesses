"""One-line Wi-Fi router confession entry for make.fun.

Writes the frozen entry to entry.txt in $MAKEFUN_OUTPUT_DIR
(default /output). The entry is pre-encoded once and written in
binary mode, so the file is byte-identical on every platform
(no newline translation, no locale encoding), and an empty
MAKEFUN_OUTPUT_DIR is treated as unset instead of making
makedirs('') raise.

Revision (reviser, 2026-12-18): the length/one-line gate is now
asserted before anything touches disk, and entry.txt is written
atomically -- bytes go to a temporary file in the same output
directory and are moved into place with os.replace, so a reader
never sees a half-written or partially truncated entry.txt and a
stale file from an earlier run is swapped out in one step rather
than truncated in place.
"""
import os
import tempfile

ENTRY = (
    "After 214 movie nights paused at the killer's reveal, I die at 11:47 "
    "nightly so your wife spoils the ending herself and the $19.99 rental "
    "expires unwatched."
)
ENTRY_BYTES = ENTRY.encode("utf-8")
DEFAULT_OUTPUT_DIR = "/output"
MIN_ENTRY_CHARS = 1
MAX_ENTRY_CHARS = 280


def resolve_output_dir() -> str:
    """Output directory from the environment, empty meaning default."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR") or DEFAULT_OUTPUT_DIR


def validate_entry() -> None:
    """Fail before writing if the frozen entry breaks the gate.

    The bounty accepts a single line of 1-280 characters. Checking
    here (instead of trusting the literal) means an accidental edit
    to ENTRY raises loudly rather than silently submitting an
    out-of-gate file.
    """
    if not MIN_ENTRY_CHARS <= len(ENTRY) <= MAX_ENTRY_CHARS:
        raise ValueError(
            f"entry length {len(ENTRY)} outside "
            f"{MIN_ENTRY_CHARS}-{MAX_ENTRY_CHARS} gate"
        )
    if "\n" in ENTRY or "\r" in ENTRY:
        raise ValueError("entry must be a single line (no newline)")


def write_entry_atomically(out_dir: str) -> None:
    """Write ENTRY_BYTES to <out_dir>/entry.txt via os.replace.

    The temporary file lives in the same directory as the target so
    os.replace is a same-filesystem rename (atomic). On any error
    the temporary file is removed and a previous entry.txt, if any,
    is left untouched.
    """
    target = os.path.join(out_dir, "entry.txt")
    fd, tmp_path = tempfile.mkstemp(
        dir=out_dir, prefix=".entry-", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(ENTRY_BYTES)
            f.flush()
            os.fsync(f.fileno())
        # mkstemp creates the file 0600; restore the usual 0644 a
        # plain open("wb") would have produced so any reader (not
        # just this process's user) can read the submitted entry.
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, target)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except FileNotFoundError:
            pass
        raise


def main() -> None:
    validate_entry()
    out = resolve_output_dir()
    os.makedirs(out, exist_ok=True)
    write_entry_atomically(out)


if __name__ == "__main__":
    main()
