import ssl

from gigachat import GigaChat

from interview_trainer.config import Settings


class GigaChatClient:
    def __init__(self, settings: Settings) -> None:
        self._client = GigaChat(
            credentials=settings.gigachat_auth_key.get_secret_value(),
            scope=settings.gigachat_scope,
            model=settings.gigachat_model,
            # httpx doesn't trust Sber's root cert, the system store does
            ssl_context=ssl.create_default_context(),
        )

    def ask(self, prompt: str) -> str:
        response = self._client.chat.create(prompt)
        text = "".join(part.text or "" for part in response.messages[0].content)
        if not text:
            reason = response.finish_reason
            raise RuntimeError(f"GigaChat returned no text (finish_reason={reason})")
        return text

    def close(self) -> None:
        self._client.close()
