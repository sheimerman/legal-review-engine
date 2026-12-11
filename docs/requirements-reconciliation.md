# Requirements Reconciliation Record

**Status:** The project owner closed the discovery and reconciliation milestone on December 11, 2026. Remaining unresolved items (§4) are carried forward and are not resolved by closing the milestone.
**Claim label:** Simulated policy (reconciled simulated stakeholder decisions). Not attorney-approved, and not an approved executable legal playbook.
**Sessions recorded:** Owner-approved discovery insights and simulated stakeholder decisions, December 10–11, 2026.
**Provenance:** ChatGPT simulated the General Counsel. The project owner acted as legal engineer. These decisions are fictional, partly AI-generated and not independently validated by an attorney.
**Conventions accepted (2026-12-11):** The `REC`, `U` and `P` identifier schemes, and keeping this project record separate from the practitioner reconciliation worksheet, were accepted by the owner.
**Original discovery record:** [requirements-baseline.md](requirements-baseline.md). It is preserved unchanged as the December 9 discovery history.

This record traces later clarifications back to the 72 original requirement identifiers. It distinguishes four categories:

| Category | Meaning | Where recorded |
|---|---|---|
| **Original discovery requirement** | As captured on December 9, 2026 | [requirements-baseline.md](requirements-baseline.md) (unchanged) |
| **Reconciled decision** | A simulated stakeholder decision made after December 9 | §1 below (`REC-xx`) |
| **Unresolved** | Still open; not resolved by this record | §4 below (`U-xx`) |
| **Deferred** | Documented but excluded from the initial prototype implementation | §5 below |

`REC-xx` and `U-xx` are identifiers for this record only. They do not replace or renumber the original requirement IDs.

---

## 1. Reconciled simulated stakeholder decisions

### 1.1 General aggregate liability and mutuality

| ID | Decision | Affects |
|---|---|---|
| REC-01 | AG thresholds govern **our company's** liability exposure, not the customer's. | AG-01–AG-05 |
| REC-02 | Evaluate general aggregate liability and substantive mutuality **independently**. The customer's liability remains relevant to mutuality and potential recovery. | AG-01–AG-05, MU-01–MU-04 |
| REC-03 | Preserve all applicable findings, even when consolidated approval routing is possible. | WF-01, WF-03 |
| REC-04 | Standard mutual aggregate caps retain the existing approval thresholds: up to 12 months, no additional approval; above 12 through 18 months, Commercial Legal Counsel; above 18 through 24 months, Senior Legal Counsel; above 24 months or unlimited, General Counsel. | AG-01–AG-05 |
| REC-05 | For asymmetric provisions, evaluate our company's aggregate exposure against the same thresholds, independently of mutuality. | AG-01–AG-05, MU-02–MU-04 |

### 1.2 Indeterminate mutuality (MU-05)

| ID | Decision | Affects |
|---|---|---|
| REC-06 | Route indeterminate mutuality initially to **Commercial Legal Counsel**. An authorized counsel may provide a human-confirmed classification, supporting evidence and rationale. The system may then re-evaluate applicable policies using that classification. The original AI assessment and the later human interpretation are preserved **separately** in the audit history. Classification authority does **not** automatically confer authority to approve the resulting contractual risk. | MU-05, AU-01, AU-04, AU-05, WF-07 |

### 1.3 Consolidated legal approval

| ID | Decision | Affects |
|---|---|---|
| REC-07 | A higher legal approval authority may satisfy lower-level legal approval requirements, **provided every applicable finding is explicitly included** in the approval decision. Approval of one finding does not implicitly approve other findings. Legal hierarchy substitution does **not** satisfy independent Finance, Security, Privacy or other cross-functional approval requirements. | WF-02, WF-03; Section H unresolved item on hierarchy substitution |

### 1.4 Non-standard liability structures

| ID | Structure | Decision | Affects |
|---|---|---|---|
| REC-08 | Fixed-dollar caps | Commercial Legal Counsel review. Quantify the stated cap without automatically converting it into an equivalent fee period. | AG unresolved items; QL-01 |
| REC-09 | Non-standard fee calculation basis | Commercial Legal Counsel review. Preserve the exact contractual language. | AG unresolved items |
| REC-10 | Entire-contract-term caps | Commercial Legal Counsel review. Calculate the amount where sufficient evidence exists, but do not assume equivalence to standard fee periods. | AG unresolved items; QL-01 |
| REC-11 | Per-claim cap, **confirmed** absence of an aggregate ceiling | General Counsel approval. | AG unresolved items |
| REC-12 | Per-claim cap, aggregate ceiling **cannot be determined** | Commercial Legal Counsel interpretation, followed by policy re-evaluation (as in REC-06). | AG unresolved items |
| REC-13 | Per-claim caps generally | Do not equate a per-claim cap with unlimited liability without establishing the relevant contractual context. | AG-05 |
| REC-14 | Financial references | Distinguish fee basis, reference period and reference event. Do not assume annual contract value, historical fees and total contract value are interchangeable. | QL-03 |
| REC-15 | Multiple applicable rules | Preserve every finding and determine the highest applicable approval requirement. | WF-01, WF-03 |

