"""Unit tests for the simulation and evaluation modules."""

import pytest


class TestStudentGenerator:

    def test_generate_returns_list(self):
        from ml.simulation.student_generator import generate_students
        students = generate_students(n_students=10, seed=1)
        assert isinstance(students, list)
        assert len(students) == 10

    def test_student_has_required_fields(self):
        from ml.simulation.student_generator import generate_students
        students = generate_students(n_students=5, seed=1)
        s = students[0]
        for key in ("student_id", "name", "scores", "attendance",
                     "quiz_scores", "assignment_completion", "study_hours"):
            assert key in s, f"Missing field: {key}"

    def test_scores_in_valid_range(self):
        from ml.simulation.student_generator import generate_students
        students = generate_students(n_students=20, seed=1)
        for s in students:
            for sc in s["scores"]:
                assert 0 <= sc["score"] <= 100

    def test_deterministic_with_seed(self):
        from ml.simulation.student_generator import generate_students
        a = generate_students(n_students=10, seed=99)
        b = generate_students(n_students=10, seed=99)
        assert a == b


class TestLearningSimulator:

    def test_simulation_runs(self):
        from ml.simulation.student_simulator import LearningSimulator
        sim = LearningSimulator(seed=1)
        result = sim.run_simulation(n_students=5, n_episodes=3)
        assert "episode_rewards" in result
        assert len(result["episode_rewards"]) == 3

    def test_scores_improve(self):
        from ml.simulation.student_simulator import LearningSimulator
        sim = LearningSimulator(seed=1)
        result = sim.run_simulation(n_students=10, n_episodes=10)
        # On average, scores should improve over episodes
        scores = result["episode_avg_scores"]
        assert scores[-1] >= scores[0], "Average scores should improve"
