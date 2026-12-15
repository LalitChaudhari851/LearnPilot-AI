from langchain.chat_models import ChatOpenAI


class PlanningAgent:

    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-4o-mini")

    def create_plan(self, weak_subjects):
        """Create a weekly study schedule based on weak subjects."""
        prompt = f"""
        Create a weekly study schedule for a student.

        Weak subjects: {weak_subjects}

        Balance revision and practice.
        """

        response = self.llm.invoke(prompt)

        return response.content
