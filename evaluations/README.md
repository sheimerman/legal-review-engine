# evaluations/

Experimental test cases, expected outcomes and recorded results. **No experiments have been run, so no results exist yet.**

Planned conventions:

- **Expected outcomes first.** Establish each case's expected outcome before evaluation. The project owner reviews and approves it before seeing any system outputs.
- **Ground-truth limits.** Project-authored expected outcomes reviewed by the project owner are experimental reference labels, not independently validated legal judgments.
- **Development vs. held-out.** Keep development cases separate from held-out evaluation cases to reduce overfitting to known examples.
- **Traceability.** Each run records, where applicable, model identifiers, prompt versions, policy versions, contract versions and relevant execution settings.
- **Repeated runs.** Plan repeated runs when measuring consistency.
- **Separate dimensions.** Score extraction, interpretation, policy decision accuracy, policy consistency and authority compliance independently.
- **Case categories.** Positive, negative, boundary, semantic, ambiguity, regression and adversarial.
- **Arms.** Compare the hybrid (LLM interpretation + deterministic policy) arm and the LLM-only arm on the same cases.
- **Results are labelled.** Keep actual observed results clearly separate from hypotheses and expectations.

See `docs/research-charter.md` for metrics and definitions.
