import unittest

from dreampath_eval import AgentRubricVote, SandboxTelemetry, evaluate_submission


class TestDreamPathEvaluator(unittest.TestCase):
    def test_verified_submission_passes(self) -> None:
        telemetry = SandboxTelemetry(passed_tests=20, total_tests=20)
        votes = [
            AgentRubricVote("spec_analyst", 0.95, 0.05),
            AgentRubricVote("code_architect", 0.94, 0.05),
            AgentRubricVote("security_auditor", 0.96, 0.04),
            AgentRubricVote("performance_critic", 0.93, 0.06),
            AgentRubricVote("pedagogical_synthesizer", 0.95, 0.05),
        ]
        result = evaluate_submission(telemetry, votes)
        self.assertTrue(result.passed_rubric)
        self.assertFalse(result.escalate_to_mentor)
        self.assertGreater(result.s_adjusted, 0.85)

    def test_security_violation_zero_gates_score(self) -> None:
        telemetry = SandboxTelemetry(passed_tests=20, total_tests=20, security_violations=1)
        votes = [AgentRubricVote("spec_analyst", 0.99, 0.01) for _ in range(5)]
        result = evaluate_submission(telemetry, votes)
        self.assertEqual(result.b_bar, 0.0)
        self.assertEqual(result.s_adjusted, 0.0)
        self.assertFalse(result.passed_rubric)

    def test_phantom_coherence_escalates_to_human_mentor(self) -> None:
        telemetry = SandboxTelemetry(passed_tests=12, total_tests=20, static_warnings=2)
        votes = [AgentRubricVote(f"agent_{i}", 0.72, 0.12) for i in range(5)]
        result = evaluate_submission(telemetry, votes)
        self.assertTrue(result.phantom_coherence)
        self.assertTrue(result.escalate_to_mentor)
        self.assertEqual(result.escalation_reason, "phantom_coherence_detected")


if __name__ == "__main__":
    unittest.main()
