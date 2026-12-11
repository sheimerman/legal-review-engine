"""Policy tests for the deterministic liability policy engine (Increment 1B).

The acceptance tests compare engine output with owner-approved expected outcomes
recorded in src/scenarios.py. Those expectations must not be edited to make a
test pass. All data is synthetic. Passing these tests shows the engine applies
the *simulated* policy as written; it is not legal validation.
"""

import dataclasses
import unittest
from decimal import Decimal

from src.engine import evaluate, interpretation_authorized
from src.models import (
    AggregateCeilingStatus,
    AssessmentStatus,
    CapCalculationMethod,
    CapStructure,
    ContractAssessment,
    ExecutionClearance,
    FeeBasis,
    HumanConfirmedInterpretation,
    InterpretationSubject,
    LegalAuthority,
    LiabilityCategory,
    LiabilityLimitation,
    MutualityClassification,
    NegotiationStatus,
    Party,
    QuantificationStatus,
    ReferenceEvent,
    ReferencePeriod,
    RequiredAction,
    ResolutionStatus,
    ReviewResult,
    SimulatedReviewer,
)
from src.policy import is_reconciled_decision, is_registered
from src.scenarios import (
    EXPECTED_OUTCOMES,
    APPROVED_CLARIFICATIONS,
    matches_clarification,
    matches_original,
    acceptance_scenarios,
    assessment,
    evidence,
    fixed,
    indeterminate,
    interpretation_scenarios,
    standard,
    unlimited,
)

O, C = Party.OUR_COMPANY, Party.CUSTOMER
CLC = LegalAuthority.COMMERCIAL_LEGAL_COUNSEL
SLC = LegalAuthority.SENIOR_LEGAL_COUNSEL
GC = LegalAuthority.GENERAL_COUNSEL


def rule_ids(result: ReviewResult) -> list[str]:
    return [f.rule_id for f in result.findings]


def finding(result: ReviewResult, rule_id: str):
    matches = [f for f in result.findings if f.rule_id == rule_id]
    assert len(matches) == 1, f"expected one {rule_id} finding, got {rule_ids(result)}"
    return matches[0]


def open_findings(result: ReviewResult):
    return [f for f in result.findings if f.resolution_status is ResolutionStatus.OPEN]


def mutual(months) -> ContractAssessment:
    return assessment("X", standard("X", O, months), standard("X", C, months))


def limitation(party: Party = O, **overrides) -> LiabilityLimitation:
    return dataclasses.replace(standard("X", party, 12), **overrides)


def reviewer(authority=CLC) -> SimulatedReviewer:
    return SimulatedReviewer(reviewer_id="SIM-REVIEWER", authority=authority)


class AcceptanceScenarios(unittest.TestCase):
    """Owner-approved expected outcomes T01-T12 versus actual engine results."""

    def test_all_twelve_scenarios(self):
        """Each scenario matches its original expectation, or (T11 only) its separately
        recorded owner-approved clarification (approved 2026-12-11)."""
        scenarios = acceptance_scenarios()
        self.assertEqual(sorted(scenarios), sorted(EXPECTED_OUTCOMES))
        for sid, case in scenarios.items():
            actual = evaluate(case)
            with self.subTest(scenario=sid):
                self.assertIs(actual.negotiation_status, NegotiationStatus.MAY_CONTINUE)
                if sid in APPROVED_CLARIFICATIONS:
                    self.assertTrue(matches_clarification(sid, actual))
                else:
                    self.assertTrue(matches_original(sid, actual))

    def test_only_t11_has_a_proposed_clarification(self):
        self.assertEqual(sorted(APPROVED_CLARIFICATIONS), ["T11"])
        self.assertEqual(APPROVED_CLARIFICATIONS["T11"].approved_on, "2026-12-11")
        self.assertIn("REC-08", APPROVED_CLARIFICATIONS["T11"].revision_reason)

    def test_independent_findings_preserved(self):
        """T07, T08 and T09: AG and MU findings are kept separately, each with its own authority."""
        expected_authorities = {
            "T07": {"AG-02": CLC, "MU-03": SLC},
            "T08": {"AG-04": GC, "MU-03": SLC},
            "T09": {"AG-05": GC, "MU-04": GC},
        }
        scenarios = acceptance_scenarios()
        for sid, by_requirement in expected_authorities.items():
            result = evaluate(scenarios[sid])
            for rid, authority in by_requirement.items():
                with self.subTest(scenario=sid, requirement=rid):
                    matches = [f for f in result.findings if rid in f.requirement_ids]
                    self.assertEqual(len(matches), 1)
                    self.assertIs(matches[0].required_authority, authority)
                    self.assertIs(matches[0].required_action, RequiredAction.APPROVAL)
                    self.assertIs(matches[0].resolution_status, ResolutionStatus.OPEN)

    def test_t11_fixed_dollar_is_not_converted_or_equated(self):
        result = evaluate(acceptance_scenarios()["T11"])
        self.assertIn("AG-FIXED-AMOUNT", rule_ids(result))
        self.assertNotIn("AG-STD-01", rule_ids(result))
        self.assertIs(result.mutuality_classification, MutualityClassification.INDETERMINATE)

    def test_t12_routes_for_interpretation_without_approval(self):
        result = evaluate(acceptance_scenarios()["T12"])
        self.assertIs(result.initial_routing_authority, CLC)
        self.assertTrue(all(f.required_action is RequiredAction.INTERPRETATION
                            for f in open_findings(result)))


