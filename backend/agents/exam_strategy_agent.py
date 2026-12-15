"""Exam Strategy Agent — Creates optimized revision schedules before exams."""

from datetime import datetime, timedelta


class ExamStrategyAgent:

    # Study techniques mapped by priority
    TECHNIQUES = {
        "weak": [
            "Solve 20 practice problems",
            "Review key formulas & concepts",
            "Watch video explanations for difficult topics",
            "Attempt previous year questions",
        ],
        "medium": [
            "Quick revision of notes",
            "Solve 10 practice problems",
            "Take a timed mock quiz",
        ],
        "strong": [
            "Light revision of key formulas",
            "Solve 5 challenge problems",
            "Teach the concept to a peer (Feynman technique)",
        ],
    }

    def create_exam_plan(
        self,
        exam_days_remaining: int,
        weak_subjects: list[str],
        all_subject_scores: dict[str, float] | None = None,
        student_id: str | None = None,
    ) -> dict:
        """
        Generate a day-by-day exam revision schedule.

        Strategy:
        - First 40% of days → focus on weakest subjects
        - Middle 30% → mix weak + medium subjects
        - Final 30% → all subjects revision + mock tests

        Args:
            exam_days_remaining: number of days until exam
            weak_subjects: list of subject names that are weak
            all_subject_scores: optional dict {subject: avg_score} for all subjects
            student_id: optional student identifier
        """
        if exam_days_remaining < 1:
            return {
                "student_id": student_id,
                "error": "Exam is today or already passed!",
                "schedule": {},
            }

        # Classify subjects
        strong_subjects = []
        medium_subjects = []

        if all_subject_scores:
            for subj, score in all_subject_scores.items():
                if subj in weak_subjects:
                    continue
                if score >= 70:
                    strong_subjects.append(subj)
                else:
                    medium_subjects.append(subj)
        else:
            # Without scores, treat non-weak as strong
            strong_subjects = ["General Revision"]

        # Phase boundaries
        phase1_end = max(1, int(exam_days_remaining * 0.4))
        phase2_end = max(phase1_end + 1, int(exam_days_remaining * 0.7))

        schedule: dict[str, dict] = {}

        for day in range(1, exam_days_remaining + 1):
            day_label = f"Day {day}"

            if day <= phase1_end:
                # Phase 1: Focus on weak subjects
                phase = "Deep Focus (Weak Subjects)"
                idx = (day - 1) % len(weak_subjects) if weak_subjects else 0
                primary = weak_subjects[idx] if weak_subjects else "General"
                techniques = self.TECHNIQUES["weak"]

            elif day <= phase2_end:
                # Phase 2: Mix weak + medium
                phase = "Mixed Revision"
                all_review = weak_subjects + medium_subjects
                if not all_review:
                    all_review = weak_subjects or ["General"]
                idx = (day - phase1_end - 1) % len(all_review)
                primary = all_review[idx]
                techniques = self.TECHNIQUES["medium"] if primary in medium_subjects else self.TECHNIQUES["weak"]

            else:
                # Phase 3: All subjects + mock tests
                phase = "Final Revision & Mock Tests"
                all_subj = weak_subjects + medium_subjects + strong_subjects
                if not all_subj:
                    all_subj = ["General"]
                idx = (day - phase2_end - 1) % len(all_subj)
                primary = all_subj[idx]

                if primary in weak_subjects:
                    techniques = self.TECHNIQUES["weak"][:2]
                elif primary in strong_subjects:
                    techniques = self.TECHNIQUES["strong"]
                else:
                    techniques = self.TECHNIQUES["medium"]

                # Add mock test on last 2 days
                if day >= exam_days_remaining - 1:
                    techniques = techniques + ["📝 Take full mock test"]

            schedule[day_label] = {
                "phase": phase,
                "primary_subject": primary,
                "tasks": techniques[:3],  # Cap at 3 tasks per day
            }

        # Summary
        total_weak_days = phase1_end
        total_mixed_days = phase2_end - phase1_end
        total_final_days = exam_days_remaining - phase2_end

        return {
            "student_id": student_id,
            "exam_days_remaining": exam_days_remaining,
            "weak_subjects": weak_subjects,
            "strategy_summary": {
                "phase_1_deep_focus_days": total_weak_days,
                "phase_2_mixed_revision_days": total_mixed_days,
                "phase_3_final_revision_days": total_final_days,
            },
            "schedule": schedule,
            "tips": [
                "🕐 Study in 50-minute blocks with 10-minute breaks (Pomodoro)",
                "📖 Revise weakest topics first when energy is highest",
                "🧪 Take at least 2 full mock tests before the exam",
                "😴 Get 7-8 hours of sleep — memory consolidates during rest",
                "🚫 No new topics in the last 2 days — only revision",
            ],
        }
