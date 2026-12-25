#!/bin/sh
# Kopiert Skript und Skill. settings.json bleibt unberuehrt, der Hook wird nur angezeigt.
set -eu

quelle=$(cd "$(dirname "$0")" && pwd)
bin_dir="$HOME/.local/bin"
claude_dir="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
skill_dir="$claude_dir/skills/self-lern"

command -v python3 >/dev/null || { echo "python3 fehlt" >&2; exit 1; }

mkdir -p "$bin_dir" "$skill_dir"
cp "$quelle/self-lern" "$bin_dir/self-lern"
chmod +x "$bin_dir/self-lern"
cp "$quelle/skill/SKILL.md" "$skill_dir/SKILL.md"

echo "Installiert: $bin_dir/self-lern und $skill_dir/SKILL.md"
case ":$PATH:" in
  *":$bin_dir:"*) ;;
  *) echo "Hinweis: $bin_dir liegt nicht im PATH. Der Skill ruft self-lern ohne Pfad auf." ;;
esac
cat <<HINWEIS

Noch offen: den SessionStart-Hook in $claude_dir/settings.json eintragen
(mit vorhandenen "hooks" zusammenfuehren, nicht ersetzen):

{
  "hooks": {
    "SessionStart": [
      { "hooks": [ { "type": "command", "command": "\"$bin_dir/self-lern\" hook" } ] }
    ]
  }
}
HINWEIS