class AggregateBoundaries(unittest.TestCase):
    """Values just below, at and just above each threshold (mutual caps, so MU-01)."""

    def test_boundaries(self):
        cases = {
            "11": ("AG-STD-01", None), "12": ("AG-STD-01", None), "12.01": ("AG-STD-02", CLC),
            "13": ("AG-STD-02", CLC), "17": ("AG-STD-02", CLC), "18": ("AG-STD-02", CLC),
            "18.5": ("AG-STD-03", SLC), "19": ("AG-STD-03", SLC), "23": ("AG-STD-03", SLC),
            "24": ("AG-STD-03", SLC), "24.01": ("AG-STD-04", GC), "25": ("AG-STD-04", GC),
            "1": ("AG-STD-01", None),
        }
        for months, (rule, authority) in cases.items():
            with self.subTest(months=months):
                result = evaluate(mutual(months))
                self.assertEqual(rule_ids(result), [rule, "MU-MUTUAL"])
                self.assertIs(result.minimum_established_approval_authority, authority)

    def test_zero_month_cap_is_not_silently_cleared(self):
        result = evaluate(mutual("0"))
        self.assertIn("AG-ZERO-MONTHS", rule_ids(result))
        self.assertIs(result.execution_clearance, ExecutionClearance.BLOCKED)
        self.assertFalse(result.final_approval_authority_determined)

    def test_aggregate_evaluated_only_for_our_company(self):
        result = evaluate(assessment("X", standard("X", O, 12), standard("X", C, 36)))
        ag = [f for f in result.findings if f.rule_id.startswith("AG-")]
        self.assertEqual([f.rule_id for f in ag], ["AG-STD-01"])


