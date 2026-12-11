# Data Model: Deterministic Liability Policy Engine (Increment 1A)

**Status:** Implemented in `src/models.py` with structural unit tests in `tests/test_models.py`. Revised 2026-12-11 after owner review (consolidated corrections). **The policy evaluation engine is not implemented.** Nothing here derives findings, routing, quantification, negotiation status or execution clearance.

**Claim status:** This is an engineering design. The vocabulary encodes *simulated* requirements and reconciled decisions (`requirements-baseline.md`, `requirements-reconciliation.md`). It is not attorney-approved legal policy, and passing structural tests says nothing about legal accuracy.

**Future workbook source:** This data dictionary is intended as a source for the *Data dictionary* and *Field rules* worksheets of the planned Legal Engineering Implementation Workbook (`practitioner-playbook/implementation-workbook.md`).

## 1. Three kinds of input

Structural validation distinguishes:

| Kind | Representation | Outcome |
|---|---|---|
| Malformed structured input | Missing identifiers, wrong types (including lists or `None` where a tuple is required), contradictory attributes | Rejected with `StructuralValidationError`, listing every issue. No other exception type is raised for malformed input. |
| Valid indeterminate or conflicting assessment | `assessment_status` = `indeterminate` or `conflicting_evidence`, with `assessment_reason` | Accepted; calculation attributes may be absent |
| Valid but unsupported structure | An `other` value (method, fee basis, reference period or event), or a `combined` cap structure, with `contractual_language` | Accepted; original language preserved |

The second and third kinds stay available for later policy evaluation. They are not rejected because they cannot be cleared automatically.

## 2. Immutability and separate records

- Every structure is a frozen dataclass, and every collection field must be a `tuple` of the declared item type.
- The original assessment is never modified. Human-confirmed interpretations, and any new evidence a reviewer introduces, are separate records held in `ContractAssessment.human_interpretations`.
- A human interpretation is contractual interpretation only. It is not risk acceptance or approval (REC-06, ADR-013). No approval mechanism exists, and reviewers are not authenticated.

## 3. Derivation responsibilities

| Responsibility | Who/what |
|---|---|
| Input structures (`ContractAssessment`, `LiabilityLimitation`, `EvidenceReference`) | Manually supplied in Increment 1. AI extraction is Increment 2. |
| `HumanConfirmedInterpretation` | Supplied by a human (simulated identity and authority) |
| Output structures (`PolicyFinding`, `PartyQuantification`, `ReviewResult`) | Policy engine. **Not yet implemented.** |
| Structural validity | `src/models.py`, at construction time |

## 4. Data dictionary

Monetary amounts and fee periods are `Decimal`. Enumerations are `StrEnum`. Optional text fields, when supplied, must be non-empty strings.

### ContractAssessment (input)

| Field | Type | Values / rule |
|---|---|---|
| `assessment_id` | str | Required, non-empty |
| `document_id` | str | Required, non-empty |
| `document_version` | str | Required, non-empty |
| `contract_type` | ContractType | `msa`, `order_form` |
| `our_company_limitation` | LiabilityLimitation | `liable_party` must be `our_company`; category must be `general` |
| `customer_limitation` | LiabilityLimitation | `liable_party` must be `customer`; category must be `general` |
| `human_interpretations` | tuple[HumanConfirmedInterpretation] | Default empty. Unique `interpretation_id`s. At most one per (subject, party): duplicate or contradictory interpretations are rejected, never silently chosen between. All are treated as active; there is no supersession or history mechanism. |

### LiabilityLimitation (input)

