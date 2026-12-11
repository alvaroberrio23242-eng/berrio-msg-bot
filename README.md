# berrio-msg-bot

Customer-support bot for messaging channels. It greets the customer, classifies what they need, asks qualifying questions and hands the conversation off to a person. Telegram is the first channel.

## Implemented

- Rule-based conversation flow (menu, name, detail, hand-off). Pure function, no network. `core/flujos.py`
- Intent classifier: keyword rules first, optional Gemini fallback. Any output outside the four known labels is discarded. `core/clasificador.py`
- SQLite storage for conversation state and hand-offs. No CRM. `core/almacen.py`
- Per-user rate limiter. `core/limitador.py`
- Telegram adapter and Flask webhook protected by a secret header, plus `/health`. `canales/telegram.py`, `app.py`
- WhatsApp Cloud API adapter: webhook handshake, HMAC-SHA256 signature check on the raw body, text-message parsing and replies. `canales/whatsapp.py`
- Long-polling runner for local use (no tunnel needed): `run_polling.py`
- Console chat to try the flows without Telegram: `run_consola.py`
- 49 pytest tests and GitHub Actions CI.

## Not verified yet

- The Telegram adapter is tested with simulated responses only. It has not been run against the real Telegram API.
- The Gemini fallback is tested with simulated responses only. It has not been run against the real API.
- The WhatsApp adapter is tested with simulated payloads only. Sending replies has not been run against the real Graph API, and the API version comes from `WHATSAPP_API_VERSION` (there is no default).

## Planned

- Facebook and Instagram, through the same core: a new channel only converts its payload to `Mensaje` and sends replies.
- PostgreSQL for state in production. SQLite on a free host loses its data when the service restarts.

## Run locally (Windows PowerShell)

    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
    .\.venv\Scripts\python.exe -m pytest -q
    .\.venv\Scripts\python.exe run_consola.py

For Telegram, copy `.env.example` to `.env` and set `TELEGRAM_BOT_TOKEN`, then run `run_polling.py`. Never commit `.env`.

## License

MIT