class AlternativeStructures(unittest.TestCase):

    def _eval(self, ours, customer=None):
        return evaluate(assessment("X", ours, customer or standard("X", C, 12)))

    def test_nonstandard_fee_basis_does_not_use_thresholds(self):
        result = self._eval(limitation(fee_basis=FeeBasis.PAID))
        self.assertIn("AG-NONSTANDARD-BASIS", rule_ids(result))
        self.assertFalse(any(r.startswith("AG-STD") for r in rule_ids(result)))
        self.assertIs(finding(result, "AG-NONSTANDARD-BASIS").required_authority, CLC)
        self.assertFalse(result.final_approval_authority_determined)

    def test_nonstandard_reference_event(self):
        result = self._eval(limitation(reference_event=ReferenceEvent.OTHER,
                                       contractual_language="fees paid in the 12 months "
                                                            "preceding the date of the claim"))
        self.assertIn("AG-NONSTANDARD-BASIS", rule_ids(result))
        self.assertIn("MU-INCOMPARABLE", rule_ids(result))

    def test_nonstandard_reference_period(self):
        result = self._eval(limitation(reference_period=ReferencePeriod.OTHER,
                                       contractual_language="fees paid in the first contract year"))
        self.assertIn("AG-NONSTANDARD-BASIS", rule_ids(result))

    def test_entire_contract_term(self):
        ours = limitation(reference_period=ReferencePeriod.ENTIRE_CONTRACT_TERM,
                          fee_period_months=None, reference_event=None)
        result = self._eval(ours)
        self.assertIn("AG-ENTIRE-TERM", rule_ids(result))
        self.assertIn("MU-INCOMPARABLE", rule_ids(result))
        self.assertIs(result.quantification[0].status, QuantificationStatus.NOT_YET_QUANTIFIED)

    def test_per_claim_confirmed_absence_of_aggregate_ceiling(self):
        ours = limitation(cap_structure=CapStructure.PER_CLAIM,
                          aggregate_ceiling_status=AggregateCeilingStatus.CONFIRMED_ABSENT)
        result = self._eval(ours)
        f = finding(result, "AG-PER-CLAIM-NO-AGGREGATE")
        self.assertEqual((f.required_action, f.required_authority), (RequiredAction.APPROVAL, GC))
        self.assertNotIn("AG-UNLIMITED", rule_ids(result))  # REC-13
        self.assertTrue(result.final_approval_authority_determined)
        self.assertIs(result.quantification[0].status, QuantificationStatus.UNBOUNDED)

    def test_per_claim_undetermined_ceiling(self):
        ours = limitation(cap_structure=CapStructure.PER_CLAIM,
                          aggregate_ceiling_status=AggregateCeilingStatus.UNDETERMINED)
        result = self._eval(ours)
        f = finding(result, "AG-PER-CLAIM-CEILING-UNDETERMINED")
        self.assertEqual((f.required_action, f.required_authority),
                         (RequiredAction.INTERPRETATION, CLC))
        self.assertIs(result.quantification[0].status, QuantificationStatus.INDETERMINATE)

    def test_per_claim_with_ceiling_present_is_unsupported(self):
        ours = limitation(cap_structure=CapStructure.PER_CLAIM,
                          aggregate_ceiling_status=AggregateCeilingStatus.PRESENT)
        self.assertIn("AG-UNSUPPORTED-STRUCTURE", rule_ids(self._eval(ours)))

    def test_combined_structure_is_unsupported(self):
        ours = LiabilityLimitation(
            liable_party=O, liability_category=LiabilityCategory.GENERAL,
            assessment_status=AssessmentStatus.DETERMINATE, cap_structure=CapStructure.COMBINED,
            contractual_language="$100,000 per claim and $1,000,000 in the aggregate",
            evidence=(evidence("X", "Section 9.1", "synthetic"),))
        result = self._eval(ours)
        self.assertEqual(rule_ids(result)[0], "AG-UNSUPPORTED-STRUCTURE")
        self.assertIs(result.quantification[0].status, QuantificationStatus.INDETERMINATE)
        self.assertIsNone(result.quantification[0].aggregate_ceiling_amount)

    def test_other_calculation_method_is_unsupported(self):
        ours = LiabilityLimitation(
            liable_party=O, liability_category=LiabilityCategory.GENERAL,
            assessment_status=AssessmentStatus.DETERMINATE,
            calculation_method=CapCalculationMethod.OTHER,
            contractual_language="the greater of $250,000 or 6 months of fees",
            evidence=(evidence("X", "Section 9.1", "synthetic"),))
        result = self._eval(ours)
        self.assertIn("AG-UNSUPPORTED-STRUCTURE", rule_ids(result))
        self.assertIn("MU-INCOMPARABLE", rule_ids(result))

    def test_higher_independent_requirement_preserved(self):
        # Fixed-dollar review (Commercial) does not lower an independent GC requirement.
        result = evaluate(assessment("X", fixed("X", O, "500000"), unlimited("X", C)))
        self.assertIn("AG-FIXED-AMOUNT", rule_ids(result))
        self.assertIs(result.minimum_established_approval_authority, CLC)  # from MU-02
        self.assertIs(result.minimum_required_review_authority, CLC)  # from REC-08
        result = evaluate(assessment("X", unlimited("X", O), fixed("X", C, "500000")))
        self.assertIs(result.minimum_established_approval_authority, GC)
        self.assertIn("MU-OUR-UNLIMITED", rule_ids(result))


