# SDLC Automation – Web UI

Web interface to run the SDLC pipeline: enter a JIRA Epic ID or URL, then see the pipeline steps and categorized tasks.

## Run locally

```bash
cd web
pip install -r requirements.txt
# Optional: set JIRA env vars for real runs
export JIRA_BASE_URL="https://your-domain.atlassian.net"
export JIRA_EMAIL="you@example.com"
export JIRA_API_TOKEN="your-token"
python app.py
```

Open **http://localhost:5000**

- **Try demo data** – uses mock data (no JIRA needed).
- **Run pipeline** – enter Epic key or full JIRA URL; use env vars or the optional credentials section.

## API

- `GET /` – Serves the single-page app.
- `GET /api/health` – Health check.
- `POST /api/run` – Body: `{ "jira_input": "PROJ-123", "jira_base_url?", "jira_email?", "jira_api_token?" }`. Returns categorized epic + tasks.
- `GET /api/demo` – Returns mock categorized data for the UI demo.
