"""Terminal interview: asks questions and follows up on weak answers."""

import random
from pathlib import Path

from interview_trainer.config import Settings
from interview_trainer.graph import InterviewState, Turn, build_graph
from interview_trainer.llm import GigaChatClient
from interview_trainer.questions import load_questions

QUESTIONS_PATH = Path("data/questions.yaml")
QUESTIONS_PER_INTERVIEW = 5


def print_summary(turns: list[Turn]) -> None:
    print("\nСобеседование окончено. Итог:")
    for number, turn in enumerate(turns, start=1):
        verdict = "слабо, было уточнение" if turn.is_weak else "норм"
        print(f"{number}. {turn.question.text}")
        print(f"   Оценка: {verdict}")


def main() -> None:
    questions = load_questions(QUESTIONS_PATH)
    picked = random.sample(questions, QUESTIONS_PER_INTERVIEW)
    start = InterviewState(
        questions=picked,
        index=0,
        answer="",
        is_weak=False,
        follow_up=None,
        follow_up_answer=None,
        turns=[],
    )

    llm = GigaChatClient(Settings())
    try:
        result = build_graph(llm).invoke(start)
    finally:
        llm.close()
    print_summary(result["turns"])


if __name__ == "__main__":
    main()