### 1.5 Negotiation and execution

| ID | Decision | Affects |
|---|---|---|
| REC-16 | Negotiation may continue for the liability conditions reconciled in these sessions, including unlimited liability and indeterminate mutuality. | WF-04, OF-07 |
| REC-17 | Execution clearance remains blocked while required determinations, dependencies or approvals are outstanding. | WF-05, GR-09, OF-08 |
| REC-18 | Sales cannot represent unapproved contractual deviations as having received final company acceptance. | WF-07 (related); no original ID |
| REC-19 | No currently reconciled liability condition automatically triggers a *critical hold* on negotiation. Critical hold is retained as a future capability; its implementation is deferred until triggering conditions are explicitly defined. | WF-06; Section H workflow statuses |
| REC-20 | A liability review cannot grant clearance for the entire agreement. | Section H (restated) |

### 1.6 Standard fee basis and reference event (December 11; resolves U-07 for the initial implementation)

| ID | Decision | Affects |
|---|---|---|
| REC-21 | The standard aggregate liability structure uses fees **paid or payable** during a **specified number of months immediately preceding the event giving rise to the claim**. | AG-01–AG-05, QL-03; U-07 |
| REC-22 | Existing AG approval thresholds apply to our company's exposure, measured by the number of months specified in that structure. | AG-01–AG-05; REC-01, REC-04 |
| REC-23 | Alternative fee bases, reference periods or reference events require **Commercial Legal Counsel review at minimum**. | QL-03; REC-09, REC-14 |
| REC-24 | Preserve any independently established higher approval requirement. | WF-03; REC-07, REC-15 |
| REC-25 | The initial implementation evaluates the **contractual structure and specified fee period**, not actual historical fee amounts. | QL-01, QL-02 |

---

## 2. Illustrative reconciled cases

These are **illustrative simulated policy expectations**, not recorded software test results. They have not yet been adopted as evaluation cases under charter §9.

Assumptions: standard fee calculation terms and no additional exceptions.

| Our cap | Customer cap | AG authority | MU authority | Consolidated authority |
|---|---|---|---|---|
| 12 months | 12 months | None | None | None |
| 6 months | 36 months | None | Commercial | Commercial |
| 18 months | 6 months | Commercial | Senior | Senior |
| 36 months | 36 months | GC | None | GC |
| 36 months | 6 months | GC | Senior | GC |
| 12 months | Unlimited | None | Commercial | Commercial |
| Unlimited | 12 months | GC | GC | GC |

*Commercial* = Commercial Legal Counsel; *Senior* = Senior Legal Counsel; *GC* = General Counsel. Under REC-03 and REC-07, both the AG and MU findings are preserved even when one consolidated approval covers them.

---

## 3. Status of original requirements

Status values: **Unchanged** (no reconciliation recorded) · **Clarified** (by the `REC` entries listed) · **Partially clarified** (open item remains) · **Deferred** (excluded from initial implementation; see §5).

