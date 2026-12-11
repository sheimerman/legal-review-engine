# Contract-Specific Modules

**Status:** Evolving, unvalidated practitioner guidance. Illustrative only.

The universal [implementation methodology](../implementation-methodology.md) stays the same across contract types. Discovery topics and legal policies differ by contract type, so each type gets its own module.

> **These examples do not expand the engine's implementation scope.** The research prototype remains limited to limitation of liability across MSAs and Order Forms (charter §3).

## Illustrative modules

| Contract type | Illustrative discovery topics |
|---|---|
| **NDA** | Mutuality, confidentiality definitions, permitted disclosures, duration, exclusions, residual knowledge, return and destruction |
| **MSA** | Liability, indemnification, intellectual property, confidentiality, termination, warranties, payment and dispute resolution |
| **Order Form** | Governing agreements, commercial terms, pricing, renewal, service scope, contractual overrides and execution dependencies |
| **DPA** | Data categories, processing purposes, security, subprocessors, transfers, breach notification and deletion |

NDAs may be appropriate simpler starting workflows in some organizations, but their complexity must be assessed rather than assumed.

## Limitation of liability: discovery questions (MSA and Order Form)

These questions came out of the simulated reconciliation sessions of December 10–11, 2026. They are discovery prompts, not policy positions.

- **Aggregate vs. per-claim.** Is the cap aggregate, per claim or both? If per claim, is there an aggregate ceiling, and how is its absence confirmed?
- **Cap form.** Is the cap a fixed dollar amount or fee-based? Should fixed amounts be compared with fee-based thresholds, and if so how?
- **Fee basis.** Are fees *paid*, *payable* or *paid or payable*?
- **Reference period.** Historical (e.g. prior twelve months), prospective, or the entire contract term?
- **Reference event.** What event fixes the calculation (e.g. the claim, the incident, the date of the cause of action)?
- **Pricing complications.** How should variable pricing, ramped contracts, extensions and missing historical payment information be handled?
- **Whose exposure.** Whose liability exposure (ours or the counterparty's) determines each approval threshold? How is mutuality assessed separately?
- **Human-confirmed interpretation.** When language is indeterminate, who may confirm an interpretation? May the system then re-evaluate automatically? How are both records preserved?
- **Approval consolidation.** Can a higher legal authority satisfy lower-level legal approvals, and on what conditions? Which cross-functional approvals (Finance, Security, Privacy, others) remain independent?

Detailed module files may be added here as implementation experience develops.
