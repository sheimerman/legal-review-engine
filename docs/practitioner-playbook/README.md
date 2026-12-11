# Practitioner Playbook

**Status:** Evolving, unvalidated practitioner guidance. This methodology has **not** been experimentally validated. It is meant to mature through actual implementation experience and evaluation.

The *practitioner playbook* is a repeatable method for planning and delivering legal engineering implementations. It is different from a *legal playbook*, which states an organization's legal positions and policies (see `playbooks/` and ADR-010).

## Research apprenticeship vs. client implementation

This methodology describes how a practitioner might approach a **real client implementation**. The research apprenticeship in this repository does not follow it end to end:

- The research scope (limitation of liability across MSAs and Order Forms) was an **experimental selection**, not the outcome of actual client opportunity prioritization (charter §3).
- Stakeholders, requirements and any historical incidents used in this project are **simulated or synthetic** (see [requirements-baseline.md](../requirements-baseline.md)).

## Governing principles

- Develop the capability, not merely the artifact.
- Treat the client's desired business outcome as the project's North Star, subject to appropriate feasibility, governance and design challenges.
- Discover progressively: from business objectives through current state, pain and future state to detailed requirements (see the [implementation methodology](implementation-methodology.md)).
- Understand the organization and its current processes before prescribing automation.
- Begin with contained workflows to reduce technical risk, build client trust, establish shared vocabulary and understand organizational behavior.
- Separate universal implementation methodology from contract-specific discovery and legal policies.
- Conduct reciprocal retrospectives after meaningful exercises (see [../retrospectives.md](../retrospectives.md)).
- Improve the methodology through implementation experience and evaluation.

## Contents

| Document | Purpose |
|---|---|
| [implementation-methodology.md](implementation-methodology.md) | Progressive discovery and iterative phases from initiation to continuous improvement |
| [discovery-framework.md](discovery-framework.md) | Purpose-first discovery, lifecycle and contract-specific discovery, engagement plan |
| [implementation-workbook.md](implementation-workbook.md) | Planned Legal Engineering Implementation Workbook (core deliverable; not yet created) |
| [requirements-reconciliation.md](requirements-reconciliation.md) | Reusable worksheet for resolving ambiguity and conflict |
| [validation-and-evaluation.md](validation-and-evaluation.md) | Attorney validation, software testing and AI evaluation |
| [contract-specific-modules/](contract-specific-modules/README.md) | Illustrative discovery modules by contract type |
| [templates/](templates/README.md) | Intended reusable artifacts |

## Change log

- **2026-12-10:** Initial version, written after the simulated discovery workshop and the December 9 preliminary retrospective observation.
- **2026-12-11:** Added discovery guidance on information access and administrative security, the negotiation lifecycle and cumulative concessions, and intelligent contract intake as a future opportunity (discovery framework §4–6). Added limitation-of-liability discovery questions to the contract-specific modules. Source: owner-approved insights from the December 10–11 simulated reconciliation sessions.
- **2026-12-11 (milestone close):** After the discovery and reconciliation retrospective, added progressive discovery and the North Star principle, purpose-first discovery questions, a proposed discovery engagement plan, guidance on recordings and transcripts, and the planned Legal Engineering Implementation Workbook.
