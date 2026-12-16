#!/usr/bin/env bash
# Commit the regenerated assets, but only when something actually changed.
#
# Nightly runs usually produce byte-identical files once a repo stops changing,
# and an empty commit on a public profile is noise. metrics.json changes every
# run because it carries generated_at, so the telemetry panel stays visibly
# fresh without anyone editing it by hand.
set -euo pipefail

FILES=(
  assets/whoami-dark.svg assets/whoami-light.svg
  assets/radar-dark.svg assets/radar-light.svg
  assets/radar-langs-dark.svg assets/radar-langs-light.svg
  assets/telemetry-dark.svg assets/telemetry-light.svg
  assets/metrics.json
)

git config user.name "github-actions[bot]"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"

if [ -z "$(git status --porcelain -- "${FILES[@]}")" ]; then
  echo "sin cambios, nada que commitear"
  exit 0
fi

git add -- "${FILES[@]}"
git commit -m "chore(assets): regenerar whoami, radares y telemetría"
git push
