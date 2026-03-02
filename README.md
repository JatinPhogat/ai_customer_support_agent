# Persona-Adaptive Customer Support Agent

Persona-adaptive customer support assistant built with Python, Streamlit, and optional Groq API, structured as a small but clean application.

## Demo Video (Note: please use 1080 P and wear headphone/earphones)

[Google drive link](https://drive.google.com/file/d/1NuM59qal2mlA5esIN0sItxOaT8Vx19km/view?usp=drive_link)
*Please use earphones/headphones if not able to hear voice properly, thankyou *

## Features

- Dynamically infers a customer persona profile using the Groq LLM (name, description, tone guidelines), with a simple rule-based classifier as a fallback.
- Retrieves simple knowledge base (KB) snippets based on user message keywords.
- Adapts response tone and content using persona and KB.
- Escalates to a human agent when needed and prepares a structured context handoff with an escalation ID and compact conversation summary.

## Project structure

- app.py – Streamlit entrypoint and UI wiring.
- config.py – loads environment variables from .env and exposes a typed Settings object.
- core/
  - __init__.py
   - types.py – shared TypedDicts for chat messages, KB items, and dynamic persona profiles.
   - persona.py – simple rule-based persona enum/classifier used mainly for fallback and routing.
   - kb.py – in-memory KB and retrieval.
   - llm.py – Groq client factory, dynamic persona detection, and response generation.
   - escalation.py – escalation rules and human handoff context builder (with per-session escalation IDs).
  - session.py – central Streamlit session state keys and initialization.
- requirements.txt – Python dependencies.

## Setup

1. Create and activate a virtual environment (recommended).
2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Configure environment variables by copying the example file:

   ```bash
   .env # Windows
   ```

   Then edit .env and set at least:

   - GROQ_API_KEY (optional but recommended for LLM-powered answers).
   - GROQ_MODEL (defaults to llama-3.1-8b-instant).
   - APP_NAME (UI title, optional).

4. Run the Streamlit app:

   ```bash
   streamlit run app.py
   ```

## Notes

- If GROQ_API_KEY is not set, the app falls back to a deterministic, template-based response generator that still respects persona and KB.
- The current KB and rule-based persona classifier are intentionally simple; for a production system you would likely plug in a real KB backend and rely primarily on the LLM-driven persona profiles.
