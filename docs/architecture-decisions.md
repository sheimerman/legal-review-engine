# Architecture Decisions

A lightweight log of architectural decisions. Each entry records the decision, its rationale and its status.

Each entry tracks three things separately:

- **Design:** `Proposed` · `Accepted` · `Superseded` · `Rejected`. *Accepted* means a human-approved design choice. It is not evidence that the architecture has been implemented or that it is effective.
- **Implementation:** `Not started` · `In progress` · `Implemented`.
- **Validation:** `Not tested` · `Tested` (with a link to recorded results).

ADR-001 to ADR-010 and ADR-012 were accepted as design decisions by the project owner on 2026-12-09. ADR-011 remains proposed. No component has been implemented, and no decision has been validated experimentally.

On 2026-12-11 the owner accepted amendments to ADR-005, ADR-007 and ADR-009, and the new ADR-013 (from proposals P-1 to P-5 in `docs/requirements-reconciliation.md` §6). Each amendment is recorded below its ADR without rewriting the original decision text, so the decision history is preserved. These are design acceptances only: none of the amended capabilities is implemented or tested.

---

### ADR-001: Separate language understanding from policy enforcement
**Design:** Accepted (2026-12-09) · **Implementation:** Not started · **Validation:** Not tested
**Decision:** Interpreting contractual language is a separate stage from applying policy to that interpretation.
**Rationale:** This makes each stage independently testable and lets extraction and interpretation errors be told apart from policy errors.

### ADR-002: Investigate a hybrid architecture
**Design:** Accepted (2026-12-09) · **Implementation:** Not started · **Validation:** Not tested
**Decision:** Probabilistic LLM interpretation produces structured findings, and a deterministic policy layer evaluates those findings.
**Rationale:** Deterministic enforcement may improve consistency and make escalation rules auditable. This is a hypothesis (see charter H1, H2).

### ADR-003: Compare against an LLM-only baseline
**Design:** Accepted (2026-12-09) · **Implementation:** Not started · **Validation:** Not tested
**Decision:** An LLM-only arm, given the same playbook and inputs, serves as the experimental baseline.
**Rationale:** The hybrid design must earn its added complexity. Its superiority is not assumed.

### ADR-004: Require source citations
**Design:** Accepted (2026-12-09) · **Implementation:** Not started · **Validation:** Not tested
**Decision:** Every contractual finding cites its source location (document and section or span). A finding without a citation is invalid.
**Rationale:** This supports human verification and makes extraction accuracy measurable.

### ADR-005: Bounded operational authority
**Design:** Accepted (2026-12-09) · **Implementation:** Not started · **Validation:** Not tested
**Decision:** The system may take **authorized operational actions**: retrieving permitted documents, requesting missing evidence, recommending playbook-designated fallback language and initiating policy-required escalation. It must never make **prohibited legal decisions**: accepting contractual risk, granting legal approval, modifying original agreements or overriding mandatory controls. In the prototype, document requests and routing are simulated outputs, not actual external actions.
**Rationale:** Legal decision-making authority stays with humans while the system still does useful operational work. Original agreements are never modified.
**Amendment 1 (2026-12-11, from P-4):** **Design:** Accepted (2026-12-11) · **Implementation:** Not started · **Validation:** Not tested. Authorized operational actions also include **flagging execution clearance as blocked** while required determinations, dependencies or approvals are outstanding. This is a simulated output in the prototype, not actual operational control of any external system.

### ADR-006: Mandatory policy-driven escalation
**Design:** Accepted (2026-12-09) · **Implementation:** Not started · **Validation:** Not tested
**Decision:** Policies can define conditions that require human escalation. These conditions are enforced, not left to model discretion.
**Rationale:** This is the core of the authority-compliance question. In the prototype, escalation routing is a simulated output.

### ADR-007: Distinct output dimensions
**Design:** Accepted (2026-12-09) · **Implementation:** Not started · **Validation:** Not tested
**Decision:** Findings report potential risk, assessment status (with a separate reason field), document availability and approval status as separate fields. Assessment status is grounded in evidence (provisionally *determinate*, *indeterminate*, *conflicting evidence*), not in self-reported model confidence.
**Rationale:** Collapsing them would hide the difference between "low risk", "insufficient evidence" and "cannot tell yet". Self-reported model confidence is not a reliable measure of certainty.
**Amendment 1 (2026-12-11, from P-3):** **Design:** Accepted (2026-12-11) · **Implementation:** Not started · **Validation:** Not tested. In addition to per-finding fields, each review reports **negotiation status** and **execution clearance** as distinct outputs. Neither is a grant of approval.

