"""Tests for Intervention Agent."""

from backend.agents.intervention_agent import InterventionAgent

agent = InterventionAgent()

# Test 1: Critical risk — should get ALL intervention types
print("=" * 50)
print("TEST 1: Critical risk interventions")
result = agent.generate_interventions(
    student_id="STU001",
    weak_subjects={"Physics": 40, "Biology": 55},
    risk_level="critical",
    risk_factors=["Low attendance", "Poor quiz scores"],
)
print(f"  Total actions: {len(result['actions'])}")
for action in result["actions"]:
    print(f"  [{action['priority']}] {action['action_type']}: {action['description']}")
assert len(result["actions"]) >= 8, "Critical risk should generate many interventions"

# Test 2: Low risk — should get only practice sets
print("\nTEST 2: Low risk interventions")
result = agent.generate_interventions(
    student_id="STU002",
    weak_subjects={"English": 58},
    risk_level="low",
    risk_factors=[],
)
print(f"  Total actions: {len(result['actions'])}")
for action in result["actions"]:
    print(f"  [{action['priority']}] {action['action_type']}: {action['description']}")
assert len(result["actions"]) == 1, "Low risk should get only practice set"

print("\n✅ All Intervention Agent tests passed!")
