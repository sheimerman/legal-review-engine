# Retrospectives

A chronological record of **reciprocal retrospectives**. Each one examines both the practitioner's performance and the quality of the AI-assisted guidance. Retrospectives happen after meaningful exercises throughout the project, not only at the end.

Entries record observations from the exercise. They are not experimental findings.

## Framework

1. What did the practitioner ask?
2. What did those questions uncover?
3. What did the practitioner overlook?
4. Why did those gaps matter?
5. What did the AI facilitator do effectively?
6. Where did the AI facilitator introduce assumptions, complexity or inadequate guidance?
7. How can the discovery or implementation methodology improve?
8. What principle transfers beyond this project?

---

## Entries

### 2026-12-09: Preliminary observation (simulated stakeholder discovery workshop)

**Type:** Preliminary observation, not a full retrospective.

The practitioner independently recognized that the workshop entered detailed clause-level discovery before sufficiently understanding the current-state contract lifecycle and cross-functional process. The AI facilitator acknowledged its contribution to this sequencing problem.

This observation motivated the revised practitioner methodology, which places lifecycle discovery, process mapping, historical failure analysis and opportunity prioritization before detailed legal requirements discovery (see [practitioner-playbook/implementation-methodology.md](practitioner-playbook/implementation-methodology.md)).

### 2026-12-11: Discovery and reconciliation retrospective (first full retrospective)

**Type:** Completed reciprocal retrospective, conducted by the project owner at the close of the discovery and reconciliation milestone. Earlier versions of this log listed it as "pending".

**Nature:** A reciprocal learning exercise between the project owner and the AI research partner. It is **not** an externally validated competency assessment. The exercise used simulated stakeholders (ChatGPT simulated the General Counsel), so it is not equivalent to a real client engagement.

#### Owner observations

- Real client discovery should begin with the client's purpose, pain, desired outcomes and definition of success.
- Ask why the stakeholders are undertaking the project, and walk through the current lifecycle of representative agreements, before conducting detailed clause-level discovery.
- The client's desired business outcome is the project's North Star, subject to appropriate feasibility, governance and design challenges.
- Existing enterprise CLM implementation experience transfers strongly to legal engineering, particularly systematic thinking, requirements discovery, workflow design and cross-functional decision-making.
- Deeper legal domain expertise and more systematic identification of contractual nuances remain development opportunities.
- AI-assisted reconciliation substantially helps organize complex requirements, but the practitioner must retain responsibility for completeness and accuracy.
- A structured implementation workbook is essential for documenting decisions and communicating requirements to engineers. The owner used comparable workbooks professionally at Selectica/Determine.
- Process diagrams are valuable engineering handoff and stakeholder validation assets.
- A planned sequence of discovery sessions, supplemented by asynchronous written questions where appropriate, could improve how the engagement is organized.
- Recorded calls and transcripts may assist requirements documentation where explicitly authorized and appropriately governed.
- Modern agent-based intake interfaces may differ from traditional CRM request forms, while the underlying identity, permissions, information requirements, routing and governance remain relevant.
- The owner is interested in comparing this simulated exercise with actual legal AI implementation engagements. No equivalence to OneGC's delivery methodology has been established.

#### Research partner (AI) observations

- Discovery began too narrowly at the clause level.
- The initial simulated policies lacked enough precision about calculation basis, reference events, party-specific exposure and overlapping rules.
- Future facilitation should distinguish realistic client discovery from isolated technical learning exercises.
- Documentation and conceptual design should be timeboxed, to allow an earlier move into implementation and empirical evaluation.
- Initial engineering increments must be clearly distinguished from the scope of the completed research prototype.

#### Resulting changes

- Practitioner methodology: progressive discovery and a proposed discovery engagement plan (see [practitioner-playbook/](practitioner-playbook/README.md)).
- The Legal Engineering Implementation Workbook is established as a core final deliverable (not yet created).
- A sequential [implementation roadmap](implementation-roadmap.md), with Increment 1 frozen.
- Learning journal entries 57–60.
