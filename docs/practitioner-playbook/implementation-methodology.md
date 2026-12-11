# Implementation Methodology

**Status:** Evolving, unvalidated practitioner guidance.

The phases below describe a proposed approach to a real client implementation. The methodology is **iterative**, not an inflexible waterfall: findings in a later phase can send work back to an earlier one, and phases may overlap.

**Retrospectives occur throughout**, after any meaningful exercise, not only at the end (see [../retrospectives.md](../retrospectives.md)).

**Sequencing principle:** current-state lifecycle discovery, cross-functional process mapping, historical failure analysis and opportunity prioritization (phases 2–5) come **before** detailed legal requirements discovery (phase 6).

## Progressive discovery

Discovery moves from organizational purpose toward executable system behavior. Each level builds on the one before, and later findings regularly send the practitioner back to an earlier level. **It is iterative, not a rigid waterfall.**

| Level | Focus | Main phases |
|---|---|---|
| 1 | Business objectives and success criteria: why the client is doing this, and what success looks like | 1 |
| 2 | Current-state contract lifecycle, walked through with representative agreements | 2–3 |
| 3 | Pain points, root causes and business impact | 4 |
| 4 | Future-state capabilities | 5, 8 |
| 5 | Detailed requirements, policies, data and authorities | 6–9 |
| 6 | Implementation and validation | 10–11 |

The client's desired business outcome is the project's **North Star**. Feasibility, governance and design considerations may still appropriately challenge it.

Decisions and requirements from every level are recorded in the [Legal Engineering Implementation Workbook](implementation-workbook.md), with process diagrams where helpful.

## Phases

| # | Phase | Objective | Indicative outputs |
|---|---|---|---|
| 1 | Project initiation and business discovery | Establish objectives, stakeholders, constraints and success criteria | Project charter; stakeholder list; success criteria |
| 2 | Current-state contract lifecycle discovery | Understand the actual end-to-end process, not just the desired future workflow | Current-state lifecycle description |
| 3 | Cross-functional process mapping | Identify activities, ownership, systems, handoffs, decision authority and dependencies | Process map; ownership and decision-authority matrix |
| 4 | Historical failure and pain analysis | Identify bottlenecks, rework, errors, delays, root causes and business consequences; examine representative records where authorized | Failure and pain inventory; root-cause notes |
| 5 | Contract portfolio assessment and opportunity prioritization | Identify contract types, volumes, complexity, paper origin, dependencies and opportunities; select a contained initial workflow | Portfolio overview; prioritized opportunities; selected initial workflow |
| 6 | Detailed legal requirements discovery | Identify key fields, provisions, acceptable terms, deviations, exceptions, calculations and approval rules | Requirements matrix with stable identifiers |
| 7 | Requirements reconciliation | Resolve ambiguity, missing information and competing requirements before implementation | Reconciliation worksheet; open-decision list |
| 8 | Future-state workflow and structured policy design | Translate requirements into information needs, rules, workflow controls and human intervention points | Future-state workflow; structured policy drafts |
| 9 | Attorney validation | Confirm that structured policy faithfully represents legal intent; obtain version-specific authorization as appropriate | Policy validation record |
| 10 | Technical implementation | Build or configure the system within approved scope | Working system within approved scope |
| 11 | Testing and evaluation | Test software correctness, AI reliability, policy compliance, ambiguity handling and failure modes | Test results; evaluation report |
| 12 | Deployment and operational governance | Authorized deployment, training, access controls, auditability, monitoring and incident management | Deployment approval; operating procedures |
| 13 | Continuous improvement | Analyze outcomes, human decisions and recurring exceptions; validate and approve proposed changes | Improvement proposals; approved policy versions |

## Notes

- Phase 4 is a proposed real-world discovery method. Any historical incidents used in this research exercise must be explicitly labelled **synthetic**.
- Phase 9 confirms legal intent. It is not a substitute for phase 11 testing, and phase 11 is not a substitute for it (see [validation-and-evaluation.md](validation-and-evaluation.md)).
- Phase 13 does not change policy automatically. Individual exception approvals do not constitute a policy change (requirements AU-07, AU-09).
