"""Concept Knowledge Graph Service — Subject prerequisite dependencies."""


class ConceptGraphService:
    """
    Represents concept dependencies for STEM subjects.
    Prevents students from advancing if prerequisites are weak.
    """

    def __init__(self):
        # Prerequisite graph: {concept: [prerequisite concepts]}
        self._prerequisites: dict[str, list[str]] = {
            # Math chain
            "Arithmetic": [],
            "Algebra": ["Arithmetic"],
            "Geometry": ["Arithmetic"],
            "Trigonometry": ["Algebra", "Geometry"],
            "Calculus": ["Algebra", "Trigonometry"],
            "Statistics": ["Algebra"],
            "Linear Algebra": ["Algebra"],
            "Differential Equations": ["Calculus", "Linear Algebra"],

            # Physics chain
            "Mechanics": ["Algebra", "Trigonometry"],
            "Thermodynamics": ["Algebra", "Calculus"],
            "Waves & Optics": ["Trigonometry", "Mechanics"],
            "Electromagnetism": ["Calculus", "Mechanics"],
            "Modern Physics": ["Electromagnetism", "Waves & Optics"],

            # Chemistry chain
            "Basic Chemistry": ["Arithmetic"],
            "Atomic Structure": ["Basic Chemistry"],
            "Chemical Bonding": ["Atomic Structure"],
            "Organic Chemistry": ["Chemical Bonding"],
            "Physical Chemistry": ["Algebra", "Basic Chemistry"],
            "Electrochemistry": ["Physical Chemistry", "Chemical Bonding"],

            # Biology chain
            "Cell Biology": [],
            "Genetics": ["Cell Biology"],
            "Ecology": ["Cell Biology"],
            "Human Physiology": ["Cell Biology", "Basic Chemistry"],
            "Molecular Biology": ["Genetics", "Chemical Bonding"],

            # CS chain
            "Programming Basics": ["Algebra"],
            "Data Structures": ["Programming Basics"],
            "Algorithms": ["Data Structures", "Statistics"],
        }

        # Map broad subjects to concept groups
        self._subject_concepts: dict[str, list[str]] = {
            "Math": ["Arithmetic", "Algebra", "Geometry", "Trigonometry",
                     "Calculus", "Statistics", "Linear Algebra"],
            "Physics": ["Mechanics", "Thermodynamics", "Waves & Optics",
                        "Electromagnetism", "Modern Physics"],
            "Chemistry": ["Basic Chemistry", "Atomic Structure",
                          "Chemical Bonding", "Organic Chemistry",
                          "Physical Chemistry", "Electrochemistry"],
            "Biology": ["Cell Biology", "Genetics", "Ecology",
                        "Human Physiology", "Molecular Biology"],
            "Computer Science": ["Programming Basics", "Data Structures",
                                 "Algorithms"],
        }

    def get_prerequisites(self, concept: str) -> list[str]:
        """Get direct prerequisites for a concept."""
        return self._prerequisites.get(concept, [])

    def get_full_prerequisite_chain(self, concept: str) -> list[str]:
        """Get the complete prerequisite chain (recursive) for a concept."""
        visited: set[str] = set()
        chain: list[str] = []

        def _dfs(c: str):
            if c in visited:
                return
            visited.add(c)
            for prereq in self._prerequisites.get(c, []):
                _dfs(prereq)
            chain.append(c)

        _dfs(concept)
        # Remove the concept itself from its own chain
        return [c for c in chain if c != concept]

    def get_learning_path(self, target_concept: str) -> list[str]:
        """
        Get ordered learning path from fundamentals to target concept.

        Returns concepts in the order they should be studied.
        """
        chain = self.get_full_prerequisite_chain(target_concept)
        chain.append(target_concept)
        return chain

    def find_prerequisite_gaps(
        self,
        weak_subjects: list[str],
    ) -> dict:
        """
        Given weak subjects, find which prerequisites are also weak.

        Returns:
            {
                "gaps": {subject: [weak prerequisites]},
                "recommended_path": [ordered concepts to study first],
            }
        """
        gaps: dict[str, list[str]] = {}
        all_prereq_concepts: set[str] = set()

        for subject in weak_subjects:
            # Check if it's a broad subject or a specific concept
            concepts = self._subject_concepts.get(subject, [subject])

            for concept in concepts:
                prereqs = self.get_full_prerequisite_chain(concept)
                # Find prereqs that belong to weak subjects
                weak_prereqs = []
                for prereq in prereqs:
                    # Check if the prereq belongs to any weak subject group
                    for weak_subj in weak_subjects:
                        subj_concepts = self._subject_concepts.get(
                            weak_subj, [weak_subj]
                        )
                        if prereq in subj_concepts:
                            weak_prereqs.append(prereq)
                            break

                if weak_prereqs:
                    gaps[concept] = weak_prereqs
                    all_prereq_concepts.update(weak_prereqs)

        # Build recommended study order
        recommended_path = self._topological_sort(all_prereq_concepts)

        return {
            "gaps": gaps,
            "weak_prerequisites": list(all_prereq_concepts),
            "recommended_study_order": recommended_path,
        }

    def get_full_graph(self) -> dict:
        """Return the entire prerequisite graph for visualization."""
        nodes: list[dict] = []
        edges: list[dict] = []

        for concept, prereqs in self._prerequisites.items():
            # Find which subject group this concept belongs to
            group = "Other"
            for subj, concepts in self._subject_concepts.items():
                if concept in concepts:
                    group = subj
                    break

            nodes.append({"id": concept, "group": group})
            for prereq in prereqs:
                edges.append({"from": prereq, "to": concept})

        return {
            "nodes": nodes,
            "edges": edges,
            "subject_groups": {
                subj: concepts
                for subj, concepts in self._subject_concepts.items()
            },
        }

    def check_readiness(self, target_concept: str, strong_concepts: list[str]) -> dict:
        """
        Check if a student is ready to learn a target concept.

        Returns readiness status and any missing prerequisites.
        """
        prereqs = self.get_full_prerequisite_chain(target_concept)
        missing = [p for p in prereqs if p not in strong_concepts]

        return {
            "target": target_concept,
            "is_ready": len(missing) == 0,
            "prerequisites": prereqs,
            "missing_prerequisites": missing,
            "readiness_pct": round(
                (len(prereqs) - len(missing)) / max(len(prereqs), 1) * 100, 1
            ),
        }

    def _topological_sort(self, concepts: set[str]) -> list[str]:
        """Topological sort of a subset of concepts."""
        visited: set[str] = set()
        result: list[str] = []

        def visit(c: str):
            if c in visited or c not in concepts:
                return
            visited.add(c)
            for prereq in self._prerequisites.get(c, []):
                visit(prereq)
            result.append(c)

        for c in concepts:
            visit(c)
        return result

    # ── Phase 5: Mastery tracking ────────────────────────────────────

    def get_next_concepts(self, mastered_concepts: list[str]) -> list[str]:
        """Suggest the next concepts a student is ready to learn.

        Returns concepts whose **all** prerequisites are in *mastered_concepts*.
        """
        mastered = set(mastered_concepts)
        ready: list[str] = []
        for concept, prereqs in self._prerequisites.items():
            if concept in mastered:
                continue
            if all(p in mastered for p in prereqs):
                ready.append(concept)
        return ready


