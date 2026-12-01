# YouTube car-CAD research data (collected 2026-11-05)

Source material for the `god-level-automotive-cad` skill. `fetch.py` collects it with `yt-dlp` (metadata,
chapters, playlist listing) and `youtube-transcript-api` (spoken transcripts).

- `videos.json`: every video's id, title, channel, duration, description, chapters and transcript status.
- `transcripts/<id>.txt`: timestamped spoken transcripts (English auto-captions).
- `learnings.md`: the methods extracted from the transcripts (written by the skill-update subagent).

| Video | Status |
|---|---|
| vthQxhjcmwA: Aston Martin DB9 Part 1 (How it's Designed, 61 min) | transcript, 2,530 words, 10 chapters |
| tbZM5hW2uDI: Lamborghini Huracán design-tree breakdown (How it's Designed, 30 min) | transcript, 1,235 words |
| FC3c-QlDvcU: F1 vs SolidWorks time-lapse (Elite Engineers) | music only, no use |
| 5SzT4lLX4JI: Step 1 Mercedes F1 concept (Elite Engineers) | captions disabled by the uploader |
| Steps 2–16 Mercedes F1 concept | blocked: "This video is available to…" (members-only) |

Skill backup made before the update: `docs/skill-backups/god-level-automotive-cad_2026-11-05_pre-yt/`.
