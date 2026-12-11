"""Structural tests for src/models.py (Increment 1A).

These are software structure tests: they check that the data model can represent
the required situations and rejects malformed input. They are NOT legal policy
accuracy tests, and they make no claim about how any case should be routed.
All contract data is synthetic.
"""

import dataclasses
import unittest
from decimal import Decimal

from src.models import (
    AggregateCeilingStatus,
    AssessmentStatus,
    CapCalculationMethod,
    CapStructure,
    ContractAssessment,
    ContractType,
    EvidenceReference,
    ExecutionClearance,
    FeeBasis,
    HumanConfirmedInterpretation,
    InterpretationSubject,
    LegalAuthority,
    LiabilityCategory,
    LiabilityLimitation,
    MutualityClassification,
    NegotiationStatus,
    OutstandingDependency,
    Party,
    PartyQuantification,
    PolicyFinding,
    QuantificationStatus,
    ReferenceEvent,
    ReferencePeriod,
    RequiredAction,
    ReviewResult,
    SimulatedReviewer,
    StructuralValidationError,
)

DOC_ID = "SYN-MSA-001"
DOC_VERSION = "v1"


def evidence(locator: str = "Section 9.1", text: str = "synthetic clause text") -> EvidenceReference:
    return EvidenceReference(document_id=DOC_ID, document_version=DOC_VERSION,
                             locator=locator, quoted_text=text)


def standard_cap(party: Party, months: str) -> LiabilityLimitation:
    """A fee-based aggregate cap in the standard REC-21 form."""
    return LiabilityLimitation(
        liable_party=party,
        liability_category=LiabilityCategory.GENERAL,
        assessment_status=AssessmentStatus.DETERMINATE,
        cap_structure=CapStructure.AGGREGATE,
        calculation_method=CapCalculationMethod.FEE_BASED,
        fee_period_months=Decimal(months),
        fee_basis=FeeBasis.PAID_OR_PAYABLE,
        reference_period=ReferencePeriod.MONTHS_PRECEDING_REFERENCE_EVENT,
        reference_event=ReferenceEvent.EVENT_GIVING_RISE_TO_CLAIM,
        evidence=(evidence(),),
    )


def indeterminate_cap(party: Party = Party.OUR_COMPANY,
                      ev: tuple = None) -> LiabilityLimitation:  # type: ignore[assignment]
    return LiabilityLimitation(
        liable_party=party,
        liability_category=LiabilityCategory.GENERAL,
        assessment_status=AssessmentStatus.INDETERMINATE,
        assessment_reason="Exception in Section 9.4 may apply only to Provider.",
        evidence=ev if ev is not None else (evidence("Section 9.4"),),
    )


def reviewer(authority: LegalAuthority = LegalAuthority.COMMERCIAL_LEGAL_COUNSEL) -> SimulatedReviewer:
    return SimulatedReviewer(reviewer_id="SIM-REVIEWER-1", authority=authority)


def interpretation(interpretation_id: str = "HCI-001", **overrides) -> HumanConfirmedInterpretation:
    values = dict(
        interpretation_id=interpretation_id,
        subject=InterpretationSubject.MUTUALITY,
        classification=MutualityClassification.ASYMMETRIC_FAVORING_CUSTOMER,
        evidence=(evidence("Section 9.4"),),
        rationale="Section 9.4 exception applies to Provider only.",
        reviewer=reviewer(),
    )
    values.update(overrides)
    return HumanConfirmedInterpretation(**values)


def assessment(ours: LiabilityLimitation, customer: LiabilityLimitation,
               **kwargs) -> ContractAssessment:
    return ContractAssessment(
        assessment_id="A-001", document_id=DOC_ID, document_version=DOC_VERSION,
        contract_type=ContractType.MSA,
        our_company_limitation=ours, customer_limitation=customer, **kwargs,
    )


class InvalidInputAssertions(unittest.TestCase):
    def assertInvalid(self, build, fragment: str):
        """Malformed input must raise StructuralValidationError, never another exception."""
        with self.assertRaises(StructuralValidationError) as ctx:
            build()
        self.assertTrue(any(fragment in issue for issue in ctx.exception.issues),
                        f"expected an issue containing {fragment!r}, got {ctx.exception.issues}")


