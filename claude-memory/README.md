# Claude memory backup

A copy of Claude Code's memory for this workspace, kept here so it survives a wiped or new machine.

| Path | Source on the machine |
|---|---|
| `project-memory/` | `%USERPROFILE%\.claude\projects\c--Users-Giridharan-Documents-CAD-3D\memory\` (auto-memory; `MEMORY.md` is the index) |
| `global-CLAUDE.md` | `%USERPROFILE%\.claude\CLAUDE.md` (global instructions for all projects) |
| `../.claude/agent-memory/` | the `skill-learner` agent's memory (already lives in the repo) |

## Restore

```powershell
$mem = "$env:USERPROFILE\.claude\projects\c--Users-Giridharan-Documents-CAD-3D\memory"
New-Item -ItemType Directory -Force $mem | Out-Null
Copy-Item claude-memory\project-memory\*.md $mem
Copy-Item claude-memory\global-CLAUDE.md "$env:USERPROFILE\.claude\CLAUDE.md"
```

## Refresh the backup

Copy the same files back into this folder, then commit and push.
