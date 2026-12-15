"""Tests for Exam Strategy Agent."""

from backend.agents.exam_strategy_agent import ExamStrategyAgent

agent = ExamStrategyAgent()

# Test 1: 14-day plan with 2 weak subjects
print("=" * 60)
print("TEST 1: 14-day exam plan")
print("=" * 60)

result = agent.create_exam_plan(
    exam_days_remaining=14,
    weak_subjects=["Physics", "Math"],
    all_subject_scores={"Physics": 40, "Math": 45, "Chemistry": 75, "English": 80},
    student_id="STU001",
)

print(f"  Days: {result['exam_days_remaining']}")
print(f"  Weak subjects: {result['weak_subjects']}")
print(f"  Strategy: {result['strategy_summary']}")
print(f"\n  Schedule:")
for day, plan in result["schedule"].items():
    print(f"    {day}: [{plan['phase']}] {plan['primary_subject']} — {plan['tasks'][0]}")

assert len(result["schedule"]) == 14, f"Expected 14 days, got {len(result['schedule'])}"
assert result["strategy_summary"]["phase_1_deep_focus_days"] > 0

# Test 2: Short 3-day plan
print(f"\n{'=' * 60}")
print("TEST 2: 3-day emergency plan")
print("=" * 60)

result = agent.create_exam_plan(
    exam_days_remaining=3,
    weak_subjects=["Physics"],
)

print(f"  Days: {result['exam_days_remaining']}")
for day, plan in result["schedule"].items():
    print(f"    {day}: [{plan['phase']}] {plan['primary_subject']}")

assert len(result["schedule"]) == 3

# Test 3: Long 30-day plan
print(f"\n{'=' * 60}")
print("TEST 3: 30-day comprehensive plan")
print("=" * 60)

result = agent.create_exam_plan(
    exam_days_remaining=30,
    weak_subjects=["Physics", "Math", "Chemistry"],
    all_subject_scores={"Physics": 35, "Math": 40, "Chemistry": 45, "Biology": 70, "English": 80},
)

print(f"  Days: {result['exam_days_remaining']}")
print(f"  Phase 1 (deep focus): {result['strategy_summary']['phase_1_deep_focus_days']} days")
print(f"  Phase 2 (mixed): {result['strategy_summary']['phase_2_mixed_revision_days']} days")
print(f"  Phase 3 (final): {result['strategy_summary']['phase_3_final_revision_days']} days")
print(f"  Tips: {len(result['tips'])}")

assert len(result["schedule"]) == 30
assert len(result["tips"]) >= 3

print(f"\n✅ All Exam Strategy tests passed!")
