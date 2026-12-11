# Deterministic Liability Policy Engine (Increment 1B, V0.1)

**Status:** Implemented 2026-12-11 in `src/engine.py` and `src/policy.py`, with tests in `tests/test_engine.py` and `tests/test_policy.py`. V0.1 final acceptance corrections applied the same day (§3.1). Awaiting owner review.

**Claim status:** The engine applies a *simulated* policy (requirements baseline as reconciled). It is not attorney-approved and has not been legally validated. Passing tests show the engine does what the simulated policy says on synthetic inputs. They do not show the policy is right, and they say nothing about AI performance. Nothing here is production-ready.

**Run the demonstration:** `.venv/bin/python -m src.demo`

## 1. Architecture

| Layer | Where | What it does |
|---|---|---|
| Structured assessment | `src/models.py` | Manually supplied input (Increment 1A). Never modified. |
| Policy definition | `src/policy.py` | Policy version `SIM-LIABILITY-POLICY-0.1.0`; requirement registry `BASELINE-2026-12-10` (72 IDs); reconciliation registry `RECONCILIATION-2026-12-11` (REC-01 to REC-25); thresholds; authority hierarchy; rule catalogue. Validated at import. |
| 1. Interpretation resolution | `engine._resolve_interpretations` | Decides which human-confirmed interpretations apply. |
| 2. Individual evaluation | `engine._evaluate_aggregate`, `_evaluate_mutuality`, `_evaluate_evidence`, `_quantify` | One finding per rule triggered. AG and MU are evaluated independently (REC-02). |
| 3. Consolidation | `engine._consolidate` | Routing, approval authority, negotiation, execution clearance, dependencies. |

`evaluate(assessment)` is pure: identical inputs give identical `ReviewResult`s. Each result records the assessment ID, the evaluated document ID and version, and the policy version.

**Traceability.** Each finding carries `requirement_ids` (related baseline requirements) and `reconciliation_ids` (the reconciled decisions that established the treatment, if any). Where a treatment came from reconciliation, the REC is the decision source and the baseline IDs are related requirements only. For example, AG-PER-CLAIM-NO-AGGREGATE cites REC-11 for its General Counsel requirement, not UP-01. An empty `reconciliation_ids` means the baseline requirement itself is the source.

## 2. Decision logic

### Aggregate liability (our company only, REC-01)

| Condition | Rule | Action |
|---|---|---|
| Standard cap (fees paid or payable, N months preceding the event giving rise to the claim, aggregate), N ≤ 12 | AG-STD-01 (AG-01) | None |
| 12 < N ≤ 18 | AG-STD-02 (AG-02) | Commercial approval |
| 18 < N ≤ 24 | AG-STD-03 (AG-03) | Senior approval |
| N > 24 | AG-STD-04 (AG-04) | GC approval |
| Unlimited | AG-UNLIMITED (AG-05) | GC approval |
| N = 0 | AG-ZERO-MONTHS (UP-01–03) | Commercial review, minimum |
| Fixed-dollar cap | AG-FIXED-AMOUNT (REC-08) | Commercial review, minimum |
| Alternative fee basis, reference period or event | AG-NONSTANDARD-BASIS (REC-23) | Commercial review, minimum; no thresholds applied |
| Entire contract term | AG-ENTIRE-TERM (REC-10) | Commercial review, minimum |
| Per claim, aggregate ceiling confirmed absent | AG-PER-CLAIM-NO-AGGREGATE (REC-11) | GC approval |
| Per claim, aggregate ceiling undetermined | AG-PER-CLAIM-CEILING-UNDETERMINED (REC-12) | Commercial interpretation |
| Per claim with ceiling present, combined, or `other` method | AG-UNSUPPORTED-STRUCTURE (UP-01–03) | Commercial review, minimum |
| Indeterminate | AG-INDETERMINATE (UP-01, UP-02) | Commercial interpretation |
| Conflicting evidence | AG-CONFLICTING-EVIDENCE (EV-05) | Commercial interpretation; determination withheld |

Contract value is never an input to the thresholds (AG-06).

### Mutuality