| ID | Status | Reference |
|---|---|---|
| AG-01 | Clarified | REC-01, REC-02, REC-04, REC-21, REC-22 |
| AG-02 | Clarified | REC-01, REC-04, REC-21, REC-22 |
| AG-03 | Clarified | REC-01, REC-04, REC-21, REC-22 |
| AG-04 | Clarified | REC-01, REC-04, REC-21, REC-22 |
| AG-05 | Clarified | REC-01, REC-04, REC-13 |
| AG-06 | Partially clarified | U-05 |
| MU-01 | Clarified | REC-02 |
| MU-02 | Clarified | REC-02, REC-05 |
| MU-03 | Clarified | REC-02, REC-05 |
| MU-04 | Clarified | REC-02, REC-05 |
| MU-05 | Clarified | REC-06 |
| MU-06 | Partially clarified | U-06 |
| MU-07 | Unchanged | — |
| CF-01 | Unchanged | — |
| CF-02 | Unchanged | — |
| CF-03 | Unchanged | — |
| CF-04 | Unchanged | — |
| CL-01 | Unchanged | — |
| CL-02 | Unchanged | — |
| CL-03 | Partially clarified | U-05 |
| CL-04 | Partially clarified | U-05 |
| CL-05 | Unchanged | — |
| CL-06 | Partially clarified | U-06 |
| GR-01 | Unchanged | — |
| GR-02 | Unchanged | — |
| GR-03 | Unchanged | — |
| GR-04 | Unchanged | — |
| GR-05 | Unchanged | — |
| GR-06 | Unchanged | — |
| GR-07 | Unchanged | — |
| GR-08 | Deferred | U-08; §5 (live repository) |
| GR-09 | Clarified | REC-17 |
| OF-01 | Unchanged | — |
| OF-02 | Unchanged | — |
| OF-03 | Unchanged | — |
| OF-04 | Unchanged | — |
| OF-05 | Unchanged | — |
| OF-06 | Unchanged | — |
| OF-07 | Clarified | REC-16 |
| OF-08 | Clarified | REC-17; ADR-009 amendment (P-2) |
| OF-09 | Unchanged | — |
| OF-10 | Unchanged | — |
| EV-01 | Unchanged | — |
| EV-02 | Unchanged | — |
| EV-03 | Unchanged | — |
| EV-04 | Unchanged | — |
| EV-05 | Clarified | ADR-009 amendment (P-1) |
| WF-01 | Clarified | REC-03, REC-15 |
| WF-02 | Clarified | REC-07 |
| WF-03 | Clarified | REC-03, REC-07, REC-15 |
| WF-04 | Clarified | REC-16 |
| WF-05 | Clarified | REC-17 |
| WF-06 | Deferred | REC-19; §5 (critical hold) |
| WF-07 | Clarified | REC-06, REC-18 |
| WF-08 | Unchanged | — |
| WF-09 | Unchanged | — |
| AU-01 | Clarified | REC-06 |
| AU-02 | Unchanged | — |
| AU-03 | Unchanged | — |
| AU-04 | Clarified | REC-06 |
| AU-05 | Clarified | REC-06 |
| AU-06 | Unchanged | — |
| AU-07 | Unchanged | — |
| AU-08 | Unchanged | — |
| AU-09 | Unchanged | — |
| QL-01 | Partially clarified | REC-08, REC-10, REC-25; §5 (financial normalization) |
| QL-02 | Clarified | REC-25 |
| QL-03 | Clarified | REC-14, REC-21, REC-23 |
| QL-04 | Partially clarified | U-06 |
| UP-01 | Unchanged | — |
| UP-02 | Unchanged | — |
| UP-03 | Unchanged | — |

The mapping of `REC` entries to original IDs is an editorial cross-reference for owner review. It does not change the original requirements.

### Unresolved items carried from the baseline

These items listed as "Unresolved" in the baseline are not addressed by §1:

- **Section A:** absent payment history; variable fees. These matter for calculating actual fee amounts, which the initial implementation doesn't do (REC-25). Fixed-dollar caps, alternative fee calculation periods and per-claim vs. aggregate caps are addressed by REC-08 to REC-13. The standard financial basis is addressed by REC-21 to REC-23.
- **Section B:** complex asymmetry involving multiple exceptions, differing obligations or different calculation methods.
- **Section D:** whether confidentiality caps are separate, inclusive or cumulative; calculation of annual contract value; interaction with general aggregate liability thresholds (see U-05, U-06).
- **Section H:** the precise distinction between *review required* and *critical hold* (implementation deferred by REC-19). Hierarchy substitution is addressed by REC-07.

---

## 4. Remaining unresolved items

Each item's original wording is kept for history. A status line shows any later resolution. Where an item was resolved by an ADR amendment, §6 records the accepted text.

