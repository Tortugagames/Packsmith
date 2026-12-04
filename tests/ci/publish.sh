#!/usr/bin/env bash
set -euo pipefail

version=$(python -c 'from packsmith import __version__; print(__version__)')
tag="v$version"
endpoint="repos/$GITHUB_REPOSITORY/releases/tags/$tag"
assets=("Packsmith-$version.zip" "Packsmith-$version.zip.sha256" "Packsmith-Recovery.pyw" "Packsmith-Recovery.pyw.sha256")
errfile=$(mktemp)
trap 'rm -f "$errfile"' EXIT

check_head() {
  current_head=$(gh api "repos/$GITHUB_REPOSITORY/branches/main" --jq .commit.sha)
  if [[ "$current_head" != "$GITHUB_SHA" ]]; then
    echo 'Candidate superseded by a newer main commit; refusing to publish.' >&2
    exit 1
  fi
}

check_head
if gh api "$endpoint" > /dev/null 2> "$errfile"; then
  echo 'Release already exists; verifying without modifying it.'
elif grep -Fq 'HTTP 404' "$errfile"; then
  (cd dist && sha256sum --check "${assets[1]}" "${assets[3]}")
  check_head
  gh release create "$tag" "dist/${assets[0]}" "dist/${assets[1]}" "dist/${assets[2]}" "dist/${assets[3]}" --target "$GITHUB_SHA" --title "Packsmith $version" --generate-notes
else
  cat "$errfile" >&2
  exit 1
fi

# A successful command alone is not proof of a complete stable release.
actual_sha=$(gh api "repos/$GITHUB_REPOSITORY/commits/$tag" --jq .sha)
[[ "$actual_sha" == "$GITHUB_SHA" ]]
gh api "$endpoint" | jq -e --arg tag "$tag" --arg zip "${assets[0]}" --arg checksum "${assets[1]}" --arg recovery "${assets[2]}" --arg recovery_checksum "${assets[3]}" '
  .tag_name == $tag and .draft == false and .prerelease == false and
  ([.assets[] | select(.state == "uploaded" and .size > 0) | .name] as $uploaded |
    all([$zip, $checksum, $recovery, $recovery_checksum][]; . as $name | $uploaded | index($name) != null))
'
