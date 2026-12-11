# berrio-msg-bot

Customer-support bot for messaging channels. Telegram first; WhatsApp, Facebook and Instagram plug in through the same core.

- `core/flujos.py`: rule-based conversation flow (menu, qualify, hand off). Pure function, no network.
- `core/clasificador.py`: keyword rules first, Gemini only as an optional fallback; its output is restricted to known labels.
- `core/almacen.py`: SQLite for conversation state and hand-offs. No CRM.
- `canales/telegram.py`: channel adapter. A new channel only converts its payload to `Mensaje` and sends replies.

## Run locally

```
pip install -r requirements-dev.txt
pytest
copy .env.example .env   # set TELEGRAM_BOT_TOKEN
python run_polling.py
```
