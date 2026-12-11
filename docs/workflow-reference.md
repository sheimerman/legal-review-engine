# Workflow Reference (Engineering Handoff)

**Status:** Documentation only. **Nothing here has been implemented.** These diagrams show the reconciled simulated policy decisions (see [requirements-reconciliation.md](requirements-reconciliation.md)) as workflows, to support a later engineering handoff.

**Claim label:** Simulated policy, shown as conceptual workflows. Not attorney-approved.

## Legend

Each diagram separates three kinds of step:

| Style | Meaning |
|---|---|
| **Solid blue** | **Planned prototype scope**: a capability the research prototype is intended to include, working on static synthetic inputs. Planned only; not yet built. |
| **Dashed grey** | **Conceptual production workflow**: documented for context, but **deferred** from the prototype (requirements reconciliation §5). |
| **Orange** | **Human decision or action**: performed by an authorized person, never by the system. |

In the prototype, document requests, escalation routing and execution blocks are **simulated outputs**, not actions in any external system (ADR-005, ADR-006).

"Planned prototype scope" spans all five increments in the [implementation roadmap](implementation-roadmap.md). Increment 1 covers only the deterministic policy steps, working from manually supplied structured inputs. Governing agreement resolution, for example, belongs to Increment 3.

---

## 1. Governing agreement resolution and consolidated findings

An Order Form can't be assessed until its governing MSA is resolved (GR-01 to GR-09). Once effective terms are established across both documents, general aggregate liability (AG) and mutuality (MU) are evaluated **independently** (REC-01, REC-02). Every finding is preserved, and the highest legal approval authority is determined (REC-03, REC-07, REC-15).

```mermaid
flowchart TD
    A["Order Form input<br/>(static, synthetic)"]:::planned --> B{"Governing MSA<br/>resolved?"}:::planned
    B -->|"Identified and available"| C["Joint review of MSA<br/>and Order Form"]:::planned
    B -->|"Identified but unavailable"| R1["Request document<br/>(simulated output)"]:::planned
    B -->|"Multiple plausible or<br/>conflicting references"| R2["Commercial Legal Counsel<br/>resolves the match"]:::human
    B -->|"None identified"| R3["Request clarification<br/>(simulated output)"]:::planned
    B -->|"MSA not yet executed"| R4["Record execution dependency<br/>(see U-02)"]:::planned
    B -.->|"Still unresolved"| S["Expand live repository search<br/>(GR-08, deferred)"]:::deferred
    R2 --> C
    C --> D["Identify Order Form overrides<br/>and test validity (OF-01, OF-02)"]:::planned
    D --> E["Effective liability terms<br/>across documents (OF-03)"]:::planned
    E --> F["AG evaluation:<br/>our company's exposure (REC-01)"]:::planned
    E --> G["MU evaluation:<br/>substantive mutuality (REC-02)"]:::planned
    E --> H["CL evaluation<br/>(interaction with AG open: U-05, U-06)"]:::planned
    F --> I["Consolidated findings:<br/>preserve every finding;<br/>highest legal authority"]:::planned
    G --> I
    H --> I
    I --> J["Execution clearance blocked while<br/>approvals are outstanding (REC-17)<br/>(simulated output)"]:::planned
    J --> K["Authorized counsel approves or rejects;<br/>every finding explicitly included (REC-07)"]:::human

    classDef planned fill:#dbeafe,stroke:#1d4ed8,color:#0b1d3a
    classDef deferred fill:#f3f4f6,stroke:#6b7280,stroke-dasharray:5 5,color:#374151
    classDef human fill:#ffedd5,stroke:#c2410c,color:#431407
```

**Notes**

- Execution status is recorded separately from document availability (ADR-009 amendment 2, resolving U-02). The CL/AG interaction (U-05, U-06) remains unresolved. The diagram marks it and does not resolve it.
- A consolidated legal approval does not satisfy independent cross-functional approvals (REC-07, U-09).
- A liability review cannot clear the entire agreement (REC-20).

