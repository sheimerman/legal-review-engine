# Requirements Baseline

**Status:** Draft, pending requirements reconciliation. This is **not** an approved executable legal playbook.
**Claim label:** Simulated requirement (see charter §4).
**Source:** Simulated stakeholder discovery workshop, December 9, 2026.

> **Reconciliation in progress.** This document is kept unchanged as the original discovery record. Later clarifications (December 10–11, 2026) are recorded, by requirement ID, in [requirements-reconciliation.md](requirements-reconciliation.md).

## Provenance and limitations

- **Participants:** ChatGPT simulated the General Counsel. The project owner acted as legal engineer.
- **Nature:** These requirements are fictional and partly AI-generated. No attorney has independently validated them.
- **Use:** They are simulated ground truth for this research exercise, not independently validated legal judgments.
- **Approval roles** (Commercial Legal Counsel, Senior Legal Counsel, General Counsel) belong to the simulated organization. "Our company" means that simulated organization.
- **Next step:** The project owner will reconcile these requirements independently, using [requirements-reconciliation.md](practitioner-playbook/requirements-reconciliation.md), before the first executable policy is approved.
- **Scope:** This baseline does not expand the engine's implementation scope (charter §3). Where a requirement goes beyond what the prototype implements, it is recorded here and is not a commitment to build it.
- **Unresolved questions** are kept as the workshop left them. They are not resolved here.

---

## A. General aggregate liability

| ID | Condition | Required approval |
|---|---|---|
| AG-01 | Mutual cap up to 12 months of fees | None for this issue |
| AG-02 | Above 12 through 18 months | Commercial Legal Counsel |
| AG-03 | Above 18 through 24 months | Senior Legal Counsel |
| AG-04 | Above 24 months | General Counsel |
| AG-05 | Unlimited liability | General Counsel |
| AG-06 | Different contract values | Do not change approval thresholds |

The standard position is twelve months of fees paid or payable. Lower caps are generally acceptable provided mutuality is preserved.

**Unresolved:** fixed-dollar caps, alternative fee calculation periods, absent payment history, variable fees, per-claim versus aggregate caps and the precise financial basis for calculations.

## B. Mutuality and unilateral exceptions

| ID | Condition | Required approval |
|---|---|---|
| MU-01 | Mutual liability within permitted thresholds | No additional approval |
| MU-02 | Asymmetry favoring our company | Commercial Legal Counsel |
| MU-03 | Asymmetry favoring the customer | Senior Legal Counsel |
| MU-04 | Our liability unlimited while customer's is capped | General Counsel |
| MU-05 | Mutuality cannot be determined | Legal review; withhold clearance |
| MU-06 | Unilateral exception increasing our exposure | Senior Legal Counsel at minimum |
| MU-07 | Exception increasing only customer exposure | Commercial Legal Counsel |

Assess substantive mutuality, including subsequent exceptions. Do not rely solely on phrases such as "each party."

Any substantive departure from mutuality requires review in the initial simulated policy.

**Unresolved:** complex asymmetry involving multiple exceptions, differing obligations or different calculation methods.

## C. Confidentiality classification

| ID | Classification | Illustrative information |
|---|---|---|
| CF-01 | Ordinary business confidentiality | Pricing, commercial strategies, business plans, product roadmaps |
| CF-02 | Sensitive customer information | Personal information, patient records, regulated financial data, confidential customer records entrusted to the company |
| CF-03 | Mixed confidentiality | Both ordinary and sensitive information |
| CF-04 | Indeterminate | Missing, ambiguous or conflicting definitions |

Follow contractual definitions and cross-references. Keywords may help locate provisions but do not establish their substantive meaning.

Apply sensitive-information policy to mixed classifications while preserving evidence of both categories.

Route indeterminate classifications to Commercial Legal Counsel and withhold clearance.

## D. Confidentiality liability

| ID | Condition | Required approval |
|---|---|---|
| CL-01 | Ordinary confidentiality within applicable general cap | None for this issue |
| CL-02 | Ordinary confidentiality with higher separate cap | Commercial Legal Counsel at minimum |
| CL-03 | Sensitive information capped at up to 2× annual contract value | None for this issue, subject to mutuality |
| CL-04 | Sensitive information capped above 2× annual contract value | Senior Legal Counsel |
| CL-05 | Unlimited confidentiality liability | General Counsel |
| CL-06 | Unilateral confidentiality supercap applying only to our company | Senior Legal Counsel at minimum |

