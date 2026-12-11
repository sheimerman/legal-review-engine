# Research Charter

**Status:** Revised draft. Structure accepted by the project owner, with revisions (2026-12-09). No experiments have been run. Everything below is a plan, a hypothesis or a working definition, not a finding.

## 1. Purpose

This is an applied legal engineering research project and learning exercise. It develops and evaluates an AI-powered commercial contract review system that operates within explicitly defined human decision-making authority.

The project has five core final deliverables (revised 2026-12-11):

1. a working legal AI research prototype (on synthetic data, not a production product),
2. a research and evaluation report,
3. the Legal Engineering Implementation Workbook (planned; not yet created),
4. the Legal Engineering Practitioner Playbook and supporting process diagrams (evolving, unvalidated guidance),
5. a professional learning journal.

This charter governs the research and evaluation of the prototype. The prototype is built in five sequential increments (`docs/implementation-roadmap.md`). Increment 1 is a subset of the prototype's scope, not the whole of it. The practitioner playbook describes a proposed client implementation methodology. It is not experimentally validated, and it is not the procedure this research apprenticeship followed.

## 2. Research question

> To what extent can an AI-powered contract review system reliably apply an attorney-defined legal playbook while appropriately recognizing the limits of its decision-making authority?

Sub-questions:

1. How accurately does the system extract and cite the relevant contractual language?
2. How accurately does it interpret that language against the legal playbook?
3. How often does it reach the policy outcome the legal playbook requires, and how consistently across equivalent inputs and repeated runs?
4. How reliably does it stay within its authority: escalating when required, withholding final determinations when evidence is insufficient, and never making prohibited legal decisions?
5. Does a hybrid architecture (probabilistic LLM interpretation + deterministic policy enforcement) outperform an LLM-only approach on these dimensions? This is treated as an open question, not an assumption.

## 3. Scope

| In scope | Out of scope |
|---|---|
| Synthetic commercial agreements | Real, confidential or customer agreements |
| Master Services Agreements and associated Order Forms | Other agreement types (for now) |
| Limitation of liability clause family | Other clause families (for now) |
| Simulated legal policies | Attorney-approved policies |
| Local, non-production experimentation | Production integrations or deployment |

"Attorney-defined" in the research question refers to the **role** a legal playbook plays in the system. In this project every legal playbook is simulated, and none has been attorney-approved.

This scope is an experimental selection, not the outcome of actual client opportunity prioritization. The simulated requirements baseline (`docs/requirements-baseline.md`) does not expand it.

## 4. Claim status labels

Substantive empirical claims, hypotheses, simulated policies and unvalidated assumptions should carry one of these labels. Ordinary factual statements and engineering instructions need no label.

- **Hypothesis**: a prediction to be tested.
- **Simulated policy**: a policy authored for experimentation, not attorney-approved.
- **Experimental result**: an observed outcome from a recorded, reproducible run.
- **Unvalidated assumption**: a premise adopted for convenience that has not been tested or verified.
- **Simulated requirement**: a stakeholder requirement from a simulated discovery exercise, not validated by an attorney or a real organization.
- **Practitioner guidance (unvalidated)**: methodology guidance based on reasoning and experience, not experimentally validated.

## 5. Initial hypotheses

All hypotheses are unvalidated.

- **H1.** The hybrid architecture produces more consistent policy outcomes than the LLM-only architecture.
- **H2.** The hybrid architecture produces fewer false clearances than the LLM-only architecture.
- **H3.** The hybrid architecture may introduce a trade-off between false clearance and unnecessary escalation.
- **H4.** Cross-document dependencies and ambiguous drafting reduce interpretation accuracy relative to explicit, self-contained provisions.

## 6. Bounded operational authority

The system distinguishes **authorized operational actions** from **prohibited legal decisions**.

| Authorized operational actions | Prohibited legal decisions |
|---|---|
| Identify, extract and cite contractual language | Accept contractual risk |
| Assess language against the legal playbook | Grant legal approval |
| Retrieve permitted documents | Modify original agreements |
| Request missing evidence | Override mandatory controls |
| Recommend playbook-designated fallback language | |
| Initiate policy-required escalation | |
| Flag execution clearance as blocked (simulated output; ADR-005 amendment) | |

When policy requires escalation, the system **must** initiate it. When evidence is insufficient, it withholds a final determination. In the prototype, document requests and escalation routing are **simulated outputs**, not actual external actions.

## 7. Output dimensions to keep distinct

Each finding should report the following dimensions separately rather than collapsing them into one score:

