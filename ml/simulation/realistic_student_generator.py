"""Realistic Student Data Generator for LearnPilot AI.

Generates 2000+ students with:
- 8 subjects with correlated scores
- Semester-based progression
- Realistic correlations (attendance ↔ scores, engagement ↔ improvement)
- Exam results (midterm/final)
- Dropout simulation
- Time-series weekly logs
"""

from __future__ import annotations

import json
import numpy as np
import pandas as pd
from pathlib import Path
from datetime import datetime, timedelta


SUBJECTS = [
    "Mathematics", "Physics", "Chemistry", "Biology",
    "English", "Computer Science", "History", "Economics"
]

SCHOOLS = [
    "Delhi Public School", "St. Xavier's Academy", "Modern High School",
    "Sunrise International", "Global Tech Institute"
]

GRADES = ["9th", "10th", "11th", "12th"]


def generate_realistic_students(
    n_students: int = 2000,
    n_semesters: int = 3,
    seed: int = 42,
) -> dict:
    """Generate a rich, correlated dataset of student records.

    Returns dict with 'students' (list of student dicts) and 'weekly_logs' (list of weekly log dicts).
    """
    rng = np.random.RandomState(seed)

    students = []
    weekly_logs = []
    base_date = datetime(2025, 7, 1)

    for i in range(n_students):
        student_id = f"STU{i + 1:04d}"
        name = _generate_name(rng, i)
        gender = rng.choice(["M", "F"], p=[0.52, 0.48])
        grade = rng.choice(GRADES, p=[0.3, 0.3, 0.25, 0.15])
        school = rng.choice(SCHOOLS)

        # Base characteristics (latent ability, motivation, home support)
        ability = rng.normal(65, 18)  # latent academic ability
        motivation = rng.beta(2.5, 2.5) * 100  # 0-100
        home_support = rng.beta(3, 2) * 100

        # Attendance correlated with motivation
        attendance = np.clip(
            motivation * 0.6 + home_support * 0.2 + rng.normal(10, 8), 30, 100
        )

        # Study hours correlated with motivation
        study_hours = np.clip(
            motivation * 0.25 + rng.normal(5, 4), 2, 40
        )

        # Engagement correlated with motivation and ability
        engagement = np.clip(
            motivation * 0.4 + ability * 0.15 + rng.normal(10, 8), 10, 100
        )

        # Assignment completion correlated with motivation
        assignment_completion = np.clip(
            motivation * 0.5 + home_support * 0.2 + rng.normal(10, 10), 20, 100
        )

        # Subject scores — correlated with ability + subject-specific noise
        semester_records = []
        prev_scores = {}

        dropped_out = False

        for sem in range(n_semesters):
            if dropped_out:
                break

            sem_scores = {}
            for subj in SUBJECTS:
                # Subject difficulty modifier
                difficulty = _subject_difficulty(subj, rng)

                # Score = ability + attendance factor + engagement factor + noise
                base = (
                    ability * 0.5
                    + attendance * 0.15
                    + engagement * 0.1
                    + study_hours * 0.3
                    - difficulty * 0.3
                    + rng.normal(0, 8)
                )

                # Semester progression: slight improvement if motivated
                if sem > 0 and subj in prev_scores:
                    improvement = (motivation - 50) * 0.05 + rng.normal(0, 2)
                    base = prev_scores[subj] + improvement

                score = float(np.clip(base, 5, 100))
                sem_scores[subj] = round(score, 1)

            # Midterm and final exams
            midterm = float(np.clip(np.mean(list(sem_scores.values())) + rng.normal(0, 5), 0, 100))
            final = float(np.clip(np.mean(list(sem_scores.values())) + rng.normal(2, 4), 0, 100))

            semester_records.append({
                "semester": sem + 1,
                "scores": sem_scores,
                "midterm_avg": round(midterm, 1),
                "final_avg": round(final, 1),
            })

            prev_scores = sem_scores

            # Dropout simulation: very low performers may drop out
            if sem >= 1 and np.mean(list(sem_scores.values())) < 25 and rng.random() < 0.3:
                dropped_out = True

        # Latest scores for risk computation
        latest = semester_records[-1] if semester_records else {}
        avg_score = round(float(np.mean(list(latest.get("scores", {}).values()))), 1) if latest else 0

        # Risk level
        risk_level = _compute_risk(avg_score, attendance, assignment_completion)

        students.append({
            "student_id": student_id,
            "name": name,
            "gender": gender,
            "grade": grade,
            "school": school,
            "attendance": round(float(attendance), 1),
            "study_hours": round(float(study_hours), 1),
            "engagement": round(float(engagement), 1),
            "assignment_completion": round(float(assignment_completion), 1),
            "avg_score": avg_score,
            "risk_level": risk_level,
            "dropped_out": dropped_out,
            "semesters": semester_records,
            "scores": [
                {"subject": subj, "score": latest.get("scores", {}).get(subj, 0)}
                for subj in SUBJECTS
            ] if latest else [],
        })

        # Generate weekly logs (last 12 weeks)
        for week in range(12):
            week_date = base_date + timedelta(weeks=week)
            weekly_score_delta = rng.normal(0, 2) + (motivation - 50) * 0.02
            weekly_logs.append({
                "student_id": student_id,
                "week": week + 1,
                "date": week_date.strftime("%Y-%m-%d"),
                "study_hours": round(float(np.clip(study_hours + rng.normal(0, 2), 0, 42)), 1),
                "attendance_pct": round(float(np.clip(attendance + rng.normal(0, 5), 0, 100)), 1),
                "score_delta": round(float(weekly_score_delta), 2),
                "engagement_score": round(float(np.clip(engagement + rng.normal(0, 5), 0, 100)), 1),
            })

    return {
        "students": students,
        "weekly_logs": weekly_logs,
        "metadata": {
            "total_students": len(students),
            "subjects": SUBJECTS,
            "schools": SCHOOLS,
            "grades": GRADES,
            "n_semesters": n_semesters,
            "generated_at": datetime.now().isoformat(),
        }
    }


