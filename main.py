#!/usr/bin/env python3
"""One Line to Your Past Self Before That Trade - make.fun program/v1 entry.

Writes one line of text to /output/entry.txt (or $MAKEFUN_OUTPUT_DIR/entry.txt
for local checks). Runs on Python 3.13, standard library only; no network.
The text is validated against the competition gate BEFORE anything is written:
a missing/blank text or a text over the character limit fails loudly
(a clear message and a non-zero exit) instead of leaving a bad file behind
a success exit code.
"""
import os
import sys
import tempfile

TEXT = "Stop — don't open that long. It's you from Saturday: that 'once-in-a-lifetime' BTC long at $59k prints $41k in four days, down 30%. Close the tab, go for a walk, thank me later."
MAX_CHARS = 280
OUT_NAME = "entry.txt"


def main() -> int:
    text = TEXT
    if not text.strip():
        print("gate: text is empty or only whitespace", file=sys.stderr)
        return 1
    if len(text) > MAX_CHARS:
        print(
            f"gate: text is {len(text)} characters, over the {MAX_CHARS} limit",
            file=sys.stderr,
        )
        return 1
    try:
        text.encode("utf-8")
    except UnicodeEncodeError as exc:
        print(f"gate: text is not valid UTF-8: {exc}", file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, OUT_NAME)
    # Atomic write: a crash or full disk can't leave a partial entry.txt
    # behind, and the content is read back and verified before success.
    fd, tmp_path = tempfile.mkstemp(dir=out_dir, prefix=OUT_NAME + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            f.write(text + "\n")
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, path)
    except OSError as exc:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        print(f"gate: failed to write {path}: {exc}", file=sys.stderr)
        return 1
    with open(path, encoding="utf-8") as f:
        if f.read() != text + "\n":
            print(f"gate: verification failed, {path} does not match", file=sys.stderr)
            return 1
    print(f"wrote {path} ({len(text)} characters)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
