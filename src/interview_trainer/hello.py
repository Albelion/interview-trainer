"""Quick check that GigaChat answers."""

from interview_trainer.config import Settings
from interview_trainer.llm import GigaChatClient


def main() -> None:
    client = GigaChatClient(Settings())
    try:
        print(client.ask("Ты отвечаешь коротко.", "Объясни в двух предложениях, что такое RAG."))
    finally:
        client.close()


if __name__ == "__main__":
    main()
