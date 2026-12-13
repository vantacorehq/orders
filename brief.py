#!/usr/bin/env python3
"""Check that a work brief has the required fields.

Required, non-empty: title, language, deadline, budget.
Reads flags from argv, a text file path from argv, or text on stdin.
Does not take payment and does not talk to a network.

Exit 0 when every required field is present.
Exit 2 when one is missing or blank, printing which one.
"""
from __future__ import annotations

import sys

FIELDS = ("title", "language", "deadline", "budget")
MAX_BRIEF_BYTES = 64 * 1024


def parse_text(text: str) -> dict[str, str]:
    if len(text.encode("utf-8")) > MAX_BRIEF_BYTES:
        raise ValueError(f"brief exceeds the {MAX_BRIEF_BYTES}-byte limit")
    fields = {k: "" for k in FIELDS}
    seen: set[str] = set()
    for line_number, raw in enumerate(text.splitlines(), start=1):
        # UTF-8 BOMs are common in text files saved by Windows editors.
        if line_number == 1:
            raw = raw.removeprefix("\ufeff")
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if ":" not in line:
            raise ValueError(f"expected 'field: value' (line {line_number})")
        key, value = line.split(":", 1)
        key = key.strip().lower()
        if key not in fields:
            raise ValueError(f"unknown field: {key} (line {line_number})")
        if key in seen:
            raise ValueError(f"duplicate field: {key} (line {line_number})")
        fields[key] = value.strip()
        seen.add(key)
    return fields

def _read_stdin_text() -> str:
    # Decode stdin explicitly as UTF-8 on every platform; Windows console
    # defaults may otherwise reinterpret a UTF-8 BOM as cp1252 characters.
    binary = getattr(sys.stdin, "buffer", None)
    if binary is not None:
        return binary.read(MAX_BRIEF_BYTES + 1).decode("utf-8-sig")
    return sys.stdin.read(MAX_BRIEF_BYTES + 1).removeprefix(chr(0xFEFF))


def missing_fields(fields: dict[str, str]) -> list[str]:
    return [
        name for name in FIELDS
        if fields.get(name) is None or not str(fields.get(name, "")).strip()
    ]

def _from_flags(argv: list[str]) -> dict:
    fields = {k: "" for k in FIELDS}
    i = 0
    seen = set()
    while i < len(argv):
        tok = argv[i]
        if tok == "--":
            if i != len(argv) - 1:
                raise SystemExit("unexpected arguments after --")
            break
        if not tok.startswith("--"):
            raise SystemExit(f"unexpected argument: {tok}")
        key = tok[2:].replace("-", "_").lower()
        if key not in fields:
            raise SystemExit(f"unknown field: {key}")
        if key in seen:
            raise SystemExit(f"duplicate field: {key}")
        if i + 1 >= len(argv) or argv[i + 1].startswith("--"):
            raise SystemExit(f"missing value for --{key}")
        fields[key] = argv[i + 1].strip()
        seen.add(key)
        i += 2

    # Apply the same input budget to flags as to files and stdin. Without this
    # check a caller could bypass MAX_BRIEF_BYTES by passing oversized values.
    encoded = "".join(f"{name}: {fields[name]}\n" for name in FIELDS).encode("utf-8")
    if len(encoded) > MAX_BRIEF_BYTES:
        raise SystemExit(f"brief exceeds the {MAX_BRIEF_BYTES}-byte limit")
    return fields


def check(argv: list[str]) -> int:
    if any(a.startswith("--") for a in argv):
        try:
            fields = _from_flags(argv)
        except SystemExit as exc:
            print(exc)
            return 2
    elif len(argv) == 1:
        try:
            with open(argv[0], encoding="utf-8") as fh:
                fields = parse_text(fh.read(MAX_BRIEF_BYTES + 1))
        except (OSError, UnicodeError) as exc:
            print(f"cannot read brief: {exc}")
            return 2
        except ValueError as exc:
            print(f"invalid brief: {exc}")
            return 2
    elif len(argv) == 0:
        try:
            fields = parse_text(_read_stdin_text())
        except (ValueError, UnicodeError) as exc:
            print(f"invalid brief: {exc}")
            return 2
    else:
        print("usage: python3 brief.py [--title T --language L --deadline D --budget B] [file]")
        return 2

    missing = missing_fields(fields)
    if missing:
        for name in missing:
            print(f"missing: {name}")
        return 2
    print("ok")
    return 0


