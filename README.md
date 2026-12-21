# Kriya — RBU Admission FAQ Chatbot
Independent academic project, not an official Rayat Bahra University service. Source data: published 2026–27 fee structure and official public RBU pages (see web/data.js or the Sources menu). Campus photography credits are displayed in the interface. Confirm permission before public reuse of third-party university photography.

## Start locally (Windows)
1. Extract the ZIP and open this folder in VS Code. Use Python 3.11–3.13 (Python 3.12 tested).
2. Terminal: `py -m venv .venv` then `.venv\Scripts\Activate.ps1` (PowerShell).
3. `python -m pip install -r requirements.txt`
4. Optional human staff support: set your own strong password with `$env:KRIYA_STAFF_PASSWORD="choose-your-own-strong-password"`.
5. `python app.py`. Open http://127.0.0.1:5000. Database `kriya.sqlite3` is created automatically.
6. Visit http://127.0.0.1:5000/staff in a second browser or incognito window to respond to practice live-chat tickets. No university staff are connected.
7. Run `python -m unittest -v` to test chatbot, persistence, access isolation, CSRF and two-way staff messages.

## How it works
Python Flask receives questions at POST /api/chat. The Python engine uses exact intent aliases and TF-IDF character n-gram cosine similarity to retrieve from a curated multilingual knowledge base; a course and language context supports follow-up questions. Replies and sources are preauthored rather than fabricated by a large language model. The frontend uses the actual Python API in this edition. Session-scoped SQLite records store conversations, application drafts, practice applications and live staff chat. Staff login requires the configured password; no default password is provided.
For integration, an HTML iframe can point to the running server /?embed=1. External cross-origin API access is intentionally disabled; for public integration deploy behind HTTPS and configure permitted origin authentication and abuse controls. Use the same-origin API (/api/state to obtain session and CSRF token then POST /api/chat with X-CSRF-Token and JSON question, context, language).
For production, replace Flask development server with a production WSGI deployment, set HTTPS=1 and a stable SECRET_KEY, review access controls, privacy retention, rate limiting, backups, content permissions and admissions-office consent. This is an academic prototype, not an official or production-authorized admissions system. Do not use real applicants' personal information.

## Updating the knowledge base
Edit web/data.js (course facts, sources and aliases) and web/engine.js (authored response templates). Run node build_knowledge.js to regenerate knowledge.json, then restart Python. No Node runtime required for ordinary usage. Use official university sources; do not invent eligibility or placement results.
