"""Tests for Teacher Analytics Agent."""

import json
from backend.agents.teacher_analytics_agent import TeacherAnalyticsAgent

# Load sample students
with open("data/sample_students.json") as f:
    students = json.load(f)

agent = TeacherAnalyticsAgent()

print("=" * 60)
print("TEACHER ANALYTICS TEST")
print("=" * 60)

result = agent.analyze_class(students)

print(f"\n📊 Class Overview:")
print(f"   Class size: {result['class_size']}")
print(f"   Class average: {result['class_average']}")
print(f"   Avg attendance: {result['avg_attendance']}%")
print(f"   Avg study hours: {result['avg_study_hours']}h/week")

print(f"\n📚 Subject Difficulty (lowest avg = hardest):")
for subj, avg in result["subject_averages"].items():
    print(f"   {subj}: {avg}")
print(f"   Hardest: {result['hardest_subject']}")
print(f"   Easiest: {result['easiest_subject']}")

print(f"\n⚠️  High-Risk Students ({len(result['high_risk_students'])}):")
for s in result["high_risk_students"]:
    print(f"   {s['name']} — avg: {s['avg_score']}, risk: {s['risk_level']}, prob: {s['failure_probability']}")

# Assertions
assert result["class_size"] == 5, f"Expected 5 students, got {result['class_size']}"
assert result["hardest_subject"] is not None
assert len(result["high_risk_students"]) >= 1, "Should have at least 1 high-risk student"
assert result["class_average"] > 0

print(f"\n✅ All Teacher Analytics tests passed!")
