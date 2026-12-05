import os, requests

def send(message):
    token, chat = os.getenv("TELEGRAM_BOT_TOKEN",""), os.getenv("TELEGRAM_CHAT_ID","")
    if not token or not chat:
        print("[alert]", message)
        return
    try:
        requests.post(f"https://api.telegram.org/bot{token}/sendMessage",
                      json={"chat_id":chat,"text":message}, timeout=10).raise_for_status()
    except Exception as exc:
        print("Telegram error:", exc)