class RepresentableCases(unittest.TestCase):
    """Situations the model must be able to represent."""

    def test_mutual_standard_12_month_aggregate_caps(self):
        a = assessment(standard_cap(Party.OUR_COMPANY, "12"), standard_cap(Party.CUSTOMER, "12"))
        self.assertEqual(a.our_company_limitation.fee_period_months, Decimal("12"))
        self.assertEqual(a.customer_limitation.fee_period_months, Decimal("12"))
        self.assertEqual(a.human_interpretations, ())

    def test_asymmetric_18_and_6_month_aggregate_caps(self):
        a = assessment(standard_cap(Party.OUR_COMPANY, "18"), standard_cap(Party.CUSTOMER, "6"))
        self.assertEqual(a.our_company_limitation.fee_period_months, Decimal("18"))
        self.assertEqual(a.customer_limitation.fee_period_months, Decimal("6"))

    def test_fixed_500000_cap_with_customer_standard_cap(self):
        ours = LiabilityLimitation(
            liable_party=Party.OUR_COMPANY,
            liability_category=LiabilityCategory.GENERAL,
            assessment_status=AssessmentStatus.DETERMINATE,
            cap_structure=CapStructure.AGGREGATE,
            calculation_method=CapCalculationMethod.FIXED_AMOUNT,
            fixed_amount=Decimal("500000"),
            currency="USD",
            evidence=(evidence(),),
        )
        a = assessment(ours, standard_cap(Party.CUSTOMER, "12"))
        self.assertEqual(a.our_company_limitation.fixed_amount, Decimal("500000"))
        # No conversion into a fee period is performed (REC-08).
        self.assertIsNone(a.our_company_limitation.fee_period_months)

    def test_unlimited_liability(self):
        ours = LiabilityLimitation(
            liable_party=Party.OUR_COMPANY,
            liability_category=LiabilityCategory.GENERAL,
            assessment_status=AssessmentStatus.DETERMINATE,
            calculation_method=CapCalculationMethod.UNLIMITED,
            evidence=(evidence(text="Nothing limits Provider's liability."),),
        )
        a = assessment(ours, standard_cap(Party.CUSTOMER, "12"))
        self.assertIs(a.our_company_limitation.calculation_method, CapCalculationMethod.UNLIMITED)

    def test_indeterminate_contractual_language(self):
        a = assessment(indeterminate_cap(), standard_cap(Party.CUSTOMER, "12"))
        self.assertIs(a.our_company_limitation.assessment_status, AssessmentStatus.INDETERMINATE)
        self.assertIsNone(a.our_company_limitation.calculation_method)

    def test_indeterminate_with_explanation_of_unavailable_evidence(self):
        limitation = LiabilityLimitation(
            liable_party=Party.CUSTOMER,
            liability_category=LiabilityCategory.GENERAL,
            assessment_status=AssessmentStatus.INDETERMINATE,
            assessment_reason="Liability section not supplied.",
            evidence_unavailable_reason="Pages 7-9 missing from synthetic input.",
        )
        self.assertEqual(limitation.evidence, ())

    def test_conflicting_evidence(self):
        ours = LiabilityLimitation(
            liable_party=Party.OUR_COMPANY,
            liability_category=LiabilityCategory.GENERAL,
            assessment_status=AssessmentStatus.CONFLICTING_EVIDENCE,
            assessment_reason="Section 9.1 states 12 months; Section 14.3 states 24 months.",
            evidence=(evidence("Section 9.1"), evidence("Section 14.3")),
        )
        a = assessment(ours, standard_cap(Party.CUSTOMER, "12"))
        self.assertEqual(len(a.our_company_limitation.evidence), 2)

    def test_per_claim_cap_with_unknown_aggregate_ceiling(self):
        ours = dataclasses.replace(
            standard_cap(Party.OUR_COMPANY, "12"),
            cap_structure=CapStructure.PER_CLAIM,
            aggregate_ceiling_status=AggregateCeilingStatus.UNDETERMINED,
        )
        a = assessment(ours, standard_cap(Party.CUSTOMER, "12"))
        self.assertIs(a.our_company_limitation.aggregate_ceiling_status,
                      AggregateCeilingStatus.UNDETERMINED)

    def test_entire_contract_term_cap_without_month_count_or_reference_event(self):
        ours = LiabilityLimitation(
            liable_party=Party.OUR_COMPANY,
            liability_category=LiabilityCategory.GENERAL,
            assessment_status=AssessmentStatus.DETERMINATE,
            cap_structure=CapStructure.AGGREGATE,
            calculation_method=CapCalculationMethod.FEE_BASED,
            fee_basis=FeeBasis.PAID_OR_PAYABLE,
            reference_period=ReferencePeriod.ENTIRE_CONTRACT_TERM,
            evidence=(evidence(text="fees paid or payable over the term of this Agreement"),),
        )
        self.assertIsNone(ours.fee_period_months)
        self.assertIsNone(ours.reference_event)

    def test_combined_cap_with_preserved_language(self):
        ours = LiabilityLimitation(
            liable_party=Party.OUR_COMPANY,
            liability_category=LiabilityCategory.GENERAL,
            assessment_status=AssessmentStatus.DETERMINATE,
            cap_structure=CapStructure.COMBINED,
            contractual_language=("$100,000 per claim and fees paid in the prior "
                                  "12 months in the aggregate"),
            evidence=(evidence(),),
        )
        self.assertIsNone(ours.fixed_amount)
        self.assertIsNone(ours.fee_period_months)

    def test_understood_but_unsupported_calculation_method(self):
        ours = LiabilityLimitation(
            liable_party=Party.OUR_COMPANY,
            liability_category=LiabilityCategory.GENERAL,
            assessment_status=AssessmentStatus.DETERMINATE,
            calculation_method=CapCalculationMethod.OTHER,
            contractual_language="the greater of $250,000 or fees paid in the prior 6 months",
            evidence=(evidence(),),
        )
        a = assessment(ours, standard_cap(Party.CUSTOMER, "12"))
        self.assertIn("greater of", a.our_company_limitation.contractual_language)

    def test_alternative_fee_basis_preserves_language(self):
        ours = dataclasses.replace(
            standard_cap(Party.OUR_COMPANY, "12"),
            fee_basis=FeeBasis.OTHER,
            contractual_language="fees invoiced (whether or not paid) in the prior 12 months",
        )
        self.assertIs(ours.fee_basis, FeeBasis.OTHER)

    def test_zero_fee_period_is_structurally_valid(self):
        # Zero is nonnegative; its policy treatment is intentionally undefined here.
        self.assertEqual(standard_cap(Party.CUSTOMER, "0").fee_period_months, Decimal("0"))