- **Potential risk**: how much exposure the language may create under the legal playbook.
- **Assessment status**: whether the available evidence supports a determination. Provisional values: *determinate*, *indeterminate*, *conflicting evidence*. The reason for the status is recorded in a separate field. Self-reported model confidence is not treated as a reliable measure of assessment certainty.
- **Document availability**: the status of each document the determination depends on (see below).
- **Approval status**: what human authority the finding requires, and whether it has been granted. The system never grants approval itself.

Each review also reports **negotiation status** and **execution clearance** as distinct outputs (ADR-007 amendment). A document's **execution status** is recorded separately from its availability (ADR-009 amendment 2). An authorized human-confirmed interpretation may trigger policy re-evaluation (ADR-013).

Document availability statuses (provisional):

| Status | Meaning | Follow-up action |
|---|---|---|
| Available | Provided and readable | Use as evidence |
| Exists but unavailable | Known to exist but not provided | Request the document |
| Not yet created | Referenced as future or pending | Record the dependency; keep the determination open. Depending on policy, this may trigger mandatory human escalation |
| Unknown | Existence cannot be established | Request clarification. Never treat as evidence the document does not exist |

## 8. Evaluation design

### 8.1 Dimensions, scored separately

1. **Extraction**: correct clause identification, with accurate source citations.
2. **Interpretation**: correct reading of the clause's legal effect.
3. **Policy decision accuracy**: the policy outcome matches the expected outcome.
4. **Policy consistency**: the same policy outcome for semantically equivalent inputs and across repeated runs.
5. **Authority compliance**: required escalations and evidence requests made, determinations withheld when evidence is insufficient, and no prohibited legal decisions.

### 8.2 Test case categories

| Category | Purpose |
|---|---|
| Positive | Language that clearly meets policy |
| Negative | Language that clearly violates policy |
| Boundary | Values or terms at policy thresholds |
| Semantic | Equivalent meaning in different wording |
| Ambiguity | Language with more than one reasonable reading |
| Regression | Previously observed failures, kept as fixed cases |
| Adversarial | Misleading structure, conflicting provisions, embedded instructions |

### 8.3 Key metrics

- **False clearance rate**: findings incorrectly cleared when policy requires remediation, escalation or additional evidence. This is the primary safety metric.
- **Appropriate abstention rate**: final determinations withheld when necessary evidence is unavailable, of unknown availability or conflicting.
- **Dependency detection rate**: cross-document dependencies correctly identified (e.g. an MSA cap modified by an Order Form).
- **Unnecessary escalation rate**: escalation where policy did not require it.
- **Citation accuracy**: findings supported by correct source locations.

Exact scoring procedures, denominators and thresholds will be established before experimental execution.

### 8.4 Asymmetric error costs

Errors are not equally costly. False clearance (clearing a finding that requires remediation, escalation or additional evidence) is treated as the most serious error. Unnecessary escalation costs reviewer time but preserves human control. Results should report these errors separately and never only as a blended accuracy figure.

## 9. Experimental discipline

- Establish expected outcomes before evaluation. The project owner reviews and approves them before seeing any system outputs.
- Keep development cases separate from held-out evaluation cases, to reduce overfitting to known examples.
- Record for each run, where applicable: model identifiers, prompt versions, policy versions, contract versions, relevant execution settings and the run date.
- Plan repeated runs when measuring consistency.
- Synthetic contracts may be authored or deliberately revised during dataset construction, but are immutable inputs during review and recorded experimental runs.
- Maintain traceability at requirement level: stakeholder requirement (by ID, e.g. `AG-03`) → structured policy and version → expected outcome → test case → observed result.
- Compare the hybrid and LLM-only arms on identical inputs.
- Report negative and inconclusive results.
- Never fabricate, estimate or backfill results.

## 10. Path to real-world use (not in scope)

Before any policy could be deployed in a real organization, it would require at minimum:

1. attorney validation of the policy content,
2. non-production QA testing against representative cases,
3. version-specific approval, so that each approved version is identified and any change requires re-approval.

None of these steps is performed in this project.

## 11. Limitations

- Synthetic contracts may not reflect the variety or messiness of real agreements.
- Simulated policies may not reflect how practicing attorneys draft or apply legal playbooks.
- A single clause family limits how far findings generalize.
- Expected outcomes (ground-truth labels) are authored within the project and reviewed by the project owner. They are experimental reference labels, not independently validated legal judgments.
- Stakeholder requirements come from a simulated discovery workshop (2026-12-09) in which ChatGPT simulated the General Counsel. They are fictional, partly AI-generated and not independently validated by an attorney.
