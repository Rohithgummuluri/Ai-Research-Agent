# AI Research Agent

A Flask-based research assistant with two modes:
- Text summarization
- Topic research using Serper web search and Google Books, followed by Gemini or OpenRouter analysis

## Requirements
- Python 3.10+
- API key for Gemini or OpenRouter
- Serper API key for web research
- Internet connection

## Run locally (Windows PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Open `.env`, add your own API keys, then run:

```powershell
python app.py
```

Open http://127.0.0.1:5000

## Security
Never commit `.env` or share API keys. The `.gitignore` excludes `.env`.
If a key has been exposed, revoke it and create a new one.

## Notes
The app displays the sources returned by Serper and Google Books. AI-generated claims should still be checked against the linked sources.
