# CLAUDE.md

Working instructions for AI-assisted development in this repository.

## Project nature

This is an **educational, applied research project**, not a product. The goal is to learn, and to produce honest, reproducible evidence about AI contract review within defined human authority. Read `docs/research-charter.md`, `docs/architecture-decisions.md`, `docs/requirements-baseline.md` and `docs/requirements-reconciliation.md` before substantive work, and `docs/practitioner-playbook/` before methodology work.

There are five core final deliverables: a working legal AI research prototype (synthetic data, not a production product), a research and evaluation report, the Legal Engineering Implementation Workbook (planned, not yet created), the practitioner playbook with supporting process diagrams, and the professional learning journal. Develop the capability, not merely the artifact.

The prototype is built in increments (`docs/implementation-roadmap.md`). Work only within the current increment. Don't present Increment 1 as the whole prototype, and don't pull later-increment or deferred production capabilities into it.

Keep the *research apprenticeship* distinct from the *client implementation* the practitioner playbook describes. Write *legal playbook* (legal positions and policies, `playbooks/`) and *practitioner playbook* (delivery methodology) in full; don't use "playbook" alone.

## How to work

- **Work incrementally.** Make small, reviewable changes, one concern per change. Propose the plan before larger steps.
- **Keep a human in the loop.** The user reviews and decides. Don't commit, push, install dependencies or select a model, runtime or provider unless the user asks.
- **Keep it simple.** Avoid speculative abstractions. Add complexity only when an experiment needs it.
- **Explain changes.** After each change, say what changed, why, and any assumptions you introduced.
- **Development model vs. runtime model.** AI-assisted development currently uses Claude Opus 5.5. That is not a choice of runtime model for contract review, which remains an open decision.

## Learning journal

`docs/learnings.md` is a living educational record, separate from the charter and ADRs.

- At meaningful milestones (for example, a design revision, a first experiment, or a notable mistake or correction), **propose** journal additions. Don't add them until the user has reviewed and approved them.
- Follow the journal's maintenance format: what we learned, what happened in the project, why it matters, how it transfers.
- Keep the plain-English style, and distinguish established concepts, design observations, hypotheses and actual experimental findings.

## Retrospectives

After meaningful exercises, the project owner may run a reciprocal retrospective (`docs/retrospectives.md`). Assess your own guidance candidly, including assumptions, unnecessary complexity and sequencing problems you introduced, not only the practitioner's performance. Don't record a retrospective as completed unless it took place.

## Research integrity

- **Never invent experimental results.** Results come only from recorded, reproducible runs.
- **Label substantive claims.** Empirical claims, hypotheses, simulated policies and unvalidated assumptions get a claim-status label (charter §4). Ordinary factual statements and engineering instructions don't need one.
- **Never describe a policy as attorney-approved.** All legal playbooks are `simulated`.
- **Treat the requirements baseline as a draft.** It holds simulated requirements, not an approved executable legal playbook. Preserve requirement IDs. Don't resolve its open questions or change accepted ADRs to fit it; record conflicts for the project owner.
- **Keep the baseline as the original discovery record.** Record later clarifications in `docs/requirements-reconciliation.md`, referencing original IDs. Propose ADR amendments there; don't apply them without owner approval.
- **Respect deferred capabilities.** Documenting a capability (for example in the reconciliation record §5 or `docs/workflow-reference.md`) doesn't put it in implementation scope.
- **Label practitioner methodology as unvalidated.** Don't present it as experimentally established.
- **Establish expected outcomes before evaluation.** The project owner reviews and approves them before seeing any system outputs.
- **Keep development and held-out evaluation cases separate** to reduce overfitting to known examples.
- **Record run metadata** where applicable: model identifiers, prompt versions, policy versions, contract versions and execution settings. Plan repeated runs when measuring consistency.
- **Maintain traceability** from requirement ID to structured policy and version, expected outcome, test case, system configuration and result.
- Report negative and inconclusive results.

## Data constraints

- Synthetic contracts only. Never add real, confidential or customer documents.
- Synthetic contracts may be authored or deliberately revised during dataset construction. During review and recorded experimental runs they are immutable inputs, and the system must never modify them.

## Design guardrails (from the ADRs)

- Keep language interpretation separate from policy enforcement.
- Every finding needs a source citation.
- Bounded operational authority: the system may retrieve permitted documents, request evidence, recommend playbook-designated fallback language and initiate required escalation (all simulated outputs in the prototype). It never accepts risk, grants approval, modifies agreements or overrides mandatory controls.
- Escalation rules are enforced, not left to discretion.
- Withhold final determinations when evidence is insufficient. Document availability is *available*, *exists but unavailable*, *not yet created* or *unknown*. Never treat *unknown* as nonexistent.
- Report potential risk, assessment status (with reason), document availability and approval status as separate fields. Don't treat self-reported model confidence as certainty.
- *Conflicting evidence* is an assessment status, not an availability status. Record execution status separately from availability. Report negotiation status and execution clearance as distinct outputs.
- A human-confirmed interpretation may trigger policy re-evaluation. Keep the original assessment, and remember that interpretation authority is not approval authority (ADR-013).

## Directory conventions

- `playbooks/`: simulated legal playbooks; every policy is versioned.
- `contracts/`: synthetic MSAs and Order Forms.
- `src/`: implementation (empty until implementation begins).
- `tests/`: software tests for `src/`.
- `evaluations/`: experimental cases, expected outcomes and recorded results.
- `docs/`: charter, ADRs, requirements baseline, reconciliation record, workflow reference, implementation roadmap, retrospectives and learning journal; `docs/practitioner-playbook/` holds the practitioner methodology. Update the ADRs when a decision changes. An *Accepted* ADR is an approved design choice, not evidence it is implemented or effective.
