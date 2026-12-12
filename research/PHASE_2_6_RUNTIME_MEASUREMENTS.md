# Phase 2.6 — Runtime measurements

Development only. Reuses Phase 2.5 measurements; no new container runs beyond
the two already recorded.

## 1. Separated times (seconds)

| Bug | Checkout | Compile | Ant/JVM overhead | Test execution | Total per class |
| --- | --- | --- | --- | --- | --- |
| Lang-63 | 3.3-3.6 | 4.1-4.4 | 0.47-0.48 | 0.01-0.06 | 0.48-0.54 |
| Lang-28 | 3.3-3.4 | 4.1-4.3 | 0.47-0.48 | 0.01-0.06 | 0.48-0.54 |
| Time-5 | 3.3-3.4 | 5.9-6.2 | 0.95-1.09 | 0.04-0.13 | 1.06-1.13 |

## 2. Overhead share

Consistently 88-92% of a class run is Ant/JVM startup, not test execution.
The isolation-preserving design keeps this cost. No reduction was made.

## 3. Limitations

- Only 11 of 399 eligible classes were measured. Full-population measurement
  was attempted in Phase 2.5 and failed (container exit). This remains open.
- Environmental conditions: 4 GB RAM, 2 CPUs, read-only container, no network,
  tmpfs /work. Documented in Phase 2.3 preflight.