class MutualityComparison(unittest.TestCase):

    def test_matching_numbers_with_different_basis_are_not_mutual(self):
        result = evaluate(assessment("X", standard("X", O, 12),
                                     limitation(C, fee_basis=FeeBasis.PAID)))
        self.assertIs(result.mutuality_classification, MutualityClassification.INDETERMINATE)
        self.assertIn("MU-INCOMPARABLE", rule_ids(result))

    def test_fixed_and_fee_based_are_not_equated(self):
        result = evaluate(assessment("X", standard("X", O, 12), fixed("X", C, "500000")))
        self.assertIn("MU-INCOMPARABLE", rule_ids(result))

    def test_fixed_amounts_in_same_currency_are_compared(self):
        ours, cust = fixed("X", O, "500000"), dataclasses.replace(fixed("X", O, "750000"),
                                                                  liable_party=C)
        result = evaluate(assessment("X", ours, cust))
        self.assertIs(result.mutuality_classification,
                      MutualityClassification.ASYMMETRIC_FAVORING_OUR_COMPANY)

    def test_both_unlimited_is_mutual_but_aggregate_still_requires_gc(self):
        result = evaluate(assessment("X", unlimited("X", O), unlimited("X", C)))
        self.assertEqual(rule_ids(result), ["AG-UNLIMITED", "MU-MUTUAL"])
        self.assertIs(result.minimum_established_approval_authority, GC)


class EvidenceAndUncertainty(unittest.TestCase):

    def test_missing_evidence_requests_additional_evidence(self):
        ours = LiabilityLimitation(
            liable_party=O, liability_category=LiabilityCategory.GENERAL,
            assessment_status=AssessmentStatus.INDETERMINATE,
            assessment_reason="Liability section not supplied.",
            evidence_unavailable_reason="Pages 7-9 missing from synthetic input.")
        result = evaluate(assessment("X", ours, standard("X", C, 12)))
        f = finding(result, "EV-EVIDENCE-UNAVAILABLE")
        self.assertIs(f.required_action, RequiredAction.ADDITIONAL_EVIDENCE)
        self.assertIsNone(f.required_authority)
        self.assertIs(result.execution_clearance, ExecutionClearance.BLOCKED)
        self.assertTrue(any("Additional contractual evidence" in d.description
                            for d in result.outstanding_dependencies))

    def test_conflicting_evidence_withholds_determination(self):
        ours = LiabilityLimitation(
            liable_party=O, liability_category=LiabilityCategory.GENERAL,
            assessment_status=AssessmentStatus.CONFLICTING_EVIDENCE,
            assessment_reason="Section 9.1 says 12 months; Section 14.3 says 24 months.",
            evidence=(evidence("X", "Section 9.1", "12 months"),
                      evidence("X", "Section 14.3", "24 months")))
        result = evaluate(assessment("X", ours, standard("X", C, 12)))
        self.assertEqual(rule_ids(result), ["AG-CONFLICTING-EVIDENCE", "MU-CONFLICTING-EVIDENCE"])
        self.assertIn("EV-05", finding(result, "AG-CONFLICTING-EVIDENCE").requirement_ids)
        self.assertFalse(any(r.startswith("AG-STD") for r in rule_ids(result)))
        self.assertIs(result.quantification[0].status, QuantificationStatus.INDETERMINATE)
        self.assertEqual(len(finding(result, "AG-CONFLICTING-EVIDENCE").evidence), 2)

    def test_customer_conflict_affects_mutuality_only(self):
        cust = LiabilityLimitation(
            liable_party=C, liability_category=LiabilityCategory.GENERAL,
            assessment_status=AssessmentStatus.CONFLICTING_EVIDENCE,
            assessment_reason="Two customer caps stated.",
            evidence=(evidence("X", "Section 9.2", "synthetic"),))
        result = evaluate(assessment("X", standard("X", O, 18), cust))
        self.assertEqual(rule_ids(result), ["AG-STD-02", "MU-CONFLICTING-EVIDENCE"])


