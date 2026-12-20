#!/usr/bin/env bash
# Fetch vendored upstream references into skills/ at pinned revisions.
# To update, change the pinned revision below and re-run this script.
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
skills="$repo_root/skills"

context7_sha="ac91d14f5e33e2f5cbae8705ffad2978ecd6f503"

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

# using-ctx7/references/context7-cli <- upstash/context7 skills/context7-cli
mkdir "$tmp/context7"
curl -fsSL "https://github.com/upstash/context7/archive/${context7_sha}.tar.gz" \
  | tar -xzf - -C "$tmp/context7" --strip-components 3 "context7-${context7_sha}/skills/context7-cli"
# The repository-root MIT license covers skills/context7-cli, which has no license file of its own.
curl -fsSL -o "$tmp/context7/LICENSE" \
  "https://raw.githubusercontent.com/upstash/context7/${context7_sha}/LICENSE"
rm -rf "$skills/using-ctx7/references/context7-cli"
mkdir -p "$skills/using-ctx7/references"
mv "$tmp/context7" "$skills/using-ctx7/references/context7-cli"

# writing-with-cognitive-rhythm/references/upstream.md
mkdir -p "$skills/writing-with-cognitive-rhythm/references"
curl -fsSL -o "$tmp/writing-with-cognitive-rhythm.md" \
  "https://gist.githubusercontent.com/k16shikano/eb2929f13ed19c97188393d297be8432/raw/a3b1e26beced71d582e13314fb6f5b179b023c76/SKILL.md"
mv "$tmp/writing-with-cognitive-rhythm.md" "$skills/writing-with-cognitive-rhythm/references/upstream.md"

# writing-japanese-tech-docs/references/upstream.md
mkdir -p "$skills/writing-japanese-tech-docs/references"
curl -fsSL -o "$tmp/writing-japanese-tech-docs.md" \
  "https://gist.githubusercontent.com/k16shikano/fd287c3133457c4fd8f5601d34aa817d/raw/8f2d57610a73efc97d743c9b0b0ecb1002e09fa4/SKILL.md"
mv "$tmp/writing-japanese-tech-docs.md" "$skills/writing-japanese-tech-docs/references/upstream.md"