class HumanInterpretations(InvalidInputAssertions):

    def test_mutuality_interpretation_preserves_original_assessment(self):
        original = indeterminate_cap()
        a = assessment(original, standard_cap(Party.CUSTOMER, "12"),
                       human_interpretations=(interpretation(),))
        self.assertIs(a.our_company_limitation, original)
        self.assertIs(a.our_company_limitation.assessment_status, AssessmentStatus.INDETERMINATE)
        self.assertIs(a.human_interpretations[0].classification,
                      MutualityClassification.ASYMMETRIC_FAVORING_CUSTOMER)
        with self.assertRaises(dataclasses.FrozenInstanceError):
            a.our_company_limitation.assessment_status = AssessmentStatus.DETERMINATE  # type: ignore[misc]

    def test_interpretation_relies_on_existing_evidence(self):
        original = indeterminate_cap()
        existing = original.evidence[0]
        hci = interpretation(evidence=(existing,))
        a = assessment(original, standard_cap(Party.CUSTOMER, "12"),
                       human_interpretations=(hci,))
        self.assertIs(a.human_interpretations[0].evidence[0], existing)
        self.assertEqual(a.our_company_limitation.evidence, (existing,))

    def test_interpretation_introduces_additional_evidence_without_changing_original(self):
        original = indeterminate_cap()
        new = evidence("Section 1.4", "'Provider' means the supplying party.")
        hci = interpretation(evidence=(original.evidence[0], new))
        a = assessment(original, standard_cap(Party.CUSTOMER, "12"),
                       human_interpretations=(hci,))
        self.assertEqual(len(a.our_company_limitation.evidence), 1)
        self.assertEqual(len(a.human_interpretations[0].evidence), 2)

    def test_multiple_distinct_interpretations(self):
        per_claim = dataclasses.replace(
            standard_cap(Party.OUR_COMPANY, "12"), cap_structure=CapStructure.PER_CLAIM,
            aggregate_ceiling_status=AggregateCeilingStatus.UNDETERMINED)
        ceiling_ours = interpretation(
            "HCI-002", subject=InterpretationSubject.AGGREGATE_CEILING,
            classification=AggregateCeilingStatus.CONFIRMED_ABSENT, party=Party.OUR_COMPANY)
        ceiling_customer = interpretation(
            "HCI-003", subject=InterpretationSubject.AGGREGATE_CEILING,
            classification=AggregateCeilingStatus.PRESENT, party=Party.CUSTOMER)
        a = assessment(per_claim, standard_cap(Party.CUSTOMER, "12"),
                       human_interpretations=(interpretation(), ceiling_ours, ceiling_customer))
        self.assertEqual(len(a.human_interpretations), 3)
        # The original per-claim record still says the ceiling is undetermined.
        self.assertIs(a.our_company_limitation.aggregate_ceiling_status,
                      AggregateCeilingStatus.UNDETERMINED)

    def test_duplicate_interpretation_ids_rejected(self):
        ceiling = interpretation(subject=InterpretationSubject.AGGREGATE_CEILING,
                                 classification=AggregateCeilingStatus.PRESENT,
                                 party=Party.OUR_COMPANY)
        self.assertInvalid(lambda: assessment(
            indeterminate_cap(), standard_cap(Party.CUSTOMER, "12"),
            human_interpretations=(interpretation(), ceiling)), "interpretation_id")

    def test_contradictory_active_interpretations_rejected(self):
        other = interpretation("HCI-002", classification=MutualityClassification.MUTUAL)
        self.assertInvalid(lambda: assessment(
            indeterminate_cap(), standard_cap(Party.CUSTOMER, "12"),
            human_interpretations=(interpretation(), other)), "more than one active mutuality")

    def test_duplicate_active_interpretations_rejected(self):
        same = interpretation("HCI-002")
        self.assertInvalid(lambda: assessment(
            indeterminate_cap(), standard_cap(Party.CUSTOMER, "12"),
            human_interpretations=(interpretation(), same)), "more than one active mutuality")

    def test_interpretation_classification_must_match_subject(self):
        self.assertInvalid(lambda: interpretation(classification=AggregateCeilingStatus.PRESENT),
                           "classification for mutuality")

    def test_aggregate_ceiling_interpretation_requires_party(self):
        self.assertInvalid(lambda: interpretation(
            subject=InterpretationSubject.AGGREGATE_CEILING,
            classification=AggregateCeilingStatus.PRESENT), "party is required")

    def test_interpretation_requires_rationale_and_evidence(self):
        with self.assertRaises(StructuralValidationError) as ctx:
            interpretation(evidence=(), rationale="")
        self.assertEqual(len(ctx.exception.issues), 2)