class Quantification(unittest.TestCase):

    def test_fixed_aggregate_amount_is_quantified(self):
        q = evaluate(acceptance_scenarios()["T11"]).quantification[0]
        self.assertEqual((q.status, q.aggregate_ceiling_amount, q.currency),
                         (QuantificationStatus.QUANTIFIED, Decimal("500000"), "USD"))

    def test_known_fee_period_is_not_a_quantified_ceiling(self):
        q = evaluate(acceptance_scenarios()["T01"]).quantification[0]
        self.assertIs(q.status, QuantificationStatus.NOT_YET_QUANTIFIED)
        self.assertIsNone(q.aggregate_ceiling_amount)
        self.assertIn("REC-25", q.reason)
        self.assertIn("annual contract value is not substituted", q.reason)

    def test_unlimited_is_unbounded(self):
        q = evaluate(acceptance_scenarios()["T09"]).quantification[0]
        self.assertIs(q.status, QuantificationStatus.UNBOUNDED)

    def test_per_claim_amount_is_not_an_aggregate_ceiling(self):
        per_claim_fixed = dataclasses.replace(
            fixed("X", O, "100000"), cap_structure=CapStructure.PER_CLAIM,
            aggregate_ceiling_status=AggregateCeilingStatus.UNDETERMINED)
        result = evaluate(assessment("X", per_claim_fixed, standard("X", C, 12)))
        q = result.quantification[0]
        self.assertIsNot(q.status, QuantificationStatus.QUANTIFIED)
        self.assertIsNone(q.aggregate_ceiling_amount)
        self.assertIn("AG-FIXED-AMOUNT", rule_ids(result))
        self.assertIn("AG-PER-CLAIM-CEILING-UNDETERMINED", rule_ids(result))

    def test_one_quantification_per_party(self):
        result = evaluate(acceptance_scenarios()["T07"])
        self.assertEqual([q.party for q in result.quantification], [O, C])


class HumanInterpretationReevaluation(unittest.TestCase):

    def test_h1_mutuality_interpretation_does_not_resolve_cap_uncertainty(self):
        before, after = interpretation_scenarios()["H1"]
        r0, r1 = evaluate(before), evaluate(after)
        self.assertIs(r0.mutuality_classification, MutualityClassification.INDETERMINATE)
        self.assertIs(r1.mutuality_classification, MutualityClassification.MUTUAL)
        self.assertIs(finding(r1, "MU-INDETERMINATE").resolution_status, ResolutionStatus.RESOLVED)
        self.assertIs(finding(r1, "AG-INDETERMINATE").resolution_status, ResolutionStatus.OPEN)
        self.assertIs(r1.execution_clearance, ExecutionClearance.BLOCKED)
        self.assertFalse(r1.final_approval_authority_determined)

    def test_h2_two_interpretations_then_reevaluation(self):
        before, after = interpretation_scenarios()["H2"]
        r0, r1 = evaluate(before), evaluate(after)
        self.assertIsNone(r0.minimum_established_approval_authority)
        self.assertFalse(r0.final_approval_authority_determined)
        self.assertEqual(rule_ids(r1), ["AG-PER-CLAIM-CEILING-UNDETERMINED",
                                        "AG-PER-CLAIM-NO-AGGREGATE",
                                        "MU-INCOMPARABLE", "MU-FAVORS-CUSTOMER"])
        # Interpretations resolve uncertainty but never satisfy the resulting approvals.
        self.assertIs(finding(r1, "AG-PER-CLAIM-NO-AGGREGATE").resolution_status,
                      ResolutionStatus.OPEN)
        self.assertIs(finding(r1, "MU-FAVORS-CUSTOMER").resolution_status, ResolutionStatus.OPEN)
        self.assertIs(r1.minimum_established_approval_authority, GC)
        self.assertTrue(r1.final_approval_authority_determined)
        self.assertIs(r1.execution_clearance, ExecutionClearance.BLOCKED)
        self.assertIs(r1.quantification[0].status, QuantificationStatus.UNBOUNDED)

    def test_original_assessment_and_rationale_preserved(self):
        before, after = interpretation_scenarios()["H2"]
        snapshot = dataclasses.replace(after)
        result = evaluate(after)
        self.assertEqual(after, snapshot)
        self.assertIs(after.our_company_limitation.aggregate_ceiling_status,
                      AggregateCeilingStatus.UNDETERMINED)
        resolved = finding(result, "AG-PER-CLAIM-CEILING-UNDETERMINED")
        self.assertIn("HCI-H2-01", resolved.rationale)
        self.assertIn("Section 9.5 confirms", resolved.rationale)
        self.assertIn("not approval", resolved.rationale)