| Field | Type | Values / rule |
|---|---|---|
| `liable_party` | Party | `our_company`, `customer` |
| `liability_category` | LiabilityCategory | `general`; `confidentiality` exists for Increment 4 only and is rejected by `ContractAssessment` |
| `assessment_status` | AssessmentStatus | `determinate`, `indeterminate`, `conflicting_evidence` |
| `assessment_reason` | str or None | Required when status is `indeterminate` or `conflicting_evidence` |
| `cap_structure` | CapStructure or None | `aggregate`, `per_claim`, `combined`. Required when determinate and method is `fee_based` or `fixed_amount`. Must be absent for `unlimited` |
| `calculation_method` | CapCalculationMethod or None | `fee_based`, `fixed_amount`, `unlimited`, `other`. Required when determinate (except `combined`) |
| `fee_period_months` | Decimal or None | Finite, ≥ 0. Contractual fee period, preserved as stated. Required for a determinate fee-based cap whose reference period is `months_preceding_reference_event` |
| `fee_basis` | FeeBasis or None | `paid`, `payable`, `paid_or_payable`, `other`. Required for a determinate fee-based cap |
| `reference_period` | ReferencePeriod or None | `months_preceding_reference_event`, `entire_contract_term`, `other`. Required for a determinate fee-based cap |
| `reference_event` | ReferenceEvent or None | `event_giving_rise_to_claim`, `other`. Required with `months_preceding_reference_event`; not required for `entire_contract_term` |
| `fixed_amount` | Decimal or None | Finite, ≥ 0. Required for a determinate fixed-amount cap. Not converted to a fee period (REC-08) |
| `currency` | str or None | Three-letter uppercase code. Required with `fixed_amount` |
| `aggregate_ceiling_status` | AggregateCeilingStatus or None | `present`, `confirmed_absent`, `undetermined`. Required for `per_claim`; must be absent for `aggregate` and `combined` |
| `contractual_language` | str or None | Exact original language. Required when any `other` value is used, and for `combined` |
| `evidence` | tuple[EvidenceReference] | See evidence rules below |
| `evidence_unavailable_reason` | str or None | Explicit explanation when no evidence is supplied (indeterminate only) |

Evidence rules:

| Assessment status | Evidence requirement |
|---|---|
| `determinate` | At least one evidence reference. An unavailable-evidence explanation is not a substitute. |
| `conflicting_evidence` | At least one evidence reference documenting the conflict. |
| `indeterminate` | Evidence, or an explicit `evidence_unavailable_reason`. |

Cross-field rules:

- `fee_based` forbids `fixed_amount` and `currency`. `fixed_amount` forbids all fee attributes.
- `unlimited` forbids every calculation attribute, `cap_structure` and `aggregate_ceiling_status`.
- `combined` (per-claim and aggregate together) is understood but unsupported for automated evaluation in Increment 1. It requires `contractual_language`, allows `calculation_method` only as omitted or `other`, and forbids all fee and fixed-amount attributes, because one set of attributes cannot represent both limits.
- Entire-contract-term caps are supported without a month count or reference event.
- Zero values are structurally valid. Their policy treatment is not defined here.

### EvidenceReference (supporting)

| Field | Type | Rule |
|---|---|---|
| `document_id`, `document_version`, `locator`, `quoted_text` | str | All required, non-empty |

### HumanConfirmedInterpretation (supporting)

| Field | Type | Rule |
|---|---|---|
| `interpretation_id` | str | Required |
| `subject` | InterpretationSubject | `mutuality`, `aggregate_ceiling` |
| `classification` | MutualityClassification or AggregateCeilingStatus | Must match the subject |
| `party` | Party or None | Required for `aggregate_ceiling`; must be absent for `mutuality` |
| `evidence` | tuple[EvidenceReference] | At least one. May reuse references already cited in the original assessment; newly discovered evidence is not required |
| `rationale` | str | Required |
| `reviewer` | SimulatedReviewer | `reviewer_id` (str) and `authority` (LegalAuthority). Simulated; not authenticated |

### PolicyFinding (output; derivation not implemented)

| Field | Type | Rule |
|---|---|---|
| `finding_id` | str | Required; unique within a ReviewResult |
| `requirement_ids` | tuple[str] | At least one. **Format only** is validated (`AG-01` style, one of the eleven baseline prefixes, two digits). Membership in the 72 baseline requirements is **not** verified (see PE-01) |
| `rule_id` | str | Required |
| `description`, `rationale` | str | Required |
| `required_action` | RequiredAction | `no_action`, `approval`, `interpretation`, `additional_evidence`, `legal_review` |
| `required_authority` | LegalAuthority or None | `commercial_legal_counsel`, `senior_legal_counsel`, `general_counsel`. Required for `approval`, `interpretation`, `legal_review`; must be absent for `no_action` |
| `evidence` | tuple[EvidenceReference] | Optional |
| `resolution_status` | ResolutionStatus | `open` (default), `resolved`, `no_action_required` |
| `reconciliation_ids` | tuple[str] | Default empty. `REC-01` format; membership checked against the reconciliation registry in `src/policy.py`. The reconciliation decisions that established the treatment (added in the V0.1 corrections) |

