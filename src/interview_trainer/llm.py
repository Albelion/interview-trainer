import ssl

from gigachat import GigaChat
from pydantic import BaseModel

from interview_trainer.config import Settings


def build_messages(system: str, user: str) -> dict:
    return {
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ]
    }


class GigaChatClient:
    def __init__(self, settings: Settings) -> None:
        self._client = GigaChat(
            credentials=settings.gigachat_auth_key.get_secret_value(),
            scope=settings.gigachat_scope,
            model=settings.gigachat_model,
            # httpx doesn't trust Sber's root cert, the system store does
            ssl_context=ssl.create_default_context(),
        )

    def ask(self, system: str, user: str) -> str:
        response = self._client.chat.create(build_messages(system, user))
        text = "".join(part.text or "" for part in response.messages[0].content)
        if not text:
            reason = response.finish_reason
            raise RuntimeError(f"GigaChat returned no text (finish_reason={reason})")
        return text

    def ask_structured[T: BaseModel](self, system: str, user: str, schema: type[T]) -> T:
        _, parsed = self._client.chat.parse(build_messages(system, user), response_format=schema)
        return parsed

    def close(self) -> None:
        self._client.close()