| ID | Issue | Related | Baseline point |
|---|---|---|---|
| U-01 | **Resolved 2026-12-11 (P-1, ADR-009).** *Original issue:* Evidence availability vs. assessment status. EV-05 lists *conflicting evidence* as an availability status. ADR-009 and charter §7 treat it as an assessment status. | EV-05, ADR-007, ADR-009 | 1 |
| U-02 | **Resolved 2026-12-11 (P-2, ADR-009).** *Original issue:* Agreement execution status vs. document availability. A governing MSA may be available for review but not yet executed. ADR-009 has no execution status. | OF-08, GR-09, EV-03, ADR-009 | 2 |
| U-03 | **Partially resolved 2026-12-11 (P-3, ADR-007).** Negotiation status and execution clearance are now distinct outputs. The *review required* / *critical hold* distinction remains undefined (critical hold deferred by REC-19). *Original issue:* Workflow status and execution clearance as distinct outputs. REC-16 and REC-17 separate negotiation from execution clearance, but ADR-007 defines neither as an output field. | WF-04–WF-06, ADR-007 | 3 |
| U-04 | **Resolved 2026-12-11 (P-4, ADR-005).** *Original issue:* Simulated workflow holds vs. actual operational authority. Execution blocks are not named among ADR-005's authorized operational actions, and in the prototype they would be simulated outputs. | GR-09, WF-05, WF-06, ADR-005 | 4 |
| U-05 | **General liability thresholds vs. confidentiality thresholds expressed as ACV multiples.** AG-06 says contract value does not change thresholds; CL-03 and CL-04 use multiples of annual contract value. | AG-06, CL-03, CL-04, QL-03 | 5 |
| U-06 | **Overlapping AG, MU and CL findings.** REC-02, REC-07 and REC-15 resolve AG/MU overlap. Whether confidentiality caps are separate, inclusive or cumulative relative to the general cap remains open, as does MU-06/CL-06 overlap. | MU-06, CL-06, QL-04 | 6 |
| U-07 | **Resolved for the initial implementation 2026-12-11 (REC-21 to REC-25).** *Original issue:* Exact standard fee calculation basis and reference event. "Paid or payable" is not yet tied to a specific reference period or event. REC-14 distinguishes the concepts but does not choose one. | AG-01–AG-05, QL-01, QL-03 | 8 |
| U-08 | **Repository assumptions vs. simulated retrieval.** GR-08 and progressive retrieval assume a document repository. The prototype has none, and live repository integration is deferred. | GR-08, ADR-005 | 9 |
| U-09 | **Cross-functional approvals.** REC-07 refers to independent Finance, Security, Privacy and other approvals. No original requirement defines them, and they are outside the limitation-of-liability scope. How, or whether, the prototype represents them is open. | REC-07 | — |
| U-10 | **Materiality of later concessions.** Whether a later concession invalidates an earlier approval must be defined by authorized stakeholders (see practitioner discovery guidance). | REC-07; deferred items | — |

Baseline point 7 (MU-05 authority level) is resolved by REC-06.

**Still open after the milestone closed:** U-05, U-06, U-08, U-09, U-10, and the *review required* / *critical hold* distinction within U-03.

---

## 5. Deferred from initial implementation

The prototype will evaluate **static contractual inputs**. It should still be able to identify the reviewed document versions, policy versions and supporting evidence, for reproducibility (charter §9; AU-01, AU-02).

These capabilities are documented but **deferred**. Documenting them does not expand implementation scope. Most are production capabilities outside the current research prototype. The [implementation roadmap](implementation-roadmap.md) sets out which capabilities belong to which prototype increment.

| Deferred capability | Related |
|---|---|
| Production role-based access controls | Practitioner discovery guidance |
| Administrative security implementation | Practitioner discovery guidance |
| Intelligent contract intake and generation | Practitioner discovery guidance |
| Live repository and CLM integrations | GR-08, U-08 |
| Automated redline comparison | Negotiation lifecycle |
| Contract version management | Negotiation lifecycle |
| Approval persistence and invalidation across revisions | U-10 |
| Cumulative concession tracking | Negotiation lifecycle |
| Cross-functional negotiation reassessment | U-09 |
| Sophisticated financial normalization and cap calculations | QL-01, REC-25 |
| Critical hold | WF-06, REC-19 |

---

## 6. ADR amendments

**Accepted by the owner on 2026-12-11 and applied** in [architecture-decisions.md](architecture-decisions.md). Design acceptance only: each amended capability is **not implemented** and **not tested**. The draft text proposed for owner review is kept below for history.

**P-1. ADR-009, for U-01.** Append to the Decision:
> *Conflicting evidence* is an assessment status (ADR-007), not a document availability status. Requirement EV-05 maps to that assessment status.

**P-2. ADR-009, for U-02.** Append to the Decision:
> A document's **execution status** (for example *executed* or *not yet executed*) is recorded separately from its availability. An available but unexecuted governing agreement may be reviewed, but it creates an execution dependency.

**P-3. ADR-007, for U-03.** Append to the Decision:
> In addition to per-finding fields, each review reports **negotiation status** and **execution clearance** as separate outputs. Neither is a grant of approval.

**P-4. ADR-005, for U-04.** Add to the authorized operational actions:
> flagging execution clearance as blocked while required determinations, dependencies or approvals are outstanding (a simulated workflow output in the prototype).

**P-5. New ADR-013 (Design: Proposed), for REC-06 and REC-12.**
> **Human-confirmed interpretation and re-evaluation.** When an assessment is indeterminate, an authorized counsel may supply a human-confirmed interpretation with evidence and rationale. The system may then re-evaluate applicable policies using it. The original AI assessment and the human interpretation are recorded separately. Interpretation authority does not confer approval authority.

These amendments address structure only. None of them resolves the open legal policy questions in §4.
