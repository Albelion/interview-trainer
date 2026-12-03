import pytest
from pydantic import BaseModel, ValidationError

from interview_trainer.graph import Turn
from interview_trainer.judge import Grade, format_turn, grade_turn
from interview_trainer.questions import Question

QUESTION = Question(id="rag", topic="RAG", text="Что такое RAG?", key_points=["поиск", "генерация"])
GRADE = Grade(missed=["генерация"], completeness=1, accuracy=2, example=0, clarity=2)


class FakeJudgeLLM:
    def __init__(self) -> None:
        self.calls: list[tuple[str, str]] = []

    def ask_structured[T: BaseModel](self, system: str, user: str, schema: type[T]) -> T:
        self.calls.append((system, user))
        return GRADE


def make_turn(follow_up: str | None = None, follow_up_answer: str | None = None) -> Turn:
    return Turn(
        question=QUESTION,
        answer="что-то ищем",
        is_weak=follow_up is not None,
        follow_up=follow_up,
        follow_up_answer=follow_up_answer,
    )


def test_format_turn_without_follow_up() -> None:
    assert format_turn(make_turn()) == "<answer>что-то ищем</answer>"


def test_format_turn_with_follow_up() -> None:
    text = format_turn(make_turn("А потом что?", "генерируем ответ"))

    assert "<answer>что-то ищем</answer>" in text
    assert "Уточнение интервьюера: А потом что?" in text
    assert "<answer>генерируем ответ</answer>" in text


def test_grade_turn_keeps_answer_out_of_system() -> None:
    llm = FakeJudgeLLM()

    grade = grade_turn(make_turn(), llm)

    system, user = llm.calls[0]
    assert grade == GRADE
    assert "Что такое RAG?" in system
    assert "что-то ищем" not in system
    assert "что-то ищем" in user


def test_grade_rejects_score_out_of_range() -> None:
    with pytest.raises(ValidationError):
        Grade(missed=[], completeness=4, accuracy=0, example=0, clarity=0)
