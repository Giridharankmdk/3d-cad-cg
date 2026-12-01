---
name: github-backup-repo
description: CAD-3D workspace is a git repo pushed to github.com/Giridharankmdk/3d-cad-cg (public); memory backup lives in claude-memory/
metadata:
  node_type: memory
  type: reference
  originSessionId: a00134fe-954b-4cb9-b9dc-e47656303f6d
  modified: 2026-12-01T21:45:32.757Z
---

CAD-3D workspace = git repo, remote https://github.com/Giridharankmdk/3d-cad-cg (PUBLIC), branch main. First push 2026-12-02.

- `claude-memory/project-memory/` = copy of this memory folder; `claude-memory/global-CLAUDE.md` = copy of ~/.claude/CLAUDE.md;
  `claude-memory/README.md` has restore steps.
- Excluded by .gitignore (user's choice): `projects/`, `secret - 3d cad car/`, `tools/`, venvs/caches,
  `docs/yt-car-cad/local_videos/` and `local_out/`.

**How to apply:** when memories change and the user wants a backup, re-copy them into `claude-memory/`, commit, push.
Never commit `projects/` or the secret car folder. Repo is public, so keep secrets out of commits.
