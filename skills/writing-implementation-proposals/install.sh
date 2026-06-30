#!/usr/bin/env bash
# Link this skill into the skills directory of each supported runtime.
# Safe to re-run; never overwrites an existing non-matching entry.
set -euo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
NAME="$(basename "$SRC")"

targets=(
  "$HOME/.claude/skills"          # Claude Code
  "$HOME/.agents/skills"          # Codex / Copilot CLI / Gemini CLI (cross-runtime alias)
  "$HOME/.config/opencode/skill"  # opencode
)

echo "Source: $SRC"
for dir in "${targets[@]}"; do
  link="$dir/$NAME"
  # already the canonical location itself
  if [ "$link" = "$SRC" ]; then
    echo "= $link (source, skipping)"
    continue
  fi
  # already correctly linked
  if [ -L "$link" ] && [ "$(readlink "$link")" = "$SRC" ]; then
    echo "= $link (already linked)"
    continue
  fi
  if [ -e "$link" ] || [ -L "$link" ]; then
    echo "! $link exists and differs — leaving it (remove it to re-link)"
    continue
  fi
  mkdir -p "$dir"
  ln -s "$SRC" "$link"
  echo "+ linked $link -> $SRC"
done

echo
echo "Done. Restart your agent so it discovers the skill."
echo "Then install deps:  pip3 install -r \"$SRC/scripts/requirements.txt\""
