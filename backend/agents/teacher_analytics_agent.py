"""Teacher Analytics Agent — Class-level performance analysis for educators."""

import pandas as pd
from backend.agents.performance_agent import PerformanceAgent
from backend.agents.risk_agent import RiskAgent


class TeacherAnalyticsAgent:

    def __init__(self):
        self._performance_agent = PerformanceAgent()
        self._risk_agent = RiskAgent()

    def analyze_class(self, students: list[dict]) -> dict:
        """
        Analyze class-level data to generate teacher insights.

        Args:
            students: list of student dicts with keys:
                name, student_id, scores, attendance,
                quiz_scores, assignment_completion, study_hours

        Returns:
            Teacher analytics report with class stats,
            at-risk students, and subject difficulty ranking.
        """
        all_scores: list[dict] = []
        student_reports: list[dict] = []

        for student in students:
            scores = student["scores"]
            all_scores.extend(scores)

            # Per-student performance
            perf = self._performance_agent.analyze_performance(scores)
            score_vals = [s["score"] for s in scores]
            avg_score = round(sum(score_vals) / len(score_vals), 2) if score_vals else 0

            # Risk assessment
            risk = self._risk_agent.predict_risk({
                "attendance": student["attendance"],
                "quiz_scores": student["quiz_scores"],
                "assignment_completion": student["assignment_completion"],
                "study_hours": student["study_hours"],
                "avg_score": avg_score,
            })

            student_reports.append({
                "student_id": student["student_id"],
                "name": student["name"],
                "avg_score": avg_score,
                "weak_subjects": perf["weak_subjects"],
                "strong_subjects": perf["strong_subjects"],
                "risk_level": risk["risk_level"],
                "failure_probability": risk["failure_probability"],
            })

        # Class-level metrics
        df = pd.DataFrame(all_scores)
        subject_avg = df.groupby("subject")["score"].mean().round(2)
        class_average = round(df["score"].mean(), 2)

        # Identify struggling students (high/critical risk OR avg < 50)
        high_risk_students = [
            r for r in student_reports
            if r["risk_level"] in ("high", "critical") or r["avg_score"] < 50
        ]

        # Subject difficulty ranking (lowest avg = hardest)
        subject_difficulty = subject_avg.sort_values().to_dict()
        hardest_subject = subject_avg.idxmin() if not subject_avg.empty else None
        easiest_subject = subject_avg.idxmax() if not subject_avg.empty else None

        # Attendance & engagement summary
        avg_attendance = round(
            sum(s["attendance"] for s in students) / len(students), 2
        ) if students else 0
        avg_study_hours = round(
            sum(s["study_hours"] for s in students) / len(students), 2
        ) if students else 0

        return {
            "class_size": len(students),
            "class_average": class_average,
            "avg_attendance": avg_attendance,
            "avg_study_hours": avg_study_hours,
            "hardest_subject": hardest_subject,
            "easiest_subject": easiest_subject,
            "subject_averages": subject_difficulty,
            "high_risk_students": [
                {
                    "name": s["name"],
                    "student_id": s["student_id"],
                    "avg_score": s["avg_score"],
                    "risk_level": s["risk_level"],
                    "failure_probability": s["failure_probability"],
                }
                for s in high_risk_students
            ],
            "student_reports": student_reports,
        }