---

## 2. Indeterminate assessment, human interpretation and re-evaluation

When the evidence doesn't support a determination (for example, indeterminate mutuality under MU-05, or a per-claim cap whose aggregate ceiling can't be determined under REC-12), the case goes to authorized counsel. A human-confirmed interpretation lets the system re-evaluate policy. That interpretation is **not** an approval of the resulting risk (REC-06).

```mermaid
flowchart TD
    A["AI interpretation of<br/>contract language"]:::planned --> B{"Assessment status<br/>(evidence-grounded)"}:::planned
    B -->|"Determinate"| P["Apply structured policy"]:::planned
    B -->|"Conflicting evidence"| W["Withhold affected determination<br/>(EV-05; see U-01)"]:::planned
    B -->|"Indeterminate"| C["Route to Commercial Legal Counsel<br/>(simulated output)"]:::planned
    C --> D["Authorized counsel provides<br/>human-confirmed classification,<br/>evidence and rationale"]:::human
    D --> E["Audit history keeps the original AI assessment<br/>and the human interpretation separately"]:::planned
    E --> F["Re-evaluate applicable policies<br/>using the confirmed classification"]:::planned
    F --> P
    P --> G["Required approval authority<br/>for each finding"]:::planned
    G --> H["Authorized approver decides on the risk.<br/>Classification authority does not<br/>confer approval authority."]:::human

    classDef planned fill:#dbeafe,stroke:#1d4ed8,color:#0b1d3a
    classDef human fill:#ffedd5,stroke:#c2410c,color:#431407
```

**Notes**

- No routing is drawn after *conflicting evidence*. The baseline says only "withhold affected determination" (EV-05), and no reconciled decision says where that case goes next.
- How a human-confirmed interpretation is captured and fed back is governed by ADR-013 (design accepted 2026-12-11; not implemented, not tested). In Increment 1 it is represented as a structured input.

---

## 3. The negotiation lifecycle and where static review fits

The prototype evaluates one **static** set of contract inputs. In production, review happens repeatedly as versions, redlines and concessions arrive. Later changes may require reassessment, and authorized stakeholders define what counts as material.

```mermaid
flowchart TD
    A["Intelligent intake and<br/>template selection"]:::deferred --> B["Draft version"]:::deferred
    B --> C["Static contract review of one version<br/>(prototype scope)"]:::planned
    C --> D["Findings, approval routing and<br/>execution clearance"]:::planned
    D --> E["Negotiation continues where policy allows<br/>(REC-16)"]:::human
    E --> F["Counterparty redline or<br/>cross-functional concession"]:::human
    F --> G["Change detection and<br/>redline comparison"]:::deferred
    G --> H{"Material change to<br/>earlier approval assumptions?<br/>(stakeholder-defined, U-10)"}:::deferred
    H -->|"Yes, or unclear"| C
    H -->|"No"| I["Approval persists<br/>(persistence rules deferred)"]:::deferred
    I --> J["Holistic reassessment of<br/>cumulative concessions before execution"]:::deferred
    J --> K["Verify executed agreement matches<br/>the reviewed and approved version"]:::deferred
    K --> L["Execution by authorized signatories"]:::human
    L --> M["Post-execution management"]:::deferred

    classDef planned fill:#dbeafe,stroke:#1d4ed8,color:#0b1d3a
    classDef deferred fill:#f3f4f6,stroke:#6b7280,stroke-dasharray:5 5,color:#374151
    classDef human fill:#ffedd5,stroke:#c2410c,color:#431407
```

**Notes**

- Only the two blue steps fall within the planned prototype scope. Version management, redline comparison, approval persistence and invalidation, cumulative concession tracking and cross-functional reassessment are all deferred (requirements reconciliation §5).
- For reproducibility, the prototype should still record which document versions, policy versions and supporting evidence each review used.
- Individually acceptable concessions can combine into an unacceptable outcome. That is why holistic reassessment appears before execution, even though it is deferred.
