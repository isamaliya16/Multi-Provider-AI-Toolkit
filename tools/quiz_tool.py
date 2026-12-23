"""
quiz_tool.py - Tool 3: Notes Quiz Maker.
"""

from core.schemas import Quiz
from tools.helpers import ask


def count_words(text):
    return len(text.split())


def quiz_maker(provider, notes, n_questions):
    system = ("[task: quiz]\nYou make multiple-choice quizzes. Use ONLY facts that are written in the "
              "notes. Each question has exactly 4 options. correct_index is 0, 1, 2 or 3.")
    user = f"Number of questions: {n_questions}\nNOTES:\n{notes}"

    def check_count(data):
        if len(data.questions) != n_questions:
            raise ValueError(f"I asked for {n_questions} questions but got {len(data.questions)}")

    return ask(Quiz, system, user, provider, "quiz_maker", check=check_count)
