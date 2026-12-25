# claude-self-lern

A small Claude Code skill with a helper script. Claude keeps an append-only lessons-learned file: after each finished task it adds a short retrospective (what went wrong, what to do better, what went well, one rule). The one-line rules are loaded into context at every session start.

The skill text, the script's messages and its option names are German.

## Install as a plugin (recommended)

```
/plugin marketplace add xXUltraGoldXx/claude-plugins
/plugin install self-lern@ultragold
```

Skill, SessionStart hook and CLI come with the plugin. Update with `claude plugin marketplace update ultragold`, then `claude plugin update self-lern@ultragold`.

## Install manually (Linux, macOS)

Needs Python 3.9+. Use the plugin or this, not both, or the hook runs twice.

```bash
git clone https://github.com/xXUltraGoldXx/claude-self-lern.git
cd claude-self-lern
./install.sh
```

It copies the script to `~/.local/bin` and the skill to `~/.claude/skills/self-lern`, then prints the hook to add to your `settings.json`. It does not edit that file. `~/.local/bin` has to be on your `PATH`.

## Usage

| Command | Effect |
|---|---|
| `self-lern eintrag --thema T --schief S --besser B --gut G --merke M` | append an entry: topic, what went wrong, what to do better, what went well, rule |
| `self-lern lesen [word]` | print the file, or the entries containing a word |
| `self-lern hook` | text for the SessionStart hook with the latest 40 rules |
| `self-lern selftest` | quick check on a temporary file |

The file is `~/.claude/self-lern/LERNEN.md`. Set `SELF_LERN_DATEI` to move it.

Try it with the made-up example entries:

```bash
SELF_LERN_DATEI=examples/LERNEN.md ./self-lern hook
```

## Notes

- Never write secrets or customer data into the file. It goes into context on every start.
- Read a learning file from someone else before you use it, for the same reason.
- On Windows the script runs without a file lock, so two entries written at the same time may get mixed.

## Tests

```bash
python3 -m unittest discover -s tests
```

## License

MIT, see [LICENSE](LICENSE).
