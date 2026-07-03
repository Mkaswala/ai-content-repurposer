# 🔁 AI Content Repurposing Tool

Turn one piece of long-form content (a blog post, article, or transcript) into
multiple ready-to-post formats — a Twitter/X thread, a LinkedIn post, an email
newsletter summary, and SEO tags — in one click, with independent
regeneration per format and a live API cost tracker.

## Demo

*(Add a screenshot or a 10-15s screen recording here once deployed — this is
the single highest-impact thing you can add to this README.)*

**Live demo:** *(add your Streamlit Cloud link here after deploying)*

## Problem

Creators and small businesses produce one piece of long-form content and then
spend significant time manually rewriting it for every platform. This tool
automates that repurposing step while keeping a human in the loop — every
output can be individually regenerated if it's not quite right, instead of
forcing a full re-run.

## Key Features

- Paste any long-form text and generate 4 output formats at once
- **Tone control** (professional / casual / witty) applied consistently across all formats
- **Independent regeneration** — fix one output without re-generating the rest
- **Live cost tracker** in the sidebar — shows estimated USD spend and call count per session
- Clean separation between prompt logic, LLM client, and UI (see Architecture below)

## Tech Stack

- **LLM:** Groq API running Llama 3.3 70B (fast + free-tier friendly)
- **UI:** Streamlit
- **Language:** Python 3.11+
- **Testing:** Pytest

## Architecture

```
ai-content-repurposer/
├── src/
│   ├── config.py       # env-based settings, no secrets hardcoded
│   ├── prompts.py       # prompt templates, one per output format + tone injection
│   ├── llm_client.py    # thin Groq API wrapper (swap providers by editing only this file)
│   └── app.py           # Streamlit UI — no prompt logic lives here
├── tests/
│   └── test_prompts.py  # unit tests for prompt construction
├── requirements.txt
├── .env.example
└── README.md
```

The core design decision: **prompt templates are separated from the LLM
client, which is separated from the UI.** This means:
- Swapping Groq for OpenAI/Anthropic later only touches `llm_client.py`
- Adding a new output format only touches `prompts.py`
- Prompt logic is unit-testable without ever calling the real API

## How to Run Locally

```bash
# 1. Clone and enter the project
git clone <your-repo-url>
cd ai-content-repurposer

# 2. Create a virtual environment
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set up your API key
cp .env.example .env
# then edit .env and paste your free key from https://console.groq.com/keys

# 5. Run the app
streamlit run src/app.py
```

## Running Tests

```bash
pytest tests/ -v
```

## Deployment (Free)

This app deploys directly from GitHub on **Streamlit Community Cloud**:

1. Push this repo to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io), connect your GitHub, and select this repo
3. Set `src/app.py` as the entry point
4. Add `GROQ_API_KEY` under **Settings → Secrets** (do not commit your real `.env` file)
5. Deploy — you'll get a public URL to put in this README and in your resume/portfolio

## Results / What This Demonstrates

- Prompt engineering: 4 distinct, tested prompt templates rather than one generic prompt reused for everything
- LLM application architecture: clean separation of concerns (prompts / client / UI), not just a single script calling an API
- Cost-awareness: token usage and estimated spend are tracked and surfaced, which matters once an LLM feature is running in production
- UX consideration: streaming-ready client, per-output regeneration instead of all-or-nothing re-runs

## What I'd Improve With More Time

- Add a lightweight LLM-as-judge evaluation step to score outputs against a rubric before showing them
- Support multiple LLM providers with automatic fallback if one is down or rate-limited
- Add YouTube transcript ingestion (via `youtube-transcript-api`) so users can paste a video URL instead of raw text
- Cache identical requests to avoid redundant API calls and cost

## License

MIT
