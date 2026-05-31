#!/usr/bin/env python3
"""Categorize JIRA issues into Security, Reliability, Performance, Functionality."""

import json
import sys

CATEGORIES = ["SECURITY", "RELIABILITY", "PERFORMANCE", "FUNCTIONALITY"]

KEYWORDS = {
    "SECURITY": [
        "auth", "authorization", "encrypt", "password", "token", "jwt", "oauth", "ssl", "tls",
        "xss", "csrf", "injection", "sanitize", "validation", "owasp", "secret", "vulnerability",
        "permission", "rbac", "ldap", "saml", "certificate", "hash", "bcrypt", "secure",
    ],
    "RELIABILITY": [
        "retry", "circuit breaker", "idempotent", "timeout", "fallback", "resilience",
        "error handling", "exception", "rollback", "transaction", "consistency", "availability",
        "recovery", "backup", "redundancy", "failover", "dead letter", "dlq",
    ],
    "PERFORMANCE": [
        "cache", "caching", "async", "performance", "latency", "throughput", "connection pool",
        "index", "query optimization", "profiling", "bottleneck", "scalability", "load",
        "lazy load", "batch", "pagination", "compression", "cdn",
    ],
    "FUNCTIONALITY": [],  # default bucket
}


def categorize_issue(issue: dict) -> str:
    text = " ".join([
        str(issue.get("summary", "")),
        str(issue.get("description", "")),
        str(issue.get("issuetype", "")),
    ]).lower()
    scores = {}
    for cat in ["SECURITY", "RELIABILITY", "PERFORMANCE"]:
        scores[cat] = sum(1 for k in KEYWORDS[cat] if k in text)
    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else "FUNCTIONALITY"


def run_categorize(raw_data: dict) -> dict:
    """Takes raw epic+children dict, returns categorized result. Used by web API."""
    epic = raw_data.get("epic", {})
    children = raw_data.get("children", [])
    categorized = {c: [] for c in CATEGORIES}
    for issue in children:
        cat = categorize_issue(issue)
        categorized.setdefault(cat, []).append(issue)
    return {
        "epic": epic,
        "categories": categorized,
        "category_order": CATEGORIES,
    }


def main():
    data = json.load(sys.stdin)
    out = run_categorize(data)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
