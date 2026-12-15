"""Tests for Reflection Agent."""

from backend.agents.reflection_agent import ReflectionAgent

agent = ReflectionAgent()

# Test 1: Improving student
print("=" * 50)
print("TEST 1: Improving student")
result = agent.evaluate_improvement(
    current_scores=[
        {"subject": "Physics", "score": 65},
        {"subject": "Math", "score": 80},
        {"subject": "Chemistry", "score": 75},
    ],
    previous_scores=[
        {"subject": "Physics", "score": 42},
        {"subject": "Math", "score": 72},
        {"subject": "Chemistry", "score": 68},
    ],
)
print(f"  Trend: {result['trend']}")
print(f"  Score change: {result['score_change']}")
print(f"  Improving: {result['improvement_subjects']}")
print(f"  Declining: {result['declining_subjects']}")
print(f"  Recommendation: {result['recommendation']}")
assert result["trend"] == "improving"

# Test 2: Declining student
print("\nTEST 2: Declining student")
result = agent.evaluate_improvement(
    current_scores=[
        {"subject": "Physics", "score": 30},
        {"subject": "Math", "score": 40},
        {"subject": "Chemistry", "score": 35},
    ],
    previous_scores=[
        {"subject": "Physics", "score": 55},
        {"subject": "Math", "score": 62},
        {"subject": "Chemistry", "score": 58},
    ],
)
print(f"  Trend: {result['trend']}")
print(f"  Score change: {result['score_change']}")
print(f"  Declining: {result['declining_subjects']}")
print(f"  Recommendation: {result['recommendation']}")
assert result["trend"] == "declining"

# Test 3: Stable student
print("\nTEST 3: Stable student")
result = agent.evaluate_improvement(
    current_scores=[
        {"subject": "Physics", "score": 70},
        {"subject": "Math", "score": 72},
    ],
    previous_scores=[
        {"subject": "Physics", "score": 69},
        {"subject": "Math", "score": 71},
    ],
)
print(f"  Trend: {result['trend']}")
print(f"  Score change: {result['score_change']}")
assert result["trend"] == "stable"

print("\n✅ All Reflection Agent tests passed!")
