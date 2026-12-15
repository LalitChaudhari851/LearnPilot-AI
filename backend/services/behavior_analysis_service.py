"""Student Behavior Analysis Service for LearnPilot AI.

Analyzes student behavioral patterns to generate actionable insights:
- Study duration analysis
- Completion rate trends
- Activity frequency patterns
- Engagement scoring
- Behavioral pattern detection
"""

from __future__ import annotations

from datetime import datetime, timezone


class BehaviorAnalysisService:
    """Analyze student behavioral data and produce engagement insights."""

    # ── Engagement weight configuration ──────────────────────────────

    WEIGHTS = {
        "study_hours": 0.25,
        "attendance": 0.25,
        "assignment_completion": 0.25,
        "quiz_scores": 0.25,
    }

    ENGAGEMENT_THRESHOLDS = {
        "highly_engaged": 80,
        "moderately_engaged": 60,
        "at_risk": 40,
        "disengaged": 0,
    }

    # ── Public API ───────────────────────────────────────────────────

    def analyze_behavior(self, student_data: dict) -> dict:
        """Run a full behavioral analysis on a single student.

        Parameters
        ----------
        student_data : dict
            Must contain: study_hours, attendance, assignment_completion,
            quiz_scores. Optionally: scores (list of score dicts).

        Returns
        -------
        dict
            Behavioral profile with engagement score, patterns, and recommendations.
        """
        study_analysis = self._analyze_study_duration(student_data)
        completion_analysis = self._analyze_completion_rate(student_data)
        activity_analysis = self._analyze_activity_frequency(student_data)
        engagement = self.get_engagement_score(student_data)
        patterns = self.detect_patterns(student_data)

        return {
            "student_id": student_data.get("student_id", "unknown"),
            "engagement": engagement,
            "study_duration": study_analysis,
            "completion_rate": completion_analysis,
            "activity_frequency": activity_analysis,
            "patterns": patterns,
            "analyzed_at": datetime.now(timezone.utc).isoformat(),
        }

    def get_engagement_score(self, student_data: dict) -> dict:
        """Compute a weighted engagement score (0-100).

        Combines study hours, attendance, assignment completion, and quiz
        performance into a single score with a descriptive label.
        """
        # Normalize study hours to 0-100 (cap at 25 hrs/week as "100 %")
        study_norm = min(student_data.get("study_hours", 0) / 25 * 100, 100)
        attendance = student_data.get("attendance", 0)
        completion = student_data.get("assignment_completion", 0)
        quiz = student_data.get("quiz_scores", 0)

        score = round(
            study_norm * self.WEIGHTS["study_hours"]
            + attendance * self.WEIGHTS["attendance"]
            + completion * self.WEIGHTS["assignment_completion"]
            + quiz * self.WEIGHTS["quiz_scores"],
            2,
        )

        level = "disengaged"
        for label, threshold in self.ENGAGEMENT_THRESHOLDS.items():
            if score >= threshold:
                level = label
                break

        return {
            "score": score,
            "level": level,
            "components": {
                "study_hours_normalized": round(study_norm, 2),
                "attendance": attendance,
                "assignment_completion": completion,
                "quiz_scores": quiz,
            },
        }

    def detect_patterns(self, student_data: dict) -> list[dict]:
        """Detect notable behavioral patterns and flag concerns.

        Returns a list of pattern objects, each with a type, description,
        and severity (info / warning / critical).
        """
        patterns: list[dict] = []
        study_hours = student_data.get("study_hours", 0)
        attendance = student_data.get("attendance", 0)
        completion = student_data.get("assignment_completion", 0)
        quiz = student_data.get("quiz_scores", 0)

        # ── Low study hours ──
        if study_hours < 5:
            patterns.append({
                "type": "insufficient_study_time",
                "description": f"Only {study_hours} hrs/week — well below the recommended 10–15 hrs.",
                "severity": "critical",
                "recommendation": "Set daily study goals and use a timer to track sessions.",
            })
        elif study_hours < 10:
            patterns.append({
                "type": "below_average_study_time",
                "description": f"{study_hours} hrs/week is below the class average.",
                "severity": "warning",
                "recommendation": "Add 1–2 focused study blocks per week.",
            })

        # ── Attendance gaps ──
        if attendance < 50:
            patterns.append({
                "type": "chronic_absence",
                "description": f"Attendance at {attendance}% — missing over half of classes.",
                "severity": "critical",
                "recommendation": "Schedule a parent-teacher meeting to address attendance barriers.",
            })
        elif attendance < 75:
            patterns.append({
                "type": "inconsistent_attendance",
                "description": f"Attendance at {attendance}% — frequent absences detected.",
                "severity": "warning",
                "recommendation": "Identify the days most often missed and create accountability.",
            })

        # ── Assignment completion ──
        if completion < 40:
            patterns.append({
                "type": "assignment_neglect",
                "description": f"Only {completion}% of assignments completed.",
                "severity": "critical",
                "recommendation": "Break assignments into smaller chunks with interim deadlines.",
            })

        # ── High effort, low results ──
        if study_hours >= 15 and quiz < 50:
            patterns.append({
                "type": "ineffective_study_strategy",
                "description": "High study hours but low quiz performance — study methods may be inefficient.",
                "severity": "warning",
                "recommendation": "Try active recall and spaced repetition instead of passive reading.",
            })

        # ── Strong performer ──
        if attendance >= 85 and completion >= 85 and quiz >= 80:
            patterns.append({
                "type": "high_performer",
                "description": "Excellent engagement across all metrics.",
                "severity": "info",
                "recommendation": "Consider advanced coursework or peer mentoring roles.",
            })

        return patterns

    # ── Internal analysis methods ────────────────────────────────────

    @staticmethod
    def _analyze_study_duration(data: dict) -> dict:
        hours = data.get("study_hours", 0)
        if hours < 5:
            category = "critically_low"
        elif hours < 10:
            category = "below_average"
        elif hours < 16:
            category = "adequate"
        elif hours < 22:
            category = "above_average"
        else:
            category = "exceptional"

        return {
            "weekly_hours": hours,
            "category": category,
            "daily_average": round(hours / 7, 1),
            "recommended_minimum": 10,
        }

    @staticmethod
    def _analyze_completion_rate(data: dict) -> dict:
        completion = data.get("assignment_completion", 0)
        return {
            "rate": completion,
            "status": (
                "excellent" if completion >= 90
                else "good" if completion >= 70
                else "needs_improvement" if completion >= 50
                else "critical"
            ),
            "gap_from_target": max(0, round(90 - completion, 1)),
        }

    @staticmethod
    def _analyze_activity_frequency(data: dict) -> dict:
        """Infer activity frequency from available proxy metrics."""
        attendance = data.get("attendance", 0)
        quiz = data.get("quiz_scores", 0)
        # Use attendance + quiz engagement as a proxy for frequency
        freq_score = round((attendance + quiz) / 2, 1)
        return {
            "frequency_score": freq_score,
            "level": (
                "daily_active" if freq_score >= 80
                else "regular" if freq_score >= 60
                else "sporadic" if freq_score >= 40
                else "inactive"
            ),
        }