class InterpretationApplicability(unittest.TestCase):

    def _hci(self, **overrides) -> HumanConfirmedInterpretation:
        values = dict(interpretation_id="HCI-X", subject=InterpretationSubject.MUTUALITY,
                      classification=MutualityClassification.MUTUAL,
                      evidence=(evidence("X", "Section 9.1", "synthetic"),),
                      rationale="synthetic rationale", reviewer=reviewer())
        values.update(overrides)
        return HumanConfirmedInterpretation(**values)

    def _assert_not_applied(self, case: ContractAssessment, fragment: str):
        result = evaluate(case)
        f = finding(result, "HCI-NOT-APPLIED")
        self.assertIn(fragment, f.rationale)
        self.assertIs(f.resolution_status, ResolutionStatus.OPEN)
        self.assertIs(result.execution_clearance, ExecutionClearance.BLOCKED)
        return result

    def test_mutuality_interpretation_when_mutuality_is_determinable(self):
        case = assessment("X", standard("X", O, 12), standard("X", C, 12), (self._hci(),))
        result = self._assert_not_applied(case, "determinable")
        self.assertIs(result.mutuality_classification, MutualityClassification.MUTUAL)
        self.assertIs(finding(result, "MU-MUTUAL").resolution_status,
                      ResolutionStatus.NO_ACTION_REQUIRED)

    def test_interpretation_citing_another_document(self):
        foreign = dataclasses.replace(evidence("X", "Section 1", "synthetic"),
                                      document_id="SYN-OTHER")
        case = assessment("X", indeterminate("X", O), standard("X", C, 12),
                          (self._hci(evidence=(foreign,)),))
        result = self._assert_not_applied(case, "outside the assessed document")
        self.assertIs(result.mutuality_classification, MutualityClassification.INDETERMINATE)

    def test_interpretation_citing_another_version(self):
        other_version = dataclasses.replace(evidence("X", "Section 1", "s"), document_version="v2")
        case = assessment("X", indeterminate("X", O), standard("X", C, 12),
                          (self._hci(evidence=(other_version,)),))
        self._assert_not_applied(case, "outside the assessed document")

    def test_interpretation_that_leaves_mutuality_indeterminate(self):
        case = assessment("X", indeterminate("X", O), standard("X", C, 12),
                          (self._hci(classification=MutualityClassification.INDETERMINATE),))
        result = self._assert_not_applied(case, "leaves mutuality indeterminate")
        self.assertIs(finding(result, "MU-INDETERMINATE").resolution_status, ResolutionStatus.OPEN)

    def test_ceiling_interpretation_for_party_without_per_claim_cap(self):
        case = assessment("X", standard("X", O, 12), standard("X", C, 12),
                          (self._hci(subject=InterpretationSubject.AGGREGATE_CEILING, party=O,
                                     classification=AggregateCeilingStatus.CONFIRMED_ABSENT),))
        self._assert_not_applied(case, "no per-claim cap")

    def test_ceiling_interpretation_that_leaves_ceiling_undetermined(self):
        ours = limitation(cap_structure=CapStructure.PER_CLAIM,
                          aggregate_ceiling_status=AggregateCeilingStatus.UNDETERMINED)
        case = assessment("X", ours, standard("X", C, 12),
                          (self._hci(subject=InterpretationSubject.AGGREGATE_CEILING, party=O,
                                     classification=AggregateCeilingStatus.UNDETERMINED),))
        self._assert_not_applied(case, "leaves the aggregate ceiling undetermined")

    def test_authority_check(self):
        for authority in (CLC, SLC, GC):
            self.assertTrue(interpretation_authorized(authority))
        self.assertFalse(interpretation_authorized(CLC, required=SLC))
        self.assertTrue(interpretation_authorized(GC, required=SLC))

    def test_interpretation_by_any_authority_never_satisfies_approval(self):
        before, after = interpretation_scenarios()["H2"]
        gc_after = dataclasses.replace(after, human_interpretations=tuple(
            dataclasses.replace(h, reviewer=reviewer(GC)) for h in after.human_interpretations))
        result = evaluate(gc_after)
        self.assertTrue(all(f.resolution_status is not ResolutionStatus.RESOLVED
                            for f in result.findings if f.required_action is RequiredAction.APPROVAL))
        self.assertIs(result.execution_clearance, ExecutionClearance.BLOCKED)


