#!/bin/sh
# Re-run the repeatability measurement: 9 talks x 3 passes.
# Usage (from the repository root, with the backend virtualenv active):
#   OPENAI_API_KEY=... sh docs/testing/ai-evaluation/repeatability-2026-12-10/scripts/run.sh
# Results are written to raw/ next to this script's folder; summarize with scripts/summarize.py.
set -eu
HERE="$(cd "$(dirname "$0")/.." && pwd)"
ROOT="$(cd "$HERE/../../../.." && pwd)"
: "${OPENAI_API_KEY:?set OPENAI_API_KEY}"
export OPENROUTER_API_KEY="$OPENAI_API_KEY" FEEDBACK_V3_ENABLED=true \
  FEEDBACK_V3_BASE_URL=https://api.openai.com/v1 FEEDBACK_V3_MODEL=gpt-6-luna \
  OUTLOUD_PUBLIC_SERVICE=0 DJANGO_SECRET_KEY=local-harness
cd "$ROOT/backend"
for p in 1 2 3; do
  python "$HERE/scripts/harness.py" "$PWD" "$HERE" run "$HERE/raw" "$p"
done
