"""Reflection Agent — Evaluates improvement over time and recommends adjustments."""

import pandas as pd
from backend.models.schemas import TrendDirection


class ReflectionAgent:

    def evaluate_improvement(
        self,
        current_scores: list[dict],
        previous_scores: list[dict],
    ) -> dict:
        """
        Compare current vs previous scores to evaluate trend.

        Args:
            current_scores: list of {subject, score} dicts (recent)
            previous_scores: list of {subject, score} dicts (older)

        Returns:
            Reflection result with trend, changes, and recommendation.
        """
        current_df = pd.DataFrame(current_scores)
        previous_df = pd.DataFrame(previous_scores)

        current_avg = current_df.groupby("subject")["score"].mean()
        previous_avg = previous_df.groupby("subject")["score"].mean()

        # Find common subjects
        common_subjects = current_avg.index.intersection(previous_avg.index)

        improving = []
        declining = []

        for subject in common_subjects:
            diff = current_avg[subject] - previous_avg[subject]
            if diff > 2:  # improved by more than 2 points
                improving.append(subject)
            elif diff < -2:  # declined by more than 2 points
                declining.append(subject)

        # Overall score change
        overall_current = current_avg.mean()
        overall_previous = previous_avg.mean()
        score_change = round(overall_current - overall_previous, 2)

        # Determine trend
        if score_change > 3:
            trend = TrendDirection.IMPROVING
        elif score_change < -3:
            trend = TrendDirection.DECLINING
        else:
            trend = TrendDirection.STABLE

        # Generate recommendation
        recommendation = self._generate_recommendation(
            trend, improving, declining, score_change,
        )

        return {
            "trend": trend.value,
            "score_change": score_change,
            "improvement_subjects": improving,
            "declining_subjects": declining,
            "recommendation": recommendation,
        }

    def _generate_recommendation(
        self,
        trend: TrendDirection,
        improving: list[str],
        declining: list[str],
        score_change: float,
    ) -> str:
        """Generate a human-readable recommendation based on reflection."""
        if trend == TrendDirection.IMPROVING:
            msg = f"Great progress! Overall scores improved by {score_change} points. "
            if improving:
                msg += f"Strong improvement in: {', '.join(improving)}. "
            msg += "Continue the current study plan."
            return msg

        elif trend == TrendDirection.DECLINING:
            msg = f"Attention needed — scores declined by {abs(score_change)} points. "
            if declining:
                msg += f"Subjects needing urgent focus: {', '.join(declining)}. "
            msg += "Recommend increasing study hours and scheduling revision sessions."
            return msg

        else:
            msg = f"Performance is stable (change: {score_change} points). "
            if declining:
                msg += f"Watch these subjects closely: {', '.join(declining)}. "
            if improving:
                msg += f"Positive trend in: {', '.join(improving)}. "
            msg += "Consider fine-tuning the study plan for better results."
            return msg
