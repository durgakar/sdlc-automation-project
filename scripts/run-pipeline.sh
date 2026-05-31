#!/usr/bin/env bash
set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
OUTPUT="$ROOT/output"
GENERATED="$OUTPUT/generated-project"
EPIC_INPUT="${1:?Usage: run-pipeline.sh <JIRA_EPIC_ID_OR_LINK>}"

mkdir -p "$OUTPUT"

echo "=== Fetching JIRA Epic: $EPIC_INPUT ==="
python3 "$ROOT/jira-integration/fetch_epic.py" "$EPIC_INPUT" > "$OUTPUT/raw-epic.json"

echo "=== Categorizing tasks ==="
python3 "$ROOT/categorizer/categorize.py" < "$OUTPUT/raw-epic.json" > "$OUTPUT/categorized-tasks.json"
echo "Categories written to $OUTPUT/categorized-tasks.json"

echo "=== Scaffolding Java project ==="
mkdir -p "$GENERATED"
cp -r "$ROOT/java-template/"* "$GENERATED/"
cp "$OUTPUT/categorized-tasks.json" "$GENERATED/" 2>/dev/null || true
cd "$GENERATED"
mvn -q -DskipTests package
mvn -q test
echo "Build and tests passed. Project: $GENERATED"
echo "Done. Implement features from categorized-tasks.json and run: mvn test && mvn package"
