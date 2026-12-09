# AASER AI Telegram
Modular Arabic/English Telegram AI assistant using Python, aiogram, OpenRouter, and SQLite.

## Included
- Multi-turn text chat with per-user SQLite memory
- `/start`, `/help`, `/new`, `/models`, `/model`, `/task`
- Task presets: explain, summarize, translate, write, code, brainstorm
- Explicit free-model allowlist; no paid fallback
- Environment-based secrets, basic rate limits, Docker, and CI tests

## Setup
1. Create a bot with https://t.me/BotFather and privately copy its token.
2. Create an OpenRouter key at https://openrouter.ai/keys.
3. Copy `.env.example` to `.env`, then fill `BOT_TOKEN` and `OPENROUTER_API_KEY`.
4. Run:
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   python -m app.main
   ```

For GitHub Codespaces, store `BOT_TOKEN` and `OPENROUTER_API_KEY` under repository Settings → Secrets and variables → Codespaces. Never commit `.env` or paste tokens into chat.

The default `openrouter/free` router selects only free models. Alternatively, set a specific currently available `:free` model in both `FREE_MODELS` and `DEFAULT_MODEL`. Verify availability at https://openrouter.ai/models?pricing=free.

Free models are rate-limited and can be unavailable. The bot never switches to a paid model. Codespaces is for development and may stop when idle; persistent hosting is a separate deployment step.

This starter implements text chat and task presets. Image/PDF/voice analysis, web search, and external actions are future modules and are not represented as implemented.
