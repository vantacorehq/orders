# VantaCore Engineering Intake

A structured intake repository for scoped engineering work, with a local brief validator.

This repository defines the information needed to estimate a technical engagement and provides `brief.py` for validating a plain-text brief locally. The validator runs on Python 3.10+ and does not send data or contact a network.

## What belongs in a brief

A useful request describes:

- The problem and the expected behavior.
- Language, runtime, operating system, and deployment environment.
- Dependency and compatibility constraints.
- Performance, reliability, or resource-bound requirements.
- Acceptance criteria and verification expectations.
- Budget range and target date.

Do not include credentials, private keys, customer records, production dumps, or other secrets in a public issue. Keep public briefs sanitized.

## Validate a brief

```bash
python3 brief.py --title "WAL recovery review" --language Rust --deadline 2026-12-20 --budget "Discuss"
```

Run the built-in self-test:

```bash
python3 brief.py selftest
```

For automation, add `--json` to receive a structured result on stdout:

```bash
python3 brief.py --json --title "WAL recovery review" --language Rust --deadline 2026-12-20 --budget "Discuss"
```

A valid brief returns `{"ok":true,"missing":[],"fields":{...}}` with exit code `0`. An incomplete brief returns `ok: false`, a `missing` array, and the parsed fields with exit code `2`. Parse errors return `ok: false` and an `error` string.

The validator requires non-empty `title`, `language`, `deadline`, and `budget` fields. Duplicate known fields are rejected rather than silently overwritten.

Exit status:

- `0` — brief is complete.
- `2` — a required field is missing or blank, or the brief is invalid.

## Engagement workflow

1. **Scope** — define the problem, constraints, deliverables, and acceptance criteria.
2. **Estimate** — agree on budget, schedule, milestones, and payment terms before implementation.
3. **Implement** — build the agreed scope with relevant tests and technical documentation.
4. **Verify** — run the agreed checks and provide reproducible commands and results.
5. **Handoff** — deliver source, usage notes, verification evidence, and operational boundaries.

Changes outside the agreed scope are estimated separately.

## Contact

- [Telegram: @vantacode_rs](https://t.me/vantacode_rs)
- [VantaCore on X](https://x.com/vantacorehq)
- [VantaCore repositories](https://github.com/vantacorehq)

## License

See [LICENSE](LICENSE).
