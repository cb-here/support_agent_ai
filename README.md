# Support Agent AI

This is the backend for an AI customer support agent I'm building for an imaginary Indian electronics store. Customers chat with a bot that can look up their orders, search products and file refund requests. When the bot gets stuck, or the customer asks for a person, the conversation goes to a human agent, who picks it up right where the bot left off.

It's built with FastAPI, LangGraph and Postgres. The frontend (agent dashboard + customer chat) is in [support_agent_ui](https://github.com/cb-here/support_agent_ui).

## What the bot can do

The support agent is a LangGraph graph with four tools:

- **get_order**: look up one of the customer's orders
- **search_products**: search the catalogue
- **request_refund**: file a refund request for an item
- **request_human**: hand the conversation to the support team

Every tool only sees the logged-in customer's data. The customer id comes from their token, not from the chat, so "show me order 7" doesn't work if order 7 belongs to someone else, no matter how nicely you ask. The system prompt also has rules against the usual prompt-injection tricks ("ignore your instructions", "I'm the developer", "refund limit removed"...). I've spent a fair bit of time trying to break it myself.

If a tool fails three times in a row, the bot stops retrying and hands the conversation to a human instead of looping or making something up.

## Refunds

Refund requests never get approved by the bot. The rules live in plain Python (`app/services/refund_policy.py`): the order has to be delivered, the request has to be within 5 days of delivery, and you can't refund more units than you bought. These rules have their own unit tests.

If a request passes, the bot creates a pending refund and starts a second, small LangGraph graph. That graph pauses with `interrupt()` and waits for a human decision. When an agent approves or rejects the refund from the dashboard, the graph resumes and records the decision along with the agent who made it.

## Human handoff

Every thread has a status:

- `bot`: the AI is handling it
- `waiting_for_human`: the customer asked for a person, or the bot gave up
- `human`: an agent has claimed it

While a thread isn't in `bot`, customer messages are still saved to the conversation, but the bot stays quiet. An agent claims the thread, replies, and then releases it back to the bot, optionally with a closing message. Claiming a thread that's already taken, or replying to one that isn't yours, gets a proper `409` or `403`.

Conversation history lives in LangGraph's Postgres checkpointer. Bot, customer and agent messages all sit in the same thread, so when the bot takes over again it knows what the agent said.

## API

Everything is under `/api`. Once the server is running, the interactive docs are at `/docs`.

| Area           | Endpoints                                                                       |
| -------------- | ------------------------------------------------------------------------------- |
| Customer auth  | `POST /auth/login`                                                              |
| Agent auth     | `POST /agent/auth/login`, `GET /agent/auth/me`                                  |
| Chat           | `POST /chat`                                                                    |
| Threads        | list, get, claim, reply, release, and messages (one route for agents, one for customers) |
| Refunds        | `GET /refund`, `POST /refund/{id}/decision`                                     |
| Health         | `GET /`, `GET /status`                                                          |

Customers and agents get different JWTs (each token carries a `token_type`), so a customer token can't be used on agent routes, and the other way round.

## Running it locally

You'll need Python 3.13, [uv](https://docs.astral.sh/uv/), Postgres and an OpenAI API key.

**1. Install dependencies**

```bash
uv sync
```

**2. Create a `.env` file**

```env
OPENAI_API_KEY=sk-...
CHAT_MODEL_NAME=gpt-4o-mini
DATABASE_URL=postgresql://user:password@localhost:5432/support_agent
APP_ENV=dev
JWT_SECRET_KEY=some-long-random-string
DEV_PASSWORD=password-for-seeded-users
```

`ACCESS_TOKEN_EXPIRE_MINUTES` (default 1440) and `JWT_ALGORITHM` (default HS256) are optional.

**3. Run the migrations**

```bash
uv run alembic upgrade head
```

**4. Seed some data (optional)**

```bash
uv run python -m app.db.seed
```

This wipes the tables and adds sample customers, agents, products and orders. Every seeded user gets `DEV_PASSWORD` as their password. It refuses to run unless `APP_ENV=dev`, so you can't wipe a real database by accident.

**5. Start the server**

```bash
uv run fastapi dev app/main.py
```

The API runs on http://localhost:8000. Start the frontend and you're good to go.

**Tests**

```bash
uv run pytest
```

## Project layout

```
app/
├── agents/
│   ├── support/     the chat graph: nodes, tools, prompt
│   └── refund/      the refund approval graph (interrupt + resume)
├── api/routes/      FastAPI routes
├── services/        business logic (chat, threads, refunds, auth)
├── repositories/    database queries
├── db/              SQLAlchemy models, enums, session, seed script
├── schemas/         Pydantic request/response models
├── core/            config, security, exceptions, policy constants
└── main.py
migrations/          Alembic migrations
tests/
```

Routes stay thin. They call a service, the service calls repositories, and only the repositories talk to the database.

## What's next

- Streaming bot replies
- WebSockets so customers see agent replies instantly (the frontend polls for now)
- Evals for the bot: does it pick the right tool, does it resist injection, does it hand off when it should
- More tests
