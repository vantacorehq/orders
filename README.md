<p align="center">
  <img src="banner.svg" alt="VantaCore Systems — paid systems engineering orders" width="100%">
</p>

# VantaCore Systems — Orders

Paid systems engineering for infrastructure where correctness, predictable performance, and failure behavior matter.

## Work accepted

- Lock-free and low-level memory allocators
- Deterministic memory and runtime components
- Storage engines, WALs, caches, and data structures
- Backend and payment-infrastructure components
- Architecture and performance reviews
- Private code and reliability audits

Requests are assessed by scope and technical fit. No project is accepted on the basis of an unverified performance promise.

## Request a quote

**Open an issue using the [Paid engineering request form](https://github.com/vantacorehq/orders/issues/new/choose).**

Include:
- The problem and the behavior you need
- Relevant language, runtime, OS, and deployment environment
- Constraints: dependencies, compatibility, throughput, latency, memory, or reliability
- Acceptance criteria and how the result will be evaluated
- Your budget range and target date

Do not post credentials, private keys, customer data, production dumps, or other secrets in a public issue. Keep the public brief technical and sanitized.

## Delivery process

1. **Scope** — clarify the problem, constraints, deliverables, and acceptance criteria.
2. **Estimate** — agree on budget, schedule, milestones, and payment terms before implementation.
3. **Build** — implement the agreed scope with tests and relevant documentation.
4. **Verify** — run the agreed checks and provide reproducible commands and results.
5. **Handoff** — deliver the source, usage notes, limitations, and any follow-up items.

The final scope is agreed in writing before work starts. Changes outside that scope are estimated separately.

## Payment

ETH or USDC can be discussed for accepted work. Payment details and milestones are agreed privately after scope approval; do not post wallet addresses or transaction details in a public issue.

## Brief validator

`brief.py` is an offline helper for checking a plain-text brief (Python 3.10+). Duplicate known fields are rejected rather than silently overwritten. It requires four non-empty fields: `title`, `language`, `deadline`, and `budget`. It does not send data, accept payments, or contact a network.

```sh
python3 brief.py --title "WAL recovery review" --language Rust --deadline 2026-12-20 --budget "Discuss"
python3 brief.py selftest
```

It exits with code `0` when complete and `2` when a required field is missing or blank.

## Contact

- [VantaCore on X](https://x.com/vantacorehq)
- [Engineering portfolio](https://github.com/vantacorehq)