Caps are compared only when both are determinate aggregate caps on an equivalent basis: the same fee basis, reference period and event (none `other`), or fixed amounts in the same currency. Lower for us → MU-02 (Commercial); higher → MU-03 (Senior); equal → MU-01. Our liability unlimited and the customer's capped → MU-04 (GC). The customer's unlimited and ours capped → MU-02. Both unlimited → MU-01.

Anything else gives an indeterminate classification with a Commercial interpretation (MU-05, REC-06): an indeterminate limitation, conflicting evidence (adds EV-05), or bases that differ or are unsupported (adds UP-01, UP-02). Matching numbers on different bases are not treated as mutual.

### Evidence and quantification

A limitation with no evidence produces EV-EVIDENCE-UNAVAILABLE (EV-04), an additional-evidence request. Quantification describes the aggregate monetary ceiling only:

| Situation | Status |
|---|---|
| Fixed aggregate amount | quantified (amount, currency) |
| Fee-based cap (fee period known) | not yet quantified (REC-25; QL-03) |
| Unlimited, or per claim with no aggregate ceiling | unbounded |
| Indeterminate, conflicting, unsupported, or per-claim ceiling unknown or not captured | indeterminate, with reason |

### Human-confirmed interpretation (ADR-013)

An interpretation is applied only if it cites evidence from the assessed document and version, the reviewer's simulated authority is at least Commercial Legal Counsel, and it resolves an uncertainty that actually exists. That means indeterminate mutuality, or that party's per-claim cap with an undetermined ceiling, and the interpretation itself must not be indeterminate. When applied, the original finding is kept and marked *resolved*, with the interpretation, rationale and evidence, and the policy is re-evaluated. Otherwise an open HCI-NOT-APPLIED finding is raised. Interpretations never resolve unrelated findings and never satisfy an approval.

### Consolidation

- **Blockers** are open findings that require an action. No approval is ever recorded as granted.
- **Initial routing** is the highest authority among the blockers.
- **Minimum established risk approval** is the highest authority among open *approval* findings only.
- **Minimum required review** is the highest authority among open *legal review* findings. A mandatory review routes and blocks execution, but it is not by itself a risk approval.
- **Approval dependency.** Open approvals are listed as one consolidated dependency: the highest required authority may approve all of them, provided each finding is explicitly included (REC-07). Alternatively, each finding may be approved by its own authority. Routing is not approval.
- **Final authority determined** means there are no open interpretation, review or evidence findings, or a General Counsel risk approval is already required.
- **Negotiation** may always continue (REC-16).
- **Execution clearance** is `blocked` while any blocker remains, otherwise `not_blocked_by_this_review` (PE-02).

## 3. Acceptance scenarios

Expected outcomes were approved by the owner before implementation. They are recorded in `src/scenarios.py` (`EXPECTED_OUTCOMES`) and kept separate from results.

| ID | Our cap | Customer cap | Expected (owner-approved) |
|---|---|---|---|
| T01 | 12 months | 12 months | None |
| T02 | 6 months | 6 months | None |
| T03 | 18 months | 18 months | Commercial |
| T04 | 24 months | 24 months | Senior |
| T05 | 36 months | 36 months | GC |
| T06 | 6 months | 36 months | Commercial |
| T07 | 18 months | 6 months | Senior (AG-02 and MU-03 preserved) |
| T08 | 36 months | 6 months | GC (AG-04 and MU-03 preserved) |
| T09 | Unlimited | 12 months | GC (AG-05 and MU-04 preserved) |
| T10 | 12 months | Unlimited | Commercial |
| T11 | $500,000 | 12 months | Commercial minimum; final authority undetermined |
| T12 | Indeterminate | 12 months | Interpretation required; final authority undetermined |

All twelve permit negotiation. Only T01 and T02 have no execution blockers.

**Actual results, first run** (2026-12-11, policy `SIM-LIABILITY-POLICY-0.1.0`, Python 3.13.18, `.venv/bin/python -m src.demo`): 12 of 12 matched the original expectations. T12's minimum established approval was *None*: no approval authority is established until the interpretation is supplied.