class MalformedInputs(InvalidInputAssertions):
    """Invalid or contradictory structured inputs must be rejected."""

    def test_missing_assessment_identifier(self):
        self.assertInvalid(lambda: dataclasses.replace(
            assessment(standard_cap(Party.OUR_COMPANY, "12"), standard_cap(Party.CUSTOMER, "12")),
            assessment_id=" "), "assessment_id")

    def test_missing_document_identifier(self):
        self.assertInvalid(lambda: dataclasses.replace(
            assessment(standard_cap(Party.OUR_COMPANY, "12"), standard_cap(Party.CUSTOMER, "12")),
            document_id=""), "document_id")

    def test_party_mismatch(self):
        self.assertInvalid(lambda: assessment(standard_cap(Party.CUSTOMER, "12"),
                                              standard_cap(Party.CUSTOMER, "12")),
                           "our_company_limitation must have liable_party")

    def test_confidentiality_not_accepted_in_increment_1(self):
        conf = dataclasses.replace(standard_cap(Party.OUR_COMPANY, "12"),
                                   liability_category=LiabilityCategory.CONFIDENTIALITY)
        self.assertInvalid(lambda: assessment(conf, standard_cap(Party.CUSTOMER, "12")),
                           "general liability")

    def test_determinate_fee_based_missing_period(self):
        self.assertInvalid(lambda: dataclasses.replace(
            standard_cap(Party.OUR_COMPANY, "12"), fee_period_months=None), "fee_period_months")

    def test_determinate_fixed_amount_missing_currency(self):
        self.assertInvalid(lambda: LiabilityLimitation(
            liable_party=Party.OUR_COMPANY, liability_category=LiabilityCategory.GENERAL,
            assessment_status=AssessmentStatus.DETERMINATE, cap_structure=CapStructure.AGGREGATE,
            calculation_method=CapCalculationMethod.FIXED_AMOUNT,
            fixed_amount=Decimal("500000"), evidence=(evidence(),)), "currency")

    def test_fixed_amount_with_fee_attributes(self):
        self.assertInvalid(lambda: dataclasses.replace(
            standard_cap(Party.OUR_COMPANY, "12"),
            calculation_method=CapCalculationMethod.FIXED_AMOUNT,
            fixed_amount=Decimal("500000"), currency="USD"), "fee attributes must be omitted")

    def test_negative_amount(self):
        self.assertInvalid(lambda: standard_cap(Party.OUR_COMPANY, "-1"), "nonnegative")

    def test_float_instead_of_decimal(self):
        self.assertInvalid(lambda: dataclasses.replace(
            standard_cap(Party.OUR_COMPANY, "12"), fee_period_months=12.0), "Decimal")

    def test_non_finite_decimal(self):
        self.assertInvalid(lambda: standard_cap(Party.OUR_COMPANY, "Infinity"), "finite")

    def test_unlimited_with_calculation_attributes(self):
        self.assertInvalid(lambda: dataclasses.replace(
            standard_cap(Party.OUR_COMPANY, "12"),
            calculation_method=CapCalculationMethod.UNLIMITED), "not applicable to unlimited")

    def test_indeterminate_without_reason(self):
        self.assertInvalid(lambda: LiabilityLimitation(
            liable_party=Party.OUR_COMPANY, liability_category=LiabilityCategory.GENERAL,
            assessment_status=AssessmentStatus.INDETERMINATE, evidence=(evidence(),)),
            "assessment_reason")

    def test_conflicting_without_reason(self):
        self.assertInvalid(lambda: LiabilityLimitation(
            liable_party=Party.OUR_COMPANY, liability_category=LiabilityCategory.GENERAL,
            assessment_status=AssessmentStatus.CONFLICTING_EVIDENCE, evidence=(evidence(),)),
            "assessment_reason")

    def test_per_claim_without_aggregate_ceiling_status(self):
        self.assertInvalid(lambda: dataclasses.replace(
            standard_cap(Party.OUR_COMPANY, "12"), cap_structure=CapStructure.PER_CLAIM),
            "aggregate_ceiling_status is required")

    def test_aggregate_ceiling_status_on_aggregate_cap(self):
        self.assertInvalid(lambda: dataclasses.replace(
            standard_cap(Party.OUR_COMPANY, "12"),
            aggregate_ceiling_status=AggregateCeilingStatus.PRESENT),
            "applies only to per-claim")

    def test_other_without_original_language(self):
        self.assertInvalid(lambda: LiabilityLimitation(
            liable_party=Party.OUR_COMPANY, liability_category=LiabilityCategory.GENERAL,
            assessment_status=AssessmentStatus.DETERMINATE,
            calculation_method=CapCalculationMethod.OTHER, evidence=(evidence(),)),
            "contractual_language")

    def test_determinate_without_calculation_method(self):
        self.assertInvalid(lambda: LiabilityLimitation(
            liable_party=Party.OUR_COMPANY, liability_category=LiabilityCategory.GENERAL,
            assessment_status=AssessmentStatus.DETERMINATE, evidence=(evidence(),)),
            "calculation_method is required")

    def test_string_instead_of_enum(self):
        self.assertInvalid(lambda: dataclasses.replace(
            standard_cap(Party.OUR_COMPANY, "12"), liable_party="our_company"), "liable_party")

    def test_optional_text_field_wrong_type(self):
        self.assertInvalid(lambda: dataclasses.replace(
            indeterminate_cap(), assessment_reason=123), "assessment_reason")

    def test_optional_text_field_blank_when_supplied(self):
        self.assertInvalid(lambda: dataclasses.replace(
            standard_cap(Party.OUR_COMPANY, "12"), contractual_language="  "),
            "contractual_language")


