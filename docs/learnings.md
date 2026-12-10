# Legal Engineering Research Apprenticeship

## Learning Journal

**Started:** December 9, 2026
**Project:** Legal Review Engine
**Purpose:** Develop transferable capabilities in legal engineering, AI system design, experimentation and enterprise decision-making.

This is a living record of concepts learned throughout the project. It captures practical lessons in plain English, using examples from our own development and research activities.

> These lessons reflect our design discussions and development experience. They are not yet empirical findings from our contract review experiments.

---

## Part I — Designing Intelligent Systems

### 1. Intelligence and authority are different things

**The lesson:** Just because an AI system can make a decision does not mean it should be authorized to make that decision.

An AI might correctly identify unlimited liability in a commercial agreement. That does not give it the authority to accept that risk on behalf of the organization.

The system can identify the issue, explain it, recommend alternative language and initiate an approval workflow. The appropriate human retains the authority to accept the risk.

**Why it matters:** Designing enterprise AI systems requires understanding who owns decisions, not just which tasks AI can perform.

**Key concept:** Bounded operational authority.

### 2. Probabilistic reasoning versus deterministic rules

**The lesson:** Some problems require interpretation. Others require consistent execution of established rules.

An LLM can interpret contractual language that appears in many different forms. A deterministic rules engine can then enforce a policy that requires senior legal approval whenever confidentiality liability is unlimited.

Given identical structured inputs and rules, the deterministic engine should produce the same result.

**Why it matters:** Combining these approaches may allow organizations to benefit from AI's flexibility without sacrificing control over critical decisions.

However, deterministic rules cannot correct an inaccurate interpretation supplied by the AI. Both components must be evaluated.

**Key concept:** Hybrid AI architecture.

### 3. Commercial value and risk exposure are not the same

**The lesson:** The financial value of a transaction does not necessarily determine the magnitude of its risk.

A $50,000 agreement with unlimited confidentiality liability could expose a company to losses far greater than the agreement's value.

Commercial value may influence a company's willingness to accept risk, but an organization could still require the same mandatory legal approval regardless of deal size.

**Why it matters:** Approval workflows should reflect the actual nature of risk rather than relying exclusively on convenient commercial thresholds.

### 4. Missing information is not the same as information that does not exist

**The lesson:** An AI system must distinguish between what it knows, what it cannot access and what has not happened yet.

An MSA might reference an Order Form that modifies its liability provisions.

The Order Form could be available, inaccessible, not yet created or of unknown status. Each situation requires a different response.

An unavailable document may need to be requested. A document that has not yet been created may require a future review obligation.

**Why it matters:** Intelligent workflows must account for the lifecycle of business information, not merely the contents of individual documents.

**Key concept:** Cross-document and temporal dependencies.

### 5. Confidence is not evidence

**The lesson:** An AI system expressing confidence does not establish that it has enough information to reach a reliable conclusion.

An AI might confidently interpret an MSA while lacking the Order Form needed to determine the final liability position.

The correct assessment may still be indeterminate.

**Why it matters:** Reliable systems should ground their assessment status in observable evidence, including document availability, unresolved references and conflicting information.

Self-reported model confidence should not substitute for evidence.

### 6. Knowing when not to answer is a capability

**The lesson:** A system that appropriately withholds a conclusion can be more useful than one that always provides an answer.

If the evidence required to evaluate a contractual provision is unavailable, the system should identify the limitation and explain what is needed to resolve it.

It can still report potential risk and initiate appropriate follow-up actions.

**Why it matters:** Reliability includes recognizing the limits of available knowledge.

**Key concept:** Appropriate abstention.

### 7. Escalation does not necessarily mean stopping all work

**The lesson:** Organizations can impose different levels of process control.

An advisory flag informs someone of a problem. A conditional gate prevents a particular milestone from being completed. A hard block prevents a defined process from continuing.

An unresolved liability issue might allow contract negotiations to continue while preventing final clearance without legal approval.

**Why it matters:** Good workflow design balances operational efficiency with appropriate risk controls.

---

## Part II — Translating Human Intent into System Behavior

### 8. Semantic drift

**The lesson:** AI can preserve the general appearance of an instruction while subtly changing its meaning.

During our documentation review, Claude translated our concept of evidence-grounded assessment status into how confident the system is in its reading.

These concepts sound similar, but they could produce very different behavior.

Claude also titled an architectural decision "Recommend, never act," even though we intended to permit operational actions such as requesting documents and initiating approval workflows.

**Why it matters:** Reviewing AI-generated work requires more than checking whether it sounds reasonable. We must verify whether it preserves the original intent.

**Practical application:** Compare original requirements with translated rules and expected system behavior before approving implementation.

### 9. Natural language and structured policies serve different purposes

