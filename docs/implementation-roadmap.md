# Implementation Roadmap

**Status:** Recorded by the project owner on 2026-12-11, when the discovery and reconciliation milestone closed. **No increment has been implemented.** Increment 1 is frozen.

The research prototype is built in five sequential increments. **All five belong to the research prototype** described in the [research charter](research-charter.md). A capability deferred from Increment 1 is not necessarily excluded from the overall project; it may belong to a later increment.

Production integrations, actual approval interfaces, live negotiation management and the other deferred production capabilities listed in [requirements-reconciliation.md](requirements-reconciliation.md) §5 remain **outside** current implementation scope.

## Increment 1: Deterministic liability policy engine (frozen)

- Manually supplied structured inputs (no AI interpretation yet).
- General aggregate liability thresholds.
- Substantive mutuality classifications.
- Unlimited liability.
- Unsupported and indeterminate conditions.
- Individual findings and consolidated legal approval routing.
- Negotiation permission and execution clearance outputs.
- Policy and input version identifiers.
- Human-confirmed classifications represented as structured inputs for re-evaluation (ADR-013).
- Automated software tests.

## Increment 2: AI contractual interpretation

Natural-language extraction and interpretation, structured findings, supporting citations and appropriate abstention.

## Increment 3: Cross-document resolution

Synthetic MSA and Order Form relationships, governing context, valid overrides, missing evidence and conflicting evidence.

## Increment 4: Confidentiality liability

Confidentiality classifications, exceptions, supercaps and overlapping approval requirements.

## Increment 5: End-to-end comparative evaluation

Controlled comparison of the hybrid and LLM-only approaches, including failure analysis (charter §5, §8).

## Next step

Structured policy and data model design for Increment 1, followed by software implementation. Neither has started.

Open reconciliation items that may affect later increments (U-05, U-06, U-08, U-09, U-10, and the *critical hold* distinction in U-03) remain unresolved. See [requirements-reconciliation.md](requirements-reconciliation.md) §4.
