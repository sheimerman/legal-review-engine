"""Deterministic liability policy engine (Increment 1B, V0.1).

Evaluates a structured ``ContractAssessment`` against the simulated policy in
``src/policy.py`` and returns a ``ReviewResult``. Three layers are kept apart:

1. Interpretation resolution: which human-confirmed interpretations apply.
2. Individual policy evaluation: aggregate liability (our company only),
   mutuality, evidence and quantification, each producing its own findings.
3. Consolidation: routing, approval authority, negotiation status, execution
   clearance and outstanding dependencies.

The engine never modifies its input, never grants approval and never clears a
whole agreement. Routing a finding to an authority is not approval. All
outputs are simulated. No AI, retrieval or financial normalization is used.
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
    EvidenceReference,
    ExecutionClearance,
    FeeBasis,
    HumanConfirmedInterpretation,
    InterpretationSubject,
    LegalAuthority,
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
    ResolutionStatus,
    ReviewResult,
)
from src.policy import (
    AG_ABOVE_LAST_THRESHOLD,
    is_reconciled_decision,
    AG_THRESHOLDS,
    AUTHORITY_LABEL,
    AUTHORITY_RANK,
    INTERPRETATION_AUTHORITY,
    POLICY_VERSION,
    RULES,
    highest,
    is_registered,
)

_PARTY_LABEL = {Party.OUR_COMPANY: "our company", Party.CUSTOMER: "customer"}
_LIMITATION_OF = {Party.OUR_COMPANY: "our limitation", Party.CUSTOMER: "the customer's limitation"}
_UNCERTAINTY_ACTIONS = (RequiredAction.INTERPRETATION, RequiredAction.LEGAL_REVIEW,
                        RequiredAction.ADDITIONAL_EVIDENCE)

_InterpretationKey = tuple[InterpretationSubject, Party | None]


@dataclass(frozen=True, slots=True)
class _Draft:
    """A finding before identifiers are assigned."""

    rule_id: str
    rationale: str
    evidence: tuple[EvidenceReference, ...]
    context: str
    resolved: bool = False


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------


def evaluate(assessment: ContractAssessment) -> ReviewResult:
    """Evaluate one structured assessment. Pure and deterministic."""
    if not isinstance(assessment, ContractAssessment):
        raise TypeError("evaluate() requires a ContractAssessment")
    ours = assessment.our_company_limitation
    customer = assessment.customer_limitation

    # Layer 1: interpretation resolution.
    automated_mutuality = _classify_mutuality(ours, customer)
    applied, rejected = _resolve_interpretations(assessment, automated_mutuality[0])

    # Layer 2: individual policy evaluation.
    drafts: list[_Draft] = []
    drafts += _evaluate_aggregate(
        ours, applied.get((InterpretationSubject.AGGREGATE_CEILING, Party.OUR_COMPANY)))
    mutuality_drafts, classification = _evaluate_mutuality(
        automated_mutuality, ours, customer,
        applied.get((InterpretationSubject.MUTUALITY, None)))
    drafts += mutuality_drafts
    drafts += _evaluate_evidence(ours) + _evaluate_evidence(customer)
    drafts += [_not_applied_draft(h, reason) for h, reason in rejected]

    findings = _materialize(assessment.assessment_id, drafts)
    quantification = (
        _quantify(ours, applied.get((InterpretationSubject.AGGREGATE_CEILING, Party.OUR_COMPANY))),
        _quantify(customer, applied.get((InterpretationSubject.AGGREGATE_CEILING, Party.CUSTOMER))),
    )

    # Layer 3: consolidation.
    return _consolidate(assessment, findings, classification, quantification)


def interpretation_authorized(authority: LegalAuthority,
                              required: LegalAuthority = INTERPRETATION_AUTHORITY) -> bool:
    """Whether a (simulated) reviewer authority meets the required interpretation authority."""
    return AUTHORITY_RANK[authority] >= AUTHORITY_RANK[required]


# ---------------------------------------------------------------------------
# Layer 1: human-confirmed interpretations (ADR-013)
# ---------------------------------------------------------------------------


def _resolve_interpretations(
    assessment: ContractAssessment,
    automated_mutuality: MutualityClassification,
) -> tuple[dict[_InterpretationKey, HumanConfirmedInterpretation],
           list[tuple[HumanConfirmedInterpretation, str]]]:
    applied: dict[_InterpretationKey, HumanConfirmedInterpretation] = {}
    rejected: list[tuple[HumanConfirmedInterpretation, str]] = []
    for h in assessment.human_interpretations:
        reason = _inapplicability(assessment, h, automated_mutuality)
        if reason:
            rejected.append((h, reason))
        else:
            applied[(h.subject, h.party)] = h
    return applied, rejected


def _inapplicability(assessment: ContractAssessment, h: HumanConfirmedInterpretation,
                     automated_mutuality: MutualityClassification) -> str | None:
    foreign = [e.locator for e in h.evidence
               if (e.document_id, e.document_version)
               != (assessment.document_id, assessment.document_version)]
    if foreign:
        return ("cites evidence outside the assessed document and version "
                f"({assessment.document_id} {assessment.document_version})")
    if not interpretation_authorized(h.reviewer.authority):
        return (f"reviewer authority {AUTHORITY_LABEL[h.reviewer.authority]} is below the required "
                f"{AUTHORITY_LABEL[INTERPRETATION_AUTHORITY]}")

    if h.subject is InterpretationSubject.MUTUALITY:
        if automated_mutuality is not MutualityClassification.INDETERMINATE:
            return ("mutuality was determinable from the structured input "
                    f"({automated_mutuality}); the interpretation is not needed and is not applied")
        if h.classification is MutualityClassification.INDETERMINATE:
            return "the interpretation leaves mutuality indeterminate"
        return None

    limitation = (assessment.our_company_limitation if h.party is Party.OUR_COMPANY
                  else assessment.customer_limitation)
    if not (limitation.assessment_status is AssessmentStatus.DETERMINATE
            and limitation.cap_structure is CapStructure.PER_CLAIM
            and limitation.aggregate_ceiling_status is AggregateCeilingStatus.UNDETERMINED):
        return (f"{_LIMITATION_OF[h.party]} has no per-claim cap with an "
                "undetermined aggregate ceiling")
    if h.classification is AggregateCeilingStatus.UNDETERMINED:
        return "the interpretation leaves the aggregate ceiling undetermined"
    return None


def _interpretation_note(h: HumanConfirmedInterpretation) -> str:
    return (f"Human-confirmed interpretation {h.interpretation_id} by simulated reviewer "
            f"{h.reviewer.reviewer_id} ({AUTHORITY_LABEL[h.reviewer.authority]}): "
            f"{h.classification}. Rationale: {h.rationale} "
            "Interpretation is not approval of the resulting risk (REC-06, ADR-013).")


def _not_applied_draft(h: HumanConfirmedInterpretation, reason: str) -> _Draft:
    party = f" ({_PARTY_LABEL[h.party]})" if h.party else ""
    return _Draft("HCI-NOT-APPLIED",
                  f"Interpretation {h.interpretation_id} on {h.subject}{party} was not applied: "
                  f"{reason}. Clearance is withheld until a valid interpretation is supplied "
                  "(UP-03, ADR-013).",
                  h.evidence, f"{h.interpretation_id}, {h.subject}{party}")


# ---------------------------------------------------------------------------
# Layer 2a: general aggregate liability (our company only; REC-01, REC-02)
# ---------------------------------------------------------------------------


def _describe(lim: LiabilityLimitation) -> str:
    if lim.assessment_status is not AssessmentStatus.DETERMINATE:
        return lim.assessment_status.value.replace("_", " ")
    if lim.calculation_method is CapCalculationMethod.UNLIMITED:
        return "unlimited"
    if lim.cap_structure is CapStructure.COMBINED or \
            lim.calculation_method is CapCalculationMethod.OTHER:
        return f"unsupported structure: \"{lim.contractual_language}\""
    structure = (lim.cap_structure or "").replace("_", "-")
    if lim.calculation_method is CapCalculationMethod.FIXED_AMOUNT:
        return f"fixed amount {lim.currency} {lim.fixed_amount:,} ({structure})"
    basis = (lim.fee_basis or "").replace("_", " ")
    if lim.reference_period is ReferencePeriod.MONTHS_PRECEDING_REFERENCE_EVENT:
        event = ("the event giving rise to the claim"
                 if lim.reference_event is ReferenceEvent.EVENT_GIVING_RISE_TO_CLAIM
                 else f"reference event {lim.reference_event}")
        return (f"{lim.fee_period_months} months of fees {basis} preceding {event} "
                f"({structure})")
    return f"fees {basis}, reference period {lim.reference_period} ({structure})"


def _nonstandard_elements(lim: LiabilityLimitation) -> list[str]:
    """Departures from the standard structure (REC-21) for a fee-based cap."""
    elements = []
    if lim.fee_basis is not FeeBasis.PAID_OR_PAYABLE:
        elements.append(f"fee basis {lim.fee_basis}")
    if lim.reference_period is ReferencePeriod.OTHER:
        elements.append("reference period other")
    if lim.reference_event is not None and \
            lim.reference_event is not ReferenceEvent.EVENT_GIVING_RISE_TO_CLAIM:
        elements.append(f"reference event {lim.reference_event}")
    return elements


def _evaluate_aggregate(lim: LiabilityLimitation,
                        ceiling_interp: HumanConfirmedInterpretation | None) -> list[_Draft]:
    ev, ctx, desc = lim.evidence, "our company", _describe(lim)

    if lim.assessment_status is AssessmentStatus.CONFLICTING_EVIDENCE:
        return [_Draft("AG-CONFLICTING-EVIDENCE",
                       f"Evidence about our limitation conflicts: {lim.assessment_reason} "
                       "The aggregate liability determination is withheld (EV-05).", ev, ctx)]
    if lim.assessment_status is AssessmentStatus.INDETERMINATE:
        return [_Draft("AG-INDETERMINATE",
                       f"Our limitation cannot be determined: {lim.assessment_reason} "
                       "Aggregate thresholds cannot be applied; routed for interpretation "
                       "(UP-01, UP-02).", ev, ctx)]

    method, structure = lim.calculation_method, lim.cap_structure
    if method is CapCalculationMethod.UNLIMITED:
        return [_Draft("AG-UNLIMITED",
                       "Our liability is unlimited, which requires General Counsel approval "
                       "(AG-05).", ev, ctx)]
    if structure is CapStructure.COMBINED or method is CapCalculationMethod.OTHER:
        return [_Draft("AG-UNSUPPORTED-STRUCTURE",
                       f"Our cap is understood but outside automated coverage ({desc}). "
                       "No standard treatment is assumed; routed to Commercial Legal Counsel at "
                       "minimum (UP-01 to UP-03).", ev, ctx)]

    drafts: list[_Draft] = []
    if structure is CapStructure.PER_CLAIM:
        ceiling = lim.aggregate_ceiling_status
        if ceiling is AggregateCeilingStatus.UNDETERMINED:
            rationale = ("Our cap is per claim and its aggregate ceiling cannot be determined. "
                         "A per-claim cap is not equated with unlimited liability (REC-12, REC-13).")
            if ceiling_interp:
                drafts.append(_Draft("AG-PER-CLAIM-CEILING-UNDETERMINED",
                                     rationale + " Resolved: " + _interpretation_note(ceiling_interp),
                                     ev + ceiling_interp.evidence, ctx, resolved=True))
                ceiling = ceiling_interp.classification  # type: ignore[assignment]
            else:
                drafts.append(_Draft("AG-PER-CLAIM-CEILING-UNDETERMINED", rationale, ev, ctx))
        via = (f" Established by interpretation {ceiling_interp.interpretation_id}."
               if ceiling_interp else "")
        if ceiling is AggregateCeilingStatus.CONFIRMED_ABSENT:
            drafts.append(_Draft("AG-PER-CLAIM-NO-AGGREGATE",
                                 "Our cap is per claim with confirmed absence of an aggregate "
                                 f"ceiling, which requires General Counsel approval (REC-11).{via}",
                                 ev + (ceiling_interp.evidence if ceiling_interp else ()), ctx))
        elif ceiling is AggregateCeilingStatus.PRESENT:
            drafts.append(_Draft("AG-UNSUPPORTED-STRUCTURE",
                                 "Our cap is per claim with a separate aggregate ceiling whose "
                                 "terms are not captured in the structured input. No standard "
                                 f"treatment is assumed (UP-01 to UP-03).{via}",
                                 ev + (ceiling_interp.evidence if ceiling_interp else ()), ctx))

    if method is CapCalculationMethod.FIXED_AMOUNT:
        drafts.append(_Draft("AG-FIXED-AMOUNT",
                             f"Our cap is a {desc}. It is not converted into an "
                             "equivalent fee period (REC-08).", ev, ctx))

    if method is CapCalculationMethod.FEE_BASED:
        nonstandard = _nonstandard_elements(lim)
        if nonstandard:
            drafts.append(_Draft("AG-NONSTANDARD-BASIS",
                                 "Our cap departs from the standard structure ("
                                 + ", ".join(nonstandard) + "). Standard thresholds are not "
                                 "applied (REC-14, REC-23).", ev, ctx))
        if lim.reference_period is ReferencePeriod.ENTIRE_CONTRACT_TERM:
            drafts.append(_Draft("AG-ENTIRE-TERM",
                                 "Our cap is measured over the entire contract term and is not "
                                 "assumed equivalent to a standard fee period (REC-10).", ev, ctx))
        if (not nonstandard and structure is CapStructure.AGGREGATE
                and lim.reference_period is ReferencePeriod.MONTHS_PRECEDING_REFERENCE_EVENT):
            drafts.append(_threshold_draft(lim.fee_period_months, desc, ev))  # type: ignore[arg-type]
    return drafts


def _threshold_draft(months: Decimal, desc: str, ev) -> _Draft:
    ctx = "our company"
    if months == 0:
        return _Draft("AG-ZERO-MONTHS",
                      f"Our cap is {desc}. A zero-month cap has no established policy "
                      "treatment and is not cleared by default (UP-01 to UP-03).", ev, ctx)
    rule_id = AG_ABOVE_LAST_THRESHOLD
    for upper, candidate in AG_THRESHOLDS:
        if months <= upper:
            rule_id = candidate
            break
    rule = RULES[rule_id]
    outcome = ("no additional approval" if rule.authority is None
               else f"{AUTHORITY_LABEL[rule.authority]} approval")
    return _Draft(rule_id,
                  f"Our cap is {desc}. {rule.summary}: {outcome} "
                  f"({rule.requirement_ids[0]}; {', '.join(rule.reconciliation_ids)}). Contract value does not alter "
                  "the threshold (AG-06).", ev, ctx)


# ---------------------------------------------------------------------------
# Layer 2b: mutuality (REC-02, REC-05, REC-06)
# ---------------------------------------------------------------------------

_Classification = tuple[MutualityClassification, str, str]  # classification, rule_id, reason


def _is_capped(lim: LiabilityLimitation) -> bool:
    return (lim.assessment_status is AssessmentStatus.DETERMINATE
            and (lim.calculation_method in (CapCalculationMethod.FEE_BASED,
                                            CapCalculationMethod.FIXED_AMOUNT)
                 or lim.cap_structure is CapStructure.COMBINED))


def _comparable_basis(lim: LiabilityLimitation):
    """(basis key, value) for directly comparable aggregate caps, else None."""
    if lim.assessment_status is not AssessmentStatus.DETERMINATE \
            or lim.cap_structure is not CapStructure.AGGREGATE:
        return None
    if lim.calculation_method is CapCalculationMethod.FEE_BASED:
        if any(v is not None and v.value == "other"
               for v in (lim.fee_basis, lim.reference_period, lim.reference_event)):
            return None
        return ("fee", lim.fee_basis, lim.reference_period, lim.reference_event), \
            lim.fee_period_months
    if lim.calculation_method is CapCalculationMethod.FIXED_AMOUNT:
        return ("fixed", lim.currency), lim.fixed_amount
    return None


def _classify_mutuality(ours: LiabilityLimitation, customer: LiabilityLimitation) -> _Classification:
    indeterminate = MutualityClassification.INDETERMINATE
    for lim in (ours, customer):
        if lim.assessment_status is AssessmentStatus.CONFLICTING_EVIDENCE:
            return (indeterminate, "MU-CONFLICTING-EVIDENCE",
                    f"{_LIMITATION_OF[lim.liable_party].capitalize()} has conflicting evidence: "
                    f"{lim.assessment_reason}")
    for lim in (ours, customer):
        if lim.assessment_status is AssessmentStatus.INDETERMINATE:
            return (indeterminate, "MU-INDETERMINATE",
                    f"{_LIMITATION_OF[lim.liable_party].capitalize()} is indeterminate: "
                    f"{lim.assessment_reason}")

    ours_unlimited = ours.calculation_method is CapCalculationMethod.UNLIMITED
    customer_unlimited = customer.calculation_method is CapCalculationMethod.UNLIMITED
    if ours_unlimited and customer_unlimited:
        return (MutualityClassification.MUTUAL, "MU-MUTUAL",
                "Both parties' liability is unlimited.")
    if ours_unlimited and _is_capped(customer):
        return (MutualityClassification.ASYMMETRIC_FAVORING_CUSTOMER, "MU-OUR-UNLIMITED",
                f"Our liability is unlimited while the customer's is capped ({_describe(customer)}).")
    if customer_unlimited and _is_capped(ours):
        return (MutualityClassification.ASYMMETRIC_FAVORING_OUR_COMPANY, "MU-FAVORS-OUR-COMPANY",
                f"The customer's liability is unlimited while ours is capped ({_describe(ours)}).")

    ours_basis, customer_basis = _comparable_basis(ours), _comparable_basis(customer)
    incomparable = (indeterminate, "MU-INCOMPARABLE",
                    f"Our cap ({_describe(ours)}) and the customer's cap ({_describe(customer)}) "
                    "do not share an equivalent, supported calculation basis. Matching numbers "
                    "are not treated as mutuality (REC-13, REC-14).")
    if ours_basis is None or customer_basis is None or ours_basis[0] != customer_basis[0]:
        return incomparable
    ours_value, customer_value = ours_basis[1], customer_basis[1]
    if ours_value is None and customer_value is None:
        return (MutualityClassification.MUTUAL, "MU-MUTUAL",
                f"Both caps use the same basis ({_describe(ours)}).")
    if ours_value is None or customer_value is None:
        return incomparable
    if ours_value == customer_value:
        return (MutualityClassification.MUTUAL, "MU-MUTUAL",
                f"Both caps are {_describe(ours)}.")
    if ours_value < customer_value:
        return (MutualityClassification.ASYMMETRIC_FAVORING_OUR_COMPANY, "MU-FAVORS-OUR-COMPANY",
                f"Our cap ({_describe(ours)}) is lower than the customer's "
                f"({_describe(customer)}).")
    return (MutualityClassification.ASYMMETRIC_FAVORING_CUSTOMER, "MU-FAVORS-CUSTOMER",
            f"Our cap ({_describe(ours)}) is higher than the customer's ({_describe(customer)}).")


_INTERPRETED_MUTUALITY_RULE = {
    MutualityClassification.MUTUAL: "MU-MUTUAL",
    MutualityClassification.ASYMMETRIC_FAVORING_OUR_COMPANY: "MU-FAVORS-OUR-COMPANY",
    MutualityClassification.ASYMMETRIC_FAVORING_CUSTOMER: "MU-FAVORS-CUSTOMER",
}


def _evaluate_mutuality(automated: _Classification, ours: LiabilityLimitation,
                        customer: LiabilityLimitation,
                        interp: HumanConfirmedInterpretation | None,
                        ) -> tuple[list[_Draft], MutualityClassification]:
    classification, rule_id, reason = automated
    ev, ctx = ours.evidence + customer.evidence, "mutuality"
    if classification is not MutualityClassification.INDETERMINATE or interp is None:
        return [_Draft(rule_id, reason, ev, ctx)], classification

    resolved = _Draft(rule_id, reason + " Resolved: " + _interpretation_note(interp),
                      ev + interp.evidence, ctx, resolved=True)
    new_class: MutualityClassification = interp.classification  # type: ignore[assignment]
    new_rule = RULES[_INTERPRETED_MUTUALITY_RULE[new_class]]
    re_evaluated = _Draft(new_rule.rule_id,
                          f"Re-evaluated using interpretation {interp.interpretation_id}: "
                          f"{new_class}. {new_rule.summary} ({new_rule.requirement_ids[0]}). "
                          "The interpretation does not satisfy any required approval.",
                          interp.evidence, ctx)
    return [resolved, re_evaluated], new_class


# ---------------------------------------------------------------------------
# Layer 2c: evidence and quantification
# ---------------------------------------------------------------------------


def _evaluate_evidence(lim: LiabilityLimitation) -> list[_Draft]:
    if lim.evidence:
        return []
    party = _PARTY_LABEL[lim.liable_party]
    return [_Draft("EV-EVIDENCE-UNAVAILABLE",
                   f"No contractual evidence was supplied for {_LIMITATION_OF[lim.liable_party]}: "
                   f"{lim.evidence_unavailable_reason} Request clarification (EV-04).",
                   (), party)]


def _quantify(lim: LiabilityLimitation,
              ceiling_interp: HumanConfirmedInterpretation | None) -> PartyQuantification:
    party = lim.liable_party

    def q(status: QuantificationStatus, reason: str, amount=None, currency=None):
        return PartyQuantification(party=party, status=status, aggregate_ceiling_amount=amount,
                                   currency=currency, reason=reason)

    if lim.assessment_status is not AssessmentStatus.DETERMINATE:
        return q(QuantificationStatus.INDETERMINATE,
                 f"Limitation is {lim.assessment_status}: {lim.assessment_reason}")
    if lim.calculation_method is CapCalculationMethod.UNLIMITED:
        return q(QuantificationStatus.UNBOUNDED, "Liability is unlimited.")
    if lim.cap_structure is CapStructure.COMBINED or \
            lim.calculation_method is CapCalculationMethod.OTHER:
        return q(QuantificationStatus.INDETERMINATE,
                 "Unsupported structure; original contractual language preserved, not quantified.")
    if lim.cap_structure is CapStructure.PER_CLAIM:
        ceiling = ceiling_interp.classification if ceiling_interp else lim.aggregate_ceiling_status
        if ceiling is AggregateCeilingStatus.CONFIRMED_ABSENT:
            return q(QuantificationStatus.UNBOUNDED,
                     "Per-claim cap with confirmed absence of an aggregate ceiling. The per-claim "
                     "amount is not an aggregate ceiling.")
        return q(QuantificationStatus.INDETERMINATE,
                 f"Per-claim cap; aggregate ceiling {ceiling}. The per-claim amount is not an "
                 "aggregate ceiling.")
    if lim.calculation_method is CapCalculationMethod.FIXED_AMOUNT:
        return q(QuantificationStatus.QUANTIFIED, "Explicit fixed aggregate amount.",
                 lim.fixed_amount, lim.currency)
    return q(QuantificationStatus.NOT_YET_QUANTIFIED,
             f"Fee-based cap ({_describe(lim)}). Historical fee amounts are not evaluated "
             "(REC-25), and annual contract value is not substituted for fees (QL-03).")


# ---------------------------------------------------------------------------
# Finding construction and Layer 3: consolidation
# ---------------------------------------------------------------------------


def _materialize(assessment_id: str, drafts: list[_Draft]) -> tuple[PolicyFinding, ...]:
    findings = []
    for index, draft in enumerate(drafts, start=1):
        rule = RULES[draft.rule_id]
        unregistered = [r for r in rule.requirement_ids if not is_registered(r)]
        unregistered += [r for r in rule.reconciliation_ids if not is_reconciled_decision(r)]
        if unregistered:  # defensive: the policy definition is validated at import
            raise RuntimeError(f"{rule.rule_id} cites unregistered requirements {unregistered}")
        if rule.action is RequiredAction.NO_ACTION:
            status = ResolutionStatus.NO_ACTION_REQUIRED
        elif draft.resolved:
            status = ResolutionStatus.RESOLVED
        else:
            status = ResolutionStatus.OPEN
        findings.append(PolicyFinding(
            finding_id=f"{assessment_id}-F{index:02d}",
            requirement_ids=rule.requirement_ids,
            rule_id=rule.rule_id,
            description=f"{rule.summary} [{draft.context}]",
            required_action=rule.action,
            required_authority=rule.authority,
            rationale=draft.rationale,
            evidence=draft.evidence,
            resolution_status=status,
            reconciliation_ids=rule.reconciliation_ids,
        ))
    return tuple(findings)


_DEPENDENCY_TEXT = {
    RequiredAction.LEGAL_REVIEW: "Mandatory legal review by {label} (at minimum) of the listed findings",
    RequiredAction.INTERPRETATION: "Human-confirmed interpretation by {label} or higher",
    RequiredAction.ADDITIONAL_EVIDENCE: "Additional contractual evidence or clarification (EV-04)",
}


def _approval_dependency(approvals: list[PolicyFinding]) -> OutstandingDependency:
    """One consolidated approval dependency (REC-07, REC-15).

    The highest required authority may approve every listed finding, provided each
    is explicitly included. Separate lower-authority approvals are not required,
    though each finding's own authority may approve it. Routing is not approval.
    """
    top = highest(f.required_authority for f in approvals)
    return OutstandingDependency(
        description=(f"Risk approval: {AUTHORITY_LABEL[top]} may approve all listed findings "
                     "if each is explicitly included in the approval (REC-07); alternatively each "
                     "finding may be approved by its own required authority. Routing is not approval."),
        finding_ids=tuple(f.finding_id for f in approvals))


def _consolidate(assessment: ContractAssessment, findings: tuple[PolicyFinding, ...],
                 classification: MutualityClassification,
                 quantification: tuple[PartyQuantification, ...]) -> ReviewResult:
    blockers = [f for f in findings if f.resolution_status is ResolutionStatus.OPEN]
    approvals = [f for f in blockers if f.required_action is RequiredAction.APPROVAL]
    approval_authority = highest(f.required_authority for f in approvals)
    review_authority = highest(f.required_authority for f in blockers
                               if f.required_action is RequiredAction.LEGAL_REVIEW)
    uncertain = any(f.required_action in _UNCERTAINTY_ACTIONS for f in blockers)

    dependencies = [_approval_dependency(approvals)] if approvals else []
    groups: dict[tuple[RequiredAction, LegalAuthority | None], list[str]] = {}
    for f in blockers:
        if f.required_action is not RequiredAction.APPROVAL:
            groups.setdefault((f.required_action, f.required_authority), []).append(f.finding_id)
    dependencies += [
        OutstandingDependency(
            description=_DEPENDENCY_TEXT[action].format(
                label=AUTHORITY_LABEL[authority] if authority else ""),
            finding_ids=tuple(ids))
        for (action, authority), ids in groups.items()]

    return ReviewResult(
        assessment_id=assessment.assessment_id,
        document_id=assessment.document_id,
        document_version=assessment.document_version,
        policy_version=POLICY_VERSION,
        findings=findings,
        mutuality_classification=classification,
        quantification=quantification,
        initial_routing_authority=highest(f.required_authority for f in blockers),
        # Mandatory risk approvals only; legal reviews are reported separately.
        minimum_established_approval_authority=approval_authority,
        minimum_required_review_authority=review_authority,
        # Nothing ranks above General Counsel, so a GC approval requirement fixes the final
        # authority even while other uncertainties remain.
        final_approval_authority_determined=(
            not uncertain or approval_authority is LegalAuthority.GENERAL_COUNSEL),
        # Every currently reconciled liability condition permits negotiation (REC-16, REC-19).
        negotiation_status=NegotiationStatus.MAY_CONTINUE,
        # Any open finding blocks clearance within this review's scope (REC-17, PE-02).
        execution_clearance=(ExecutionClearance.BLOCKED if blockers
                             else ExecutionClearance.NOT_BLOCKED_BY_THIS_REVIEW),
        outstanding_dependencies=tuple(dependencies),
    )
