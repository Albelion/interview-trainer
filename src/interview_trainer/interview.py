"""Terminal interview: asks questions one by one and collects answers."""

import random
from dataclasses import dataclass
from pathlib import Path

from interview_trainer.questions import Question, load_questions

QUESTIONS_PATH = Path("data/questions.yaml")
QUESTIONS_PER_INTERVIEW = 5


@dataclass
class Turn:
    question: Question
    answer: str


def read_answer() -> str:
    while True:
        answer = input("> ").strip()
        if answer:
            return answer
        print("Пустой ответ. Напиши хоть что-нибудь, даже «не знаю».")


def run_interview(questions: list[Question], count: int) -> list[Turn]:
    picked = random.sample(questions, count)
    turns = []
    for number, question in enumerate(picked, start=1):
        print(f"\nВопрос {number}/{count}: {question.text}")
        answer = read_answer()
        turns.append(Turn(question=question, answer=answer))
    return turns


def main() -> None:
    questions = load_questions(QUESTIONS_PATH)
    turns = run_interview(questions, QUESTIONS_PER_INTERVIEW)
    print(f"\nСобеседование окончено. Вопросов: {len(turns)}.")


if __name__ == "__main__":
    main()