def _generate_name(rng, idx: int) -> str:
    first_names = [
        "Arjun", "Priya", "Rahul", "Sneha", "Karan", "Aarav", "Ishaan", "Meera",
        "Rohan", "Ananya", "Vikram", "Diya", "Aditya", "Kavya", "Nikhil", "Riya",
        "Siddharth", "Pooja", "Amit", "Deepika", "Rajesh", "Nisha", "Varun",
        "Shreya", "Manish", "Tanvi", "Akash", "Simran", "Gaurav", "Neha"
    ]
    last_names = [
        "Sharma", "Patel", "Verma", "Gupta", "Singh", "Kumar", "Joshi", "Reddy",
        "Nair", "Chauhan", "Mishra", "Rao", "Desai", "Bhat", "Kapoor"
    ]
    return f"{rng.choice(first_names)} {rng.choice(last_names)}"


def _subject_difficulty(subject: str, rng) -> float:
    base_difficulty = {
        "Mathematics": 20, "Physics": 18, "Chemistry": 15, "Biology": 12,
        "English": 8, "Computer Science": 14, "History": 10, "Economics": 13,
    }
    return base_difficulty.get(subject, 12) + rng.normal(0, 3)


def _compute_risk(avg_score: float, attendance: float, assignment_completion: float) -> str:
    risk = 0
    if avg_score < 40: risk += 3
    elif avg_score < 55: risk += 2
    elif avg_score < 65: risk += 1

    if attendance < 50: risk += 2
    elif attendance < 70: risk += 1

    if assignment_completion < 40: risk += 2
    elif assignment_completion < 60: risk += 1

    if risk >= 5: return "critical"
    if risk >= 3: return "high"
    if risk >= 2: return "medium"
    return "low"


def generate_and_save(n_students: int = 2000, seed: int = 42) -> dict:
    """Generate realistic data and save to disk."""
    data = generate_realistic_students(n_students=n_students, seed=seed)

    data_dir = Path(__file__).resolve().parent.parent.parent / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    # Save students JSON
    with open(data_dir / "realistic_students.json", "w", encoding="utf-8") as f:
        json.dump(data["students"], f, indent=2)

    # Save weekly logs CSV
    df_logs = pd.DataFrame(data["weekly_logs"])
    df_logs.to_csv(data_dir / "weekly_logs.csv", index=False)

    # Save summary CSV
    df_students = pd.DataFrame([{
        "student_id": s["student_id"],
        "name": s["name"],
        "gender": s["gender"],
        "grade": s["grade"],
        "school": s["school"],
        "attendance": s["attendance"],
        "study_hours": s["study_hours"],
        "engagement": s["engagement"],
        "assignment_completion": s["assignment_completion"],
        "avg_score": s["avg_score"],
        "risk_level": s["risk_level"],
        "dropped_out": s["dropped_out"],
    } for s in data["students"]])
    df_students.to_csv(data_dir / "realistic_students.csv", index=False)

    return data["metadata"]


if __name__ == "__main__":
    meta = generate_and_save(n_students=2000)
    print(f"Generated {meta['total_students']} students")
    print(f"Saved to data/ directory at {meta['generated_at']}")