Unlimited confidentiality liability is not categorically prohibited. It requires explicit General Counsel approval regardless of contract value.

**Unresolved:** whether confidentiality caps are separate, inclusive or cumulative; calculation of annual contract value; interaction with general aggregate liability thresholds.

## E. Governing agreement resolution

| ID | Requirement |
|---|---|
| GR-01 | Identify the MSA governing each dependent Order Form |
| GR-02 | Verify contracting entities, agreement status and permitted scope |
| GR-03 | Evaluate relevant affiliate provisions |
| GR-04 | Check applicable amendments and superseding agreements |
| GR-05 | Do not establish a match solely through customer names |
| GR-06 | Do not assume parent or subsidiary agreements automatically take precedence |
| GR-07 | Explain the evidence supporting each document match |
| GR-08 | Expand repository search when governing context remains unresolved |
| GR-09 | Block Order Form execution clearance until governing contractual context is established |

Repository metadata may include agreement ID, agreement type, contracting legal entities, customer account ID, effective and expiration dates, agreement status, parent agreement references, amendments and affiliate provisions.

Standard Order Forms may contain unique Order Form ID, customer account ID, governing MSA ID, MSA effective date and expressly negotiated exceptions.

Counterparty paper may use less precise references.

Document resolution outcomes:

| Situation | Outcome |
|---|---|
| Governing MSA identified and available | Joint review |
| Governing MSA identified but unavailable | Request document |
| Multiple plausible MSAs | Commercial Legal Counsel resolution |
| Conflicting references | Commercial Legal Counsel resolution |
| No governing agreement identified | Request clarification |
| Governing MSA not yet executed | Establish execution dependency |

Use progressive retrieval rather than reviewing every agreement within a corporate family unnecessarily.

## F. Order Form exceptions

| ID | Requirement |
|---|---|
| OF-01 | Identify provisions modifying the governing MSA |
| OF-02 | Establish whether the override is valid under governing terms |
| OF-03 | Assess effective liability across documents |
| OF-04 | Apply identical liability thresholds regardless of document origin |
| OF-05 | Route uncertain overrides to Commercial Legal Counsel |
| OF-06 | Route standalone Order Forms for full legal review |
| OF-07 | Permit concurrent negotiation of MSAs and Order Forms |
| OF-08 | Require governing MSA execution before or simultaneously with dependent Order Form execution |
| OF-09 | Permit otherwise acceptable MSAs to be executed before an Order Form exists |
| OF-10 | Require subsequent Order Forms to undergo review before execution |

An Order Form may override an MSA where the contractual framework permits it and the alternative terms are expressly and clearly established.

Standalone Order Forms containing their own governing terms are permitted exceptionally, but automated substantive review of them is outside initial scope.

## G. Evidence availability

| ID | Status | Response |
|---|---|---|
| EV-01 | Available | Retrieve and evaluate |
| EV-02 | Exists but unavailable | Request access |
| EV-03 | Not yet created | Establish future review dependency; escalate if required |
| EV-04 | Unknown | Request clarification |
| EV-05 | Conflicting evidence | Withhold affected determination |

Distinguish missing evidence from evidence that something does not exist. Assessment status is evidence-grounded, not model self-reported confidence.

## H. Approval and workflow management

| ID | Requirement |
|---|---|
| WF-01 | Identify and preserve every individual finding |
| WF-02 | Determine required approval authority for each finding |
| WF-03 | Identify highest required approval authority across findings |
| WF-04 | Permit continued negotiation where policy allows |
| WF-05 | Prevent final clearance while required approvals remain outstanding |
| WF-06 | Block execution where critical unresolved conditions require it |
| WF-07 | Never autonomously accept contractual risk |
| WF-08 | Never autonomously modify original agreements |
| WF-09 | Never override mandatory controls |

Provisional workflow statuses:

| Status | Negotiation | Execution |
|---|---|---|
| No outstanding issues within review scope | Can continue | No execution block from this review |
| Review required | Can continue | Blocked pending resolution |
| Critical hold | Restricted as specified by policy | Blocked |

A limitation-of-liability review cannot clear the entire agreement.

