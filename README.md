# Orders — Engineering Intake

[![CI](https://github.com/vantacorehq/orders/actions/workflows/ci.yml/badge.svg)](https://github.com/vantacorehq/orders/actions/workflows/ci.yml) ![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white) ![License: MIT](https://img.shields.io/badge/License-MIT-8A7BDA)

<p align="center">
  <img src="docs/architecture.svg" alt="Engineering intake" width="100%">
</p>
A dependency-free CLI that validates engineering briefs before estimation or handoff. It accepts command-line flags, UTF-8 text files, or standard input, and can emit machine-readable JSON for automation.

**Runtime:** Python 3.10+ · **Dependencies:** none · **Network access:** none

## Quick start

Validate a brief directly:

```bash
python3 brief.py --title "WAL recovery review" --language Rust --deadline 2026-12-20 --budget "Discuss"
```

Validate a file:

```bash
python3 brief.py examples/engineering-brief.txt
```

Validate input from a pipe:

```bash
cat examples/engineering-brief.txt | python3 brief.py
```

Get structured output for scripts and CI:

```bash
python3 brief.py --json --title "WAL review" --language Rust --deadline 2026-12-20 --budget "Discuss"
```

## GitHub intake

The repository includes an issue form for engineering requests. It captures the problem, expected outcome, environment, constraints, acceptance criteria, deadline, budget, and verification expectations. Public requests should contain sanitized information only.

The issue form is the human intake path; `brief.py` is the local and automation validator for the four minimum fields. Submitting an issue does not trigger payment, estimation, or implementation.

## Contract

The validator requires four non-empty fields and accepts six optional context fields. The same contract is available through flags, UTF-8 text files, and standard input:

- `title` — concise work item name.
- `language` — primary implementation language or runtime.
- `deadline` — requested date or agreed scheduling target.
- `budget` — amount, range, or an explicit value such as `Discuss`.

Optional context fields:
- `problem` — current problem and observed behavior.
- `outcome` — expected result.
- `environment` — language/runtime, OS, versions, and deployment context.
- `constraints` — compatibility, performance, reliability, and security requirements.
- `acceptance` — observable acceptance criteria.
- `verification` — reproduction steps, tests, or benchmark expectations.

Text input uses one `field: value` per line. Each field value is a single line; use the GitHub issue form for long, multi-paragraph briefs. Field names are case-insensitive. Blank lines and comment lines beginning with `#` are ignored. Duplicate and unknown fields, malformed lines, invalid UTF-8, and inputs larger than 64 KiB are rejected.

A successful JSON response has `ok: true`, an empty `missing` array, and normalized `fields`. Invalid or incomplete input returns `ok: false` and exit code `2`. Successful validation exits with `0`. JSON mode is intended for programmatic callers; diagnostics remain on stdout as a single JSON object.

## Verification

Run the built-in integration checks and the regression suite:

```bash
python3 brief.py selftest
python3 -m unittest discover -s tests -v
python3 bench_brief.py
```

The GitHub Actions workflow runs syntax checks, self-tests, regression tests (including a deterministic 2,000-input adversarial sweep), and the parser throughput/p50/p99 benchmark on Python 3.10–3.12 across Linux, Windows, and macOS. Ubuntu/Python 3.12 benchmark output is archived as a CI artifact.

## Scope and data handling

This tool validates intake structure. It does not accept payments, estimate engineering effort, create a contract, or submit requests to a remote service. It reads only the input supplied to the process and writes its result to stdout; no network calls or third-party packages are used.

Never place passwords, API tokens, private keys, personal customer data, or production secrets in a brief. Use sanitized examples in public repositories and issues.

## Workflow

1. Describe the problem, expected behavior, and acceptance criteria.
2. State the environment, constraints, and required integrations.
3. Agree on scope, milestones, schedule, and payment terms before implementation.
4. Verify the delivered work against the agreed acceptance criteria.
5. Hand off source code, run instructions, and verification results.

See [LICENSE](LICENSE) for the project license.
