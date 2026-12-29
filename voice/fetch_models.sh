#!/bin/sh
# Downloads Kokoro's model and voices into models/ and checks them against pinned hashes.
set -eu
cd "$(dirname "$0")/.."
mkdir -p models
base=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1

fetch() { # name sha256
  if [ ! -f "models/$1" ]; then
    curl -fL --retry 2 -o "models/$1.part" "$base/$1"
    mv "models/$1.part" "models/$1"
  fi
  echo "$2  models/$1" | sha256sum -c - >/dev/null || { echo "fetch_models: bad SHA-256 for models/$1; delete it and rerun" >&2; exit 1; }
}

fetch kokoro-v1.0.onnx beb0d1848dee9a49da392cc3df26958d46cfa35d321edf434f52949153f0df3a
fetch voices-v1.0.bin bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d
