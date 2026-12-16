# Legal Review Engine

An applied legal engineering research project and learning exercise. It explores whether an AI-powered commercial contract review system can apply a legal playbook reliably while staying within explicitly defined human decision-making authority.

> **Not legal advice. Not a production system.** All contracts are synthetic. All policies are simulated and have not been reviewed or approved by an attorney.

## Research question

> To what extent can an AI-powered contract review system reliably apply an attorney-defined legal playbook while appropriately recognizing the limits of its decision-making authority?

The project will compare a **hybrid architecture**, in which probabilistic LLM interpretation is followed by deterministic policy enforcement, against an **LLM-only** baseline. It does not assume either approach is better.

See [docs/research-charter.md](docs/research-charter.md) for hypotheses, evaluation design and metrics, and [docs/architecture-decisions.md](docs/architecture-decisions.md) for architecture decisions and their design, implementation and validation status.

Because this is also a learning exercise, [docs/learnings.md](docs/learnings.md) keeps a living journal of lessons in plain English. Those lessons come from design discussions and development experience, not from experimental findings.

## Deliverables

The project has five core final deliverables (revised 2026-12-11; previously three):

1. **Working legal AI research prototype.** A functional, evaluated prototype on synthetic data, built in five increments (see [docs/implementation-roadmap.md](docs/implementation-roadmap.md)). Not a production product.
2. **Research and evaluation report**, drawing on `docs/` and `evaluations/`.
3. **Legal Engineering Implementation Workbook.** A planned spreadsheet of interconnected worksheets: [docs/practitioner-playbook/implementation-workbook.md](docs/practitioner-playbook/implementation-workbook.md). Not yet created.
4. **Legal Engineering Practitioner Playbook and supporting process diagrams.** [docs/practitioner-playbook/](docs/practitioner-playbook/README.md) and [docs/workflow-reference.md](docs/workflow-reference.md): evolving, unvalidated practitioner guidance.
5. **Professional learning journal.** [docs/learnings.md](docs/learnings.md).

The *research apprenticeship* in this repository is different from the *client implementation* the practitioner playbook describes. The research scope was an experimental selection, not the outcome of client opportunity prioritization. Stakeholders and requirements are simulated: see [docs/requirements-baseline.md](docs/requirements-baseline.md). Reciprocal retrospectives are recorded in [docs/retrospectives.md](docs/retrospectives.md).

A *legal playbook* (in `playbooks/`) states legal positions and policies. The *practitioner playbook* (in `docs/practitioner-playbook/`) is a delivery methodology.

## Current status

- Project scaffolded. Research charter and ADR log drafted, then revised after the project owner's review.
- Simulated stakeholder discovery workshop held on 2026-12-09. The requirements baseline is kept unchanged as the original discovery record; the project owner reconciled it, and that reconciliation closed on 2026-12-11. It is not an approved executable legal playbook.
- Reconciliation closed on 2026-12-11. Simulated stakeholder decisions from 2026-12-10 to 12-11, remaining open items and capabilities deferred from the prototype are recorded in [docs/requirements-reconciliation.md](docs/requirements-reconciliation.md). Conceptual workflows for engineering handoff are in [docs/workflow-reference.md](docs/workflow-reference.md); none of them is implemented.
- The discovery and reconciliation milestone closed on 2026-12-11 after a reciprocal retrospective.
- **V0.1, the deterministic liability policy engine (Increment 1), is implemented.** It evaluates manually supplied, structured limitation-of-liability assessments against a simulated legal playbook (policy `SIM-LIABILITY-POLICY-0.1.0`). It flags missing or conflicting evidence and routes exceptions, interpretations and required approvals to the appropriate simulated legal authority for human review. **It never grants approval**, and its execution output never clears the whole agreement. See [docs/policy-engine.md](docs/policy-engine.md) and [docs/data-model.md](docs/data-model.md).
- **No language model or API provider has been selected** for contract review.
- Development is AI-assisted using Claude Opus 5.5 (via Claude Code). This is the development assistant only. It has not been selected as the runtime model for contract review.
- **V0.1 test results** (synthetic software checks, recorded 2026-12-11 in [docs/policy-engine.md](docs/policy-engine.md) and re-run 2026-12-16):
  - 155 unit tests pass: 87 structural data model tests and 68 policy engine and registry tests.
  - Of the 12 owner-approved acceptance scenarios, 11 match their original expected outcomes. T11 matches a clarification the owner approved on 2026-12-11, after seeing system outputs; its original expectation is kept for history.
  - Run all 155 unit tests with `.venv/bin/python -m unittest discover -s tests -t .`
  - Run the acceptance-scenario demo (the 12 scenarios plus two human-interpretation examples, not the unit tests) with `.venv/bin/python -m src.demo`.
- These checks show only that the engine applies the simulated policy as written to synthetic inputs. They are **not** the planned hybrid vs. LLM-only model comparison, which has not been run; `evaluations/` holds no experimental results yet.
- **Not yet in place:** AI contract extraction or interpretation (Increment 2), independent legal validation of the policies or results, and any measure of production readiness or return on investment.

## Initial scope

- **Documents:** synthetic Master Services Agreements and associated Order Forms.
- **Clause family:** limitation of liability.
- **Policies:** simulated legal playbooks only.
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
- Stakeholder requirements are fictional and partly AI-generated (ChatGPT simulated the General Counsel), and no attorney has independently validated them.
- Findings, once produced, will not support conclusions about production readiness.

## Directory structure

```
.
├── README.md            Project overview (this file)
├── CLAUDE.md            Working instructions for AI-assisted development
├── docs/
│   ├── research-charter.md        Research question, scope, hypotheses, evaluation design
│   ├── architecture-decisions.md  Architecture decision log (ADRs)
│   ├── requirements-baseline.md   Simulated stakeholder requirements (original discovery record)
│   ├── requirements-reconciliation.md  Reconciled decisions, open items and deferrals
│   ├── workflow-reference.md      Conceptual workflow diagrams (engineering handoff)
│   ├── implementation-roadmap.md  Five prototype increments (Increment 1 frozen)
│   ├── data-model.md              V0.1 structured data model and data dictionary
│   ├── policy-engine.md           V0.1 decision logic, acceptance scenarios and results
│   ├── practitioner-playbook/     Practitioner methodology (unvalidated, evolving)
│   ├── retrospectives.md          Reciprocal retrospectives (chronological)
│   └── learnings.md               Learning journal (living document)
├── playbooks/           Simulated legal playbooks (guidance + structured policies)
├── contracts/           Synthetic MSAs and Order Forms
├── src/                 Data model, simulated policy definition, deterministic engine, demo
├── tests/               Software tests for src/
└── evaluations/         Experimental test cases, expected outcomes and results
```
