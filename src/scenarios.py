"""Synthetic acceptance scenarios for Increment 1B (all data synthetic).

``EXPECTED_OUTCOMES`` transcribes the owner-approved expected outcomes (T01-T12),
established before implementation. They are recorded here separately from any
actual engine result and must not be edited to make tests pass. Owner-approved
clarifications of an original expectation are recorded separately in
``APPROVED_CLARIFICATIONS``; the original expectation is kept for history.

Standard calculation language and no additional exceptions are assumed unless
stated otherwise.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from src.models import (
    AggregateCeilingStatus,
    AssessmentStatus,
    CapCalculationMethod,
    CapStructure,
    ContractAssessment,
    ContractType,
    EvidenceReference,
    FeeBasis,
    HumanConfirmedInterpretation,
    InterpretationSubject,
    LegalAuthority,
    LiabilityCategory,
    LiabilityLimitation,
    MutualityClassification,
    Party,
    ReferenceEvent,
    ReferencePeriod,
    SimulatedReviewer,
)

DOCUMENT_VERSION = "v1"


def _doc_id(scenario_id: str) -> str:
    return f"SYN-MSA-{scenario_id}"


def evidence(scenario_id: str, locator: str, text: str) -> EvidenceReference:
    return EvidenceReference(document_id=_doc_id(scenario_id), document_version=DOCUMENT_VERSION,
                             locator=locator, quoted_text=text)


def standard(scenario_id: str, party: Party, months: str | int) -> LiabilityLimitation:
    who = "Provider" if party is Party.OUR_COMPANY else "Customer"
    return LiabilityLimitation(
        liable_party=party,
        liability_category=LiabilityCategory.GENERAL,
        assessment_status=AssessmentStatus.DETERMINATE,
        cap_structure=CapStructure.AGGREGATE,
        calculation_method=CapCalculationMethod.FEE_BASED,
        fee_period_months=Decimal(str(months)),
        fee_basis=FeeBasis.PAID_OR_PAYABLE,
        reference_period=ReferencePeriod.MONTHS_PRECEDING_REFERENCE_EVENT,
        reference_event=ReferenceEvent.EVENT_GIVING_RISE_TO_CLAIM,
        evidence=(evidence(scenario_id, "Section 9.1" if party is Party.OUR_COMPANY else "Section 9.2",
                           f"{who}'s aggregate liability shall not exceed the fees paid or payable "
                           f"in the {months} months immediately preceding the event giving rise "
                           "to the claim."),),
    )


def unlimited(scenario_id: str, party: Party) -> LiabilityLimitation:
    who = "Provider" if party is Party.OUR_COMPANY else "Customer"
    return LiabilityLimitation(
        liable_party=party,
        liability_category=LiabilityCategory.GENERAL,
        assessment_status=AssessmentStatus.DETERMINATE,
        calculation_method=CapCalculationMethod.UNLIMITED,
        evidence=(evidence(scenario_id, "Section 9.3" if party is Party.OUR_COMPANY else "Section 9.4",
                           f"Nothing in this Agreement limits {who}'s liability."),),
    )


def fixed(scenario_id: str, party: Party, amount: str) -> LiabilityLimitation:
    return LiabilityLimitation(
        liable_party=party,
        liability_category=LiabilityCategory.GENERAL,
        assessment_status=AssessmentStatus.DETERMINATE,
        cap_structure=CapStructure.AGGREGATE,
        calculation_method=CapCalculationMethod.FIXED_AMOUNT,
        fixed_amount=Decimal(amount),
        currency="USD",
        evidence=(evidence(scenario_id, "Section 9.1",
                           f"Provider's aggregate liability shall not exceed US${Decimal(amount):,}."),),
    )


def indeterminate(scenario_id: str, party: Party) -> LiabilityLimitation:
    return LiabilityLimitation(
        liable_party=party,
        liability_category=LiabilityCategory.GENERAL,
        assessment_status=AssessmentStatus.INDETERMINATE,
        assessment_reason=("Section 9.1 caps liability at 'the applicable fees' without "
                           "defining the period or basis."),
        evidence=(evidence(scenario_id, "Section 9.1",
                           "Provider's liability shall be limited to the applicable fees."),),
    )


def assessment(scenario_id: str, ours: LiabilityLimitation, customer: LiabilityLimitation,
               interpretations: tuple[HumanConfirmedInterpretation, ...] = ()) -> ContractAssessment:
    return ContractAssessment(
        assessment_id=scenario_id,
        document_id=_doc_id(scenario_id),
        document_version=DOCUMENT_VERSION,
        contract_type=ContractType.MSA,
        our_company_limitation=ours,
        customer_limitation=customer,
        human_interpretations=interpretations,
    )


# ---------------------------------------------------------------------------
# Owner-approved acceptance scenarios T01-T12
# ---------------------------------------------------------------------------

_O, _C = Party.OUR_COMPANY, Party.CUSTOMER
_CLC = LegalAuthority.COMMERCIAL_LEGAL_COUNSEL
_SLC = LegalAuthority.SENIOR_LEGAL_COUNSEL
_GC = LegalAuthority.GENERAL_COUNSEL


def acceptance_scenarios() -> dict[str, ContractAssessment]:
    return {
        "T01": assessment("T01", standard("T01", _O, 12), standard("T01", _C, 12)),
        "T02": assessment("T02", standard("T02", _O, 6), standard("T02", _C, 6)),
        "T03": assessment("T03", standard("T03", _O, 18), standard("T03", _C, 18)),
        "T04": assessment("T04", standard("T04", _O, 24), standard("T04", _C, 24)),
        "T05": assessment("T05", standard("T05", _O, 36), standard("T05", _C, 36)),
        "T06": assessment("T06", standard("T06", _O, 6), standard("T06", _C, 36)),
        "T07": assessment("T07", standard("T07", _O, 18), standard("T07", _C, 6)),
        "T08": assessment("T08", standard("T08", _O, 36), standard("T08", _C, 6)),
        "T09": assessment("T09", unlimited("T09", _O), standard("T09", _C, 12)),
        "T10": assessment("T10", standard("T10", _O, 12), unlimited("T10", _C)),
        "T11": assessment("T11", fixed("T11", _O, "500000"), standard("T11", _C, 12)),
        "T12": assessment("T12", indeterminate("T12", _O), standard("T12", _C, 12)),
    }


@dataclass(frozen=True)
class ExpectedOutcome:
    our_cap: str
    customer_cap: str
    expected_approval: str  # verbatim from the owner-approved table
    minimum_authority: LegalAuthority | None
    final_authority_determined: bool
    interpretation_required: bool
    no_execution_blockers: bool
    independent_requirements: tuple[str, ...] = ()  # findings that must be preserved separately


EXPECTED_OUTCOMES: dict[str, ExpectedOutcome] = {
    "T01": ExpectedOutcome("12 months", "12 months", "None", None, True, False, True),
    "T02": ExpectedOutcome("6 months", "6 months", "None", None, True, False, True),
    "T03": ExpectedOutcome("18 months", "18 months", "Commercial", _CLC, True, False, False),
    "T04": ExpectedOutcome("24 months", "24 months", "Senior", _SLC, True, False, False),
    "T05": ExpectedOutcome("36 months", "36 months", "GC", _GC, True, False, False),
    "T06": ExpectedOutcome("6 months", "36 months", "Commercial", _CLC, True, False, False),
    "T07": ExpectedOutcome("18 months", "6 months", "Senior", _SLC, True, False, False,
                           ("AG-02", "MU-03")),
    "T08": ExpectedOutcome("36 months", "6 months", "GC", _GC, True, False, False,
                           ("AG-04", "MU-03")),
    "T09": ExpectedOutcome("Unlimited", "12 months", "GC", _GC, True, False, False,
                           ("AG-05", "MU-04")),
    "T10": ExpectedOutcome("12 months", "Unlimited", "Commercial", _CLC, True, False, False),
    "T11": ExpectedOutcome("$500,000", "12 months",
                           "Commercial minimum; final authority undetermined",
                           _CLC, False, False, False),
    # Reading of "Interpretation required": no approval authority is yet established.
    "T12": ExpectedOutcome("Indeterminate", "12 months",
                           "Interpretation required; final authority undetermined",
                           None, False, True, False),
}
# All twelve scenarios permit continued negotiation.


@dataclass(frozen=True)
class ApprovedClarification:
    """An owner-approved clarification of an original expectation, recorded separately.

    It governs acceptance for its scenario, but the original expectation in
    EXPECTED_OUTCOMES is kept unchanged for history.
    """

    approved_on: str
    note: str
    revision_reason: str
    initial_routing: LegalAuthority | None
    minimum_risk_approval: LegalAuthority | None
    minimum_required_review: LegalAuthority | None
    final_authority_determined: bool
    no_execution_blockers: bool


# V0.1 acceptance correction 1 (2026-12-11): a mandatory legal review routes and blocks
# execution but does not by itself establish a mandatory risk approval. Proposed after
# implementation and approved by the project owner on 2026-12-11.
APPROVED_CLARIFICATIONS: dict[str, ApprovedClarification] = {
    "T11": ApprovedClarification(
        approved_on="2026-12-11",
        note=("'Commercial minimum' is a mandatory Commercial legal review and routing "
              "requirement, plus a mutuality interpretation; no risk approval is yet "
              "established."),
        revision_reason=("REC-08 requires Commercial Legal Counsel review of a fixed-dollar "
                         "cap. A mandatory legal review routes and blocks execution but does not "
                         "by itself establish a mandatory risk approval, so the original "
                         "'Commercial minimum' is reported as the minimum required review "
                         "authority, not the minimum risk approval authority."),
        initial_routing=_CLC,
        minimum_risk_approval=None,
        minimum_required_review=_CLC,
        final_authority_determined=False,
        no_execution_blockers=False,
    ),
}

# ---------------------------------------------------------------------------
# Human-confirmed interpretation demonstrations (not owner-approved acceptance cases)
# ---------------------------------------------------------------------------


def _reviewer() -> SimulatedReviewer:
    return SimulatedReviewer(reviewer_id="SIM-CLC-01", authority=_CLC)


def interpretation_scenarios() -> dict[str, tuple[ContractAssessment, ContractAssessment]]:
    """Each value is (before interpretation, after interpretation)."""
    # H1: T12 plus a mutuality interpretation. The unrelated cap uncertainty must remain.
    h1_before = assessment("H1", indeterminate("H1", _O), standard("H1", _C, 12))
    h1_interp = HumanConfirmedInterpretation(
        interpretation_id="HCI-H1-01",
        subject=InterpretationSubject.MUTUALITY,
        classification=MutualityClassification.MUTUAL,
        evidence=h1_before.our_company_limitation.evidence,  # relies on existing evidence
        rationale="Read with Section 9.2, both parties' caps use the same fee basis.",
        reviewer=_reviewer(),
    )
    h1_after = assessment("H1", h1_before.our_company_limitation,
                          h1_before.customer_limitation, (h1_interp,))

    # H2: our per-claim cap with an undetermined aggregate ceiling, then two interpretations.
    per_claim = LiabilityLimitation(
        liable_party=_O,
        liability_category=LiabilityCategory.GENERAL,
        assessment_status=AssessmentStatus.DETERMINATE,
        cap_structure=CapStructure.PER_CLAIM,
        calculation_method=CapCalculationMethod.FEE_BASED,
        fee_period_months=Decimal("12"),
        fee_basis=FeeBasis.PAID_OR_PAYABLE,
        reference_period=ReferencePeriod.MONTHS_PRECEDING_REFERENCE_EVENT,
        reference_event=ReferenceEvent.EVENT_GIVING_RISE_TO_CLAIM,
        aggregate_ceiling_status=AggregateCeilingStatus.UNDETERMINED,
        evidence=(evidence("H2", "Section 9.1",
                           "For each claim, Provider's liability shall not exceed the fees paid "
                           "or payable in the 12 months preceding the event giving rise to that "
                           "claim."),),
    )
    h2_before = assessment("H2", per_claim, standard("H2", _C, 12))
    new_evidence = evidence("H2", "Section 9.5",
                            "The limitations in Section 9.1 apply separately to each claim.")
    h2_interps = (
        HumanConfirmedInterpretation(
            interpretation_id="HCI-H2-01",
            subject=InterpretationSubject.AGGREGATE_CEILING,
            party=_O,
            classification=AggregateCeilingStatus.CONFIRMED_ABSENT,
            evidence=(per_claim.evidence[0], new_evidence),  # existing plus additional evidence
            rationale="Section 9.5 confirms there is no aggregate ceiling across claims.",
            reviewer=_reviewer(),
        ),
        HumanConfirmedInterpretation(
            interpretation_id="HCI-H2-02",
            subject=InterpretationSubject.MUTUALITY,
            classification=MutualityClassification.ASYMMETRIC_FAVORING_CUSTOMER,
            evidence=(new_evidence,),
            rationale="Our per-claim exposure repeats across claims; the customer's is "
                      "aggregate, so the allocation favors the customer.",
            reviewer=_reviewer(),
        ),
    )
    h2_after = assessment("H2", per_claim, h2_before.customer_limitation, h2_interps)
    return {"H1": (h1_before, h1_after), "H2": (h2_before, h2_after)}


# ---------------------------------------------------------------------------
# Comparison of actual results with expectations (results are never stored here)
# ---------------------------------------------------------------------------


def matches_original(scenario_id: str, result) -> bool:
    """Compare an actual ReviewResult with the original owner-approved expectation."""
    from src.models import ExecutionClearance, RequiredAction, ResolutionStatus
    e = EXPECTED_OUTCOMES[scenario_id]
    requirements = {rid for f in result.findings for rid in f.requirement_ids}
    open_interpretation = any(
        f.required_action is RequiredAction.INTERPRETATION
        and f.resolution_status is ResolutionStatus.OPEN for f in result.findings)
    return (result.minimum_established_approval_authority == e.minimum_authority
            and result.final_approval_authority_determined == e.final_authority_determined
            and (result.execution_clearance is ExecutionClearance.NOT_BLOCKED_BY_THIS_REVIEW)
            == e.no_execution_blockers
            and (open_interpretation or not e.interpretation_required)
            and set(e.independent_requirements) <= requirements)


def matches_clarification(scenario_id: str, result) -> bool:
    """Compare an actual ReviewResult with an approved clarification, if one exists."""
    from src.models import ExecutionClearance
    c = APPROVED_CLARIFICATIONS.get(scenario_id)
    return c is not None and (
        result.initial_routing_authority == c.initial_routing
        and result.minimum_established_approval_authority == c.minimum_risk_approval
        and result.minimum_required_review_authority == c.minimum_required_review
        and result.final_approval_authority_determined == c.final_authority_determined
        and (result.execution_clearance is ExecutionClearance.NOT_BLOCKED_BY_THIS_REVIEW)
        == c.no_execution_blockers)
