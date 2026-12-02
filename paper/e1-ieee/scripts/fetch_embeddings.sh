#!/usr/bin/env bash
# Download the two E1 embeddings.npz files from the GitHub release e1-embeddings-v1 into the run
# folders and check their SHA-256. Where they come from: EMBEDDINGS.md next to the runs.
#
#   bash paper/e1-ieee/scripts/fetch_embeddings.sh [RUNS]
#
# RUNS defaults to outputs/kaggle-e1-clip-saved/e1/c9bdfa100011/kaggle-v4/runs. A file already in
# place with the right SHA-256 is kept. Uses `gh release download` when gh is logged in (needed
# while the repository is private), otherwise a plain HTTPS download.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
cd "$root"

REPO=tlong-ds/vlm-cultural-reliability
TAG=e1-embeddings-v1
RUNS="${1:-${RUNS:-outputs/kaggle-e1-clip-saved/e1/c9bdfa100011/kaggle-v4/runs}}"

expected() {  # SHA-256 recorded in outputs/e1-cpu-verification/verification.json
  case "$1" in
    siglip2_b16__dollarstreet__en3) echo 78dee6737a84d38201b32c23925effa736809d3edfee6c29d8b4e4833ab29db6 ;;
    clip_l14__dollarstreet__en3) echo 7218a3d065951816c85565d1f62decd02795c47cf4cf31dfc4c133de1b41611c ;;
  esac
}

sha256() {
  if command -v sha256sum > /dev/null; then sha256sum "$1"; else shasum -a 256 "$1"; fi | cut -d' ' -f1
}

for run in siglip2_b16__dollarstreet__en3 clip_l14__dollarstreet__en3; do
  want=$(expected "$run")
  dest="$RUNS/$run/embeddings.npz"
  if [ -f "$dest" ] && [ "$(sha256 "$dest")" = "$want" ]; then
    echo "present  $dest"
    continue
  fi
  mkdir -p "$RUNS/$run"
  asset="$run.embeddings.npz"
  part="$dest.part"
  if command -v gh > /dev/null && gh auth status > /dev/null 2>&1; then
    gh release download "$TAG" -R "$REPO" -p "$asset" -O "$part" --clobber
  else
    curl -fL --retry 3 -o "$part" "https://github.com/$REPO/releases/download/$TAG/$asset"
  fi
  got=$(sha256 "$part")
  if [ "$got" != "$want" ]; then
    rm -f "$part"
    echo "SHA-256 of $asset is $got, expected $want" >&2
    exit 1
  fi
  mv "$part" "$dest"
  echo "fetched  $dest"
done
