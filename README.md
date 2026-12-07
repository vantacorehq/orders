<p align="center">
  <img src="banner.svg" alt="VantaCore — engineering engagements" width="100%">
</p>

# VantaCore Systems — Engineering

**Paid systems engineering for infrastructure where correctness, resource bounds, and failure behavior matter.**

Engagements are scoped around a concrete technical problem, measurable acceptance criteria, and a verified handoff. No work is accepted on the basis of an unverified performance promise.

## Areas of work

- Low-level and lock-free memory allocators
- Deterministic memory and runtime components
- Storage engines, WALs, caches, and data structures
- Backend and payment-infrastructure components
- Architecture and performance reviews
- Private code and reliability audits

## Request an estimate

Open an issue using the [engineering request form](https://github.com/vantacorehq/orders/issues/new/choose).

A useful brief includes the problem, required behavior, language/runtime/OS, deployment environment, dependency and compatibility constraints, performance or reliability targets, acceptance criteria, budget range, and target date.

Do not include credentials, private keys, customer records, production dumps, or other secrets in a public issue. Keep the brief sanitized; private material is handled only after scope is agreed.

## Engagement lifecycle

1. **Scope** — define the problem, constraints, deliverables, and acceptance criteria.
2. **Estimate** — agree on budget, schedule, milestones, and payment terms before implementation.
3. **Implement** — build the agreed scope with relevant tests and technical documentation.
4. **Verify** — run the agreed checks and provide reproducible commands and results.
5. **Handoff** — deliver source, usage notes, verification evidence, and known operational boundaries.

The scope is agreed in writing before work begins. Changes outside the agreed scope are estimated separately.

## Payment

ETH or USDC can be discussed for accepted work. Payment details and milestones are agreed privately after scope approval. Do not publish wallet addresses or transaction details in an issue.

## Offline brief validator

`brief.py` validates a plain-text brief locally (Python 3.10+). It rejects duplicate known fields rather than silently overwriting them and requires non-empty `title`, `language`, `deadline`, and `budget` fields. It does not send data, accept payments, or contact a network.

```sh
python3 brief.py --title "WAL recovery review" --language Rust --deadline 2026-12-20 --budget "Discuss"
python3 brief.py selftest
```

Exit status is 0 for a complete brief and 2 when a required field is missing or blank.

## Contact

- [VantaCore on X](https://x.com/vantacorehq)
- [Engineering portfolio](https://github.com/vantacorehq)