class MasteryTracker:
    """Track per-student concept mastery levels (0-100).

    Mastery levels:
    - 0–39  : novice
    - 40–69 : developing
    - 70–89 : proficient
    - 90–100: mastered
    """

    MASTERY_LABELS = {
        90: "mastered",
        70: "proficient",
        40: "developing",
        0: "novice",
    }

    def __init__(self, graph: ConceptGraphService | None = None):
        self._graph = graph or ConceptGraphService()
        # {student_id: {concept: mastery_score}}
        self._mastery: dict[str, dict[str, float]] = {}

    def update_mastery(
        self,
        student_id: str,
        concept: str,
        score: float,
        alpha: float = 0.3,
    ) -> dict:
        """Update mastery level for a student on a concept.

        Uses exponential moving average: new = α·score + (1-α)·old.
        """
        if student_id not in self._mastery:
            self._mastery[student_id] = {}
        old = self._mastery[student_id].get(concept, 0.0)
        new_val = round(alpha * score + (1 - alpha) * old, 2)
        self._mastery[student_id][concept] = new_val

        return {
            "student_id": student_id,
            "concept": concept,
            "previous_mastery": old,
            "new_mastery": new_val,
            "label": self._label(new_val),
        }

    def get_mastery_report(self, student_id: str) -> dict:
        """Get a full mastery report for a student."""
        levels = self._mastery.get(student_id, {})
        report: dict[str, list[str]] = {
            "mastered": [],
            "proficient": [],
            "developing": [],
            "novice": [],
        }
        for concept, score in levels.items():
            report[self._label(score)].append(concept)

        mastered = set(levels.keys())
        next_concepts = self._graph.get_next_concepts(
            [c for c, s in levels.items() if s >= 70]
        )

        return {
            "student_id": student_id,
            "total_concepts_tracked": len(levels),
            "levels": {c: {"score": s, "label": self._label(s)} for c, s in levels.items()},
            "summary": {k: len(v) for k, v in report.items()},
            "next_recommended_concepts": next_concepts,
        }

    @classmethod
    def _label(cls, score: float) -> str:
        for threshold, label in cls.MASTERY_LABELS.items():
            if score >= threshold:
                return label
        return "novice"

