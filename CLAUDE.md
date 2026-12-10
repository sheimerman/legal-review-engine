# CLAUDE.md

Working instructions for AI-assisted development in this repository.

## Project nature

This is an **educational, applied research project**, not a product. The goal is to learn, and to produce honest, reproducible evidence about AI contract review within defined human authority. Read `docs/research-charter.md` and `docs/architecture-decisions.md` before substantive work.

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

## Research integrity

- **Never invent experimental results.** Results come only from recorded, reproducible runs.
- **Label substantive claims.** Empirical claims, hypotheses, simulated policies and unvalidated assumptions get a claim-status label (charter §4). Ordinary factual statements and engineering instructions don't need one.
- **Never describe a policy as attorney-approved.** All playbooks are `simulated`.
- **Establish expected outcomes before evaluation.** The project owner reviews and approves them before seeing any system outputs.
- **Keep development and held-out evaluation cases separate** to reduce overfitting to known examples.
- **Record run metadata** where applicable: model identifiers, prompt versions, policy versions, contract versions and execution settings. Plan repeated runs when measuring consistency.
- **Maintain traceability** between policy ID and version, test case, system configuration and result.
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

## Directory conventions

- `playbooks/`: simulated playbooks; every policy is versioned.
- `contracts/`: synthetic MSAs and Order Forms.
- `src/`: implementation (empty until implementation begins).
- `tests/`: software tests for `src/`.
- `evaluations/`: experimental cases, expected outcomes and recorded results.
- `docs/`: charter, ADRs and learning journal. Update the ADRs when a decision changes. An *Accepted* ADR is an approved design choice, not evidence it is implemented or effective.
