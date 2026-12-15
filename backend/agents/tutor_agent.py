"""AI Tutor Agent — concept explanations, practice questions, and adaptive hints.

Provides three core capabilities:
1. **explain_concept** — clear, student-friendly explanations
2. **generate_questions** — practice problems graded by difficulty
3. **provide_hint** — progressive hints that guide without giving the answer

When an OpenAI API key is available the agent delegates to an LLM.
Otherwise it falls back to a rich rule-based engine so the platform
remains fully functional without external API calls.
"""

from __future__ import annotations

import os
import random
from datetime import datetime, timezone


# ── Rule-based knowledge store ───────────────────────────────────────

_EXPLANATIONS: dict[str, str] = {
    "Algebra": (
        "Algebra is the branch of mathematics that uses letters and symbols "
        "to represent numbers and quantities in formulas and equations. "
        "For example, in the equation 2x + 3 = 7, 'x' is the unknown we solve for. "
        "Key concepts: variables, expressions, equations, and inequalities."
    ),
    "Calculus": (
        "Calculus studies how things change. It has two main branches: "
        "Differential calculus (rates of change and slopes) and "
        "Integral calculus (accumulation of quantities and areas). "
        "For example, a derivative tells you the speed of a car at any instant."
    ),
    "Mechanics": (
        "Mechanics is the study of motion and forces. Newton's three laws form "
        "the foundation: (1) Objects at rest stay at rest, (2) F = ma, "
        "(3) Every action has an equal and opposite reaction. "
        "It covers kinematics, dynamics, work, energy, and momentum."
    ),
    "Organic Chemistry": (
        "Organic Chemistry studies carbon-containing compounds. Carbon atoms can "
        "form four bonds, creating diverse structures — chains, rings, and branches. "
        "Key topics: functional groups, reaction mechanisms (SN1, SN2, E1, E2), "
        "and stereochemistry."
    ),
    "Genetics": (
        "Genetics studies heredity — how traits pass from parents to offspring. "
        "DNA carries genetic information in sequences of bases (A, T, G, C). "
        "Mendel's laws (segregation, independent assortment) explain inheritance "
        "patterns. Modern genetics also covers mutations, gene expression, and epigenetics."
    ),
}

_QUESTION_BANK: dict[str, list[dict]] = {
    "Algebra": [
        {"difficulty": "easy", "question": "Solve for x: 2x + 4 = 10", "answer": "x = 3"},
        {"difficulty": "medium", "question": "Factor: x² + 5x + 6", "answer": "(x + 2)(x + 3)"},
        {"difficulty": "hard", "question": "Solve: |2x - 3| > 5", "answer": "x < -1 or x > 4"},
    ],
    "Calculus": [
        {"difficulty": "easy", "question": "Find d/dx of 3x²", "answer": "6x"},
        {"difficulty": "medium", "question": "Evaluate ∫(2x + 1)dx", "answer": "x² + x + C"},
        {"difficulty": "hard", "question": "Find d/dx of ln(sin(x))", "answer": "cot(x)"},
    ],
    "Mechanics": [
        {"difficulty": "easy", "question": "A 5 kg object accelerates at 2 m/s². What is the force?", "answer": "10 N (F = ma)"},
        {"difficulty": "medium", "question": "A ball is thrown up at 20 m/s. Find max height. (g=10)", "answer": "20 m"},
        {"difficulty": "hard", "question": "Two blocks (3 kg, 5 kg) on a frictionless surface are connected by a string. A 40 N force pulls the 5 kg block. Find tension.", "answer": "15 N"},
    ],
}

_HINT_CHAINS: dict[str, list[str]] = {
    "Algebra": [
        "Start by isolating the variable on one side of the equation.",
        "Use inverse operations — if something is added, subtract it from both sides.",
        "Check your answer by substituting it back into the original equation.",
    ],
    "Calculus": [
        "Identify the rule to apply: power rule, chain rule, or product rule?",
        "For derivatives, bring the exponent down and reduce it by one.",
        "For integrals, reverse the process — increase the exponent by one and divide.",
    ],
    "Mechanics": [
        "Draw a free-body diagram showing all forces acting on the object.",
        "Apply Newton's second law: ΣF = ma along each axis.",
        "Check units — force in Newtons, mass in kg, acceleration in m/s².",
    ],
}


# ── Agent class ──────────────────────────────────────────────────────

