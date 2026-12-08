# Nimbus Support – AI-Powered Enterprise Customer Support Chatbot

An AI customer support assistant built with **Flask** and the **Groq API (GPT-OSS 120B)**. It understands customer questions, answers professionally, and remembers the conversation so follow-up questions work naturally.

> Live demo: **ADD_YOUR_VERCEL_LINK_HERE**

## Screenshots

| Chat | Error handling |
|------|----------------|
| ![Chat](screenshots/chat.png) | ![Error](screenshots/error.png) |

_(Take screenshots of your running app and save them in a `screenshots/` folder.)_

## Features

- **AI chat** – each message is answered by an LLM through the Groq API.
- **Conversation memory** – the last 20 messages are sent with every request, so the bot keeps context.
- **Professional AI persona** – a detailed system prompt (polite, honest, escalates to humans, never asks for secrets).
- **Error handling** – empty messages, over-long messages, missing API key, invalid key, rate limits, network failures and API errors all return clear messages.
- **Secure API management** – keys live in `.env` (ignored by Git); `.env.example` is provided.
- **Responsive UI** – works on desktop and mobile, with quick-question shortcuts and a typing indicator.

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python, Flask, python-dotenv |
| LLM | Groq API (`openai/gpt-oss-120b`) |
| Frontend | HTML, CSS, JavaScript |
| Deployment | Vercel |

## Project Structure

```
enterprise-ai-chatbot/
├── app.py
├── requirements.txt
├── vercel.json
├── .env.example
├── .gitignore
├── README.md
├── templates/
│   └── index.html
└── static/
    ├── style.css
    └── script.js
```

## Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/<your-username>/enterprise-ai-chatbot.git
   cd enterprise-ai-chatbot
   ```
2. **Create a virtual environment**
   ```bash
   python -m venv venv
   venv\Scripts\activate        # Windows
   source venv/bin/activate     # macOS / Linux
   ```
3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```
4. **Add your API key** – get a free key from [console.groq.com](https://console.groq.com), then:
   ```bash
   cp .env.example .env         # Windows: copy .env.example .env
   ```
   Open `.env` and set `GROQ_API_KEY=your_real_key`.
5. **Run the app**
   ```bash
   python app.py
   ```
   Open http://127.0.0.1:5000

## How It Works

1. The browser sends `{ message, history }` to `POST /api/chat`.
2. The server validates the message, cleans the history, and builds the prompt: system prompt + history + new message.
3. Groq generates the reply, which is returned as JSON and shown in the chat.
4. The browser stores the history (in `sessionStorage`) so memory survives a page refresh and works on serverless hosting.

### API

| Route | Method | Description |
|-------|--------|-------------|
| `/` | GET | Chat interface |
| `/api/chat` | POST | Body `{message, history}` → `{reply}` or `{error}` |
| `/health` | GET | Status and whether the API key is configured |

## Deploy to Vercel

1. Push the project to GitHub (make sure `.env` is **not** committed).
2. Import the repository in [Vercel](https://vercel.com).
3. Add the environment variable `GROQ_API_KEY` under *Settings → Environment Variables*.
4. Deploy, then paste the live link at the top of this README.

## Security

- API keys are read from environment variables only.
- `.env` is listed in `.gitignore`; only `.env.example` is committed.
- User input is length-limited and rendered safely (HTML is escaped).

## Future Improvements

- Streaming responses
- Knowledge-base search (RAG) over company FAQs
- Human-agent handoff and ticket creation
- User authentication and chat history database

## Author

Laraib Rafaquat Ali