**Actual results after the V0.1 corrections** (same environment): 11 of 12 match the original expectations. T11 matches its clarification (§3.1), approved by the owner on 2026-12-11, but not the literal original field. Under the clarification, the "Commercial minimum" is a minimum *review* authority, not a minimum *risk approval* authority. The other eleven results are unchanged.

### 3.1 Clarification of T11 (owner-approved 2026-12-11)

Proposed after implementation, during the V0.1 final acceptance corrections, and approved by the project owner on 2026-12-11. It is recorded separately in `src/scenarios.py` (`APPROVED_CLARIFICATIONS`) and now governs T11 acceptance. The original T11 expectation is kept unchanged for history. Unlike T01–T12, this clarification was approved *after* the owner had seen system outputs (charter §9).

**Reason for revision:** REC-08 requires Commercial Legal Counsel *review* of a fixed-dollar cap. A mandatory legal review routes and blocks execution, but it does not by itself establish a mandatory risk approval. The original "Commercial minimum" is therefore reported as the minimum required *review* authority, not the minimum *risk approval* authority. All other T11 outcomes (routing, interpretation, undetermined final authority, negotiation permitted, execution blocked) are unchanged.

| Field | Original T11 expectation | Approved clarification |
|---|---|---|
| Wording | Commercial minimum; final authority undetermined | Mandatory Commercial legal review and mutuality interpretation; no risk approval yet established |
| Initial routing | (not stated) | Commercial Legal Counsel |
| Minimum risk approval | Commercial (as encoded) | None |
| Minimum required review | (not distinguished) | Commercial Legal Counsel |
| Final authority determined | No | No |
| Negotiation / execution | Permitted / blocked | Permitted / blocked |

## 4. Decisions made without explicit owner guidance

**Owner acceptance:** On 2026-12-11 the project owner accepted these disclosed decisions within the current simulated policy scope. Acceptance is not legal validation, and it does not extend to later increments or to production use.

1. Indeterminate or conflicting caps on our side route to Commercial *interpretation* (UP-01 and REC-06 by analogy).
2. "Review" outcomes (REC-08 to REC-10, REC-23, UP-01) are `legal_review` at a Commercial minimum. They count toward the minimum required review authority (not risk approval) and leave the final authority undetermined.
3. A General Counsel requirement makes the final authority determined even while other uncertainties remain, because nothing ranks higher.
4. Non-standard structures on the customer's side affect only mutuality. No AG finding is raised for the customer (REC-01).
5. A per-claim cap with a confirmed absent aggregate ceiling is quantified as *unbounded*, without being treated as AG-05 (REC-13).
6. A per-claim cap with an aggregate ceiling *present* is treated as unsupported, because the ceiling's terms are not captured.
7. A fixed per-claim cap raises both the per-claim and the fixed-amount findings.
8. Fixed amounts in the same currency are compared for mutuality.
9. A superfluous or inapplicable interpretation blocks clearance rather than being ignored.
10. Mutuality interpretations map directly to MU-01, MU-02 or MU-03. MU-04 is never inferred from an interpretation.
11. Reconciled decisions without their own baseline ID (REC-08 to REC-12) list the nearest baseline IDs as *related* requirements (QL-01, QL-03, UP-01, UP-02), and their REC IDs as the decision source.
12. Reconciliation sources assigned: AG-STD rules REC-01, REC-04, REC-05, REC-21, REC-22; AG-UNLIMITED REC-01, REC-04; MU-01 to MU-04 REC-02; MU-05 variants and HCI-NOT-APPLIED REC-06. Rules taken directly from the baseline (zero months, unsupported structure, indeterminate or conflicting caps, missing evidence) cite none. REC-06 is applied to indeterminate *caps* only by analogy, so it is not cited there.
13. The reconciliation registry is fixed at REC-01 to REC-25, and a test checks it against the reconciliation record.

## 5. Limitations

- Complex unilateral exceptions (MU-06, MU-07) are not represented in the input model, so they are not evaluated.
- The interpretation authority check can't fail with the current authority set, because every simulated authority is at least Commercial. It is tested through `interpretation_authorized`.
- U-03 (the critical-hold distinction), U-05 and U-06 remain open. Confidentiality isn't evaluated.