class EvidenceRequirements(InvalidInputAssertions):

    def test_determinate_without_evidence(self):
        self.assertInvalid(lambda: dataclasses.replace(
            standard_cap(Party.OUR_COMPANY, "12"), evidence=()),
            "determinate assessment requires supporting contractual evidence")

    def test_determinate_with_only_unavailable_explanation(self):
        self.assertInvalid(lambda: dataclasses.replace(
            standard_cap(Party.OUR_COMPANY, "12"), evidence=(),
            evidence_unavailable_reason="Not supplied."),
            "determinate assessment requires supporting contractual evidence")

    def test_conflicting_without_evidence(self):
        self.assertInvalid(lambda: LiabilityLimitation(
            liable_party=Party.OUR_COMPANY, liability_category=LiabilityCategory.GENERAL,
            assessment_status=AssessmentStatus.CONFLICTING_EVIDENCE,
            assessment_reason="Two sections disagree.",
            evidence_unavailable_reason="Not supplied."),
            "conflicting_evidence assessment requires evidence")

    def test_indeterminate_without_evidence_or_explanation(self):
        self.assertInvalid(lambda: indeterminate_cap(ev=()), "evidence_unavailable_reason")


class CollectionTypes(InvalidInputAssertions):
    """Collections must be tuples of the right item type. Lists and None are rejected."""

    def test_evidence_as_list(self):
        self.assertInvalid(lambda: dataclasses.replace(
            standard_cap(Party.OUR_COMPANY, "12"), evidence=[evidence()]),
            "evidence must be a tuple")

    def test_evidence_as_none(self):
        self.assertInvalid(lambda: dataclasses.replace(
            standard_cap(Party.OUR_COMPANY, "12"), evidence=None), "evidence must be a tuple")

    def test_evidence_with_wrong_item_type(self):
        self.assertInvalid(lambda: dataclasses.replace(
            standard_cap(Party.OUR_COMPANY, "12"), evidence=("Section 9.1",)),
            "only EvidenceReference")

    def test_interpretation_evidence_as_list(self):
        self.assertInvalid(lambda: interpretation(evidence=[evidence()]),
                           "evidence must be a tuple")

    def test_human_interpretations_as_list(self):
        self.assertInvalid(lambda: assessment(
            indeterminate_cap(), standard_cap(Party.CUSTOMER, "12"),
            human_interpretations=[interpretation()]), "human_interpretations must be a tuple")

    def test_human_interpretations_as_none(self):
        self.assertInvalid(lambda: assessment(
            indeterminate_cap(), standard_cap(Party.CUSTOMER, "12"),
            human_interpretations=None), "human_interpretations must be a tuple")

    def test_human_interpretations_as_single_record(self):
        self.assertInvalid(lambda: assessment(
            indeterminate_cap(), standard_cap(Party.CUSTOMER, "12"),
            human_interpretations=interpretation()), "human_interpretations must be a tuple")

    def test_requirement_ids_as_string(self):
        self.assertInvalid(lambda: _finding(requirement_ids="AG-02"),
                           "requirement_ids must be a tuple")

    def test_requirement_ids_as_list(self):
        self.assertInvalid(lambda: _finding(requirement_ids=["AG-02"]),
                           "requirement_ids must be a tuple")

    def test_requirement_ids_with_non_string(self):
        self.assertInvalid(lambda: _finding(requirement_ids=(2,)), "only str")

    def test_finding_evidence_as_list(self):
        self.assertInvalid(lambda: _finding(evidence=[evidence()]), "evidence must be a tuple")

    def test_dependency_finding_ids_as_list(self):
        self.assertInvalid(lambda: OutstandingDependency(description="d", finding_ids=["F-1"]),
                           "finding_ids must be a tuple")

    def test_review_result_findings_as_list(self):
        self.assertInvalid(lambda: _review_result(findings=[_finding()]),
                           "findings must be a tuple")

    def test_review_result_quantification_as_none(self):
        self.assertInvalid(lambda: _review_result(quantification=None),
                           "quantification must be a tuple")

    def test_review_result_dependencies_as_list(self):
        self.assertInvalid(lambda: _review_result(
            outstanding_dependencies=[OutstandingDependency(description="d")]),
            "outstanding_dependencies must be a tuple")


