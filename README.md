# Interview Trainer — тренажёр собеседований на ИИ-разработчика

ИИ-интервьюер проводит техническое собеседование под конкретную вакансию, ИИ-судья оценивает ответы по рубрике, а качество самого судьи проверяется evals.

> Статус: в разработке.

## Как устроено (целевая архитектура)

```mermaid
flowchart LR
    U[Пользователь] --> API[FastAPI]
    API --> G[LangGraph]
    G --> I[Интервьюер]
    G --> J[Судья]
    G --> C[Коуч]
    I & J & C --> M[Адаптер моделей<br/>GigaChat / Ollama]
    G --> DB[(Postgres + pgvector<br/>вопросы, вакансии, история)]
    E[Evals в CI] -.проверяет.-> J
```

## Стек
Python 3.12 · FastAPI · LangGraph · Pydantic · Postgres + pgvector · GigaChat · Ollama · Docker Compose · pytest · GitHub Actions