class TutorAgent:
    """AI tutor providing explanations, questions, and hints.

    Uses an LLM when ``OPENAI_API_KEY`` is set, otherwise falls back to
    a built-in rule-based engine.
    """

    def __init__(self):
        self._llm_available = bool(os.getenv("OPENAI_API_KEY"))

    # ── Public API ───────────────────────────────────────────────────

    def explain_concept(self, concept: str, detail_level: str = "normal") -> dict:
        """Generate a student-friendly explanation of a concept.

        Parameters
        ----------
        concept : str
            Topic name (e.g. "Algebra", "Mechanics").
        detail_level : str
            One of "brief", "normal", "detailed".
        """
        if self._llm_available:
            explanation = self._llm_explain(concept, detail_level)
        else:
            explanation = self._rule_explain(concept, detail_level)

        return {
            "concept": concept,
            "detail_level": detail_level,
            "explanation": explanation,
            "source": "llm" if self._llm_available else "rule_engine",
            "generated_at": datetime.now(timezone.utc).isoformat(),
        }

    def generate_questions(
        self,
        concept: str,
        count: int = 3,
        difficulty: str | None = None,
    ) -> dict:
        """Generate practice questions for a concept.

        Parameters
        ----------
        count : int
            Number of questions to generate.
        difficulty : str or None
            Filter by "easy", "medium", or "hard". None = mixed.
        """
        if self._llm_available:
            questions = self._llm_questions(concept, count, difficulty)
        else:
            questions = self._rule_questions(concept, count, difficulty)

        return {
            "concept": concept,
            "difficulty": difficulty or "mixed",
            "questions": questions,
            "count": len(questions),
            "source": "llm" if self._llm_available else "rule_engine",
        }

    def provide_hint(
        self,
        concept: str,
        question: str = "",
        hint_level: int = 1,
    ) -> dict:
        """Provide a progressive hint that guides without revealing the answer.

        Parameters
        ----------
        hint_level : int
            1 = gentle nudge, 2 = more specific, 3 = almost the answer.
        """
        if self._llm_available:
            hint = self._llm_hint(concept, question, hint_level)
        else:
            hint = self._rule_hint(concept, hint_level)

        return {
            "concept": concept,
            "hint_level": hint_level,
            "hint": hint,
            "next_hint_available": hint_level < 3,
            "source": "llm" if self._llm_available else "rule_engine",
        }

    # ── Rule-based fallbacks ─────────────────────────────────────────

    def _rule_explain(self, concept: str, detail_level: str) -> str:
        base = _EXPLANATIONS.get(concept)
        if base is None:
            return (
                f"{concept} is an important academic topic. "
                f"To master it, start with the fundamentals and build up through "
                f"practice problems and concept maps. Consult your textbook for "
                f"detailed theory and worked examples."
            )
        if detail_level == "brief":
            return base.split(". ")[0] + "."
        if detail_level == "detailed":
            return (
                base + " To deepen understanding, work through progressively "
                "harder problems, create concept maps linking related ideas, "
                "and try explaining the concept to someone else."
            )
        return base

    @staticmethod
    def _rule_questions(concept: str, count: int, difficulty: str | None) -> list[dict]:
        bank = _QUESTION_BANK.get(concept, [])
        if not bank:
            return [
                {
                    "difficulty": difficulty or "medium",
                    "question": f"Practice problem {i+1} for {concept}: "
                                f"Review the key formulas and solve a textbook exercise.",
                    "answer": "Refer to your course material for the solution.",
                }
                for i in range(count)
            ]
        if difficulty:
            filtered = [q for q in bank if q["difficulty"] == difficulty]
            pool = filtered if filtered else bank
        else:
            pool = bank
        selected = random.sample(pool, min(count, len(pool)))
        if len(selected) < count:
            selected = (selected * ((count // len(selected)) + 1))[:count]
        return selected

    @staticmethod
    def _rule_hint(concept: str, hint_level: int) -> str:
        chain = _HINT_CHAINS.get(concept, [
            "Read the problem carefully and identify what is given vs. what is asked.",
            "Write down the relevant formulas or definitions.",
            "Substitute the known values and solve step by step.",
        ])
        idx = min(hint_level - 1, len(chain) - 1)
        return chain[idx]

    # ── LLM integration stubs ────────────────────────────────────────

    def _llm_explain(self, concept: str, detail_level: str) -> str:
        """Generate explanation via OpenAI. Falls back on error."""
        try:
            from openai import OpenAI
            client = OpenAI()
            resp = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are an expert tutor. Explain concepts clearly for students."},
                    {"role": "user", "content": f"Explain '{concept}' at a {detail_level} level of detail."},
                ],
                max_tokens=500,
            )
            return resp.choices[0].message.content or self._rule_explain(concept, detail_level)
        except Exception:
            return self._rule_explain(concept, detail_level)

    def _llm_questions(self, concept: str, count: int, difficulty: str | None) -> list[dict]:
        try:
            from openai import OpenAI
            import json as _json
            client = OpenAI()
            diff_str = f" at {difficulty} difficulty" if difficulty else ""
            resp = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "Generate practice questions as JSON array with keys: difficulty, question, answer."},
                    {"role": "user", "content": f"Generate {count} practice questions for '{concept}'{diff_str}."},
                ],
                max_tokens=800,
            )
            content = resp.choices[0].message.content or "[]"
            return _json.loads(content)
        except Exception:
            return self._rule_questions(concept, count, difficulty)

    def _llm_hint(self, concept: str, question: str, hint_level: int) -> str:
        try:
            from openai import OpenAI
            client = OpenAI()
            resp = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "Give a progressive hint without revealing the answer."},
                    {"role": "user", "content": f"Concept: {concept}. Question: {question}. Hint level {hint_level}/3."},
                ],
                max_tokens=200,
            )
            return resp.choices[0].message.content or self._rule_hint(concept, hint_level)
        except Exception:
            return self._rule_hint(concept, hint_level)