class CombinedCaps(InvalidInputAssertions):

    def _combined(self, **overrides) -> LiabilityLimitation:
        values = dict(
            liable_party=Party.OUR_COMPANY, liability_category=LiabilityCategory.GENERAL,
            assessment_status=AssessmentStatus.DETERMINATE, cap_structure=CapStructure.COMBINED,
            contractual_language="$100,000 per claim and $1,000,000 in the aggregate",
            evidence=(evidence(),),
        )
        values.update(overrides)
        return LiabilityLimitation(**values)

    def test_combined_without_language(self):
        self.assertInvalid(lambda: self._combined(contractual_language=None),
                           "required for a combined cap structure")

    def test_combined_with_single_fixed_amount(self):
        self.assertInvalid(lambda: self._combined(fixed_amount=Decimal("1000000"), currency="USD"),
                           "cannot be represented by a single set")

    def test_combined_with_fee_attributes(self):
        self.assertInvalid(lambda: self._combined(fee_period_months=Decimal("12")),
                           "cannot be represented by a single set")

    def test_combined_with_supported_calculation_method(self):
        self.assertInvalid(lambda: self._combined(
            calculation_method=CapCalculationMethod.FIXED_AMOUNT),
            "omitted or OTHER")

    def test_combined_with_other_method_accepted(self):
        self.assertIs(self._combined(calculation_method=CapCalculationMethod.OTHER).cap_structure,
                      CapStructure.COMBINED)


