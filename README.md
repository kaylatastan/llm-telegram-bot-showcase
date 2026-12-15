# LLM Telegram Support Bot

A Telegram support assistant that lets customers browse services, submit a structured request, or ask a question answered by a locally hosted language model. Staff can review submitted requests through an admin interface.

This repository documents a private implementation. The [offline example](examples/demo.py) uses synthetic data and a scripted responder. It has no connection to the deployed bot.

![Request flow from Telegram through a Python worker and FastAPI to Ollama, with separate draft and record storage](assets/diagrams/architecture.svg)

## Engineering contributions

- Separated guided support workflows from model inference so a draft can span several steps without feeding its contents into the model.
- Preserved the order of AI replies within each chat while allowing independent chats to run concurrently.
- Added sliding-window rate limits, duplicate suppression and bounded model concurrency to control bursts.
- Distinguished capacity refusals from ambiguous timeouts to avoid repeating expensive generation.
- Validated model output and split long answers for Telegram delivery, with a visible notice when generation hit its token limit.

## Message lifecycle

1. A polling worker receives Telegram Bot API updates and checks private-chat eligibility and duplicates.
2. The active interaction determines whether text belongs to a guided request, menu navigation or AI chat.
3. An eligible AI message passes rate, size and pending-work checks. A per-chat lock preserves order.
4. The worker sends authenticated JSON to FastAPI. The service pairs a server-side system instruction with the current message and calls Ollama.
5. The worker delivers the validated answer in order or shows a localized failure message.

[Architecture and deployment](docs/ARCHITECTURE.md) · [Case study on retry decisions](docs/CASE_STUDY.md)

## Run the offline demo

From the repository root with Python 3.9+ and the standard library, run

```sh
python3 -IB examples/demo.py
python3 -IB -m unittest discover -s examples
```

The example accepts partial Telegram-shaped updates and returns simulated send operations. It omits addressing, polling, authentication, persistence and real inference. Change the synthetic questions in the example to try the fallback response.

![Rendered output of the offline Python example showing a greeting, an hours question and a fallback](assets/screenshots/offline-demo.png)

## Private implementation stack

| Layer | Technology |
| --- | --- |
| Telegram worker | Python 3.12, asyncio, python-telegram-bot 22 |
| Service and inference | FastAPI, Uvicorn, HTTPX, Pydantic, Ollama |
| Support records | PostgreSQL, asyncpg, SQLAlchemy, Alembic |
| Administration and packaging | Next.js, TypeScript, Docker Compose |

Capabilities above were verified by reviewing source, dependencies, deployment definitions and test cases. The runnable example exercises only the illustrative handler. No live service, performance benchmark or production access is provided.
