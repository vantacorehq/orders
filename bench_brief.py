#!/usr/bin/env python3
"""Deterministic parser throughput and p50/p99 latency benchmark."""
from __future__ import annotations

import statistics
import time

import brief

SAMPLES = 101
ITERATIONS = 1_000
INPUT = """title: WAL recovery audit
language: Rust
deadline: 2026-12-30
budget: Discuss
problem: Validate bounded input and reject malformed fields
outcome: Return normalized structured data
environment: Linux, Python 3.12
constraints: No network access or third-party dependencies
acceptance: Required fields are present and non-empty
verification: Run unit tests and adversarial parser checks
"""


def percentile(values: list[int], percent: int) -> int:
    ordered = sorted(values)
    return ordered[((len(ordered) - 1) * percent + 99) // 100]


def main() -> None:
    samples = []
    checksum = 0
    for _ in range(SAMPLES):
        started = time.perf_counter_ns()
        for _ in range(ITERATIONS):
            fields = brief.parse_text(INPUT)
            checksum += len(fields["title"]) + len(fields["verification"])
        samples.append(time.perf_counter_ns() - started)
    p50 = percentile(samples, 50)
    p99 = percentile(samples, 99)
    throughput = ITERATIONS * 1_000_000_000 / p50
    print(
        f"orders-parser: iterations={ITERATIONS} samples={SAMPLES} "
        f"throughput_p50={throughput:.0f} parses/s "
        f"latency_p50={p50 / ITERATIONS / 1_000:.3f} us/parse "
        f"latency_p99={p99 / ITERATIONS / 1_000:.3f} us/parse "
        f"checksum={checksum}"
    )


if __name__ == "__main__":
    main()
