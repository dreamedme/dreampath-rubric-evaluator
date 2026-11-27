"""5-Agent Adversarial Rubric Evaluator coupled with deterministic container sandbox telemetry.

Production architecture reference for EdMe AI (https://edme.pro) DreamPath Engine v2.0.
Prevents single-LLM grading sycophancy by anchoring 5 specialized evaluator agents
to hard Docker/gVisor test-runner telemetry and escalating low-coherence reviews (< 0.72)
to senior human mentors.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence, Tuple

AGENT_ROLES: Tuple[str, ...] = (
    "spec_analyst",
    "code_architect",
    "security_auditor",
    "performance_critic",
    "pedagogical_synthesizer",
)


def _validate_unit(val: float, name: str) -> float:
    if not (0.0 <= val <= 1.0):
        raise ValueError(f"{name} must be in [0.0, 1.0], got {val}")
    return float(val)


@dataclass(frozen=True)
class SandboxTelemetry:
    """Deterministic execution telemetry collected from an isolated Docker/gVisor test runner."""

    passed_tests: int
    total_tests: int
    static_warnings: int = 0
    security_violations: int = 0
    timeout_exceeded: bool = False

    @property
    def execution_score(self) -> float:
        if self.total_tests <= 0:
            raise ValueError("total_tests must be positive")
        if self.timeout_exceeded or self.security_violations > 0:
            return 0.0
        base = self.passed_tests / self.total_tests
        penalty = min(0.30, 0.03 * max(0, self.static_warnings))
        return max(0.0, round(base - penalty, 6))

    @property
    def safety_gate(self) -> float:
        if self.security_violations > 0 or self.timeout_exceeded:
            return 0.0
        return 1.0


@dataclass(frozen=True)
class AgentRubricVote:
    """Rubric evaluation emitted by one of the 5 adversarial evaluator agents."""

    role: str
    structural_completeness: float  # F in [0, 1]
    defect_rate: float              # sigma in [0, 1]
    rationale: str = ""

    def compute_anchored_b(self, telemetry: SandboxTelemetry) -> float:
        f_val = _validate_unit(self.structural_completeness, "structural_completeness")
        sig_val = _validate_unit(self.defect_rate, "defect_rate")
        e_val = telemetry.execution_score
        lam_val = telemetry.safety_gate
        if 0.0 in (f_val, e_val, 1.0 - sig_val, lam_val):
            return 0.0
        return f_val * e_val * (1.0 - sig_val) * lam_val


@dataclass(frozen=True)
class RubricEvaluationResult:
    """Final multi-agent rubric decision with human-mentor escalation routing."""

    passed_rubric: bool
    b_scores: Tuple[float, ...]
    b_bar: float
    s_team: float
    s_adjusted: float
    phantom_coherence: bool
    escalate_to_mentor: bool
    escalation_reason: str


def _pairwise_agreement(scores: Sequence[float]) -> float:
    n = len(scores)
    if n <= 1:
        return 1.0
    diff = 0.0
    for i in range(n):
        for j in range(i + 1, n):
            diff += abs(scores[i] - scores[j])
    return max(0.0, 1.0 - (2.0 / (n * (n - 1))) * diff)


def evaluate_submission(
    telemetry: SandboxTelemetry,
    votes: Sequence[AgentRubricVote],
    coherence_escalation_floor: float = 0.72,
    rubric_pass_threshold: float = 0.70,
) -> RubricEvaluationResult:
    """Evaluate a learner's code/SQL submission across 5 adversarial rubric agents."""
    if not votes:
        raise ValueError("votes must not be empty")

    b_scores = tuple(round(v.compute_anchored_b(telemetry), 6) for v in votes)
    b_bar = sum(b_scores) / len(b_scores)
    s_team = _pairwise_agreement(b_scores)
    s_adjusted = s_team * b_bar

    # Phantom coherence occurs when agents agree closely (S_team > 0.70) on a low-scoring artifact
    phantom = (s_team > 0.70) and (s_adjusted < 0.50) and (telemetry.execution_score > 0.0)

    escalate = False
    reason = "none"
    if s_team < coherence_escalation_floor:
        escalate = True
        reason = "inter_agent_disagreement_below_floor"
    elif phantom:
        escalate = True
        reason = "phantom_coherence_detected"

    passed = (not escalate) and (s_adjusted >= rubric_pass_threshold) and (telemetry.safety_gate == 1.0)

    return RubricEvaluationResult(
        passed_rubric=passed,
        b_scores=b_scores,
        b_bar=round(b_bar, 6),
        s_team=round(s_team, 6),
        s_adjusted=round(s_adjusted, 6),
        phantom_coherence=phantom,
        escalate_to_mentor=escalate,
        escalation_reason=reason,
    )
