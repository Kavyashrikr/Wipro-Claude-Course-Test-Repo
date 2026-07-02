# Project 3 — Troubleshooting

## GitHub MCP 401/403

- Regenerate PAT with `repo` + `workflow` scopes
- Use `${GITHUB_PERSONAL_ACCESS_TOKEN}` in settings.json — never hardcode

## Hooks not firing

- Restart `claude` after editing `.claude/settings.json`
- `chmod +x scripts/hooks/*.sh`
- PostToolUse matcher must include `Write|Edit|MultiEdit`

## Bandit not installed

```bash
pip install bandit
bandit --version
```

## CI workflow never triggers

- Workflow must be on default branch or feature branch with open PR to `main`
- Check `paths:` filter includes your changed `.py` files
- `OPENROUTER_API_KEY` secret must exist in repo Settings → Actions

## compliance-scoring score 0

- Headless `claude` failed — check Actions log for auth errors
- Verify `ANTHROPIC_API_KEY=""` in workflow env block

## validate_p3.py fails

Run from repo root:
```bash
python M6_P3_GitHub_CI_CD_Gate/starter_files/validate_p3.py
```

Default checks `M6_P3_GitHub_CI_CD_Gate/workspace/`.