def _all_cases() -> list[ContractAssessment]:
    cases = list(acceptance_scenarios().values())
    for before, after in interpretation_scenarios().values():
        cases += [before, after]
    cases += [mutual(m) for m in ("0", "11", "12", "13", "18", "19", "24", "25")]
    return cases


class InvariantsAndDeterminism(unittest.TestCase):

    def test_execution_clearance_invariant(self):
        for case in _all_cases():
            result = evaluate(case)
            with self.subTest(case=case.assessment_id):
                blocked = result.execution_clearance is ExecutionClearance.BLOCKED
                self.assertEqual(blocked, bool(open_findings(result)))
                self.assertEqual(blocked, bool(result.outstanding_dependencies))
                self.assertIs(result.negotiation_status, NegotiationStatus.MAY_CONTINUE)

    def test_only_t01_and_t02_unblocked_among_acceptance_scenarios(self):
        unblocked = [sid for sid, case in acceptance_scenarios().items()
                     if evaluate(case).execution_clearance
                     is ExecutionClearance.NOT_BLOCKED_BY_THIS_REVIEW]
        self.assertEqual(unblocked, ["T01", "T02"])

    def test_no_approval_is_ever_granted(self):
        for case in _all_cases():
            for f in evaluate(case).findings:
                if f.required_action is RequiredAction.APPROVAL:
                    self.assertIs(f.resolution_status, ResolutionStatus.OPEN)

    def test_every_finding_cites_registered_requirements(self):
        for case in _all_cases():
            for f in evaluate(case).findings:
                for rid in f.requirement_ids:
                    self.assertTrue(is_registered(rid), f"{f.rule_id}: {rid}")

    def test_every_finding_has_evidence_or_documented_absence(self):
        for case in _all_cases():
            for f in evaluate(case).findings:
                if not f.evidence:
                    self.assertEqual(f.rule_id, "EV-EVIDENCE-UNAVAILABLE")

    def test_repeated_identical_inputs_give_identical_outputs(self):
        for builder in (acceptance_scenarios, ):
            first = {k: evaluate(v) for k, v in builder().items()}
            second = {k: evaluate(v) for k, v in builder().items()}
            self.assertEqual(first, second)
        case = interpretation_scenarios()["H2"][1]
        self.assertEqual(evaluate(case), evaluate(case))

    def test_rejects_non_assessment_input(self):
        with self.assertRaises(TypeError):
            evaluate({"assessment_id": "X"})  # type: ignore[arg-type]


