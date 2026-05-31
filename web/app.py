"""
SDLC Automation Web App: accepts JIRA Epic ID/URL, runs pipeline, returns categorized data.
"""
import os
import sys
import json
import subprocess

from flask import Flask, request, jsonify, send_from_directory

# Project root (parent of web/)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from categorizer.categorize import run_categorize

app = Flask(__name__, static_folder="static", static_url_path="/static")


@app.route("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.route("/api/health")
def health():
    return jsonify({"status": "ok"})


@app.route("/api/run", methods=["POST"])
def run_pipeline():
    """Run fetch + categorize. Body: jira_input, optional jira_base_url, jira_email, jira_api_token."""
    data = request.get_json() or {}
    jira_input = (data.get("jira_input") or "").strip()
    if not jira_input:
        return jsonify({"error": "jira_input is required"}), 400

    base_url = data.get("jira_base_url") or os.environ.get("JIRA_BASE_URL", "")
    email = data.get("jira_email") or os.environ.get("JIRA_EMAIL", "")
    token = data.get("jira_api_token") or os.environ.get("JIRA_API_TOKEN", "")

    if not all([base_url, email, token]):
        return jsonify({
            "error": "JIRA credentials required. Set jira_base_url, jira_email, jira_api_token in request body or env (JIRA_BASE_URL, JIRA_EMAIL, JIRA_API_TOKEN).",
        }), 400

    env = os.environ.copy()
    env["JIRA_BASE_URL"] = base_url.rstrip("/")
    env["JIRA_EMAIL"] = email
    env["JIRA_API_TOKEN"] = token

    # Step 1: Fetch from JIRA
    fetch_script = os.path.join(ROOT, "jira-integration", "fetch_epic.py")
    try:
        result = subprocess.run(
            [sys.executable, fetch_script, jira_input],
            capture_output=True,
            text=True,
            timeout=60,
            cwd=ROOT,
            env=env,
        )
        if result.returncode != 0:
            return jsonify({
                "error": "JIRA fetch failed",
                "detail": result.stderr or result.stdout or "Unknown error",
            }), 502
        raw = json.loads(result.stdout)
    except subprocess.TimeoutExpired:
        return jsonify({"error": "JIRA request timed out"}), 504
    except json.JSONDecodeError as e:
        return jsonify({"error": "Invalid response from JIRA", "detail": str(e)}), 502

    # Step 2: Categorize
    try:
        categorized = run_categorize(raw)
    except Exception as e:
        return jsonify({"error": "Categorization failed", "detail": str(e)}), 500

    return jsonify({
        "step1_fetch": "ok",
        "step2_categorize": "ok",
        "epic": categorized["epic"],
        "categories": categorized["categories"],
        "category_order": categorized["category_order"],
    })


@app.route("/api/demo")
def demo():
    """Return mock categorized data for demo without JIRA credentials."""
    mock = {
        "step1_fetch": "ok",
        "step2_categorize": "ok",
        "epic": {
            "key": "DEMO-1",
            "summary": "Demo Epic: User Authentication & API Resilience",
            "description": "Implement login, token validation, and resilient API layer.",
            "issuetype": "Epic",
            "status": "To Do",
            "priority": "High",
        },
        "categories": {
            "SECURITY": [
                {"key": "DEMO-2", "summary": "Add JWT token validation", "description": "Validate tokens and expiry.", "issuetype": "Task", "status": "To Do", "priority": "High"},
                {"key": "DEMO-3", "summary": "Implement password hashing with bcrypt", "description": "Hash passwords securely.", "issuetype": "Task", "status": "To Do", "priority": "High"},
            ],
            "RELIABILITY": [
                {"key": "DEMO-4", "summary": "Add retry and circuit breaker for external API", "description": "Resilience for downstream calls.", "issuetype": "Task", "status": "To Do", "priority": "Medium"},
            ],
            "PERFORMANCE": [
                {"key": "DEMO-5", "summary": "Add response caching", "description": "Cache GET responses for performance.", "issuetype": "Task", "status": "To Do", "priority": "Medium"},
            ],
            "FUNCTIONALITY": [
                {"key": "DEMO-6", "summary": "User login endpoint", "description": "REST endpoint for login.", "issuetype": "Task", "status": "To Do", "priority": "High"},
            ],
        },
        "category_order": ["SECURITY", "RELIABILITY", "PERFORMANCE", "FUNCTIONALITY"],
    }
    return jsonify(mock)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
