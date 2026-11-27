#!/usr/bin/env python3
"""Demonstration benchmark for EdMe AI DreamPath v2.0 5-Agent Adversarial Rubric Evaluator."""

from dreampath_eval import AgentRubricVote, SandboxTelemetry, evaluate_submission


def main() -> None:
    print("=========================================================================")
    print(" EdMe AI DreamPath v2.0 — 5-Agent Adversarial Rubric Evaluator Benchmark")
    print("=========================================================================\n")

    # Scenario 1: Strong production submission passing isolated Docker/gVisor tests
    telemetry_ok = SandboxTelemetry(passed_tests=24, total_tests=24, static_warnings=0, security_violations=0)
    votes_ok = [
        AgentRubricVote("spec_analyst",            structural_completeness=0.96, defect_rate=0.04),
        AgentRubricVote("code_architect",          structural_completeness=0.94, defect_rate=0.05),
        AgentRubricVote("security_auditor",        structural_completeness=0.97, defect_rate=0.03),
        AgentRubricVote("performance_critic",      structural_completeness=0.93, defect_rate=0.06),
        AgentRubricVote("pedagogical_synthesizer", structural_completeness=0.95, defect_rate=0.04),
    ]
    res_ok = evaluate_submission(telemetry_ok, votes_ok)
    print("[Scenario 1] Verified Engineering Submission (24/24 Sandbox Tests Passed):")
    print(f"  B_bar={res_ok.b_bar:.3f} | S_team={res_ok.s_team:.3f} | S_adjusted={res_ok.s_adjusted:.3f}")
    print(f"  Passed Rubric={res_ok.passed_rubric} | Escalate to Mentor={res_ok.escalate_to_mentor}\n")

    # Scenario 2: Superficial submission with sycophantic consensus -> triggers Phantom Coherence escalation
    telemetry_weak = SandboxTelemetry(passed_tests=14, total_tests=24, static_warnings=3, security_violations=0)
    votes_sycophantic = [
        AgentRubricVote("spec_analyst",            structural_completeness=0.75, defect_rate=0.10),
        AgentRubricVote("code_architect",          structural_completeness=0.74, defect_rate=0.11),
        AgentRubricVote("security_auditor",        structural_completeness=0.76, defect_rate=0.10),
        AgentRubricVote("performance_critic",      structural_completeness=0.73, defect_rate=0.12),
        AgentRubricVote("pedagogical_synthesizer", structural_completeness=0.75, defect_rate=0.10),
    ]
    res_weak = evaluate_submission(telemetry_weak, votes_sycophantic)
    print("[Scenario 2] Partial Submission with Sycophantic Agreement (14/24 Sandbox Tests):")
    print(f"  B_bar={res_weak.b_bar:.3f} | S_team={res_weak.s_team:.3f} | S_adjusted={res_weak.s_adjusted:.3f}")
    print(f"  Phantom Coherence={res_weak.phantom_coherence} | Escalate to Mentor={res_weak.escalate_to_mentor} ({res_weak.escalation_reason})\n")

    # Scenario 3: Sandbox security violation -> Zero-Gate immediate rejection
    telemetry_sec = SandboxTelemetry(passed_tests=24, total_tests=24, security_violations=1)
    res_sec = evaluate_submission(telemetry_sec, votes_ok)
    print("[Scenario 3] Zero-Gate Security Violation in Container Sandbox:")
    print(f"  B_bar={res_sec.b_bar:.3f} | S_adjusted={res_sec.s_adjusted:.3f} | Passed Rubric={res_sec.passed_rubric}")


if __name__ == "__main__":
    main()