### ADR-008: Cross-document dependencies and abstention
**Design:** Accepted (2026-12-09) · **Implementation:** Not started · **Validation:** Not tested
**Decision:** The system detects when a determination depends on another document, such as an Order Form that modifies an MSA cap. When that document is not available, it withholds a final determination and takes the follow-up action for the document's availability status (ADR-009).
**Rationale:** Reaching a conclusion from incomplete evidence is a route to false clearance.

### ADR-009: Document availability status
**Design:** Accepted (2026-12-09) · **Implementation:** Not started · **Validation:** Not tested
**Decision:** Each document a determination depends on has one of four statuses: *available*, *exists but unavailable*, *not yet created* or *unknown*. Each status has its own follow-up action (charter §7). *Unknown* is never treated as evidence that a document does not exist. Depending on policy, a *not yet created* document may trigger mandatory human escalation.
**Rationale:** The statuses call for different follow-up actions, and treating *unknown* as *nonexistent* leads to false clearance.
**Amendment 1 (2026-12-11, from P-1):** **Design:** Accepted (2026-12-11) · **Implementation:** Not started · **Validation:** Not tested. *Conflicting evidence* is an assessment status (ADR-007), not a document availability status. Requirement EV-05 maps to that assessment status.
**Amendment 2 (2026-12-11, from P-2):** **Design:** Accepted (2026-12-11) · **Implementation:** Not started · **Validation:** Not tested. A document's **execution status** (for example *executed* or *not yet executed*) is recorded separately from its availability. An available but unexecuted governing agreement may be reviewed, but it creates an execution dependency.

### ADR-010: Hybrid playbook format
**Design:** Accepted (2026-12-09) · **Implementation:** Not started · **Validation:** Not tested
**Decision:** A playbook pairs natural-language attorney-style guidance with structured, executable policies, and traceability is kept between the two.
**Rationale:** Natural language carries intent and nuance. The structured form makes enforcement deterministic and testable.

### ADR-011: Layered policy scope
**Design:** Proposed (candidate; may be simplified; inheritance and precedence unresolved) · **Implementation:** Not started · **Validation:** Not tested
**Decision:** Policies may exist at organization-wide, contract-category and clause-specific layers.
**Rationale:** This mirrors how real playbooks tend to be organized. Precedence and conflict-resolution rules between layers are undecided.

### ADR-012: Policy validation and versioning
**Design:** Accepted (2026-12-09) · **Implementation:** Not started · **Validation:** Not tested
**Decision:** Every policy carries a version identifier and a status. All policies in this project are `simulated`. Real-world deployment would require attorney validation, non-production QA testing and version-specific approval, and none of these is performed here.
**Rationale:** This prevents simulated policies from being mistaken for approved ones and keeps each result tied to a specific policy version.

### ADR-013: Human-confirmed interpretation and re-evaluation
**Design:** Accepted (2026-12-11) · **Implementation:** Not started · **Validation:** Not tested
**Decision:** When an assessment is indeterminate, an authorized counsel may supply a human-confirmed interpretation with evidence and rationale. The system may then re-evaluate applicable policies using it. The original AI assessment and the human interpretation are recorded separately in the audit history. Interpretation authority does not confer approval authority.
**Rationale:** Targeted human input can resolve uncertainty and return a case to automated evaluation without losing the record of what the system originally concluded. Separating interpretation from approval keeps risk acceptance with the appropriate authority. (From P-5; requirements reconciliation REC-06, REC-12.)

---

## Open decisions

These are deliberately unresolved:

- Implementation language and runtime.
- LLM model and API provider.
- Policy representation format (e.g. a YAML/JSON schema or a rules DSL).
- Contract document format and citation scheme.
- Precedence rules between policy layers.
- Evaluation harness and result storage format.
- Final value sets for assessment status and document availability (both provisional).
- Format of simulated operational outputs (document requests, escalation routing).
- How playbook-designated fallback language is represented.
