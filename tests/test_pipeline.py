"""End-to-end pipeline test — runs all agents through LangGraph."""

import json
from backend.services.student_service import run_full_pipeline

# Load sample student
with open("data/sample_students.json") as f:
    students = json.load(f)

print("=" * 60)
print("FULL PIPELINE TEST — LearnPilot AI")
print("=" * 60)

for student in students:
    print(f"\n{'─' * 60}")
    print(f"Student: {student['name']} ({student['student_id']})")
    print(f"{'─' * 60}")

    scores = student["scores"]

    result = run_full_pipeline(
        student_id=student["student_id"],
        scores=scores,
        attendance=student["attendance"],
        quiz_scores=student["quiz_scores"],
        assignment_completion=student["assignment_completion"],
        study_hours=student["study_hours"],
    )

    perf = result["performance"]
    risk = result["risk"]
    intv = result["interventions"]

    print(f"  📊 Performance:")
    print(f"     Weak: {perf['weak_subjects']}")
    print(f"     Strong: {perf['strong_subjects']}")
    print(f"     Avg: {perf['overall_avg']}")

    print(f"  ⚠️  Risk:")
    print(f"     Probability: {risk['failure_probability']}")
    print(f"     Level: {risk['risk_level']}")
    print(f"     Factors: {risk['risk_factors']}")

    print(f"  🛠️  Interventions: {len(intv['actions'])} actions")
    for action in intv["actions"][:3]:
        print(f"     • [{action['action_type']}] {action['description']}")
    if len(intv["actions"]) > 3:
        print(f"     ... and {len(intv['actions']) - 3} more")

print(f"\n{'=' * 60}")
print("✅ Full pipeline test completed for all 5 students!")
print(f"{'=' * 60}")
