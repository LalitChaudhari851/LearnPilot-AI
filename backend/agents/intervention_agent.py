"""Intervention Agent — Assigns targeted practice based on risk and weak subjects."""

from backend.models.schemas import InterventionType, RiskLevel


class InterventionAgent:

    # Intervention templates by action type
    TEMPLATES = {
        InterventionType.EXTRA_QUIZ: "Complete extra quiz set on {subject} — focus on weak areas",
        InterventionType.REVISION_SESSION: "Attend revision session for {subject} with guided examples",
        InterventionType.PRACTICE_SET: "Solve practice problem set for {subject} (20 questions)",
        InterventionType.TUTOR_RECOMMENDATION: "Book 1-on-1 tutoring session for {subject}",
        InterventionType.PARENT_NOTIFICATION: "Notify parents about declining {subject} performance",
    }

    def generate_interventions(
        self,
        student_id: str,
        weak_subjects: dict[str, float],
        risk_level: str,
        risk_factors: list[str],
    ) -> dict:
        """
        Generate intervention actions based on weak subjects and risk level.

        Higher risk → more aggressive interventions.
        """
        actions = []
        risk = RiskLevel(risk_level)

        for subject, avg_score in weak_subjects.items():
            # Everyone gets practice sets
            actions.append({
                "action_type": InterventionType.PRACTICE_SET.value,
                "subject": subject,
                "description": self.TEMPLATES[InterventionType.PRACTICE_SET].format(subject=subject),
                "priority": 2,
            })

            # Medium+ risk → extra quizzes
            if risk in (RiskLevel.MEDIUM, RiskLevel.HIGH, RiskLevel.CRITICAL):
                actions.append({
                    "action_type": InterventionType.EXTRA_QUIZ.value,
                    "subject": subject,
                    "description": self.TEMPLATES[InterventionType.EXTRA_QUIZ].format(subject=subject),
                    "priority": 2,
                })

            # High+ risk → revision sessions
            if risk in (RiskLevel.HIGH, RiskLevel.CRITICAL):
                actions.append({
                    "action_type": InterventionType.REVISION_SESSION.value,
                    "subject": subject,
                    "description": self.TEMPLATES[InterventionType.REVISION_SESSION].format(subject=subject),
                    "priority": 1,
                })

            # Critical → tutoring + parent notification
            if risk == RiskLevel.CRITICAL:
                actions.append({
                    "action_type": InterventionType.TUTOR_RECOMMENDATION.value,
                    "subject": subject,
                    "description": self.TEMPLATES[InterventionType.TUTOR_RECOMMENDATION].format(subject=subject),
                    "priority": 1,
                })
                actions.append({
                    "action_type": InterventionType.PARENT_NOTIFICATION.value,
                    "subject": subject,
                    "description": self.TEMPLATES[InterventionType.PARENT_NOTIFICATION].format(subject=subject),
                    "priority": 1,
                })

        # Sort by priority (1 = highest)
        actions.sort(key=lambda x: x["priority"])

        return {
            "student_id": student_id,
            "risk_level": risk_level,
            "actions": actions,
        }
