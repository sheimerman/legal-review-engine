# Requirements Reconciliation

**Status:** Evolving, unvalidated practitioner guidance.

Requirements reconciliation (methodology phase 7) examines discovered requirements before any structured policy is designed or approved. It covers:

- conflicts among requirements,
- ambiguities,
- missing information,
- conflicts with accepted architectural decisions.

**Identifying an unresolved requirement is a valid discovery outcome.** Don't invent resolutions. Record the open question and who needs to resolve it. Where a requirement conflicts with an accepted architecture decision, record the conflict. Don't silently modify the ADR or the requirement.

## Review worksheet

Use one row per issue. Reference requirements by their stable identifiers (for example `AG-03`, `MU-06`).

| Check | Question to ask | Requirement IDs | Finding | Resolution owner | Status |
|---|---|---|---|---|---|
| Undefined terms and calculations | Are any terms, bases or formulas undefined? | | | | |
| Overlapping rules | Can more than one rule apply to the same facts with different outcomes? | | | | |
| Missing approval or escalation conditions | Are there relevant situations with no stated approval or escalation? | | | | |
| Ambiguous workflow statuses | Are status definitions and transitions clear? | | | | |
| Required information availability | Does any rule depend on information that may not be available? | | | | |
| Conflicts with accepted architecture decisions | Does any requirement contradict an accepted ADR? | | | | |
| Deferrable requirements | Can any requirement be deferred without undermining the initial workflow? | | | | |
| Traceability to stakeholder guidance | Can each requirement be traced to its stakeholder source? | | | | |
| Open decisions | Which decisions need stakeholder resolution? | | | | |

Suggested status values: `Open` · `Resolved (with reference)` · `Deferred` · `Out of scope`.

## In this project

The project owner will reconcile [requirements-baseline.md](../requirements-baseline.md) independently before the first executable policy is approved. That baseline lists points noticed during consolidation under "Points for reconciliation".

This worksheet is the reusable method. The project's actual reconciliation is recorded in [../requirements-reconciliation.md](../requirements-reconciliation.md).
