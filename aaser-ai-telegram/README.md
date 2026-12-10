# AASER AI — Free Intelligence Core (Telegram MVP)

Arabic/English personal assistant with a bounded tool-using agent.

## Current capabilities
- Telegram chat with per-user SQLite conversation memory.
- OpenRouter free-model routing and explicit free-model allowlist.
- Tool-calling agent with a strict four-round limit.
- Safe arithmetic calculator (AST allowlist; no eval or shell).
- User-isolated search over that user's saved messages.
- Request throttling, environment-only secrets, Docker, and CI tests.
- No automatic paid-model fallback.

## Zero-cost policy
- Default model: `openrouter/free`, which routes only to free models.
- A specifically selected OpenRouter model must end in `:free`.
- Free model availability and quotas can change. If free quota is exhausted, AASER AI stops and reports the error; it never retries on a paid model.
- Never add a paid model ID to `FREE_MODELS`.

## Setup
1. Create a Telegram bot with BotFather.
2. Create an OpenRouter API key. Free-model inference is priced at $0, but account/key limits can still block requests.
3. Copy `.env.example` to `.env` and set `BOT_TOKEN` and `OPENROUTER_API_KEY`.
4. Run `pip install -r requirements.txt`, then `python -m app.main`.

For Codespaces, add secrets under repository Settings → Secrets and variables → Codespaces. Never commit `.env` or share API keys in chat.

## Agent safety boundary
The first agent release exposes only a calculator and read-only search of the current user's own chat history. It does not expose shell execution, arbitrary Python, filesystem writes, browser control, or external account actions. Those capabilities require separate permission checks and tests before being enabled.

## Roadmap
1. Harden provider adapters and zero-cost model policy.
2. Add durable user/project memory and explicit memory controls.
3. Add read-only research and file-analysis tools.
4. Add approval-gated actions and specialist agents.
5. Build the native Android client.

The Telegram bot is the first usable interface, not the final Android product.
