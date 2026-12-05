"""Entry for make.fun's 'The One-Egg Legend'.

The whole entry is the single line in TEXT below: one egg, one pan,
one legendary breakfast — butter at the edge of brown, toast still
warm from the toaster.
"""

import os

TEXT = (
    "One egg, one pan, one legend: crack it into butter singing at "
    "the edge of brown, slide it onto toast still warm from the "
    "toaster, and breakfast becomes the best decision you'll make all "
    "day."
)

OUTPUT_NAME = "entry.txt"
MAX_CHARS = 280


def entry_text():
    """Return the entry line exactly as it should be read by the judges."""
    return TEXT


def write_entry(directory):
    """Write the entry line into a fresh entry.txt inside directory."""
    text = entry_text()
    if not 1 <= len(text) <= MAX_CHARS:
        raise ValueError(
            "entry must be 1 to %d characters, got %d" % (MAX_CHARS, len(text))
        )
    if not text.strip():
        raise ValueError("entry must not be only whitespace")
    path = os.path.join(directory, OUTPUT_NAME)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)


def main():
    # The harness points MAKEFUN_OUTPUT_DIR at the folder it reads back;
    # /output is only the local fallback for running the file by hand.
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    write_entry(out)


if __name__ == "__main__":
    main()
