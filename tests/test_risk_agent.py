"""Tests for Risk Agent."""

from backend.agents.risk_agent import RiskAgent

agent = RiskAgent()

# Test 1: High-risk student (low everything)
print("=" * 50)
print("TEST 1: High-risk student")
result = agent.predict_risk({
    "attendance": 48,
    "quiz_scores": 30,
    "assignment_completion": 35,
    "study_hours": 4,
    "avg_score": 37,
})
print(f"  Failure probability: {result['failure_probability']}")
print(f"  Risk level: {result['risk_level']}")
print(f"  Risk factors: {result['risk_factors']}")
assert result["risk_level"] in ("high", "critical"), f"Expected high/critical, got {result['risk_level']}"

# Test 2: Low-risk student (high everything)
print("\nTEST 2: Low-risk student")
result = agent.predict_risk({
    "attendance": 95,
    "quiz_scores": 88,
    "assignment_completion": 96,
    "study_hours": 22,
    "avg_score": 88,
})
print(f"  Failure probability: {result['failure_probability']}")
print(f"  Risk level: {result['risk_level']}")
print(f"  Risk factors: {result['risk_factors']}")
assert result["risk_level"] == "low", f"Expected low, got {result['risk_level']}"

# Test 3: Medium-risk student
print("\nTEST 3: Medium-risk student")
result = agent.predict_risk({
    "attendance": 65,
    "quiz_scores": 50,
    "assignment_completion": 55,
    "study_hours": 10,
    "avg_score": 53,
})
print(f"  Failure probability: {result['failure_probability']}")
print(f"  Risk level: {result['risk_level']}")
print(f"  Risk factors: {result['risk_factors']}")

print("\n✅ All Risk Agent tests passed!")
