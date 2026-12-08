"""Nimbus Support - AI-powered enterprise customer support chatbot (Flask + Groq)."""
import os

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from groq import APIConnectionError, APIStatusError, AuthenticationError, Groq, RateLimitError

load_dotenv()

app = Flask(__name__)

MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
MAX_MESSAGE_CHARS = 2000   # reject very long inputs
MAX_HISTORY = 20           # messages of memory sent to the LLM

SYSTEM_PROMPT = """You are Nimbus Assistant, the enterprise customer support assistant for Nimbus Cloud.
Help customers politely, clearly and accurately.

Guidelines:
- Be professional, warm and concise. Use short paragraphs or simple lists.
- Answer using what the customer has told you and common support best practice.
- If you do not know something (exact prices, account-specific data, internal policies),
  say so honestly and offer to escalate to a human agent. Never invent facts.
- Ask one clarifying question when a request is ambiguous.
- Never ask for passwords, full card numbers or other sensitive secrets.
- For billing disputes, security incidents or legal matters, recommend contacting
  support@nimbuscloud.example so a human agent can follow up.
- Stay on topic: customer support for Nimbus Cloud products and services.
- Reply in the same language the customer writes in."""


def get_client():
    """Return a Groq client, or None when the API key is missing."""
    key = os.getenv("GROQ_API_KEY", "").strip()
    if not key or key.startswith("your_"):
        return None
    return Groq(api_key=key)


def clean_history(raw):
    """Keep only valid user/assistant messages and trim to the memory window."""
    if not isinstance(raw, list):
        return []
    history = []
    for item in raw:
        if not isinstance(item, dict):
            continue
        role, content = item.get("role"), item.get("content")
        if role in ("user", "assistant") and isinstance(content, str) and content.strip():
            history.append({"role": role, "content": content.strip()[:MAX_MESSAGE_CHARS]})
    return history[-MAX_HISTORY:]


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/health")
def health():
    key = os.getenv("GROQ_API_KEY", "").strip()
    return jsonify(status="ok", model=MODEL, api_key_configured=bool(key) and not key.startswith("your_"))


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    message = data.get("message")

    # 1. Empty / invalid message
    if not isinstance(message, str) or not message.strip():
        return jsonify(error="Please type a message before sending."), 400
    message = message.strip()
    if len(message) > MAX_MESSAGE_CHARS:
        return jsonify(error=f"Message is too long (max {MAX_MESSAGE_CHARS} characters)."), 400

    # 2. Missing API key
    try:
        client = get_client()
    except Exception:
        app.logger.exception("Could not create Groq client")
        return jsonify(error="The AI client could not start. Run: pip install --upgrade groq"), 500
    if client is None:
        return jsonify(error="The server is missing its GROQ_API_KEY. Add it to the .env file and restart."), 500

    # 3. Conversation memory: previous turns + new message
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages += clean_history(data.get("history"))
    messages.append({"role": "user", "content": message})

    # 4. LLM call with API error handling
    try:
        completion = client.chat.completions.create(
            model=MODEL, messages=messages, temperature=0.4, max_tokens=1500
        )
        reply = (completion.choices[0].message.content or "").strip()
        if not reply:
            return jsonify(error="The assistant returned an empty answer. Please try again."), 502
        return jsonify(reply=reply)
    except AuthenticationError:
        return jsonify(error="The Groq API key is invalid. Check GROQ_API_KEY in your .env file."), 401
    except RateLimitError:
        return jsonify(error="Too many requests right now. Wait a moment and try again."), 429
    except APIConnectionError:
        return jsonify(error="Could not reach the Groq API. Check your internet connection."), 503
    except APIStatusError as exc:
        return jsonify(error=f"The AI service returned an error ({exc.status_code}). Please try again."), 502
    except Exception:
        app.logger.exception("Unexpected error in /api/chat")
        return jsonify(error="Something went wrong on our side. Please try again."), 500


if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG", "0") == "1", port=int(os.getenv("PORT", 5000)))