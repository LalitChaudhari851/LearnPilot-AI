from backend.agents.performance_agent import PerformanceAgent

data = [
    {"subject": "Physics", "score": 40},
    {"subject": "Physics", "score": 55},
    {"subject": "Math", "score": 72},
    {"subject": "Chemistry", "score": 81},
]

agent = PerformanceAgent()

result = agent.analyze_performance(data)

print("Weak Subjects:", result["weak_subjects"])
print("Strong Subjects:", result["strong_subjects"])
