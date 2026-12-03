"""Interview as a LangGraph state machine."""

from dataclasses import dataclass
from functools import partial
from typing import TypedDict

from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph

from interview_trainer.llm import GigaChatClient
from interview_trainer.prompts import build_assess_system, build_follow_up_system, wrap_answer
from interview_trainer.questions import Question


@dataclass
class Turn:
    question: Question
    answer: str
    is_weak: bool
    follow_up: str | None
    follow_up_answer: str | None


class InterviewState(TypedDict):
    questions: list[Question]
    index: int
    answer: str
    is_weak: bool
    follow_up: str | None
    follow_up_answer: str | None
    turns: list[Turn]


def read_answer() -> str:
    while True:
        answer = input("> ").strip()
        if answer:
            return answer
        print("Пустой ответ. Напиши хоть что-нибудь, даже «не знаю».")


def parse_verdict(text: str) -> bool:
    # the model sometimes wraps the word in markdown or adds a dot
    word = text.strip(" .*\n").upper()
    if word.startswith("WEAK"):
        return True
    if word.startswith("OK"):
        return False
    raise ValueError(f"Unexpected verdict from model: {text!r}")


def current_question(state: InterviewState) -> Question:
    return state["questions"][state["index"]]


def ask_question(state: InterviewState) -> dict:
    number = state["index"] + 1
    total = len(state["questions"])
    print(f"\nВопрос {number}/{total}: {current_question(state).text}")
    return {"answer": read_answer(), "follow_up": None, "follow_up_answer": None}


def assess_answer(state: InterviewState, llm: GigaChatClient) -> dict:
    system = build_assess_system(current_question(state))
    verdict = llm.ask(system, wrap_answer(state["answer"]))
    return {"is_weak": parse_verdict(verdict)}


def ask_follow_up(state: InterviewState, llm: GigaChatClient) -> dict:
    system = build_follow_up_system(current_question(state))
    follow_up = llm.ask(system, wrap_answer(state["answer"])).strip()
    print(f"\nУточнение: {follow_up}")
    return {"follow_up": follow_up, "follow_up_answer": read_answer()}


def save_turn(state: InterviewState) -> dict:
    turn = Turn(
        question=current_question(state),
        answer=state["answer"],
        is_weak=state["is_weak"],
        follow_up=state["follow_up"],
        follow_up_answer=state["follow_up_answer"],
    )
    return {"turns": state["turns"] + [turn], "index": state["index"] + 1}


def is_weak(state: InterviewState) -> bool:
    return state["is_weak"]


def has_more_questions(state: InterviewState) -> bool:
    return state["index"] < len(state["questions"])


def build_graph(llm: GigaChatClient) -> CompiledStateGraph:
    graph = StateGraph(InterviewState)
    graph.add_node("ask_question", ask_question)
    graph.add_node("assess_answer", partial(assess_answer, llm=llm))
    graph.add_node("ask_follow_up", partial(ask_follow_up, llm=llm))
    graph.add_node("save_turn", save_turn)

    graph.add_edge(START, "ask_question")
    graph.add_edge("ask_question", "assess_answer")
    graph.add_conditional_edges(
        "assess_answer", is_weak, {True: "ask_follow_up", False: "save_turn"}
    )
    graph.add_edge("ask_follow_up", "save_turn")
    graph.add_conditional_edges("save_turn", has_more_questions, {True: "ask_question", False: END})
    return graph.compile()
