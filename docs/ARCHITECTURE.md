# Architecture and operating boundaries

![Telegram worker, API, model and storage](../assets/diagrams/architecture.svg)

Arrows show the forward path of work. Replies travel back through the calling components. A database write belongs to the support workflow and is independent of generation.

## Telegram and conversation state

The worker uses long polling with asynchronous command, text and inline-button handlers. Private-chat checks, optional access restrictions and a bounded cache of recently seen messages guard the entry point. A callback also needs to belong to the person interacting with the private chat.

| State | Lifetime | Purpose |
| --- | --- | --- |
| Menu mode and draft | Worker memory, subject to expiry and restart | Route text to the correct step and allow edits before submission |
| Submitted request | Database | Support staff review and follow-up |
| Model input | One generation | System instruction and one current user message |

A draft carries a submission key so a repeated submission can be recognized. A restart can discard unfinished drafts. AI mode does not replay earlier turns. A follow-up such as “What about Sunday?” needs enough context in the new message.

## Async processing and API communication

Lightweight interactions and AI questions have separate per-user sliding windows. For AI text the worker checks length and pending work, then takes a chat-specific asyncio lock. A shared semaphore limits simultaneous backend calls across chats. A typing action gives feedback during the wait.

HTTPX sends an authenticated JSON request to FastAPI. Input validation and byte limits constrain the request. The service checks local inference capacity before starting a model call. Multiple API processes each have their own capacity counter, so adding workers can increase aggregate pressure on a shared model.

## Prompt and response handling

The server owns the system role. User text occupies a separate role. The model and output budget are configurable. Ollama is asked for one complete response with reasoning disabled. The HTTP client still reads the body in bounded chunks to enforce a byte ceiling before parsing JSON.

Pydantic validates the response shape. Completion checks reject unfinished generations and unexpected stop reasons. A display filter removes recognized reasoning blocks and rejects malformed delimiters. Untagged reasoning can still resemble ordinary text. A token-limited answer can be displayed after validation with a truncation notice.

| Condition | Chat behavior |
| --- | --- |
| Local rate limit | Give a wait hint on the first refusal in a burst |
| Capacity refusal with a retry delay | Wait and retry at most twice |
| Unavailable service without a delay, timeout or invalid answer | Report failure without replaying the model call |
| Long answer | Send ordered chunks and stop if delivery fails |

## Deployment and configuration

Docker Compose defines a polling worker, API, migration job, PostgreSQL, administration UI and Ollama with model provisioning. Deployment variants support a host model server or GPU configuration. The Python image installs hash-pinned dependencies. Alembic manages database migrations.

Environment-backed settings supply credentials, Ollama model selection, timeouts and capacity limits. These are deployment concerns for the private application. This repository ships no runtime settings or service addresses. Its example runs locally without environment setup.
