# SDLC Automation Project

Automate the software development life cycle by feeding a **JIRA Epic ID/link**. The system:

1. **Fetches & understands** the Epic and its child issues from JIRA
2. **Categorizes** tasks into: Security, Reliability, Performance, Functionality
3. **Scaffolds** a Java 21 project with TDD structure
4. **Ensures** deployable artifacts with CI/CD and full test coverage

## Prerequisites

- **Python 3.10+** (for JIRA integration, categorizer, and web UI)
- **Java 21** (OpenJDK or Temurin)
- **Maven 3.9+**
- **Docker** (optional, for containerized deploy)
- **Git** (for version control and GitHub)
- **JIRA**: API token and base URL (e.g. `https://your-domain.atlassian.net`)

## Development setup

### 1. Clone the repo

```bash
git clone https://github.com/durgakar/sdlc-automation-project.git
cd sdlc-automation-project
```

If you already have the project locally, connect it to GitHub:

```bash
cd ~/Projects/sdlc-automation
git remote add origin https://github.com/durgakar/sdlc-automation-project.git   # skip if already set
git push -u origin main
```

Use a [Personal Access Token](https://github.com/settings/tokens) as your password when GitHub prompts for credentials over HTTPS, or set up [SSH keys](https://github.com/settings/keys) and push with:

```bash
git remote set-url origin git@github.com:durgakar/sdlc-automation-project.git
git push -u origin main
```

### 2. Python virtual environment (recommended)

Create a venv in the project root so dependencies stay isolated and installs work without touching system Python:

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r jira-integration/requirements.txt
pip install -r web/requirements.txt
```

Reactivate the venv whenever you open a new terminal:

```bash
cd ~/Projects/sdlc-automation
source .venv/bin/activate
```

### 3. Run the web UI

With the venv active:

```bash
python web/app.py
```

Open **http://localhost:5000**. Use **Try demo data** to preview the pipeline without JIRA credentials, or enter an Epic key/URL and run the full flow.

Optional JIRA env vars (for real Epic runs from the CLI or web API):

```bash
export JIRA_BASE_URL="https://your-domain.atlassian.net"
export JIRA_EMAIL="your-email@example.com"
export JIRA_API_TOKEN="your-api-token"
```

Create API token: [Atlassian API Tokens](https://id.atlassian.com/manage-profile/security/api-tokens)

### 4. Run the CLI pipeline

From the project root (venv active, JIRA env vars set):

```bash
./scripts/run-pipeline.sh "PROJ-123"
# Or with full URL:
./scripts/run-pipeline.sh "https://your-domain.atlassian.net/browse/PROJ-123"
```

Output:

- `output/categorized-tasks.json` – Epic issues grouped by category
- `output/generated-project/` – Java 21 Maven project with TDD tests and CI/CD

### 5. Java template (build & test)

```bash
cd java-template
mvn test
mvn package
```

### 6. Git workflow (day-to-day)

```bash
git checkout -b feature/my-change    # create a branch for new work
# ... edit code ...
git add .
git commit -m "Describe your change"
git push -u origin feature/my-change # open a PR on GitHub
```

Pull latest from `main` before starting new work:

```bash
git checkout main
git pull origin main
```

## Project Structure

```
sdlc-automation/
├── web/                     # Web UI: form, pipeline viz, categorized task cards
├── jira-integration/        # Fetch Epic & child issues from JIRA API
├── categorizer/            # Classify issues (security, reliability, performance, functionality)
├── java-template/            # Java 21 + Maven + TDD template (scaffolded per Epic)
├── scripts/                 # Pipeline runner and utilities
├── .github/workflows/       # CI/CD for the generated project
└── output/                  # Generated artifacts (gitignored)
```

## Task Categories

| Category        | Description / Examples                                      |
|-----------------|-------------------------------------------------------------|
| **Security**    | Auth, encryption, input validation, secrets, OWASP         |
| **Reliability** | Retries, circuit breakers, idempotency, error handling     |
| **Performance** | Caching, async, DB tuning, connection pools, profiling     |
| **Functionality** | Features, business logic, APIs, integrations            |

## Generated Java Project (TDD)

- **Java 21**, **Maven**, **JUnit 5**, **AssertJ**
- Unit tests for each component; integration tests where needed
- CI: build + test on push/PR
- Dockerfile for containerized deployment

## License

MIT