**The lesson:** Natural language is a useful way for people to communicate intent. Structured rules are a useful way for software to enforce explicit requirements.

Attorneys should be able to describe their policies in familiar language.

A legal engineer, potentially assisted by AI, can translate that guidance into conditions, thresholds, exceptions and required actions.

The attorney then validates whether the translated policy reflects the intended legal position.

**Why it matters:** The legal engineer bridges domain expertise and technical implementation.

**Key concept:** Hybrid playbooks.

### 10. Legal policies can operate at multiple levels

**The lesson:** Not every policy applies equally to every agreement.

An organization may have general approval requirements, separate playbooks for MSAs, Order Forms and NDAs, and specific policies governing limitation of liability or indemnification.

These policies may overlap or conflict.

**Why it matters:** More sophisticated systems need a way to establish which policies apply and which take precedence.

Our initial prototype deliberately postpones this complexity.

**Key concepts:** Policy scope, inheritance and precedence.

### 11. Human approval and software testing answer different questions

**The lesson:** Attorney sign-off and technical testing are complementary, not interchangeable.

An attorney can confirm that a translated policy reflects the intended legal requirement.

Testing can confirm whether the software actually behaves in accordance with that requirement.

A correctly implemented rule can still reflect an incorrectly understood policy. A correctly understood policy can still be implemented incorrectly.

**Why it matters:** Both legal validation and technical validation are necessary for dependable legal engineering.

### 12. Traceability makes systems accountable

**The lesson:** We should be able to follow a system's behavior back to the requirement that authorized it.

For example:

> Original legal guidance → Structured policy → Test case → Expected outcome → Actual result → Approval.

If a system makes an incorrect decision, this chain helps identify whether the problem originated in the legal requirement, its translation, the AI interpretation or the software implementation.

**Why it matters:** Traceability supports debugging, governance, auditing and continuous improvement.

---

## Part III — Experimentation and Decision Science

### 13. Software testing and AI evaluation are different

**The lesson:** Software tests establish whether code behaves as specified. AI evaluations establish how reliably an intelligent system performs a task.

A rules engine might correctly escalate every structured finding of unlimited liability.

However, the LLM supplying those findings might fail to recognize unlimited liability when it is expressed indirectly.

The software could pass every unit test while the overall system remains unreliable.

**Why it matters:** AI-powered applications require both conventional software testing and empirical evaluation.

### 14. Establish ground truth before evaluating performance

**The lesson:** Define what a correct answer looks like before seeing the system's answer.

For our project, we will establish expected outcomes for synthetic contracts against simulated legal policies before running the review engine.

We should not simply ask the same AI to generate a contract, review it and decide whether its own review was correct.

**Why it matters:** Defining success after seeing the results can introduce bias and produce misleading conclusions.

Our project-authored expected outcomes are experimental reference labels, not independently validated legal judgments.

**Key concept:** Ground truth.

### 15. Not all errors have equal consequences

**The lesson:** Overall accuracy can conceal the errors that matter most.

Incorrectly escalating an acceptable contract creates unnecessary work.

Incorrectly clearing a contract with material liability exposure can create substantially greater business consequences.

Both are errors, but their costs are different.

**Why it matters:** Evaluation metrics should reflect the consequences of decisions, not merely count correct and incorrect answers.

**Key concept:** Asymmetric error costs.

### 16. Consistency is not the same as correctness

**The lesson:** A system can produce the same wrong answer repeatedly.

Deterministic policy enforcement may improve consistency, but consistent outcomes are valuable only when the underlying policy and interpretation are correct.

We therefore need to measure policy decision accuracy and policy consistency separately.

**Why it matters:** Predictability alone is not sufficient evidence of reliability.

### 17. Test meaning, not just wording

**The lesson:** Different language can express substantially equivalent contractual meaning.

For example, unlimited liability may be stated explicitly or expressed as an exception to an aggregate liability cap.

A system that recognizes only familiar wording may fail when presented with an unfamiliar formulation.

**Why it matters:** AI systems should be evaluated on their ability to understand meaning across different expressions, subject to the surrounding contractual context.

**Key concept:** Semantic testing.

### 18. Change one variable at a time when possible

**The lesson:** Controlled experiments help us understand why a system behaves differently.

We could create three otherwise identical contracts with different commercial values and the same unlimited liability provision.

If the policy requires escalation regardless of contract value, we can test whether changing that value improperly changes the system's decision.

**Why it matters:** Controlling other variables helps isolate the effect we intend to investigate.

### 19. Keep development examples separate from evaluation examples

**The lesson:** A system that performs well on examples used to build it may not perform equally well on unfamiliar examples.

We should use development cases to refine our prompts and rules, while reserving separate held-out cases for evaluation.

**Why it matters:** This reduces the risk of mistaking adaptation to familiar examples for generalizable capability.