### PartyQuantification (output; derivation not implemented)

Quantification refers to the party's **aggregate monetary liability ceiling**. Knowing a contractual fee period is not quantification.

| Field | Type | Rule |
|---|---|---|
| `party` | Party | |
| `status` | QuantificationStatus | `quantified`, `not_yet_quantified`, `unbounded`, `indeterminate` |
| `aggregate_ceiling_amount` | Decimal or None | Finite, ≥ 0. Required when `quantified`; must be absent otherwise. Aggregate only: a per-claim amount must not be recorded here |
| `currency` | str or None | Three-letter uppercase code. Required when `quantified`; must be absent otherwise |
| `reason` | str or None | Required when `not_yet_quantified` or `indeterminate` |

### ReviewResult (output; derivation not implemented)

| Field | Type | Rule |
|---|---|---|
| `assessment_id`, `document_id`, `document_version`, `policy_version` | str | Required. Document ID and version identify the evaluated input (added in the V0.1 corrections) |
| `findings` | tuple[PolicyFinding] | Unique finding IDs |
| `mutuality_classification` | MutualityClassification | `mutual`, `asymmetric_favoring_our_company`, `asymmetric_favoring_customer`, `indeterminate` |
| `quantification` | tuple[PartyQuantification] | Exactly one per party |
| `initial_routing_authority` | LegalAuthority or None | |
| `minimum_established_approval_authority` | LegalAuthority or None | Mandatory *risk approvals* only. None = no risk approval requirement established |
| `minimum_required_review_authority` | LegalAuthority or None | Mandatory *legal reviews*, which route and block execution but are not risk approvals (added in the V0.1 corrections) |
| `final_approval_authority_determined` | bool | |
| `negotiation_status` | NegotiationStatus | `may_continue`, `restricted` (reserved; critical hold deferred, REC-19) |
| `execution_clearance` | ExecutionClearance | `blocked`, `not_blocked_by_this_review` (a liability review never clears the whole agreement, REC-20) |
| `outstanding_dependencies` | tuple[OutstandingDependency] | Each has a `description` and a tuple of `finding_ids` |

## 5. Requirements for the forthcoming policy engine

Recorded in Increment 1A. Implemented in Increment 1B (`src/policy.py`, `src/engine.py`; see `policy-engine.md`).

| ID | Requirement |
|---|---|
| PE-01 | Validate every `requirement_id` against a **versioned requirement registry** (actual membership in the baseline), not only its format. The registry is not built in Increment 1A. |
| PE-02 | Unresolved mandatory approvals, interpretations or execution-blocking dependencies must prevent execution clearance within the review scope: `execution_clearance` must be `blocked` while any remain. |
| PE-03 | Derive `PartyQuantification` without recording a per-claim amount as an aggregate ceiling, and without financial normalization or historical fee amounts in Increment 1 (REC-25). |

## 6. Open questions for the owner

1. **"Review" vs. interpretation vs. approval.** The baseline and REC-08 to REC-10 and REC-23 say "review" without saying which. `RequiredAction.legal_review` preserves that ambiguity rather than resolving it.
2. **Mutuality classification values.** Direction of asymmetry is recorded, not magnitude.
3. **Per-claim caps for the customer.** Representable, but no reconciled decision covers them.
4. **Interpretation consistency with the record it interprets.** The model does not check, for example, that an `aggregate_ceiling` interpretation refers to a party whose limitation is per-claim.
5. **Conflicting evidence with a single reference.** One reference is accepted (a single clause may be internally inconsistent); requiring two or more is an option.
