#!/bin/sh
# Prepares a fresh container. Safe to repeat.
set -eu
cd "$(dirname "$0")/.."

for tool in google-chrome ffmpeg ffprobe node npm python3 git; do
  command -v "$tool" >/dev/null || { echo "setup: $tool is missing" >&2; exit 1; }
done

# scipy is for music/ and build/; keep the pin in step with voice/requirements.txt
python3 -m pip install -q -r voice/requirements.txt scipy==1.18.1

# npm ls fails when node_modules is absent or does not match package.json
(cd engine && { npm ls >/dev/null 2>&1 || npm ci --no-audit --no-fund; })

sh voice/fetch_models.sh
echo "setup: ok"