class Quantification(InvalidInputAssertions):

    def test_quantified_with_amount_and_currency(self):
        q = PartyQuantification(party=Party.OUR_COMPANY, status=QuantificationStatus.QUANTIFIED,
                                aggregate_ceiling_amount=Decimal("500000"), currency="USD")
        self.assertEqual(q.aggregate_ceiling_amount, Decimal("500000"))

    def test_quantified_without_amount(self):
        self.assertInvalid(lambda: PartyQuantification(
            party=Party.OUR_COMPANY, status=QuantificationStatus.QUANTIFIED, currency="USD"),
            "aggregate_ceiling_amount")

    def test_quantified_without_currency(self):
        self.assertInvalid(lambda: PartyQuantification(
            party=Party.OUR_COMPANY, status=QuantificationStatus.QUANTIFIED,
            aggregate_ceiling_amount=Decimal("1")), "currency")

    def test_quantified_amount_as_float(self):
        self.assertInvalid(lambda: PartyQuantification(
            party=Party.OUR_COMPANY, status=QuantificationStatus.QUANTIFIED,
            aggregate_ceiling_amount=500000.0, currency="USD"), "Decimal")

    def test_not_yet_quantified_with_reason(self):
        q = PartyQuantification(party=Party.CUSTOMER,
                                status=QuantificationStatus.NOT_YET_QUANTIFIED,
                                reason="12-month fee period known; fee amounts not evaluated (REC-25).")
        self.assertIsNone(q.aggregate_ceiling_amount)

    def test_not_yet_quantified_without_reason(self):
        self.assertInvalid(lambda: PartyQuantification(
            party=Party.CUSTOMER, status=QuantificationStatus.NOT_YET_QUANTIFIED), "reason")

    def test_indeterminate_without_reason(self):
        self.assertInvalid(lambda: PartyQuantification(
            party=Party.CUSTOMER, status=QuantificationStatus.INDETERMINATE), "reason")

    def test_unbounded_without_amount(self):
        q = PartyQuantification(party=Party.OUR_COMPANY, status=QuantificationStatus.UNBOUNDED)
        self.assertIs(q.status, QuantificationStatus.UNBOUNDED)

    def test_unbounded_with_amount(self):
        self.assertInvalid(lambda: PartyQuantification(
            party=Party.OUR_COMPANY, status=QuantificationStatus.UNBOUNDED,
            aggregate_ceiling_amount=Decimal("1"), currency="USD"), "must be omitted")

    def test_not_yet_quantified_with_amount(self):
        self.assertInvalid(lambda: PartyQuantification(
            party=Party.OUR_COMPANY, status=QuantificationStatus.NOT_YET_QUANTIFIED,
            reason="r", aggregate_ceiling_amount=Decimal("1")), "must be omitted")


def _finding(**overrides) -> PolicyFinding:
    values = dict(
        finding_id="F-1", requirement_ids=("AG-02",), rule_id="RULE-AG-THRESHOLD",
        description="Synthetic finding", required_action=RequiredAction.APPROVAL,
        required_authority=LegalAuthority.COMMERCIAL_LEGAL_COUNSEL,
        rationale="Structural test only",
    )
    values.update(overrides)
    return PolicyFinding(**values)


