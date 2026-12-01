# skill-learner memory

Read at the start of every run and update at the end. Keep it current: replace stale lines, don't pile up duplicates.

## Ledger (processed sources)

| Date | Source | Topic folder | Target skill | Result |
|---|---|---|---|---|
| 2026-11-05 | YT vthQxhjcmwA: Aston Martin DB9 Part 1 (How it's Designed) | docs/yt-car-cad | god-level-automotive-cad | done: transcript only, no frames yet |
| 2026-11-05 | YT tbZM5hW2uDI: Lamborghini Huracán breakdown (How it's Designed) | docs/yt-car-cad | god-level-automotive-cad | done: transcript only, no frames yet |
| 2026-11-05 | YT FC3c-QlDvcU: F1 vs SolidWorks time-lapse (Elite Engineers) | docs/yt-car-cad | — | skipped: music only |
| 2026-11-05 | YT 5SzT4lLX4JI: Step 1 Mercedes F1 concept (Elite Engineers) | docs/yt-car-cad | god-level-automotive-cad | pending: captions disabled; needs a local file (Whisper + frames) |
| 2026-11-05 | YT playlist PLjf_xn-4I1-cldINF_a5C1vM6sokjvZ5p, Steps 2–16 | docs/yt-car-cad | god-level-automotive-cad | pending: members-only; the user is buying membership and will supply local files |
| 2026-11-05 | GT-R series #1–#4 (local, uM7pnrTVOnE PXyUdX9GtWU pnxpwFmoxPo KkeDw7UQ5-M) | docs/yt-car-cad | ultra-god-level-car-cad | done: silent; frames+panel OCR; extraction in learnings.md "run 2" |
| 2026-11-05 | GT-R #5–#8, #17, #18, #20 (local) | docs/yt-car-cad | ultra-god-level-car-cad | done: frames read (~15–30 each) |
| 2026-11-05 | GT-R #9–#16, #19, #21 (after 35:12), #22 (local) | docs/yt-car-cad | ultra-god-level-car-cad | partial: OCR + 1–4 key frames each (spend limit); dialog values in learnings marked "not read" |

Open follow-ups:
- GT-R partial videos (#9–#16, #19, #21 after 35:12, #22): read more frames at the "not read" points in
  learnings.md run 2. Use `panel_firsts.txt` to pick frames. Everything is already on disk in `local_out/`.
- Pull frames for DB9 and Huracán, if the user provides local copies, to resolve the gaps listed in
  `docs/yt-car-cad/learnings.md` (roof patch boundaries, the Huracán side/fender patch edges, the DB9 24:21 and
  45:05 steps).

## Pipeline

**Topic folders:**
- `docs/yt-car-cad/` holds car-body CAD sources.
- For a new topic, create `docs/<topic>/` with the same layout: `README.md`, `videos.json`, `transcripts/`,
  `local_videos/`, `local_out/`, `learnings.md`. Copy the two scripts in, or call them with `--out`.

**YouTube (public):**
- Command: `py docs/yt-car-cad/fetch.py --out docs/<topic> <url> [<url> ...]` (videos or playlist URLs).
- It uses `yt-dlp` (metadata, chapters, playlist listing) and `youtube-transcript-api` (captions).
- It merges into `videos.json` and skips videos that already have a transcript.
- No hosted API is needed.

**Local video files** (members-only, captions disabled, or anything downloaded):
- The user drops them in `docs/<topic>/local_videos/`.
- Command: `py docs/yt-car-cad/process_local.py [files...]`. With no arguments it processes every file in
  `docs/yt-car-cad/local_videos/`.
- Output goes to `docs/yt-car-cad/local_out/<stem>/`: `transcript.txt` and `frames/t<mmm>m<ss>s.jpg`.
- Transcription: faster-whisper `large-v3-turbo` on CUDA (RTX 4060, 8 GB), float16; the CPU fallback uses `medium`.
- Frames: a frame at each scene change (at least 4 s apart), and at least one every 20 s.
- It skips work already done. `process_local.py` writes only under `docs/yt-car-cad/local_out/`; for another
  topic, copy the script into that topic folder.

**Installed (user site, Python 3.10):** yt-dlp, youtube-transcript-api, faster-whisper, imageio-ffmpeg (which
bundles ffmpeg 9), nvidia-cublas-cu12, nvidia-cudnn-cu12 9.x. The Whisper model is cached in the Hugging Face
cache.

**Silent or music-only videos** (Whisper returns 0–1 segments). Frames carry everything, so run these OCR steps
(Windows OCR via `winocr`, installed in the user site):
- `py docs/yt-car-cad/ocr_panels.py <order.txt>`: OCRs the left panel (tree / PropertyManager) of every frame into
  `local_out/<stem>/panel_ocr.txt`. It takes about 1 s per frame.
- `py docs/yt-car-cad/ocr_firsts.py <order.txt>`: writes `panel_firsts.txt`, the first time each feature name or
  dialog option appears. Grep it, then pick frames by event.
- `ocr_captions.py`: OCRs the on-screen caption band. It gave little on the GT-R series.
- `<order.txt>` holds one video path per line, in playlist order.
- Read frames downscaled to 1280×720 (PIL) to save tokens.

**Backups:** `docs/skill-backups/<skill>_<date>_<reason>/`. Existing backups: `god-level-automotive-cad_2026-11-05_pre-yt/`
and `god-level-automotive-cad_2026-11-05_base-for-ultra/` (the base snapshot for the new skill).

## Skill-update rules

**General (every skill):**
- Back up first. Don't prune existing content much; merge and refine instead. Keep the section numbering stable
  and add subsections.
- Tag every technique **[verified]** (proven in a real build in this workspace), **[untested]** (from outside
  sources; give a fallback) or **[manual]** (a UI-only check for the user). Outside knowledge is never
  **[verified]**.
- Cite sources briefly inline, for example `(DB9 vthQxhjcmwA 13:08)`.
- For each UI feature, name the likely SolidWorks 2018 API call, or write "confirm with sw_api_help".
- `SKILL.md`: concise (under about 90 lines), valid YAML frontmatter, and a description with clear trigger
  phrases. Details go in `reference.md`.
- Keep each skill's quality-report rule (passed / skipped with reason / needs manual check) and its checklist.

**Environment facts (keep these true in every skill):**
- SolidWorks **2018, API v26**, driven by the `solidworks` MCP server. Not 2025.
- Tool timeout 180 s. Long builds run through `sw_run_python` with `exec(open(...).read(), dict(globals()))`,
  log to a file and poll it. Use dev mode (`CAR_DEV` / `CAR_ONLY` / `CAR_STOP_AFTER`) to test stages.
- No G2 "curvature to face" in the 2018 loft API, so lofts are G1. Zebra Stripes is **[manual]**.
- About 4 GB of SolidWorks memory growth per full car build. Restart SolidWorks between full builds.

**god-level-automotive-cad:**
- The user wants 1:1 maximum detail by default. Print scaling is optional and only on request.
- Main route: patch-based surfacing (curve network → Boundary Surface patches), gated by the dev-mode probe in
  reference §2.3.1. Fallback: **[verified]** station lofts (§2.1). The reference implementation is
  `projects/bmw-m5/v2/` (`carlib.py`, `build_m5.py`).
- Panel gaps are 3–4 mm with 0.8–1.2 mm edge rolls. A split line is never the finished gap.
- `solidworks-photogrammetry` is archived in `docs/archived-skills/`.

**ultra-god-level-car-cad** (created 2026-11-05):
- It is a superset of `god-level-automotive-cad`: the same rules and section numbering, plus GT-R additions tagged
  **[RB, untested]** (renamed from [GTR]; RB = reference build, cite RB#N mm:ss; skill is car-agnostic) (§1.1 step 6, §2.2 step 8, §2.3.3–2.3.5, §2.4.6 step 8, §2.4.7–2.4.8, §2.5, the ends of §3.x,
  §3.6.1, and the §4.3 rows).
- New car learnings go here first. The old skill is unchanged and may be retired or narrowed by the user; don't do
  that unasked.
- GT-R dimensions are at the author's ~1:4.4 scale. The GT-R cosmetic shut-line band is construction only, never the
  finished gap.

**fixture-dfm:** follow `CLAUDE.md` and that skill's own conventions. Nothing learned for it yet.

## Lessons

- `py -I` hides user-site packages, so run the scripts with plain `py`.
- ffmpeg 9 removed `-vsync`; use `-fps_mode vfr` (already fixed in `process_local.py`).
- On Windows, the pip-installed CUDA DLLs must be added with `os.add_dll_directory` (done in `process_local.py`).
- Print UTF-8 output with `PYTHONIOENCODING=utf-8`; the default cp1252 console fails on emoji in titles.
- YouTube "This video is available to…" means members-only. "Subtitles are disabled" means the uploader turned
  captions off. Neither can be fetched; both need local files.
- Run Whisper and frame extraction as two parallel processes (GPU and CPU). The scratch runner imports
  `process_local` functions. A full 22-video series finishes in about 30 min.
- Don't spawn 5–6 frame-reading subagents at once. They hit the spend limit together (about 330k tokens each).
  Run them 2–3 at a time with an explicit frame budget, and write learnings and the ledger after each batch. A
  cut-off agent can still be asked through SendMessage to hand back what it has.
- Heredocs with many quotes and backticks can break the bash wrapper. Write long text with the Write tool to the
  scratchpad, then `cat >>`.
- Never chain `python -` (it waits on stdin) in a command.
- Tutorial authors may record on newer SolidWorks (GT-R: 2021 SP0, #22 on 2025 SP1.2). Read the status bar and
  flag newer-only options.
- Expert speech in surfacing tutorials is thin (about 40 words a minute). Frames carry most of the method, so
  always pair a transcript with frames when the video is available locally.