**Unresolved:** the precise distinction between *review required* and *critical hold*; whether higher-authority approval satisfies lower-level requirements or separate approvals remain necessary.

## I. Auditability and organizational learning

| ID | Requirement |
|---|---|
| AU-01 | Preserve each issue and supporting contractual evidence |
| AU-02 | Record applicable policy and version |
| AU-03 | Record required approval authority |
| AU-04 | Capture human approval or rejection |
| AU-05 | Capture approver rationale |
| AU-06 | Record approval scope, conditions, identity and date |
| AU-07 | Do not automatically modify policy based on individual exceptions |
| AU-08 | Support future analysis of recurring exceptions |
| AU-09 | Require explicit human validation and approval for policy changes |

Individual exception approval does not constitute a policy change.

Analysis of recurring approvals may inform future policy review, but automatic policy modification is prohibited.

## J. Additional requirements from the final discovery round

### Quantification

| ID | Requirement |
|---|---|
| QL-01 | Quantify contractual liability caps where sufficient evidence exists |
| QL-02 | Distinguish contractual liability limits, potential financial exposure and probability-weighted expected loss. Initial scope is contractual cap calculation, not expected loss estimation |
| QL-03 | Distinguish prior twelve months of fees from annual contract value. Do not assume they are interchangeable |
| QL-04 | Do not automatically add general liability caps and confidentiality supercaps |

### Undefined policy conditions

| ID | Requirement |
|---|---|
| UP-01 | Route relevant conditions not covered by existing policy to Commercial Legal Counsel at minimum |
| UP-02 | Distinguish known policy deviations, undefined policy conditions and inability to determine policy applicability |
| UP-03 | Do not interpret the absence of a prohibition as permission |

---

## Identifier summary

| Category | Prefix | Count |
|---|---|---|
| General aggregate liability | AG | 6 |
| Mutuality and unilateral exceptions | MU | 7 |
| Confidentiality classification | CF | 4 |
| Confidentiality liability | CL | 6 |
| Governing agreement resolution | GR | 9 |
| Order Form exceptions | OF | 10 |
| Evidence availability | EV | 5 |
| Approval and workflow management | WF | 9 |
| Auditability and organizational learning | AU | 9 |
| Quantification | QL | 4 |
| Undefined policy conditions | UP | 3 |
| **Total** | | **72** |

## Points for reconciliation

These were noticed while consolidating the baseline. They are listed for the project owner's reconciliation and are **not resolved here**. The accepted ADRs have not been changed.

1. **EV-05 vs. ADR-009 and charter §7.** EV-05 lists *conflicting evidence* as an evidence-availability status. ADR-009 defines four availability statuses, and the charter treats *conflicting evidence* as an *assessment status* value.
2. **"Not yet executed" vs. "not yet created".** The governing-agreement outcomes include *MSA not yet executed*. A document can exist as a draft without being executed, and ADR-009 has no status for this.
3. **Workflow status vs. ADR-007.** Section H introduces workflow statuses (*no outstanding issues*, *review required*, *critical hold*). ADR-007's output fields do not include a workflow status.
4. **Execution blocks vs. ADR-005.** GR-09, WF-05 and WF-06 call for blocking clearance or execution. ADR-005's list of authorized operational actions does not explicitly name workflow holds. They are consistent with withholding approval, but the list may need review.
5. **Thresholds tied to contract value.** AG-06 says contract value does not change approval thresholds, while CL-03 and CL-04 set thresholds as a multiple of annual contract value. They may be reconcilable (a relative threshold vs. a value-based rule), but this needs an explicit reading.
6. **Overlapping rules.** The same clause can trigger AG, MU and CL rules with different approval authorities (e.g. MU-06 and CL-06). WF-03 aggregates the highest authority, but whether higher approval satisfies lower requirements is unresolved (Section H).
7. **Unspecified authority.** MU-05 requires "legal review" without naming an approval level.
8. **Fee basis.** AG uses "twelve months of fees paid or payable". QL-03 distinguishes "prior twelve months of fees" from annual contract value. The exact basis is listed as unresolved in Section A.
9. **Repository and retrieval.** GR-08 and the progressive-retrieval guidance assume a document repository. No repository exists in the research prototype, and retrieval is simulated (ADR-005).
