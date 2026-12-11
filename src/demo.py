"""Terminal demonstration of the deterministic liability policy engine (V0.1).

Run from the project root:

    .venv/bin/python -m src.demo

All contracts and reviewers are synthetic. Policies are simulated, not
attorney-approved. Outputs are simulated; nothing is approved or cleared.
"""

from __future__ import annotations

import textwrap

from src.engine import evaluate
from src.models import ExecutionClearance, QuantificationStatus, ReviewResult
from src.policy import AUTHORITY_LABEL, POLICY_VERSION, RECONCILIATION_VERSION, REGISTRY_VERSION
from src.scenarios import (
    EXPECTED_OUTCOMES,
    APPROVED_CLARIFICATIONS,
    acceptance_scenarios,
    interpretation_scenarios,
    matches_clarification,
    matches_original,
)

WIDTH = 100
NOT_BLOCKED = "not blocked by this review"


def _authority(value) -> str:
    return AUTHORITY_LABEL[value] if value else "None"


def _execution(value: ExecutionClearance) -> str:
    return NOT_BLOCKED if value is ExecutionClearance.NOT_BLOCKED_BY_THIS_REVIEW else "blocked"


def _wrap(text: str, indent: str) -> str:
    return textwrap.fill(text, WIDTH, initial_indent=indent, subsequent_indent=indent)


def render(result: ReviewResult) -> str:
    lines = [f"  Input {result.document_id} {result.document_version} "
             f"(assessment {result.assessment_id}) | policy {result.policy_version} | "
             f"mutuality: {result.mutuality_classification}"]
    lines.append("  Findings:")
    for f in result.findings:
        authority = f" -> {_authority(f.required_authority)}" if f.required_authority else ""
        lines.append(f"    {f.finding_id} {f.rule_id}: {f.required_action}{authority} "
                     f"({f.resolution_status})")
        decided = ", ".join(f.reconciliation_ids) or "baseline requirement"
        lines.append(f"        Related requirements: {', '.join(f.requirement_ids)} | "
                     f"decided by: {decided}")
        lines.append(_wrap(f.rationale, "        "))
        if f.evidence:
            refs = "; ".join(f"{e.document_id} {e.document_version} {e.locator}"
                             for e in f.evidence)
            lines.append(_wrap(f"Evidence: {refs}", "        "))
    lines.append("  Quantification (aggregate monetary ceiling):")
    for q in result.quantification:
        if q.status is QuantificationStatus.QUANTIFIED:
            detail = f" {q.currency} {q.aggregate_ceiling_amount:,}"
        else:
            detail = f" - {q.reason}" if q.reason else ""
        lines.append(_wrap(f"{q.party}: {q.status}{detail}", "    "))
    lines.append(f"  Initial routing: {_authority(result.initial_routing_authority)} | "
                 f"minimum risk approval: "
                 f"{_authority(result.minimum_established_approval_authority)} | "
                 f"minimum legal review: {_authority(result.minimum_required_review_authority)}")
    lines.append(f"  Final approval authority determined: "
                 f"{result.final_approval_authority_determined} | "
                 f"negotiation: {result.negotiation_status} | "
                 f"execution (this review's scope only): {_execution(result.execution_clearance)}")
    for d in result.outstanding_dependencies:
        lines.append(_wrap(f"Outstanding: {d.description} [{', '.join(d.finding_ids)}]", "  "))
    return "\n".join(lines)


def main() -> int:
    print("=" * WIDTH)
    print("Deterministic liability policy engine V0.1 - SYNTHETIC DEMONSTRATION")
    print(f"Policy {POLICY_VERSION} (simulated, not attorney-approved)")
    print(f"Requirement registry {REGISTRY_VERSION} | reconciliation {RECONCILIATION_VERSION}")
    print("Routing is not approval. 'Not blocked by this review' never means the whole "
          "agreement is cleared.")
    print("=" * WIDTH)

    summary = []
    for sid, case in acceptance_scenarios().items():
        expected, result = EXPECTED_OUTCOMES[sid], evaluate(case)
        original, clarified = matches_original(sid, result), matches_clarification(sid, result)
        summary.append((sid, expected, result, original, clarified))
        print(f"\n{sid}: our cap {expected.our_cap} | customer cap {expected.customer_cap}")
        print(f"  Original expectation (owner-approved): {expected.expected_approval}")
        print(f"  Matches original expectation: {'YES' if original else 'NO'}")
        if sid in APPROVED_CLARIFICATIONS:
            clarification = APPROVED_CLARIFICATIONS[sid]
            print(_wrap(f"Owner-approved clarification ({clarification.approved_on}; governs "
                        f"acceptance, original kept for history): {clarification.note}", "  "))
            print(_wrap(f"Reason for revision: {clarification.revision_reason}", "  "))
            print(f"  Matches approved clarification: {'YES' if clarified else 'NO'}")
        print(render(result))

    for hid, (before, after) in interpretation_scenarios().items():
        print("\n" + "-" * WIDTH)
        print(f"{hid}: human-confirmed interpretation and re-evaluation")
        print("-" * WIDTH)
        print("BEFORE interpretation:")
        print(render(evaluate(before)))
        print("AFTER interpretation (original assessment unchanged):")
        for h in after.human_interpretations:
            print(f"  Interpretation {h.interpretation_id}: {h.subject}"
                  f"{' (' + h.party + ')' if h.party else ''} = {h.classification} by "
                  f"{h.reviewer.reviewer_id} ({_authority(h.reviewer.authority)}, simulated)")
        print(render(evaluate(after)))

    print("\n" + "=" * WIDTH)
    print("Acceptance summary: owner-approved expectations vs actual results")
    print(f"  {'ID':<4} {'Original expectation':<55} {'Min risk approval':<26} "
          f"{'Min review':<26} {'Final':<6} {'Execution':<27} Match")
    for sid, expected, result, original, clarified in summary:
        match = "YES" if original else ("CLARIFIED" if clarified else "NO")
        print(f"  {sid:<4} {expected.expected_approval:<55} "
              f"{_authority(result.minimum_established_approval_authority):<26} "
              f"{_authority(result.minimum_required_review_authority):<26} "
              f"{str(result.final_approval_authority_determined):<6} "
              f"{_execution(result.execution_clearance):<27} {match}")
    original_count = sum(1 for *_, o, _c in summary if o)
    clarified_count = sum(1 for *_, o, c in summary if not o and c)
    print(f"  {original_count}/{len(summary)} match the original expectation; "
          f"{clarified_count} {'matches' if clarified_count == 1 else 'match'} an "
          "owner-approved clarification (CLARIFIED).")
    return 0 if original_count + clarified_count == len(summary) else 1


if __name__ == "__main__":
    raise SystemExit(main())
