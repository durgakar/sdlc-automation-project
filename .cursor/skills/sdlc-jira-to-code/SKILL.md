---
name: sdlc-jira-to-code
description: Runs SDLC automation from a JIRA Epic link—fetches Epic, categorizes tasks (Security, Reliability, Performance, Functionality), then implements in Java 21 with TDD and deployable build. Use when the user provides a JIRA ID or link to an Epic and wants automated coding, tests, and deployment.
---

# SDLC JIRA-to-Code

## When to use

User provides a **JIRA Epic ID or full link** (e.g. `PROJ-123` or `https://domain.atlassian.net/browse/PROJ-123`) and wants the system to understand the Epic, categorize tasks, and code in Java with TDD and deployment.

## Workflow

1. **Resolve Epic key** from the given ID/link (e.g. extract `PROJ-123` from URL).
2. **Fetch Epic and children** using the project's JIRA integration:
   - Ensure `JIRA_BASE_URL`, `JIRA_EMAIL`, `JIRA_API_TOKEN` are set.
   - Run: `python3 jira-integration/fetch_epic.py "<EPIC_KEY_OR_LINK>"` → save as `output/raw-epic.json`.
3. **Categorize tasks**:
   - Run: `python3 categorizer/categorize.py < output/raw-epic.json` → save as `output/categorized-tasks.json`.
   - Categories: **Security**, **Reliability**, **Performance**, **Functionality**.
4. **Implement in Java 21 with TDD**:
   - Use the existing Java template (Maven, JUnit 5, AssertJ).
   - For each task in `categorized-tasks.json`, add or extend code under the right category (security/reliability/performance/functionality).
   - Write tests first (TDD); then implement; ensure all tests pass.
   - Keep code deployable (build with `mvn clean package`, run tests with `mvn test`).
5. **Deployment readiness**:
   - Ensure `mvn test` and `mvn package` succeed.
   - Use the provided Dockerfile for containerized deploy if needed.
   - CI workflow (`.github/workflows/ci.yml`) should run tests on push/PR.

## Conventions

- **Security**: auth, validation, encryption, secrets, OWASP-related.
- **Reliability**: retries, circuit breakers, error handling, idempotency.
- **Performance**: caching, async, connection pools, query/index tuning.
- **Functionality**: feature logic, APIs, integrations.

- Java: latest stable (21); Maven; JUnit 5 and AssertJ for tests.
- One test class per main class; cover happy path and edge cases.
