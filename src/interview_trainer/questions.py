from dataclasses import dataclass
from pathlib import Path

import yaml


@dataclass
class Question:
    id: str
    topic: str
    text: str
    key_points: list[str]


def load_questions(path: Path) -> list[Question]:
    with path.open(encoding="utf-8") as file:
        items = yaml.safe_load(file)

    questions = []
    for item in items:
        question = Question(
            id=item["id"],
            topic=item["topic"],
            text=item["question"],
            key_points=item["key_points"],
        )
        questions.append(question)
    return questions
