"""One-line Wi-Fi router confession entry for make.fun.

Writes the frozen entry to entry.txt in $MAKEFUN_OUTPUT_DIR
(default /output). The entry is pre-encoded once and written in
binary mode, so the file is byte-identical on every platform
(no newline translation, no locale encoding), and an empty
MAKEFUN_OUTPUT_DIR is treated as unset instead of making
makedirs('') raise.
"""
import os

ENTRY = (
    "After 214 movie nights paused at the killer's reveal, I die at 11:47 "
    "nightly so your wife spoils the ending herself and the $19.99 rental "
    "expires unwatched."
)
ENTRY_BYTES = ENTRY.encode("utf-8")
DEFAULT_OUTPUT_DIR = "/output"


def resolve_output_dir() -> str:
    """Output directory from the environment, empty meaning default."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR") or DEFAULT_OUTPUT_DIR


def main() -> None:
    out = resolve_output_dir()
    os.makedirs(out, exist_ok=True)
    # "wb" truncates any stale entry.txt and writes ENTRY_BYTES
    # verbatim: exactly 156 bytes, no trailing newline.
    with open(os.path.join(out, "entry.txt"), "wb") as f:
        f.write(ENTRY_BYTES)


if __name__ == "__main__":
    main()
