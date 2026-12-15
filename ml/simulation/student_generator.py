"""Synthetic student dataset generator for LearnPilot AI.

Generates realistic student learning histories matching the existing
``StudentRecord`` schema with score progressions over time.
"""

from __future__ import annotations

import csv
import random
from pathlib import Path

import numpy as np

SUBJECTS = ["Physics", "Math", "Chemistry", "English", "Biology"]

DATA_DIR = Path(__file__).resolve().parent.parent.parent / "data"
DEFAULT_OUTPUT = DATA_DIR / "simulated_students.csv"


def generate_students(
    n_students: int = 500,
    scores_per_subject: int = 3,
    seed: int = 42,
) -> list[dict]:
    """Generate synthetic student records.

    Each student gets multiple score entries per subject to simulate
    learning progression over time. Behavioral metrics (attendance,
    quiz_scores, study_hours, assignment_completion) are correlated
    with academic performance for realism.

    Parameters
    ----------
    n_students : int
        Number of students to generate.
    scores_per_subject : int
        Number of score entries per subject (simulating time steps).
    seed : int
        Random seed for reproducibility.

    Returns
    -------
    list[dict]
        List of student records matching ``StudentRecord`` schema.
    """
    rng = np.random.RandomState(seed)
    random.seed(seed)
    students: list[dict] = []

    first_names = [
        "Arjun", "Priya", "Rahul", "Sneha", "Karan", "Ananya", "Vikram",
        "Meera", "Aditya", "Pooja", "Rohan", "Neha", "Siddharth", "Kavya",
        "Amit", "Riya", "Harsh", "Simran", "Dev", "Ishita", "Nikhil",
        "Tanya", "Akash", "Divya", "Manish", "Shruti", "Raj", "Nisha",
        "Varun", "Pallavi",
    ]
    last_names = [
        "Sharma", "Patel", "Verma", "Gupta", "Singh", "Kumar", "Joshi",
        "Reddy", "Nair", "Rao", "Mehta", "Agarwal", "Mishra", "Iyer",
        "Das", "Bhat", "Chopra", "Thakur", "Malhotra", "Saxena",
    ]

    for i in range(n_students):
        student_id = f"SIM{i+1:05d}"
        name = f"{random.choice(first_names)} {random.choice(last_names)}"

        # Student archetype: base ability 20-95
        base_ability = rng.uniform(20, 95)
        # Growth rate: some students improve, some don't
        growth = rng.uniform(-2, 5)

        scores = []
        for subj in SUBJECTS:
            subject_offset = rng.uniform(-15, 15)
            for t in range(scores_per_subject):
                raw = base_ability + subject_offset + growth * t + rng.normal(0, 5)
                score = float(np.clip(round(raw, 1), 0, 100))
                scores.append({"subject": subj, "score": score})

        # Correlated behavioral metrics
        attendance = float(np.clip(round(base_ability + rng.normal(0, 10), 1), 10, 100))
        quiz_scores = float(np.clip(round(base_ability + rng.normal(-5, 12), 1), 5, 100))
        assignment_completion = float(np.clip(round(base_ability + rng.normal(0, 10), 1), 10, 100))
        study_hours = float(np.clip(round(base_ability / 4 + rng.normal(0, 3), 1), 1, 30))

        students.append({
            "student_id": student_id,
            "name": name,
            "scores": scores,
            "attendance": attendance,
            "quiz_scores": quiz_scores,
            "assignment_completion": assignment_completion,
            "study_hours": study_hours,
        })

    return students


def save_to_csv(students: list[dict], path: Path | str | None = None) -> str:
    """Flatten student records and save to CSV.

    Each row = one score entry. Student-level fields are repeated.
    """
    path = Path(path) if path else DEFAULT_OUTPUT
    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "student_id", "name", "subject", "score",
            "attendance", "quiz_scores", "assignment_completion", "study_hours",
        ])
        writer.writeheader()
        for s in students:
            for sc in s["scores"]:
                writer.writerow({
                    "student_id": s["student_id"],
                    "name": s["name"],
                    "subject": sc["subject"],
                    "score": sc["score"],
                    "attendance": s["attendance"],
                    "quiz_scores": s["quiz_scores"],
                    "assignment_completion": s["assignment_completion"],
                    "study_hours": s["study_hours"],
                })

    return str(path)


def generate_and_save(n_students: int = 500, seed: int = 42) -> dict:
    """Generate students and save to the default CSV path.

    Returns summary statistics.
    """
    students = generate_students(n_students=n_students, seed=seed)
    csv_path = save_to_csv(students)

    all_scores = [sc["score"] for s in students for sc in s["scores"]]

    return {
        "students_generated": len(students),
        "total_score_entries": len(all_scores),
        "csv_path": csv_path,
        "avg_score": round(float(np.mean(all_scores)), 2),
        "std_score": round(float(np.std(all_scores)), 2),
        "min_score": round(float(np.min(all_scores)), 2),
        "max_score": round(float(np.max(all_scores)), 2),
    }