def _quantification() -> tuple[PartyQuantification, ...]:
    return tuple(PartyQuantification(party=p, status=QuantificationStatus.NOT_YET_QUANTIFIED,
                                     reason="Fee amounts not evaluated (REC-25).")
                 for p in Party)


def _review_result(**overrides) -> ReviewResult:
    values = dict(
        assessment_id="A-001", document_id=DOC_ID, document_version=DOC_VERSION,
        policy_version="SIM-POLICY-0.0",
        findings=(_finding(),),
        mutuality_classification=MutualityClassification.MUTUAL,
        quantification=_quantification(),
        initial_routing_authority=LegalAuthority.COMMERCIAL_LEGAL_COUNSEL,
        minimum_established_approval_authority=LegalAuthority.COMMERCIAL_LEGAL_COUNSEL,
        minimum_required_review_authority=None,
        final_approval_authority_determined=False,
        negotiation_status=NegotiationStatus.MAY_CONTINUE,
        execution_clearance=ExecutionClearance.BLOCKED,
        outstanding_dependencies=(OutstandingDependency(
            description="Approval outstanding", finding_ids=("F-1",)),),
    )
    values.update(overrides)
    return ReviewResult(**values)


class AcceptanceCorrections(InvalidInputAssertions):
    """V0.1 corrections: input version traceability, review authority, reconciliation refs."""

    def test_review_result_requires_document_identity(self):
        self.assertInvalid(lambda: _review_result(document_id=""), "document_id")
        self.assertInvalid(lambda: _review_result(document_version=None), "document_version")

    def test_review_result_review_authority_is_type_checked(self):
        self.assertInvalid(lambda: _review_result(minimum_required_review_authority="clc"),
                           "minimum_required_review_authority")

    def test_finding_reconciliation_ids_format(self):
        self.assertEqual(_finding(reconciliation_ids=("REC-08",)).reconciliation_ids, ("REC-08",))
        self.assertInvalid(lambda: _finding(reconciliation_ids=("AG-01",)), "REC-01")
        self.assertInvalid(lambda: _finding(reconciliation_ids=["REC-08"]),
                           "reconciliation_ids must be a tuple")


class OutputStructures(InvalidInputAssertions):
    """Output structures can be built and are structurally checked. No derivation is tested."""

    def test_interpretation_approval_and_evidence_actions_are_distinct(self):
        approval = _finding()
        interp = _finding(finding_id="F-2", requirement_ids=("MU-05",),
                          required_action=RequiredAction.INTERPRETATION)
        evidence_request = _finding(finding_id="F-3", requirement_ids=("EV-02",),
                                    required_action=RequiredAction.ADDITIONAL_EVIDENCE,
                                    required_authority=None)
        self.assertEqual(len({approval.required_action, interp.required_action,
                              evidence_request.required_action}), 3)

    def test_requirement_id_format_rejects_malformed_identifiers(self):
        for bad in ("REC-01", "ag-01", "AG-1", "AG-001", "AG01", "XX-01", ""):
            with self.subTest(bad=bad):
                self.assertInvalid(lambda: _finding(requirement_ids=(bad,)),
                                   "requirement identifier format")

    def test_requirement_id_format_only_does_not_verify_baseline_membership(self):
        # AG-99 is well-formed but is not one of the 72 baseline requirements.
        # Membership is a policy engine responsibility (PE-01), not checked here.
        self.assertEqual(_finding(requirement_ids=("AG-99",)).requirement_ids, ("AG-99",))

    def test_finding_rejects_approval_without_authority(self):
        self.assertInvalid(lambda: _finding(required_authority=None), "required_authority")

    def test_review_result_structure(self):
        result = _review_result()
        self.assertEqual(len(result.findings), 1)
        self.assertEqual(len(result.quantification), 2)

    def test_review_result_requires_one_quantification_per_party(self):
        self.assertInvalid(lambda: _review_result(quantification=_quantification()[:1]),
                           "exactly one entry for each party")

    def test_review_result_rejects_duplicate_finding_ids(self):
        self.assertInvalid(lambda: _review_result(findings=(_finding(), _finding())),
                           "finding_id values must be unique")


if __name__ == "__main__":
    unittest.main()