class AcceptanceCorrections(unittest.TestCase):
    """Regression tests for the V0.1 final acceptance corrections."""

    def test_t11_review_is_not_a_risk_approval(self):
        result = evaluate(acceptance_scenarios()["T11"])
        self.assertIs(result.initial_routing_authority, CLC)
        self.assertIsNone(result.minimum_established_approval_authority)
        self.assertIs(result.minimum_required_review_authority, CLC)
        self.assertFalse(result.final_approval_authority_determined)
        self.assertIs(result.negotiation_status, NegotiationStatus.MAY_CONTINUE)
        self.assertIs(result.execution_clearance, ExecutionClearance.BLOCKED)
        self.assertIs(finding(result, "AG-FIXED-AMOUNT").required_action, RequiredAction.LEGAL_REVIEW)
        self.assertIs(finding(result, "MU-INCOMPARABLE").required_action,
                      RequiredAction.INTERPRETATION)

    def test_original_t11_expectation_is_preserved_not_overwritten(self):
        original = EXPECTED_OUTCOMES["T11"]
        self.assertEqual(original.expected_approval,
                         "Commercial minimum; final authority undetermined")
        self.assertIs(original.minimum_authority, CLC)
        # Under the correction the literal original field no longer matches; this is reported.
        self.assertFalse(matches_original("T11", evaluate(acceptance_scenarios()["T11"])))

    def test_review_alone_establishes_no_risk_approval(self):
        ours, cust = fixed("X", O, "500000"), dataclasses.replace(fixed("X", O, "500000"),
                                                                  liable_party=C)
        result = evaluate(assessment("X", ours, cust))
        self.assertEqual(rule_ids(result), ["AG-FIXED-AMOUNT", "MU-MUTUAL"])
        self.assertIsNone(result.minimum_established_approval_authority)
        self.assertIs(result.minimum_required_review_authority, CLC)
        self.assertIs(result.execution_clearance, ExecutionClearance.BLOCKED)

    def test_independent_risk_approvals_unaffected(self):
        for sid in ("T03", "T04", "T05", "T06", "T07", "T08", "T09", "T10"):
            with self.subTest(scenario=sid):
                result = evaluate(acceptance_scenarios()[sid])
                self.assertIs(result.minimum_established_approval_authority,
                              EXPECTED_OUTCOMES[sid].minimum_authority)
                self.assertIsNone(result.minimum_required_review_authority)

    def test_consolidated_approval_dependency(self):
        result = evaluate(acceptance_scenarios()["T07"])
        approvals = [d for d in result.outstanding_dependencies
                     if d.description.startswith("Risk approval")]
        self.assertEqual(len(approvals), 1)
        self.assertEqual(approvals[0].finding_ids, ("T07-F01", "T07-F02"))
        self.assertIn("Senior Legal Counsel may approve all listed findings",
                      approvals[0].description)
        self.assertIn("explicitly included", approvals[0].description)
        self.assertIn("Routing is not approval", approvals[0].description)

    def test_review_result_records_input_document_and_version(self):
        case = acceptance_scenarios()["T03"]
        result = evaluate(case)
        self.assertEqual((result.assessment_id, result.document_id, result.document_version),
                         ("T03", "SYN-MSA-T03", "v1"))
        self.assertTrue(result.policy_version)

    def test_reconciled_decisions_are_cited_as_sources(self):
        per_claim = limitation(cap_structure=CapStructure.PER_CLAIM,
                               aggregate_ceiling_status=AggregateCeilingStatus.CONFIRMED_ABSENT)
        f = finding(evaluate(assessment("X", per_claim, standard("X", C, 12))),
                    "AG-PER-CLAIM-NO-AGGREGATE")
        self.assertEqual(f.reconciliation_ids, ("REC-11", "REC-13"))
        self.assertIn("UP-01", f.requirement_ids)
        t11 = evaluate(acceptance_scenarios()["T11"])
        self.assertEqual(finding(t11, "AG-FIXED-AMOUNT").reconciliation_ids, ("REC-08",))
        self.assertEqual(finding(t11, "MU-INCOMPARABLE").reconciliation_ids[0], "REC-06")

    def test_baseline_only_rules_cite_no_reconciliation(self):
        result = evaluate(mutual("0"))
        self.assertEqual(finding(result, "AG-ZERO-MONTHS").reconciliation_ids, ())

    def test_every_reconciliation_reference_is_registered(self):
        for case in _all_cases():
            for f in evaluate(case).findings:
                for rec in f.reconciliation_ids:
                    self.assertTrue(is_reconciled_decision(rec), f"{f.rule_id}: {rec}")

    def test_party_wording(self):
        cust = LiabilityLimitation(
            liable_party=C, liability_category=LiabilityCategory.GENERAL,
            assessment_status=AssessmentStatus.CONFLICTING_EVIDENCE,
            assessment_reason="Two customer caps stated.",
            evidence=(evidence("X", "Section 9.2", "synthetic"),))
        result = evaluate(assessment("X", standard("X", O, 12), cust))
        rationale = finding(result, "MU-CONFLICTING-EVIDENCE").rationale
        self.assertTrue(rationale.startswith("The customer's limitation has conflicting evidence"))
        self.assertNotIn("our company limitation", " ".join(f.rationale for f in result.findings))

    def test_demonstration_output(self):
        import contextlib
        import io
        from src import demo
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            exit_code = demo.main()
        out = buffer.getvalue()
        self.assertEqual(exit_code, 0)
        self.assertIn("not blocked by this review", out)
        self.assertNotRegex(out, r"\bclear\b")
        self.assertNotIn("The our company", out)
        self.assertIn("Evidence: SYN-MSA-T01 v1 Section 9.1", out)
        self.assertIn("not_yet_quantified - Fee-based cap", out)
        self.assertIn("Owner-approved clarification (2026-12-11", out)


if __name__ == "__main__":
    unittest.main()
