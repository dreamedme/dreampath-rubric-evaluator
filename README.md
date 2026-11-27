# DreamPath Adversarial Rubric Evaluator (`EdMe AI v2.0`)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB.svg)](./src/dreampath_eval)
[![Platform](https://img.shields.io/badge/Platform-EdMe%20AI%20(edme.pro)-0F294A.svg)](https://edme.pro)

**Author:** Anton S. Pankratov — Principal AI Architect, `EdMe AI` ([https://edme.pro](https://edme.pro)) & Founder, `BFB ONE FZ-LLC` (Ras Al Khaimah, UAE | [https://www.bfb.one](https://www.bfb.one))

---

## Overview

`dreampath-rubric-evaluator` is the open-source reference scoring engine behind **EdMe AI (DreamPath Engine v2.0 — [https://edme.pro](https://edme.pro))**, an enterprise AI workforce reskilling and technical competency verification platform.

Single-LLM grading pipelines suffer from **grading sycophancy** and prompt-injection vulnerabilities when evaluating software engineering, SQL, and system-design artifacts. DreamPath v2.0 solves this by combining:
1. **Deterministic Sandbox Execution Telemetry** (`SandboxTelemetry` from isolated Docker/gVisor test runners);
2. **5-Agent Adversarial Rubric Evaluation** (*Spec Analyst, Code Architect, Security Auditor, Performance Critic, Pedagogical Synthesizer*);
3. **Quality-Adjusted Coherence Routing (`S_adjusted = S_team · B_bar`)**, which automatically escalates ambiguous or sycophantic reviews (`< 0.72` coherence or Phantom Coherence) to senior human mentors.

---

## Architecture

```text
Learner Code / SQL / API Submission
        │
        ▼
┌──────────────────────────────────────────────────────────┐
│ 1. Isolated Container Sandbox (Docker / gVisor Runner)   │
│    • Unit & integration test pass ratio (E)              │
│    • Static analysis & security invariant gate (Λ)       │
└───────────────────────────┬──────────────────────────────┘
                            │
                            ▼
┌──────────────────────────────────────────────────────────┐
│ 2. 5-Agent Adversarial Rubric Panel                      │
│    • Spec Analyst          • Performance Critic          │
│    • Code Architect        • Pedagogical Synthesizer     │
│    • Security Auditor                                    │
└───────────────────────────┬──────────────────────────────┘
                            │
                            ▼
┌──────────────────────────────────────────────────────────┐
│ 3. Coherence & Escalation Gate (S_adjusted = S_team · B̄) │
│    • S_adjusted >= 0.70 & no alerts -> Automated Pass    │
│    • S_team < 0.72 or Phantom Coherence -> Human Mentor  │
└──────────────────────────────────────────────────────────┘
```

---

## Quick Start

```bash
# 1. Run the verification benchmark scenarios
PYTHONPATH=src python3 benchmarks/run_pilot_verification_benchmark.py

# 2. Run unit tests
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

### Python Usage

```python
from dreampath_eval import AgentRubricVote, SandboxTelemetry, evaluate_submission

telemetry = SandboxTelemetry(passed_tests=24, total_tests=24, static_warnings=0, security_violations=0)
votes = [
    AgentRubricVote("spec_analyst",            structural_completeness=0.96, defect_rate=0.04),
    AgentRubricVote("code_architect",          structural_completeness=0.94, defect_rate=0.05),
    AgentRubricVote("security_auditor",        structural_completeness=0.97, defect_rate=0.03),
    AgentRubricVote("performance_critic",      structural_completeness=0.93, defect_rate=0.06),
    AgentRubricVote("pedagogical_synthesizer", structural_completeness=0.95, defect_rate=0.04),
]

result = evaluate_submission(telemetry, votes)
print(result.passed_rubric, result.s_adjusted, result.escalate_to_mentor)
# -> True 0.903864 False
```

---

## License

Released under the [MIT License](./LICENSE).
