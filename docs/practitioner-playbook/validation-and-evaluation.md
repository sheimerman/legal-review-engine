# Validation and Evaluation

**Status:** Evolving, unvalidated practitioner guidance.

For this project's specific research design, see the [research charter](../research-charter.md): §7 (output dimensions), §8 (evaluation design, test categories, metrics and asymmetric error costs) and §9 (experimental discipline). This document gives the general practitioner view and does not repeat those sections.

## Three different questions

| Activity | Question it answers | Who or what answers it |
|---|---|---|
| **Attorney validation** | Does the structured policy faithfully represent the intended legal position? | A qualified attorney, for a specific policy version |
| **Software testing** | Does the code behave as specified? | Unit and integration tests |
| **Empirical AI evaluation** | How reliably does the AI-powered system perform the task? | Evaluation against expected outcomes set in advance |

They are complementary, not interchangeable:

- A correctly implemented rule can still reflect a misunderstood policy.
- A correctly understood policy can still be implemented incorrectly.
- Software can pass every unit test while the AI component supplying its inputs is unreliable.

## Traceability

Preserve traceability from start to finish:

> Stakeholder requirement → Structured policy → Expected outcome → Test case → Observed result

When a result is wrong, this chain helps locate the source: the requirement, its translation into policy, the AI interpretation or the software implementation.

## Test categories

Cover each category:

| Category | Purpose |
|---|---|
| Positive | Inputs that clearly satisfy policy |
| Negative | Inputs that clearly violate policy |
| Boundary | Values or terms at policy thresholds |
| Semantic | Equivalent meaning expressed in different wording |
| Ambiguity | Inputs with more than one reasonable reading |
| Adversarial | Misleading structure, conflicting provisions or embedded instructions |
| Regression | Previously observed failures, kept as fixed cases |