**Key concepts:** Overfitting and held-out evaluation.

### 20. An architecture should earn its complexity

**The lesson:** A more sophisticated system is not automatically a better system.

We intend to compare an LLM-only approach against a hybrid approach combining LLM interpretation and deterministic policy enforcement.

The hybrid approach may improve consistency or reduce false clearance, but it may also introduce unnecessary escalation, implementation complexity or maintenance costs.

**Why it matters:** Architecture decisions should be informed by evidence rather than enthusiasm for a particular technology.

---

## Part IV — Practical Development and AI Collaboration

### 21. Version control creates a history of decisions

**The lesson:** Git allows us to preserve checkpoints in the development of a project.

A commit records selected changes. A branch allows proposed changes to be developed separately. A merge incorporates reviewed changes into the main project history.

GitHub provides a remote repository for storing and collaborating on that history.

**Why it matters:** Version control supports reproducibility, accountability, collaboration and recovery from mistakes.

### 22. Isolate dependencies and protect credentials

**The lesson:** A development project should have a controlled environment and should not accidentally publish sensitive information.

We created a Python virtual environment to isolate project dependencies and a `.gitignore` file to exclude local environments, credentials and temporary files from ordinary Git tracking.

We also configured a private GitHub repository and authenticated using GitHub CLI.

**Why it matters:** These practices establish a foundation for portable and maintainable development.

A private repository and `.gitignore` are useful safeguards, but neither guarantees that sensitive information cannot be exposed.

### 23. Persistent instructions help maintain continuity

**The lesson:** AI-assisted development benefits from clear, reusable project instructions.

Our `CLAUDE.md` file describes the project's purpose, working constraints, research standards and architectural guardrails.

This reduces the need to restate the same requirements in every session.

**Why it matters:** Persistent instructions can improve continuity and consistency, although they do not guarantee compliance.

### 24. Give AI bounded assignments

**The lesson:** A well-designed AI assignment specifies the objective, context, scope, deliverables, constraints and required review process.

Our first Claude Code assignment authorized project scaffolding and documentation but prohibited application implementation, dependency installation and commits.

**Why it matters:** Clear task boundaries reduce unintended changes and make AI-generated work easier to inspect.

### 25. Ask AI to disclose its assumptions

**The lesson:** AI systems often make reasonable decisions that were not explicitly requested.

Claude independently separated software tests from experimental evaluations and added citation accuracy as an evaluation metric.

Both were useful additions, but they still warranted human review.

**Why it matters:** Assumption disclosure allows people to distinguish intentional requirements from decisions introduced by the AI.

### 26. Design approval is not proof of effectiveness

**The lesson:** Agreeing that an architecture is worth implementing does not establish that it works.

We distinguish between a proposed design, an accepted design, an implemented design and an experimentally evaluated design.

Even an evaluated design may fail to meet its intended objectives.

**Why it matters:** Keeping these states separate prevents premature claims of success.

---

## Part V — Broader Professional Implications

### 27. AI can help organizations learn, not just execute faster

**The lesson:** The value of an intelligent system may extend beyond automating individual tasks.

A governed legal review system could help an organization identify recurring exceptions, measure policy consistency, discover sources of ambiguity and test proposed changes before deploying them.

**Why it matters:** AI may create competitive advantage by improving how organizations learn and adapt, rather than exclusively by increasing execution speed.

This is a broader research hypothesis, not a demonstrated outcome of our prototype.

### 28. Domain expertise remains central to AI engineering

**The lesson:** Building useful enterprise AI systems requires understanding the business process, its participants, its risks and its decision-making structure.

Experience designing conditional approvals, gathering enterprise requirements and translating business needs into software behavior remains directly relevant.

AI introduces new capabilities and new failure modes, but it does not eliminate the need for domain understanding.

**Why it matters:** Legal engineering combines domain knowledge, workflow design, technical implementation and empirical evaluation.

---

## Open Questions for Future Learning

- How should we represent nuanced legal policies in machine-readable formats?
- How should conflicting policies be resolved?
- How can we validate whether an LLM's citations actually support its conclusions?
- How should we quantify the trade-off between false clearance and unnecessary escalation?
- How much repeated testing is necessary to characterize probabilistic behavior?
- How can we distinguish model failures from policy translation and software implementation failures?
- How should organizations monitor and improve deployed AI systems?
- When does a hybrid architecture justify its additional complexity?

---

## Journal Maintenance

Update this document at meaningful project milestones.

New entries should explain:

1. What we learned.
2. What happened in our project that illustrates it.
3. Why the lesson matters.
4. How it might transfer to other professional contexts.

Distinguish established engineering concepts, design observations, hypotheses and actual experimental findings. Avoid presenting untested assumptions as proven results.
