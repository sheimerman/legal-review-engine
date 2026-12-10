# Legal Review Engine

An applied legal engineering research project and learning exercise. It explores whether an AI-powered commercial contract review system can apply a legal playbook reliably while staying within explicitly defined human decision-making authority.

> **Not legal advice. Not a production system.** All contracts are synthetic. All policies are simulated and have not been reviewed or approved by an attorney.

## Research question

> To what extent can an AI-powered contract review system reliably apply an attorney-defined legal playbook while appropriately recognizing the limits of its decision-making authority?

The project will compare a **hybrid architecture**, in which probabilistic LLM interpretation is followed by deterministic policy enforcement, against an **LLM-only** baseline. It does not assume either approach is better.

See [docs/research-charter.md](docs/research-charter.md) for hypotheses, evaluation design and metrics, and [docs/architecture-decisions.md](docs/architecture-decisions.md) for architecture decisions and their design, implementation and validation status.

Because this is also a learning exercise, [docs/learnings.md](docs/learnings.md) keeps a living journal of lessons in plain English. Those lessons come from design discussions and development experience, not from experimental findings.

## Current status

- Project scaffolded. Research charter and ADR log drafted, then revised after the project owner's review.
- **No application logic has been implemented.**
- **No runtime, model or API provider has been selected** for contract review.
- Development is AI-assisted using Claude Opus 5.5 (via Claude Code). This is the development assistant only. It has not been selected as the runtime model for contract review.
- **No experiments have been run, so there are no results.**

## Initial scope

- **Documents:** synthetic Master Services Agreements and associated Order Forms.
- **Clause family:** limitation of liability.
- **Policies:** simulated playbooks only.
- **Environment:** local and non-production. No integrations and no confidential or customer information.

## Key principles

- **Bounded operational authority:** the system may request evidence, recommend fallback language and initiate escalation (simulated in the prototype). It may not accept contractual risk, grant legal approval, modify agreements or override mandatory controls.
- Every contractual finding must cite its source.
- Escalation to a human is mandatory where policy requires it.
- The system withholds a final determination when necessary evidence, such as a referenced Order Form, is unavailable, conflicting or of unknown availability.
- Evaluation treats **false clearance** (clearing a finding that requires remediation, escalation or additional evidence) as the most serious error.

## Limitations

- Synthetic contracts and simulated policies may not reflect real-world practice.
- The initial scope is a single clause family across two document types.
- Expected outcomes (ground-truth labels) are authored within the project and reviewed by the project owner. They are not independently validated legal judgments.
- Findings, once produced, will not support conclusions about production readiness.

## Directory structure

```
.
├── README.md            Project overview (this file)
├── CLAUDE.md            Working instructions for AI-assisted development
├── docs/
│   ├── research-charter.md        Research question, scope, hypotheses, evaluation design
│   ├── architecture-decisions.md  Architecture decision log (ADRs)
│   └── learnings.md               Learning journal (living document)
├── playbooks/           Simulated legal playbooks (guidance + structured policies)
├── contracts/           Synthetic MSAs and Order Forms
├── src/                 Application source (empty)
├── tests/               Software tests for src/ (empty)
└── evaluations/         Experimental test cases, expected outcomes and results
```
