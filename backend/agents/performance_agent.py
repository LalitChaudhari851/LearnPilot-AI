import pandas as pd


class PerformanceAgent:

    def analyze_performance(self, student_data):
        """Analyze student performance data to identify weak and strong subjects."""
        df = pd.DataFrame(student_data)

        subject_scores = df.groupby("subject")["score"].mean()

        weak_subjects = subject_scores[subject_scores < 60]
        strong_subjects = subject_scores[subject_scores >= 60]

        return {
            "weak_subjects": weak_subjects.to_dict(),
            "strong_subjects": strong_subjects.to_dict(),
        }
