"""Publish the one-line late-to-work excuse stored beside this program.

The bounty gate accepts UTF-8 text of 1 to 140 characters in
/output/entry.txt. This program reads the excuse from entry.txt in the
repository, validates it against that gate plus the one-line shape the
judge brief asks for, writes it out, and reads it back to confirm the
bytes on disk are exactly the validated line.
"""

import os
import sys
from pathlib import Path

MAX_CHARS = 140
MIN_CHARS = 1


def load_excuse(source: Path) -> str:
    """Read the excuse and return it stripped of surrounding whitespace."""
    raw = source.read_bytes()
    text = raw.decode("utf-8")  # raises if the file is not valid UTF-8
    return text.strip()


def check_gate(line: str) -> list[str]:
    """Return every gate or shape problem found in the candidate line."""
    problems = []
    if not MIN_CHARS <= len(line) <= MAX_CHARS:
        problems.append(f"length {len(line)} outside {MIN_CHARS}-{MAX_CHARS}")
    if not line.strip():
        problems.append("line is only white space")
    if "\n" in line or "\r" in line:
        problems.append("excuse must be a single line")
    if "  " in line:
        problems.append("double space would read as a typo on the wall")
    words = line.split()
    if len(words) > 25:
        problems.append(f"{len(words)} words is too long to blurt out in one breath")
    if not line.lower().startswith("sorry"):
        problems.append("a late excuse should open with an apology")
    return problems


def output_dir() -> Path:
    """Use /output in the grader sandbox, a local folder elsewhere."""
    override = os.environ.get("OUTPUT_DIR")
    if override:
        return Path(override)
    sandbox = Path("/output")
    return sandbox if sandbox.is_dir() else Path("output")


def main() -> int:
    here = Path(__file__).resolve().parent
    line = load_excuse(here / "entry.txt")

    problems = check_gate(line)
    if problems:
        for problem in problems:
            print(f"gate check failed: {problem}", file=sys.stderr)
        return 1

    target_dir = output_dir()
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / "entry.txt"
    target.write_text(line + "\n", encoding="utf-8")

    written = target.read_text(encoding="utf-8").strip()
    if written != line:
        print("read-back mismatch: output differs from entry.txt", file=sys.stderr)
        return 1

    print(f"wrote {len(line)} characters to {target}")
    print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
