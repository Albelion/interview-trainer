"""Judge that grades a finished question by the rubric."""

from pydantic import BaseModel, Field

from interview_trainer.graph import Turn
from interview_trainer.llm import GigaChatClient
from interview_trainer.prompts import build_judge_system, wrap_answer


class Grade(BaseModel):
    missed: list[str]
    completeness: int = Field(ge=0, le=3)
    accuracy: int = Field(ge=0, le=3)
    example: int = Field(ge=0, le=3)
    clarity: int = Field(ge=0, le=3)


def format_turn(turn: Turn) -> str:
    text = wrap_answer(turn.answer)
    if turn.follow_up is not None and turn.follow_up_answer is not None:
        text += (
            f"\n\nУточнение интервьюера: {turn.follow_up}\n\n{wrap_answer(turn.follow_up_answer)}"
        )
    return text


def grade_turn(turn: Turn, llm: GigaChatClient) -> Grade:
    system = build_judge_system(turn.question)
    return llm.ask_structured(system, format_turn(turn), Grade)