def selftest() -> int:
    import subprocess

    script = __file__
    py = sys.executable

    def run(args, text=None):
        return subprocess.run(
            [py, script, *args],
            input=text,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=10,
        )

    def require(condition, message):
        if not condition:
            raise AssertionError(f"brief selftest failed: {message}")

    ok = run(
        ["--title", "lock-free allocator", "--language", "C",
         "--deadline", "2026-12-01", "--budget", "2 ETH"]
    )
    require(ok.returncode == 0, ok.stderr + ok.stdout)
    require("ok" in ok.stdout, "complete flag brief was not accepted")

    try:
        _from_flags(
            ["--title", "x" * (64 * 1024), "--language", "Rust",
             "--deadline", "Friday", "--budget", "500 USD"]
        )
    except SystemExit as exc:
        require("brief exceeds the 65536-byte limit" in str(exc),
                "oversized flag brief was not rejected clearly")
    else:
        raise AssertionError("brief selftest failed: oversized flag brief was accepted")

    missing_value = run(["--title", "--language", "C"])
    require(missing_value.returncode == 2, "missing flag value was accepted")
    require("missing value for --title" in missing_value.stdout, "missing flag value was not identified")

    bad = run(
        ["--title", "lock-free allocator", "--language", "C",
         "--deadline", "2026-12-01"]
    )
    require(bad.returncode == 2, "brief without budget was accepted")
    require("missing: budget" in bad.stdout, "missing budget was not identified")

    blank = run(
        ["--title", "   ", "--language", "C",
         "--deadline", "2026-12-01", "--budget", "1"]
    )
    require(blank.returncode == 2, "blank title was accepted")
    require("missing: title" in blank.stdout, "blank title was not identified")

    stdin_ok = run(
        [],
        text="title: WAL engine\nlanguage: Rust\ndeadline: 2026-08-01\nbudget: 1000 USDC\n",
    )
    require(stdin_ok.returncode == 0, stdin_ok.stdout + stdin_ok.stderr)

    stdin_bad = run([], text="title: WAL engine\nlanguage: Rust\nbudget: 10\n")
    require(stdin_bad.returncode == 2, "stdin brief without deadline was accepted")
    require("missing: deadline" in stdin_bad.stdout, "missing deadline was not identified")
    duplicate = run([], text="title: first\ntitle: second\nlanguage: Rust\ndeadline: Friday\nbudget: 10\n")
    require(duplicate.returncode == 2, "duplicate text field was accepted")
    require("duplicate field: title" in duplicate.stdout, "duplicate text field was not identified")
    unknown = run([], text="title: WAL engine\nlanguage: Rust\ndeadline: Friday\nbudget: 10\nbudegt: 20\n")
    require(unknown.returncode == 2, "unknown text field was silently ignored")
    require("unknown field: budegt" in unknown.stdout, "unknown text field was not identified")

    bom = run(
        [],
        text="\ufefftitle: WAL engine\nlanguage: Rust\ndeadline: Friday\nbudget: 10\n",
    )
    require(bom.returncode == 0, "UTF-8 BOM made a valid brief unreadable")

    oversized = run([], text="x" * (64 * 1024 + 1))
    require(oversized.returncode == 2, "oversized brief was accepted")
    require("exceeds the 65536-byte limit" in oversized.stdout,
            "oversized brief was not rejected with a clear error")

    malformed = run([], text="title WAL engine\nlanguage: Rust\ndeadline: Friday\nbudget: 10\n")
    require(malformed.returncode == 2, "malformed field line was silently ignored")
    require("expected 'field: value' (line 1)" in malformed.stdout, "malformed line was not identified")

    help_result = run(["--help"])
    require(help_result.returncode == 0, "help command failed")
    require("usage:" in help_result.stdout, "help output missing usage")


    unreadable = run(["/path/that/does/not/exist"])
    require(unreadable.returncode == 2, "unreadable file path was accepted")
    require("cannot read brief:" in unreadable.stdout, "file read error was not reported")

    print("brief selftest: ok_path=0 missing_path=2")
    return 0


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv in (["-h"], ["--help"]):
        print("usage: python3 brief.py [--title T --language L --deadline D --budget B] [file]")
        print("       python3 brief.py selftest")
        return 0
    if argv == ["selftest"]:
        return selftest()
    return check(argv)

if __name__ == "__main__":
    sys.exit(main())
