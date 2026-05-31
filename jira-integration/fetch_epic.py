#!/usr/bin/env python3
"""Fetch JIRA Epic and its child issues. Requires JIRA_BASE_URL, JIRA_EMAIL, JIRA_API_TOKEN."""

import os
import re
import sys
import json
import base64
import requests


def extract_issue_key(input_str: str) -> str:
    """Extract issue key (e.g. PROJ-123) from URL or plain key."""
    if not input_str or not input_str.strip():
        raise ValueError("JIRA ID or link is required")
    s = input_str.strip()
    # URL: https://domain.atlassian.net/browse/PROJ-123
    m = re.search(r"/browse/([A-Z][A-Z0-9]+-\d+)", s, re.IGNORECASE)
    if m:
        return m.group(1).upper()
    # Plain key: PROJ-123
    if re.match(r"^[A-Z][A-Z0-9]+-\d+$", s, re.IGNORECASE):
        return s.upper()
    raise ValueError(f"Cannot extract JIRA key from: {s}")


def get_auth_headers():
    base_url = os.environ.get("JIRA_BASE_URL", "").rstrip("/")
    email = os.environ.get("JIRA_EMAIL", "")
    token = os.environ.get("JIRA_API_TOKEN", "")
    if not all([base_url, email, token]):
        raise ValueError("Set JIRA_BASE_URL, JIRA_EMAIL, JIRA_API_TOKEN")
    auth = base64.b64encode(f"{email}:{token}".encode()).decode()
    return {
        "Authorization": f"Basic {auth}",
        "Accept": "application/json",
        "Content-Type": "application/json",
    }


def fetch_issue(base_url: str, key: str, headers: dict) -> dict:
    r = requests.get(f"{base_url}/rest/api/3/issue/{key}", headers=headers, timeout=30)
    r.raise_for_status()
    return r.json()


def fetch_epic_children(base_url: str, epic_key: str, headers: dict) -> list:
    # Jira Software: issues in Epic via JQL
    jql = f'"Epic Link" = {epic_key} OR parent = {epic_key}'
    r = requests.get(
        f"{base_url}/rest/api/3/search",
        headers=headers,
        params={
            "jql": jql,
            "maxResults": 100,
            "fields": "summary,description,issuetype,status,priority",
        },
        timeout=30,
    )
    r.raise_for_status()
    return r.json().get("issues", [])


def to_plain_issue(issue: dict) -> dict:
    fields = issue.get("fields", {})
    desc = fields.get("description")
    if isinstance(desc, dict):
        # ADF (Atlassian Document Format) - simple text extraction
        def adf_to_text(node):
            if isinstance(node, dict):
                if node.get("type") == "text":
                    return node.get("text", "")
                return "".join(adf_to_text(c) for c in node.get("content", []))
            return ""
        desc = adf_to_text(desc) if desc else ""
    else:
        desc = (desc or "").replace("\r", "")[:2000]
    return {
        "key": issue.get("key"),
        "summary": fields.get("summary", ""),
        "description": desc,
        "issuetype": (fields.get("issuetype") or {}).get("name", ""),
        "status": (fields.get("status") or {}).get("name", ""),
        "priority": (fields.get("priority") or {}).get("name", ""),
    }


def fetch_epic_data(jira_input: str, base_url: str = None, email: str = None, token: str = None) -> dict:
    """Fetch epic and children. Credentials from args override env. Used by web API."""
    prev = {}
    if base_url is not None:
        prev["JIRA_BASE_URL"] = os.environ.get("JIRA_BASE_URL")
        os.environ["JIRA_BASE_URL"] = base_url
    if email is not None:
        prev["JIRA_EMAIL"] = os.environ.get("JIRA_EMAIL")
        os.environ["JIRA_EMAIL"] = email
    if token is not None:
        prev["JIRA_API_TOKEN"] = os.environ.get("JIRA_API_TOKEN")
        os.environ["JIRA_API_TOKEN"] = token
    try:
        key = extract_issue_key(jira_input)
        base = (base_url or os.environ.get("JIRA_BASE_URL", "")).rstrip("/")
        headers = get_auth_headers()
        epic = fetch_issue(base, key, headers)
        epic_plain = to_plain_issue(epic)
        children = fetch_epic_children(base, key, headers)
        children_plain = [to_plain_issue(c) for c in children]
        return {"epic": epic_plain, "children": children_plain}
    finally:
        for k, v in prev.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


def main():
    if len(sys.argv) < 2:
        print("Usage: fetch_epic.py <JIRA_EPIC_ID_OR_LINK>", file=sys.stderr)
        sys.exit(1)
    out = fetch_epic_data(sys.argv[1])
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
